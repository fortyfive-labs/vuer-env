"""Batched ``DummySlam`` core: N envs on one device, torch only (no per-env Python loop).

``BatchedDummySlam`` is the ``DummySlam`` of ``num_envs`` envs for GPU training
(mjlab, ``VecEnv``): the pose is given (sim ground truth from ``qpos``, plus
optional ``BatchedDrift``), the map is one static occupancy grid shared by every
env, and the controller is the go-to-pose rule of ``vuer_env.base_route.GoToPose``
(the one of ``DummySlam``, the base options and the studio) written with tensors.
``tests/test_slam_batched.py`` checks it against ``GoToPose`` step by step.

This module imports only ``math``, ``numpy`` and ``torch`` (no other vuer_env
module), so a training venv without the vuer_env runtime dependencies can load it
by path. Tuning comes from any object with the ``GoToPoseConfig`` fields.

Per env (tensors on ``device``):

* ``set_goals(mask, goals, modes, poses)``: new goals (map frame) for the envs in
  ``mask``; a goal whose cell or straight path is occupied is ``blocked``.
* ``cancel(mask)``, ``reset(mask)``.
* ``step(poses, dt) -> commands (N, 3)``: base velocities (vx, vy, wz), base frame.
* ``nav(poses)``: ``{"pose", "goal" (NaN without one), "status" (int8 index into
  NAV_STATUSES), "ready", "frame_id", "path" (N, K, 2)}``.
"""

from __future__ import annotations

import math

import numpy as np

try:  # the batched core needs torch; importing this module does not (vuer-env has no torch)
    import torch
except ImportError:  # pragma: no cover - exercised by scripts/check_dists.py
    torch = None


def _need_torch() -> None:
    if torch is None:
        raise ImportError("vuer_env.slam.batched needs torch (pip install torch)")


# The same tuple as vuer_env.slam.base.NAV_STATUSES (a test checks it).
NAV_STATUSES = ("idle", "planning", "moving", "arrived", "blocked", "lost")
IDLE, PLANNING, MOVING, ARRIVED, BLOCKED, LOST = range(6)
HOLONOMIC, HEADING = 0, 1
# GoToPose phases.
MOVE, TURN, DRIVE, ALIGN, REACHED = range(5)
OCCUPIED_THRESHOLD = 65
UNKNOWN = 255
CONFIG_FIELDS = (
    "max_velocity",
    "max_acceleration",
    "position_gain",
    "yaw_gain",
    "position_tolerance_m",
    "yaw_tolerance_rad",
    "face_tolerance_rad",
    "reface_rad",
    "near_m",
    "min_turn_rad_s",
    "min_speed_m_s",
)


def wrap(a: torch.Tensor) -> torch.Tensor:
    return torch.atan2(torch.sin(a), torch.cos(a))


class StaticGridTensor:
    """One occupancy grid as a dense uint8 tensor: ``cells[row, col]``, row +y, col +x.

    ``origin`` (x, y, yaw) is the grid frame in the map frame (``GridGeometry``);
    cell (row, col) of the dense array is global cell (col0 + col, row0 + row).
    """

    def __init__(self, cells, origin, resolution_m: float, col0: int, row0: int, device):
        _need_torch()
        self.cells = torch.as_tensor(np.asarray(cells, np.uint8), device=device)
        self.origin = tuple(float(v) for v in origin)
        self.resolution_m = float(resolution_m)
        self.col0, self.row0 = int(col0), int(row0)

    @classmethod
    def from_static_grid(cls, grid, device) -> StaticGridTensor:
        """From a ``vuer_env.slam.StaticGrid`` (its tiles, densified once)."""
        g = grid.geometry
        tiles = grid.tiles(0)
        c = g.tile_cells
        if not tiles:
            return cls(np.full((1, 1), UNKNOWN), g.origin, g.resolution_m, 0, 0, device)
        tx0, ty0 = min(t["tx"] for t in tiles), min(t["ty"] for t in tiles)
        tx1, ty1 = max(t["tx"] for t in tiles), max(t["ty"] for t in tiles)
        cells = np.full(((ty1 - ty0 + 1) * c, (tx1 - tx0 + 1) * c), UNKNOWN, np.uint8)
        for t in tiles:
            pairs = np.frombuffer(bytes(t["rle"]), np.uint8).reshape(-1, 2)
            values = np.repeat(pairs[:, 1], pairs[:, 0].astype(int)).reshape(c, c)
            r, k = (t["ty"] - ty0) * c, (t["tx"] - tx0) * c
            cells[r : r + c, k : k + c] = values
        return cls(cells, g.origin, g.resolution_m, tx0 * c, ty0 * c, device)

    def save_npz(self, path, **extra) -> None:
        """Write the grid (and ``extra`` arrays, e.g. ``origin_pose``) to ``path`` (.npz)."""
        np.savez_compressed(
            path,
            cells=self.cells.cpu().numpy(),
            origin=np.asarray(self.origin, float),
            resolution_m=np.float64(self.resolution_m),
            col0=np.int64(self.col0),
            row0=np.int64(self.row0),
            **{k: np.asarray(v) for k, v in extra.items()},
        )

    @classmethod
    def load_npz(cls, path, device) -> StaticGridTensor:
        """A grid written by ``save_npz`` (numpy and torch only: loads in any training venv)."""
        data = np.load(path)
        return cls(
            data["cells"],
            data["origin"],
            float(data["resolution_m"]),
            int(data["col0"]),
            int(data["row0"]),
            device,
        )

    def values_at(self, xy: torch.Tensor) -> torch.Tensor:
        """Cell values at map-frame points ``(..., 2)``; 255 outside the grid."""
        ox, oy, oyaw = self.origin
        c, s = math.cos(oyaw), math.sin(oyaw)
        dx, dy = xy[..., 0] - ox, xy[..., 1] - oy
        gx, gy = c * dx + s * dy, -s * dx + c * dy
        col = torch.floor(gx / self.resolution_m).long() - self.col0
        row = torch.floor(gy / self.resolution_m).long() - self.row0
        h, w = self.cells.shape
        inside = (col >= 0) & (col < w) & (row >= 0) & (row < h)
        flat = (row.clamp(0, h - 1) * w + col.clamp(0, w - 1)).reshape(-1)
        values = self.cells.reshape(-1)[flat].reshape(col.shape)
        return torch.where(inside, values, torch.full_like(values, UNKNOWN))


class BatchedDrift:
    """``vuer_env.perturb.OdometryDrift`` for N poses (same formulas; torch random walks)."""

    def __init__(
        self,
        num_envs: int,
        device,
        *,
        scale=0.0,
        yaw_scale=0.0,
        yaw_rate_bias=0.0,
        position_walk=0.0,
        yaw_walk=0.0,
        seed: int | None = 0,
    ):
        _need_torch()
        self.scale, self.yaw_scale, self.yaw_rate_bias = scale, yaw_scale, yaw_rate_bias
        self.position_walk, self.yaw_walk = position_walk, yaw_walk
        self.generator = torch.Generator(device=device)
        if seed is not None:
            self.generator.manual_seed(int(seed))
        self.clean = torch.zeros(num_envs, 3, device=device)
        self.drifted = torch.zeros(num_envs, 3, device=device)

    def reset(self, mask: torch.Tensor, poses: torch.Tensor) -> None:
        # torch.where, not boolean indexing: no device-to-host sync per step.
        poses = poses.to(self.clean.dtype)
        self.clean = torch.where(mask[:, None], poses, self.clean)
        self.drifted = torch.where(mask[:, None], poses, self.drifted)

    def apply(self, poses: torch.Tensor, dt: float) -> torch.Tensor:
        clean = poses.to(self.clean.dtype)
        prev = self.clean
        c, s = torch.cos(prev[:, 2]), torch.sin(prev[:, 2])
        dx, dy = clean[:, 0] - prev[:, 0], clean[:, 1] - prev[:, 1]
        forward, left = c * dx + s * dy, -s * dx + c * dy
        dyaw = clean[:, 2] - prev[:, 2]
        d = self.drifted
        dt = max(0.0, float(dt))
        yaw = d[:, 2] + dyaw * (1 + self.yaw_scale) + self.yaw_rate_bias * dt
        if self.yaw_walk and dt:
            noise = torch.randn(len(d), generator=self.generator, device=d.device)
            yaw = yaw + noise * self.yaw_walk * math.sqrt(dt)
        c, s = torch.cos(d[:, 2]), torch.sin(d[:, 2])
        k = 1 + self.scale
        x = d[:, 0] + k * (c * forward - s * left)
        y = d[:, 1] + k * (s * forward + c * left)
        if self.position_walk and dt:
            noise = torch.randn(len(d), 2, generator=self.generator, device=d.device)
            x = x + noise[:, 0] * self.position_walk * math.sqrt(dt)
            y = y + noise[:, 1] * self.position_walk * math.sqrt(dt)
        self.drifted = torch.stack([x, y, yaw], dim=1)
        self.clean = clean.clone()
        return self.drifted


class BatchedDummySlam:
    """``DummySlam`` for N envs (see the module docs)."""

    def __init__(
        self,
        num_envs: int,
        device="cpu",
        *,
        config=None,
        grid: StaticGridTensor | None = None,
        robot_radius_m: float = 0.2,
        path_points: int = 16,
        drift: BatchedDrift | None = None,
        dtype=None,  # default torch.float32
        compile: bool | None = None,
        origin=(0.0, 0.0, 0.0),
    ):
        _need_torch()
        dtype = torch.float32 if dtype is None else dtype
        self.num_envs, self.device, self.dtype = int(num_envs), torch.device(device), dtype
        self.config = {name: getattr(config, name) for name in CONFIG_FIELDS} if config else {}
        if not self.config:
            raise TypeError("BatchedDummySlam needs config= (an object with GoToPoseConfig fields)")
        t = lambda v: torch.as_tensor(v, dtype=dtype, device=self.device)  # noqa: E731
        self.max_velocity = t(self.config["max_velocity"])
        self.max_acceleration = t(self.config["max_acceleration"])
        self.grid, self.robot_radius_m = grid, float(robot_radius_m)
        self.path_points, self.drift = int(path_points), drift
        n = self.num_envs
        z = lambda *shape: torch.zeros(*shape, dtype=dtype, device=self.device)  # noqa: E731
        self.goal = torch.full((n, 3), math.nan, dtype=dtype, device=self.device)
        self.start = z(n, 3)
        self.mode = torch.zeros(n, dtype=torch.long, device=self.device)
        self.phase = torch.full((n,), MOVE, dtype=torch.long, device=self.device)
        self.status = torch.zeros(n, dtype=torch.int8, device=self.device)
        self.command = z(n, 3)
        self.frame_id = torch.zeros(n, dtype=torch.long, device=self.device)
        self._offsets = self._inflation()
        # One fused tick on the GPU (torch.compile); eager on the CPU (and for tests).
        if compile is None:
            compile = self.device.type == "cuda"
        self.origin = tuple(float(v) for v in origin)  # map pose of the pose-source frame
        self._compiled = torch.compile(self._step_pure, dynamic=False) if compile else None
        self._observe = (
            torch.compile(self._observe_pure, dynamic=False) if compile else self._observe_pure
        )
        self._merge = (
            torch.compile(self._merge_pure, dynamic=False) if compile else self._merge_pure
        )
        self.poses = torch.zeros(n, 3, dtype=dtype, device=self.device)

    # ---------------------------------------------------------------- goals

    def _mask(self, mask) -> torch.Tensor:
        if mask is None:
            return torch.ones(self.num_envs, dtype=torch.bool, device=self.device)
        mask = torch.as_tensor(mask, device=self.device)
        if mask.dtype != torch.bool:
            out = torch.zeros(self.num_envs, dtype=torch.bool, device=self.device)
            out[mask.long()] = True
            return out
        return mask

    def reset(self, mask=None, poses: torch.Tensor | None = None) -> None:
        mask = self._mask(mask)  # torch.where below: no device-to-host sync per step
        self.goal = torch.where(mask[:, None], torch.full_like(self.goal, math.nan), self.goal)
        self.status = torch.where(mask, torch.full_like(self.status, IDLE), self.status)
        self.command = torch.where(mask[:, None], torch.zeros_like(self.command), self.command)
        self.phase = torch.where(mask, torch.full_like(self.phase, MOVE), self.phase)
        if self.drift is not None and poses is not None:
            self.drift.reset(mask, poses)

    def cancel(self, mask) -> None:
        mask = self._mask(mask)
        self.goal = torch.where(mask[:, None], torch.full_like(self.goal, math.nan), self.goal)
        self.status = torch.where(mask, torch.full_like(self.status, IDLE), self.status)

    def set_goals(self, mask, goals: torch.Tensor, modes, poses: torch.Tensor) -> None:
        """New goals for the envs in ``mask`` (``goals``/``modes`` are full ``(N, ...)`` rows)."""
        mask = self._mask(mask)
        goals = torch.as_tensor(goals, dtype=self.dtype, device=self.device)
        modes = torch.as_tensor(modes, dtype=torch.long, device=self.device).expand(self.num_envs)
        poses = poses.to(self.dtype)
        self.goal = torch.where(mask[:, None], goals, self.goal)
        self.start = torch.where(mask[:, None], poses, self.start)
        self.mode = torch.where(mask, modes, self.mode)
        distance0 = torch.hypot(goals[:, 0] - poses[:, 0], goals[:, 1] - poses[:, 1])
        first = torch.where(
            self.mode == HOLONOMIC,
            torch.full_like(self.phase, MOVE),
            torch.where(
                distance0 < self.config["position_tolerance_m"],
                torch.full_like(self.phase, ALIGN),
                torch.full_like(self.phase, TURN),
            ),
        )
        self.phase = torch.where(mask, first, self.phase)
        blocked = self._blocked(poses, goals) & mask
        self.status = torch.where(
            mask,
            torch.where(
                blocked, torch.full_like(self.status, BLOCKED), torch.full_like(self.status, MOVING)
            ),
            self.status,
        )

    def _inflation(self) -> torch.Tensor:
        if self.grid is None or self.robot_radius_m <= 0:
            return torch.zeros(1, 2, dtype=self.dtype, device=self.device)
        r, res = self.robot_radius_m, self.grid.resolution_m
        k = max(1, int(math.ceil(r / res)))
        ox, oy = torch.meshgrid(
            torch.arange(-k, k + 1, device=self.device),
            torch.arange(-k, k + 1, device=self.device),
            indexing="xy",
        )
        offsets = torch.stack([ox.reshape(-1), oy.reshape(-1)], 1).to(self.dtype) * res
        return offsets[torch.hypot(offsets[:, 0], offsets[:, 1]) <= r + 1e-9]

    def _blocked(self, starts, goals) -> torch.Tensor:
        """True where the goal cell or the straight path (inflated) is occupied."""
        if self.grid is None:
            return torch.zeros(self.num_envs, dtype=torch.bool, device=self.device)
        length = torch.hypot(goals[:, 0] - starts[:, 0], goals[:, 1] - starts[:, 1])
        finite = torch.isfinite(length)
        n = (
            max(2, int(math.ceil(float(length[finite].max()) / (0.5 * self.grid.resolution_m))) + 1)
            if bool(finite.any())
            else 2
        )
        t = torch.linspace(0.0, 1.0, n, dtype=self.dtype, device=self.device)[None, :, None]
        line = (1 - t) * starts[:, None, :2] + t * torch.nan_to_num(goals[:, None, :2])
        points = line[:, :, None, :] + self._offsets[None, None]
        values = self.grid.values_at(points)
        hit = (values != UNKNOWN) & (values >= OCCUPIED_THRESHOLD)
        return hit.flatten(1).any(1)

    # ---------------------------------------------------------------- control (GoToPose)

    def _speed(self, distance: torch.Tensor, limit) -> torch.Tensor:
        c = self.config
        speed = torch.minimum(
            torch.clamp(c["position_gain"] * distance, max=float(limit)),
            torch.sqrt(2 * c["max_acceleration"][0] * distance.clamp(min=0.0)),
        )
        speed = torch.maximum(speed, torch.clamp(distance / 0.25, max=c["min_speed_m_s"]))
        return torch.where(distance <= 0.0, torch.zeros_like(distance), speed)

    def _turn_rate(self, error: torch.Tensor) -> torch.Tensor:
        c = self.config
        rate = torch.clamp(c["yaw_gain"] * error.abs(), max=c["max_velocity"][2])
        rate = torch.clamp(rate, min=c["min_turn_rad_s"])
        return torch.where(error.abs() > 1e-9, torch.copysign(rate, error), torch.zeros_like(error))

    def _desired(self, poses, goal, mode, phase):
        """``GoToPose._desired`` for every env: (desired command (N, 3), the new phase)."""
        c = self.config
        mv = c["max_velocity"]
        x, y, yaw = poses[:, 0], poses[:, 1], poses[:, 2]
        gx, gy, gyaw = (torch.nan_to_num(goal[:, i]) for i in range(3))
        dx, dy = gx - x, gy - y
        distance = torch.hypot(dx, dy)
        yaw_error = wrap(gyaw - yaw)
        cos, sin = torch.cos(yaw), torch.sin(yaw)
        zero = torch.zeros_like(x)

        # Holonomic.
        speed = self._speed(distance, max(mv[0], mv[1]))
        safe = distance > 1e-9
        wx = torch.where(safe, dx / distance.clamp(min=1e-12) * speed, zero)
        wy = torch.where(safe, dy / distance.clamp(min=1e-12) * speed, zero)
        vx, vy = cos * wx + sin * wy, -sin * wx + cos * wy
        scale = torch.maximum(
            torch.maximum(torch.ones_like(vx), vx.abs() / mv[0]), vy.abs() / mv[1]
        )
        vx, vy = vx / scale, vy / scale
        remaining = distance / torch.hypot(vx, vy).clamp(min=0.05)
        rate = yaw_error / remaining.clamp(min=1.0 / c["yaw_gain"])
        wz = rate.clamp(-mv[2], mv[2])
        spin = (distance < c["position_tolerance_m"]) & (yaw_error.abs() >= c["yaw_tolerance_rad"])
        wz = torch.where(spin, self._turn_rate(yaw_error), wz)
        holonomic = torch.stack([vx, vy, wz], 1)

        # Heading-directed (forward legs: no face target).
        start_phase = phase
        travel = torch.atan2(dy, dx)
        heading_error = wrap(travel - yaw)
        along = dx * cos + dy * sin
        heading = mode == HEADING
        phase = torch.where(
            heading & (phase == DRIVE) & ((distance < c["position_tolerance_m"]) | (along <= 0.0)),
            torch.full_like(phase, ALIGN),
            phase,
        )
        far = distance > max(3 * c["position_tolerance_m"], c["near_m"])
        phase = torch.where(
            heading
            & ((phase == DRIVE) | (phase == ALIGN))
            & far
            & (heading_error.abs() > c["reface_rad"]),
            torch.full_like(phase, TURN),
            phase,
        )
        # Near the goal a drive with a large heading error faces the goal again.
        phase = torch.where(
            heading & (phase == DRIVE) & ~far & (heading_error.abs() > c["reface_rad"]),
            torch.full_like(phase, TURN),
            phase,
        )
        # Aligned but off to the side (align cannot close a lateral error): face it again.
        phase = torch.where(
            heading
            & (phase == ALIGN)
            & (distance >= c["position_tolerance_m"])
            & (yaw_error.abs() < c["yaw_tolerance_rad"])
            & (along.abs() < 0.5 * c["position_tolerance_m"]),
            torch.full_like(phase, TURN),
            phase,
        )
        turning = heading & (phase == TURN)
        to_align = turning & (distance < c["position_tolerance_m"])
        to_drive = turning & ~to_align & (heading_error.abs() < c["face_tolerance_rad"])
        phase = torch.where(to_align, torch.full_like(phase, ALIGN), phase)
        phase = torch.where(to_drive, torch.full_like(phase, DRIVE), phase)
        turn_cmd = torch.stack([zero, zero, self._turn_rate(heading_error)], 1)
        drive_vx = self._speed(along, mv[0]) * torch.cos(heading_error).clamp(min=0.0)
        drive_wz = torch.where(
            distance > c["near_m"], (c["yaw_gain"] * heading_error).clamp(-mv[2], mv[2]), zero
        )
        drive_cmd = torch.stack([drive_vx, zero, drive_wz], 1)
        align_vx = (c["position_gain"] * along).clamp(-0.1, 0.1)
        align_wz = torch.where(
            yaw_error.abs() >= c["yaw_tolerance_rad"], self._turn_rate(yaw_error), zero
        )
        align_cmd = torch.stack([align_vx, zero, align_wz], 1)
        heading_cmd = torch.where(
            (phase == TURN)[:, None],
            turn_cmd,
            torch.where((phase == DRIVE)[:, None], drive_cmd, align_cmd),
        )
        phase = torch.where(heading, phase, start_phase)
        return torch.where(heading[:, None], heading_cmd, holonomic), phase

    def _step_pure(self, poses, goal, mode, phase, status, command, limit):
        """One tick of every env as a pure function of tensors (``torch.compile`` fuses it)."""
        c = self.config
        moving = status == MOVING
        gx, gy, gyaw = (torch.nan_to_num(goal[:, i]) for i in range(3))
        distance = torch.hypot(gx - poses[:, 0], gy - poses[:, 1])
        yaw_error = wrap(gyaw - poses[:, 2])
        reached = (
            moving
            & (distance < c["position_tolerance_m"])
            & (yaw_error.abs() < c["yaw_tolerance_rad"])
        )
        desired, phase = self._desired(poses, goal, mode, phase)
        toward = command + torch.clamp(desired - command, -limit, limit)
        no_vy = torch.tensor([1.0, 0.0, 1.0], dtype=command.dtype, device=command.device)
        toward = torch.where((mode == HEADING)[:, None], toward * no_vy, toward)
        brake = command - torch.clamp(command, -limit, limit)
        command = torch.where(moving[:, None], toward, brake)
        command = torch.where(reached[:, None], torch.zeros_like(command), command)
        status = torch.where(reached, torch.full_like(status, ARRIVED), status)
        goal = torch.where(reached[:, None], torch.full_like(goal, math.nan), goal)
        return command, status, goal, phase

    def step(self, poses: torch.Tensor, dt: float) -> torch.Tensor:
        """Base velocities for this tick (``poses``: the map-frame poses before the step)."""
        poses = poses.to(self.device, self.dtype)
        if self.drift is not None:
            poses = self.drift.apply(poses, dt)
        limit = self.max_acceleration * max(float(dt), 0.0)
        step = self._compiled or self._step_pure
        self.command, self.status, self.goal, self.phase = step(
            poses, self.goal, self.mode, self.phase, self.status, self.command, limit
        )
        return self.command

    # ---------------------------------------------------------------- VecEnv steps

    def to_map(self, raw: torch.Tensor) -> torch.Tensor:
        """Map-frame poses of source-frame poses (``origin`` * ``raw``)."""
        ox, oy, oyaw = self.origin
        c, s = math.cos(oyaw), math.sin(oyaw)
        raw = raw.to(self.dtype)
        x = ox + c * raw[:, 0] - s * raw[:, 1]
        y = oy + s * raw[:, 0] + c * raw[:, 1]
        return torch.stack([x, y, wrap(raw[:, 2] + oyaw)], 1)

    def _observe_pure(self, raw, done, goal, status, command, phase):
        poses = self.to_map(raw)
        goal = torch.where(done[:, None], torch.full_like(goal, math.nan), goal)
        status = torch.where(done, torch.full_like(status, IDLE), status)
        command = torch.where(done[:, None], torch.zeros_like(command), command)
        phase = torch.where(done, torch.full_like(phase, MOVE), phase)
        t = torch.linspace(0.0, 1.0, self.path_points, dtype=self.dtype, device=poses.device)[
            None, :, None
        ]
        path = (1 - t) * poses[:, None, :2] + t * torch.nan_to_num(goal[:, None, :2])
        path = torch.where((status == MOVING)[:, None, None], path, torch.full_like(path, math.nan))
        return poses, goal, status, command, phase, path

    def observe(
        self, raw: torch.Tensor, done: torch.Tensor | None = None
    ) -> dict[str, torch.Tensor]:
        """After a VecEnv step: map-frame poses from ``raw`` (source frame), reset the
        ``done`` envs, and ``obs["nav"]``. One fused call on the GPU."""
        if done is None:
            done = torch.zeros(self.num_envs, dtype=torch.bool, device=self.device)
        poses, self.goal, self.status, self.command, self.phase, path = self._observe(
            raw.to(self.device),
            done.to(self.device),
            self.goal,
            self.status,
            self.command,
            self.phase,
        )
        if self.drift is not None:
            self.drift.reset(done, poses)
        self.poses = poses
        shown = self.drift.drifted if self.drift is not None else poses
        return {
            "pose": shown,
            "goal": self.goal,
            "status": self.status,
            "ready": torch.ones(self.num_envs, dtype=torch.int8, device=self.device),
            "frame_id": self.frame_id,
            "path": path,
        }

    def _merge_pure(self, command, status, chassis):
        driving = (status == MOVING) | (command.abs().sum(1) > 0)  # moving or braking
        return torch.where(driving[:, None], command, chassis.to(command.dtype))

    def merge(self, chassis: torch.Tensor | None) -> torch.Tensor:
        """The base command of each env: this wrapper's where it drives, else ``chassis``."""
        if chassis is None:
            return self.command
        return self._merge(self.command, self.status, chassis.to(self.device))

    # ---------------------------------------------------------------- observation

    def nav(self, poses: torch.Tensor) -> dict[str, torch.Tensor]:
        poses = poses.to(self.device, self.dtype)
        if self.drift is not None:
            poses = self.drift.drifted
        t = torch.linspace(0.0, 1.0, self.path_points, dtype=self.dtype, device=self.device)[
            None, :, None
        ]
        path = (1 - t) * poses[:, None, :2] + t * torch.nan_to_num(self.goal[:, None, :2])
        path = torch.where(
            (self.status == MOVING)[:, None, None], path, torch.full_like(path, math.nan)
        )
        return {
            "pose": poses,
            "goal": self.goal.clone(),
            "status": self.status.clone(),
            "ready": torch.ones(self.num_envs, dtype=torch.int8, device=self.device),
            "frame_id": self.frame_id.clone(),
            "path": path,
        }


__all__ = [
    "NAV_STATUSES",
    "BatchedDrift",
    "BatchedDummySlam",
    "StaticGridTensor",
]
