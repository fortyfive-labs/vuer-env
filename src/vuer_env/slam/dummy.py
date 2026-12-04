"""``DummySlam``: the ``Slam`` interface with a given pose and a given map.

The pose comes from a source, not from scan matching:

* ``"auto"`` (default): the sim ground truth when the observation has it
  (``obs["ground_truth"]["pose"]``, or the clean pose that ``OdometryDrift``
  keeps in ``obs["ground_truth"][key]``), else the odometry
  (``obs["odometry"]["pose"]``, else ``obs["chassis"]["pose"]``). Replay and
  other backends without ground truth use the odometry.
* ``"ground_truth"``, ``"odometry"``, ``"chassis"``: that entry only.
* a callable ``obs -> (x, y, yaw) | None``.

``drift`` (a ``vuer_env.perturb.OdometryDrift``) adds drift and noise to that pose,
seeded (``seed``), the same model as the odometry perturbation.

The map (``grid``):

* a ``StaticGrid``: occupancy rasterised once from the scene geometry (no
  LiDAR at all; the training and test default where the scene is known);
* ``"scans"``: the LiDAR clouds of the observation integrated at the dummy pose
  (``OccupancyGrid``; needs ``cloud_to_base``);
* ``None``: no map (every cell unknown).

Planning: A* on the map for each leg of the route (``plan_on_grid``: occupied cells
inflated by ``robot_radius_m``, unknown cells free, shortened by line of sight).
Tracking: the shared go-to-pose controller (``vuer_env.base_route.RouteFollower``,
the one of the base options) over the whole route at once: the path's corners and
the route points are pass-through waypoints, and the base brakes only at a ``stop``
point and at the end (one speed profile). A route point in an occupied cell, or one
with no path, makes the route ``blocked`` (with the reason). Without a pose the
status is ``lost``.

``initial_pose``: ``None`` keeps the frame of the pose source as the map frame
(ground truth: the world frame, where a static grid of the scene is); a pose
moves the map frame so that the reset pose is ``initial_pose``.
"""

from __future__ import annotations

import json
import math
from collections import deque
from collections.abc import Callable, Mapping, Sequence
from dataclasses import dataclass, field
from typing import Any

import numpy as np

from ..base_route import GoToPoseConfig, RouteFollower, Waypoint
from ..interface import step_options
from ..occupancy import (
    UNKNOWN,
    GridGeometry,
    OccupancyMapper,
    inverse,
    rle_decode,
    rle_encode,
)
from .base import Slam, SlamCapabilities, SlamConfig, compose
from .route import RoutePoint, plan_headings, route_plan

OCCUPIED = 100
FREE = 0
OCCUPIED_THRESHOLD = 65  # percent; the occupancy of a blocking cell
MAP_FORMAT = "vuer_env.dummy_slam.map/1"
TRAJECTORY_SAMPLES = 36_000  # one hour at 10 Hz

PoseSource = Callable[[Any], "tuple[float, float, float] | None"]


# ---------------------------------------------------------------------------- pose sources


def _entry_pose(obs, *path) -> tuple[float, float, float] | None:
    value = obs
    for key in path:
        if not isinstance(value, Mapping) or key not in value:
            return None
        value = value[key]
    pose = np.asarray(value, float).reshape(-1)
    if pose.size < 3 or not np.all(np.isfinite(pose[:3])):
        return None
    return (float(pose[0]), float(pose[1]), float(pose[2]))


def ground_truth_pose(obs):
    """The sim ground truth: ``obs["ground_truth"]["pose"]`` or ``OdometryDrift``'s clean pose."""
    for path in (
        ("ground_truth", "pose"),
        ("ground_truth", "odometry", "pose"),
        ("ground_truth", "chassis", "pose"),
    ):
        pose = _entry_pose(obs, *path)
        if pose is not None:
            return pose
    return None


def odometry_pose(obs):
    """The odometry: ``obs["odometry"]["pose"]``, else ``obs["chassis"]["pose"]``."""
    return _entry_pose(obs, "odometry", "pose") or _entry_pose(obs, "chassis", "pose")


def chassis_pose(obs):
    return _entry_pose(obs, "chassis", "pose")


def auto_pose(obs):
    """Ground truth when the observation has it, else the odometry."""
    return ground_truth_pose(obs) or odometry_pose(obs)


POSE_SOURCES: dict[str, PoseSource] = {
    "auto": auto_pose,
    "ground_truth": ground_truth_pose,
    "odometry": odometry_pose,
    "chassis": chassis_pose,
}


def pose_source(pose: str | PoseSource) -> tuple[PoseSource, str]:
    if callable(pose):
        return pose, getattr(pose, "__name__", "custom")
    if pose not in POSE_SOURCES:
        raise ValueError(f"pose must be one of {sorted(POSE_SOURCES)} or a callable, not {pose!r}")
    return POSE_SOURCES[pose], pose


# ---------------------------------------------------------------------------- static grid


class StaticGrid:
    """A fixed occupancy grid in ``GridGeometry`` tiles: 0 free, 100 occupied, 255 unknown.

    Build it from planar shapes in the frame of ``geometry`` (``from_shapes``):
    ``{"type": "box", "center": (x, y), "half": (hx, hy), "yaw": a}``,
    ``{"type": "disc", "center": (x, y), "radius": r}`` and
    ``{"type": "polygon", "points": [(x, y), ...]}``. The cells inside the bounds
    of all shapes (plus ``margin_m``) and outside every shape are free; the rest
    is unknown.
    """

    def __init__(self, geometry: GridGeometry | None = None):
        self.geometry = geometry or GridGeometry()
        self.revision = 1
        self._tiles: dict[tuple[int, int], np.ndarray] = {}

    @classmethod
    def from_shapes(
        cls, shapes: Sequence[Mapping], geometry: GridGeometry | None = None, *, margin_m=0.5
    ) -> StaticGrid:
        grid = cls(geometry)
        g = grid.geometry
        polygons = [_polygon(shape) for shape in shapes]
        if not polygons:
            return grid
        corners = g.to_grid(np.concatenate(polygons))
        lo = np.floor((corners.min(0) - margin_m) / g.resolution_m).astype(int)
        hi = np.ceil((corners.max(0) + margin_m) / g.resolution_m).astype(int)
        cols = np.arange(lo[0], hi[0])
        rows = np.arange(lo[1], hi[1])
        cx, cy = np.meshgrid((cols + 0.5) * g.resolution_m, (rows + 0.5) * g.resolution_m)
        centres = g.to_frame(np.c_[cx.ravel(), cy.ravel()])
        occupied = np.zeros(len(centres), bool)
        # A cell is occupied when its centre is in a shape, or a shape passes within half a cell.
        half = 0.5 * g.resolution_m
        for shape, polygon in zip(shapes, polygons, strict=True):
            if shape.get("type") == "disc":
                d = np.hypot(*(centres - np.asarray(shape["center"], float)).T)
                occupied |= d <= float(shape["radius"]) + half
            else:
                occupied |= _inside_polygon(centres, polygon, grow=half)
        values = np.where(occupied, OCCUPIED, FREE).astype(np.uint8).reshape(len(rows), len(cols))
        grid._set_cells(rows, cols, values)
        return grid

    def _set_cells(self, rows: np.ndarray, cols: np.ndarray, values: np.ndarray) -> None:
        c = self.geometry.tile_cells
        for ty in range(int(rows[0]) // c, int(rows[-1]) // c + 1):
            for tx in range(int(cols[0]) // c, int(cols[-1]) // c + 1):
                tile = self._tiles.get((tx, ty))
                if tile is None:
                    tile = self._tiles[(tx, ty)] = np.full((c, c), UNKNOWN, np.uint8)
                r0, c0 = ty * c, tx * c
                rs = slice(max(r0, int(rows[0])), min(r0 + c, int(rows[-1]) + 1))
                cs = slice(max(c0, int(cols[0])), min(c0 + c, int(cols[-1]) + 1))
                tile[rs.start - r0 : rs.stop - r0, cs.start - c0 : cs.stop - c0] = values[
                    rs.start - int(rows[0]) : rs.stop - int(rows[0]),
                    cs.start - int(cols[0]) : cs.stop - int(cols[0]),
                ]

    def values(self, key: tuple[int, int]) -> np.ndarray:
        return self._tiles[key]

    def tiles(self, since: int = 0) -> list[dict]:
        if since >= self.revision:
            return []
        return [
            {"tx": tx, "ty": ty, "revision": self.revision, "rle": rle_encode(v)}
            for (tx, ty), v in sorted(self._tiles.items())
        ]

    def load_tiles(self, tiles: Sequence[Mapping]) -> None:
        c = self.geometry.tile_cells
        self._tiles = {(int(t["tx"]), int(t["ty"])): rle_decode(t["rle"], c) for t in tiles}
        self.revision += 1

    def clear(self) -> None:
        return None  # static: reset keeps the scene


def _polygon(shape: Mapping) -> np.ndarray:
    kind = shape.get("type")
    if kind == "box":
        hx, hy = (float(v) for v in shape["half"])
        a = float(shape.get("yaw", 0.0))
        c, s = math.cos(a), math.sin(a)
        local = np.array([[hx, hy], [-hx, hy], [-hx, -hy], [hx, -hy]])
        return local @ np.array([[c, s], [-s, c]]) + np.asarray(shape["center"], float)
    if kind == "disc":
        r = float(shape["radius"])
        return np.asarray(shape["center"], float) + np.array([[r, r], [-r, r], [-r, -r], [r, -r]])
    if kind == "polygon":
        return np.asarray(shape["points"], float).reshape(-1, 2)
    raise ValueError(f"unknown shape type {kind!r}")


def _inside_polygon(points: np.ndarray, polygon: np.ndarray, *, grow: float = 0.0) -> np.ndarray:
    """Points inside the polygon, or within ``grow`` of its edges."""
    x, y = points[:, 0], points[:, 1]
    inside = np.zeros(len(points), bool)
    near = np.zeros(len(points), bool)
    n = len(polygon)
    for i in range(n):
        (x0, y0), (x1, y1) = polygon[i], polygon[(i + 1) % n]
        crosses = (y0 > y) != (y1 > y)
        with np.errstate(divide="ignore", invalid="ignore"):
            xc = x0 + (y - y0) * (x1 - x0) / (y1 - y0)
        inside ^= crosses & (x < xc)
        if grow > 0:
            d = np.array([x1 - x0, y1 - y0])
            t = np.clip(((x - x0) * d[0] + (y - y0) * d[1]) / max(d @ d, 1e-12), 0.0, 1.0)
            near |= np.hypot(x - (x0 + t * d[0]), y - (y0 + t * d[1])) <= grow
    return inside | near


def values_at(grid, xy: np.ndarray) -> np.ndarray:
    """Cell values (255 unknown) of a ``StaticGrid`` or ``OccupancyGrid`` at frame points."""
    g = grid.geometry
    xy = np.asarray(xy, float).reshape(-1, 2)
    cells = g.cell_index(xy)
    c = g.tile_cells
    tiles = np.floor_divide(cells, c)
    local = cells - tiles * c
    out = np.full(len(xy), UNKNOWN, np.uint8)
    for key in {tuple(t) for t in tiles.tolist()}:
        try:
            values = grid.values(key)
        except KeyError:
            continue
        sel = np.all(tiles == key, axis=1)
        out[sel] = values[local[sel, 1], local[sel, 0]]
    return out


def _occupied(values: np.ndarray) -> np.ndarray:
    return (values != UNKNOWN) & (values >= OCCUPIED_THRESHOLD)


def _disc(radius: float, step: float) -> np.ndarray:
    k = max(0, int(math.ceil(radius / step)))
    ox, oy = np.meshgrid(np.arange(-k, k + 1), np.arange(-k, k + 1))
    keep = np.hypot(ox, oy) * step <= radius + 1e-9
    return np.c_[ox[keep], oy[keep]]


def plan_on_grid(
    grid,
    start,
    goal,
    *,
    robot_radius_m: float = 0.3,
    resolution_m: float = 0.1,
    margin_m: float = 1.0,
):
    """A path ``[(x, y), ...]`` from ``start`` to ``goal`` around the occupied cells, or why not.

    8-connected A* on a ``resolution_m`` grid whose cells are occupied when any map
    cell in them is (the map's resolution, max-pooled), inflated by ``robot_radius_m``;
    unknown cells are free. The path is shortened by line of sight. The start cell is
    cleared (the robot is where it is). Returns a reason string when the goal is
    occupied or unreachable.
    """
    g = grid.geometry
    start, goal = np.asarray(start, float)[:2], np.asarray(goal, float)[:2]
    fine = g.resolution_m
    factor = max(1, int(round(resolution_m / fine)))
    step = fine * factor
    # The planning window: start, goal and every known tile, plus a margin.
    points = [start, goal]
    for t in grid.tiles(0):
        size = g.tile_size_m
        points.append(g.to_frame(np.array([[t["tx"] * size, t["ty"] * size]]))[0])
        points.append(g.to_frame(np.array([[(t["tx"] + 1) * size, (t["ty"] + 1) * size]]))[0])
    points = np.asarray(points)
    lo = points.min(0) - margin_m
    width, height = (np.ceil((points.max(0) + margin_m - lo) / step).astype(int) + 1).tolist()
    # Occupancy at the map resolution, max-pooled to the planning cells.
    fx = lo[0] + (np.arange(width * factor) + 0.5) * fine
    fy = lo[1] + (np.arange(height * factor) + 0.5) * fine
    xx, yy = np.meshgrid(fx, fy)
    occ = _occupied(values_at(grid, np.c_[xx.ravel(), yy.ravel()])).reshape(
        height * factor, width * factor
    )
    occ = occ.reshape(height, factor, width, factor).any(axis=(1, 3))
    blocked = np.zeros_like(occ)
    # The clearance is from the edge of an occupied cell to the centre of a free one.
    inflation = _disc(max(robot_radius_m - 0.5 * step, 0.0), step)
    for dx, dy in inflation:
        shifted = np.roll(np.roll(occ, dy, axis=0), dx, axis=1)
        if dy > 0:
            shifted[:dy] = False
        elif dy < 0:
            shifted[dy:] = False
        if dx > 0:
            shifted[:, :dx] = False
        elif dx < 0:
            shifted[:, dx:] = False
        blocked |= shifted

    def cell(p):
        c = np.floor((p - lo) / step).astype(int)
        return int(np.clip(c[1], 0, height - 1)), int(np.clip(c[0], 0, width - 1))

    s, e = cell(start), cell(goal)
    if blocked[e]:
        return "the goal is in an occupied cell"
    for dx, dy in inflation:  # leave the start, even near a wall
        r, c = s[0] + dy, s[1] + dx
        if 0 <= r < height and 0 <= c < width and not occ[r, c]:
            blocked[r, c] = False
    blocked[s] = False

    def centre(rc):
        return lo + (np.array([rc[1], rc[0]]) + 0.5) * step

    def clear(a, b) -> bool:
        n = max(2, int(math.ceil(np.linalg.norm(b - a) / (0.5 * step))) + 1)
        t = np.linspace(0.0, 1.0, n)[:, None]
        q = np.floor(((1 - t) * a + t * b - lo) / step).astype(int)
        q[:, 0] = np.clip(q[:, 0], 0, width - 1)
        q[:, 1] = np.clip(q[:, 1], 0, height - 1)
        return not blocked[q[:, 1], q[:, 0]].any()

    if clear(start, goal):
        return [tuple(start), tuple(goal)]
    import heapq

    moves = [(dr, dc, math.hypot(dr, dc)) for dr in (-1, 0, 1) for dc in (-1, 0, 1) if dr or dc]
    cost = {s: 0.0}
    parent = {s: None}
    frontier = [(math.hypot(s[0] - e[0], s[1] - e[1]), s)]
    while frontier:
        _, current = heapq.heappop(frontier)
        if current == e:
            break
        base = cost[current]
        for dr, dc, w in moves:
            nxt = (current[0] + dr, current[1] + dc)
            if not (0 <= nxt[0] < height and 0 <= nxt[1] < width) or blocked[nxt]:
                continue
            c = base + w
            if c < cost.get(nxt, math.inf):
                cost[nxt], parent[nxt] = c, current
                heapq.heappush(frontier, (c + math.hypot(nxt[0] - e[0], nxt[1] - e[1]), nxt))
    if e not in parent:
        return "no path to the goal"
    cells = []
    node = e
    while node is not None:
        cells.append(node)
        node = parent[node]
    path = [start] + [centre(rc) for rc in reversed(cells[1:-1])] + [goal]
    # Line of sight: keep the farthest visible point from each kept point.
    out, i = [path[0]], 0
    while i < len(path) - 1:
        j = len(path) - 1
        while j > i + 1 and not clear(path[i], path[j]):
            j -= 1
        out.append(path[j])
        i = j
    return [tuple(float(v) for v in p) for p in out]


def route_waypoints(
    path, start_yaw: float, goal_yaw: float, mode: str, *, position_tolerance, yaw_tolerance
) -> list[Waypoint]:
    """``Waypoint``s of a planned path: pass-through corners, then the goal (the stop).

    Holonomic: the yaw blends from ``start_yaw`` to ``goal_yaw`` along the path length.
    Heading: each corner faces the next segment. Corners are passed as every
    pass-through waypoint (``RouteFollower``: ``pass_radius_m``); the goal needs the
    arrival tolerance.
    """
    xy = np.asarray(path, float).reshape(-1, 2)
    steps = np.linalg.norm(np.diff(xy, axis=0), axis=1)
    s = np.concatenate([[0.0], np.cumsum(steps)]) / max(float(steps.sum()), 1e-9)
    turn = math.atan2(math.sin(goal_yaw - start_yaw), math.cos(goal_yaw - start_yaw))
    waypoints = []
    for i in range(1, len(xy) - 1):
        if mode == "holonomic":
            yaw = start_yaw + s[i] * turn
        else:
            yaw = math.atan2(xy[i + 1, 1] - xy[i, 1], xy[i + 1, 0] - xy[i, 0])
        waypoints.append(Waypoint(float(xy[i, 0]), float(xy[i, 1]), float(yaw), mode))
    waypoints.append(
        Waypoint(
            float(xy[-1, 0]),
            float(xy[-1, 1]),
            float(goal_yaw),
            mode,
            position_tolerance=position_tolerance,
            yaw_tolerance=yaw_tolerance,
        )
    )
    return waypoints


# ---------------------------------------------------------------------------- DummySlam


@dataclass
class DummySlamConfig(SlamConfig):
    """``SlamConfig`` plus the pose source and the map source of ``DummySlam``."""

    pose: str | PoseSource = "auto"
    drift: Any = None  # a vuer_env.perturb.OdometryDrift, or None
    seed: int | None = 0
    grid: Any = None  # StaticGrid, "scans" or None
    geometry: GridGeometry = field(default_factory=GridGeometry)
    cloud_to_base: Mapping[str, Any] | None = None  # grid="scans": LiDAR cloud frames
    sensor_in_base: Mapping[str, Any] | None = None
    robot_radius_m: float = 0.3  # clearance of the planner (inflation of occupied cells)


class DummySlam(Slam):
    """``Slam`` with a given pose and map (see the module docs).

    ``DummySlam(env, DummySlamConfig(...))`` or ``DummySlam(env, pose=..., grid=...)``.
    """

    kind = "dummy"
    capabilities = SlamCapabilities(
        scans=False, loop_closure=False, relocalization=False, ground_truth_pose=True
    )

    def __init__(self, env, config: DummySlamConfig | None = None, **options):
        super().__init__(env)
        config = config or DummySlamConfig()
        for key, value in options.items():
            if not hasattr(config, key):
                raise TypeError(f"Unknown DummySlam option {key!r}")
            setattr(config, key, value)
        self.config = config
        inner = env.action_space
        if not hasattr(inner, "spaces") or "chassis" not in inner.spaces:
            raise TypeError("DummySlam needs an inner env with a 'chassis' action part")
        self._source, self.pose_source = pose_source(config.pose)
        twist = inner.spaces["chassis"]
        high = np.asarray(getattr(twist, "high", np.full(3, np.inf)), float).reshape(-1)[:3]
        limit = np.minimum(
            np.asarray(config.max_velocity, float), np.where(np.isfinite(high), high, np.inf)
        )
        accel = config.max_acceleration or GoToPoseConfig.max_acceleration
        self.controller = GoToPoseConfig(
            max_velocity=tuple(float(v) for v in limit),
            max_acceleration=tuple(float(v) for v in accel),
            position_tolerance_m=float(config.position_tolerance_m),
            yaw_tolerance_rad=float(config.yaw_tolerance_rad),
        )
        self._grid = self._make_grid()
        self._mapper = None
        if config.grid == "scans":
            if not config.cloud_to_base:
                raise TypeError("DummySlam(grid='scans') needs cloud_to_base")
            self._mapper = OccupancyMapper(
                config.cloud_to_base,
                config.sensor_in_base,
                pose=lambda obs: self._pose,
                geometry=config.geometry,
            )
            self._grid = self._mapper.grid
        self._frame_id = 0
        self._started = False
        self._samples: deque = deque(maxlen=TRAJECTORY_SAMPLES)
        self._reset_state()

    # ---------------------------------------------------------------- state

    def _make_grid(self):
        grid = self.config.grid
        if isinstance(grid, StaticGrid):
            return grid
        if grid in (None, "scans"):
            return StaticGrid(self.config.geometry)
        raise TypeError(f"grid must be a StaticGrid, 'scans' or None, not {grid!r}")

    def _reset_state(self) -> None:
        self._map_to_source = (0.0, 0.0, 0.0)  # map pose of the source frame
        self._pose: tuple[float, float, float] | None = None
        self._source_pose = None
        self._odometry = None
        self._drift_state = None
        self._rng = np.random.default_rng(self.config.seed)
        self._follower: RouteFollower | None = None
        self._owner: list[int] = []  # route index of each follower waypoint
        self._plan_poses = np.zeros((0, 3))
        self._plan_stops = np.zeros(0, bool)
        self._init_route()
        self._status = "idle"
        self._command = np.zeros(3)
        self._reason: str | None = None
        self._time: float | None = None
        self._last_time: float | None = None

    @property
    def grid(self):
        """The map: a ``StaticGrid`` or the scan ``OccupancyGrid``."""
        return self._grid

    # ---------------------------------------------------------------- pose

    def _measure(self, observation, dt: float):
        pose = self._source(observation)
        if pose is not None and self.config.drift is not None:
            if self._drift_state is None:
                self._drift_state = self.config.drift.reset(
                    {"odometry": {"pose": np.array(pose)}}, self._rng
                )
            obs = {"odometry": {"pose": np.array(pose, float)}}
            obs = self.config.drift.apply(obs, self._drift_state, self._rng, dt)
            pose = tuple(float(v) for v in obs["odometry"]["pose"])
        self._source_pose = pose
        self._odometry = odometry_pose(observation)
        self._pose = None if pose is None else compose(self._map_to_source, pose)
        return self._pose

    def _elapsed(self, observation, dt) -> float:
        now = observation.get("time") if isinstance(observation, Mapping) else None
        if now is None:
            return float(dt) if dt is not None else self._period()
        now = float(now)
        elapsed = 0.0 if self._last_time is None else max(0.0, now - self._last_time)
        self._last_time, self._time = now, now
        return elapsed

    # ---------------------------------------------------------------- env API

    def reset(self, *, seed=None, options=None):
        options = dict(options or {})
        initial = options.pop("initial_pose", self.config.initial_pose)
        observation, info = self.env.reset(seed=seed, options=options or None)
        keep_map = self.config.persistent and self._started
        if not keep_map:
            self._grid.clear()
            if self._mapper is not None:
                self._mapper.reset()
            self._samples.clear()
        self._reset_state()
        self._started = True
        self._elapsed(observation, 0.0)
        source = self._source(observation)
        if initial is not None and source is not None:
            self._map_to_source = compose(tuple(float(v) for v in initial), inverse(source))
        self._measure(observation, 0.0)
        return self._observe(observation, info), info

    def step(self, action=None, *, modes=None, dt=None):
        inner_action = self._action(action, dt)
        observation, reward, terminated, truncated, info = self.env.step(
            inner_action, **step_options(modes, dt)
        )
        self._measure(observation, self._elapsed(observation, dt))
        return self._observe(observation, info), reward, terminated, truncated, info

    def _action(self, action, dt) -> dict:
        if not self._started:
            raise RuntimeError("Call reset() before step()")
        action = self._nav_action(action)
        step_s = float(dt) if dt is not None else self._period()
        self._command = self._control(step_s)
        action["chassis"] = self._command.astype(np.float64)
        return action

    def _cancel_route(self) -> None:
        super()._cancel_route()
        self._follower, self._status, self._reason = None, "idle", None
        self._owner, self._plan_poses = [], np.zeros((0, 3))

    def _start_route(self, route: list[RoutePoint]) -> None:
        super()._start_route(route)
        self._follower, self._reason, self._owner = None, None, []
        self._plan_poses = np.zeros((0, 3))
        if self._pose is None:
            self._status, self._reason = "lost", "no pose"
            return
        waypoints, owner, poses, stops = [], [], [], []
        start = self._pose
        tol = (self.controller.position_tolerance_m, self.controller.yaw_tolerance_rad)
        for i, point in enumerate(route):
            plan = plan_on_grid(
                self._grid, start[:2], (point.x, point.y), robot_radius_m=self.config.robot_radius_m
            )
            if isinstance(plan, str):
                where = f"route point {i + 1}: " if len(route) > 1 else ""
                self._status, self._reason = "blocked", where + plan
                return
            leg = route_waypoints(
                plan,
                start[2],
                point.yaw,
                point.mode,
                position_tolerance=tol[0],
                yaw_tolerance=tol[1],
            )
            last = leg[-1]
            if not point.stop:  # a pass-through route point: no arrival tolerance, no stop
                leg[-1] = Waypoint(last.x, last.y, last.yaw, last.mode)
            else:
                leg[-1] = Waypoint(last.x, last.y, last.yaw, last.mode, tol[0], tol[1], stop=True)
            waypoints += leg
            owner += [i] * len(leg)
            headings = plan_headings(plan, start[2], point.yaw, point.mode)
            poses.append(headings if not poses else headings[1:])
            leg_stops = np.zeros(len(headings) - (1 if len(poses) > 1 else 0), bool)
            leg_stops[-1] = point.stop
            stops.append(leg_stops)
            start = (point.x, point.y, point.yaw)
        self._plan_poses = np.concatenate(poses)
        self._plan_stops = np.concatenate(stops)
        self._owner = owner
        self._follower = RouteFollower(waypoints, self._pose, self.controller)
        self._follower.leg.command = self._command.copy()  # continue from the current velocity
        self._status = "moving"

    def _route_plan(self) -> dict:
        if not len(self._plan_poses):
            return super()._route_plan()
        c = self.controller
        return route_plan(self._plan_poses, self._plan_stops, c.max_velocity, c.max_acceleration)

    def _brake(self, step_s: float) -> np.ndarray:
        """Toward zero at the acceleration limit (after a cancel, a lost pose, a new goal)."""
        limit = np.asarray(self.controller.max_acceleration, float) * max(step_s, 0.0)
        return self._command - np.clip(self._command, -limit, limit)

    def _control(self, step_s: float) -> np.ndarray:
        if self._follower is None or self._status != "moving":
            return self._brake(step_s)
        if self._pose is None:
            self._status, self._reason, self._follower = "lost", "no pose", None
            return self._brake(step_s)
        command = self._follower.update(self._pose, step_s)
        if self._follower.state == "reached":
            # Arrived at the end of the route: obs["nav"]["goal"] is NaN again.
            self._status, self._reason = "arrived", "goal reached within tolerance"
            self._index = len(self._route) - 1
            self._follower = None
            return np.zeros(3)
        self._index = self._owner[min(self._follower.index, len(self._owner) - 1)]
        return np.asarray(command, float)

    # ---------------------------------------------------------------- observation

    def _observe(self, observation, info):
        if self._mapper is not None and isinstance(observation, Mapping):
            self._mapper.update(observation)
        pose = self._pose
        if pose is not None and self._time is not None:
            p = dict(zip(("x", "y", "yaw"), pose, strict=True))
            self._samples.append(
                {"stamp_s": self._time, "live": p, "dead_reckoned": p, "corrected": p}
            )
        goal = None
        if self._route and self._status in ("moving", "planning"):
            target = self._route[self._index]
            goal = (target.x, target.y, target.yaw)
        nav = {
            "pose": np.array(pose if pose is not None else (np.nan,) * 3, float),
            "goal": np.array(goal if goal else (np.nan,) * 3, float),
            "status": self._status,
            "ready": int(pose is not None),
            "frame_id": self._frame_id,
        }
        if self.config.include_map:
            nav["map"] = self.map()
        nav = self._nav_keys(nav, observation)
        if isinstance(info, dict):
            info["nav"] = {
                "status": self._status,
                "command": self._command.tolist(),
                "goal_error": self._goal_error,
                "reason": self._reason,
                "slam": None,
                "pose_source": self.pose_source,
                "scans_processed": self._mapper.scans if self._mapper is not None else 0,
            }
        return {**observation, "nav": nav}

    # ---------------------------------------------------------------- map and history

    def map_tiles(self, since: int = 0) -> dict[str, Any]:
        g = self._grid.geometry
        return {
            "resolution_m": g.resolution_m,
            "tile_cells": g.tile_cells,
            "revision": int(self._grid.revision),
            "frame": g.frame,
            "tiles": self._grid.tiles(int(since)),
        }

    def map(self) -> dict[str, Any]:
        """The grid as one array (``origin`` of its low corner; axis-aligned geometry only)."""
        g = self._grid.geometry
        keys = [(t["tx"], t["ty"]) for t in self._grid.tiles(0)]
        c = g.tile_cells
        if not keys:
            return {
                "cells": np.full((0, 0), UNKNOWN, np.uint8),
                "origin": np.array(g.origin[:2], float),
                "resolution": g.resolution_m,
                "revision": int(self._grid.revision),
            }
        tx0, ty0 = min(k[0] for k in keys), min(k[1] for k in keys)
        tx1, ty1 = max(k[0] for k in keys), max(k[1] for k in keys)
        cells = np.full(((ty1 - ty0 + 1) * c, (tx1 - tx0 + 1) * c), UNKNOWN, np.uint8)
        for tx, ty in keys:
            cells[(ty - ty0) * c : (ty - ty0 + 1) * c, (tx - tx0) * c : (tx - tx0 + 1) * c] = (
                self._grid.values((tx, ty))
            )
        origin = g.to_frame(np.array([[tx0 * c * g.resolution_m, ty0 * c * g.resolution_m]]))[0]
        return {
            "cells": cells,
            "origin": origin,
            "resolution": g.resolution_m,
            "revision": int(self._grid.revision),
        }

    def trajectory(self, since_s: float | None = None) -> dict[str, Any]:
        samples = [s for s in self._samples if since_s is None or s["stamp_s"] >= since_s]
        return {"samples": samples, "keyframes": [], "graph_revision": 0}

    def loop_events(self, since: int = 0) -> list[dict[str, Any]]:
        return []  # capabilities.loop_closure is False

    def map_status(self) -> dict[str, Any]:
        relation = (
            compose(self._pose, inverse(self._source_pose))
            if self._pose is not None and self._source_pose is not None
            else self._map_to_source
        )
        return {
            "localization": "localized" if self._pose is not None else "lost",
            "segment": self._frame_id,
            "keyframes": 0,
            "loaded_keyframes": 0,
            "loop_closures": 0,
            "rejected_loops": 0,
            "graph_revision": 0,
            "map_to_odom": dict(zip(("x", "y", "yaw"), relation, strict=True)),
            "last_correction_m": 0.0,
            "pose_source": self.pose_source,
        }

    def save_map(self, path: str | None = None) -> bytes:
        g = self._grid.geometry
        data = json.dumps(
            {
                "format": MAP_FORMAT,
                "geometry": {**g.describe(), "origin": list(g.origin)},
                "tiles": [
                    {"tx": t["tx"], "ty": t["ty"], "rle": bytes(t["rle"]).hex()}
                    for t in self._grid.tiles(0)
                ],
            }
        ).encode()
        if path is not None:
            with open(path, "wb") as f:
                f.write(data)
        return data

    def load_map(self, data: bytes | str) -> int:
        if isinstance(data, str):
            with open(data, "rb") as f:
                data = f.read()
        record = json.loads(bytes(data).decode())
        if record.get("format") != MAP_FORMAT:
            raise ValueError(f"not a DummySlam map ({record.get('format')!r})")
        geometry = record["geometry"]
        g = self._grid.geometry
        if (
            abs(geometry["resolution_m"] - g.resolution_m) > 1e-9
            or geometry["tile_cells"] != g.tile_cells
        ):
            raise ValueError("the saved map has another grid geometry")
        grid = StaticGrid(g) if not isinstance(self._grid, StaticGrid) else self._grid
        grid.load_tiles([{**t, "rle": bytes.fromhex(t["rle"])} for t in record["tiles"]])
        self._grid, self._mapper = grid, None
        return len(record["tiles"])


__all__ = [
    "MAP_FORMAT",
    "POSE_SOURCES",
    "DummySlam",
    "DummySlamConfig",
    "StaticGrid",
    "auto_pose",
    "chassis_pose",
    "ground_truth_pose",
    "odometry_pose",
    "plan_on_grid",
    "pose_source",
    "route_waypoints",
    "values_at",
]
