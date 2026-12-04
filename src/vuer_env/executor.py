"""Per-part command executor: one model for the sim base envs and the robot/sim workers.

This module is pure (numpy only). It imports no robot, no simulator and no I/O.
The sim base envs (``rigs.sim``) and the ``SafetyCore`` of the control workers
(``rigs.safety``) use it, so sim and robot run the same commands the same way.

Each part holds one command. A new command for a part replaces its active
command (a rejected command also replaces it: the part holds its setpoint).
Parts without a new command keep theirs. Modes per part:

* ``joint_position`` (instant): ``[q...]``, the setpoint at the next tick.
* ``joint_trajectory`` (lookahead): ``{"t": [s...], "q": [[...], ...]}``, ``t`` in
  seconds from receipt, strictly increasing. Cubic (Hermite) segments join the
  knots. The path starts at the current setpoint and its velocity at ``t = 0``
  (or jumps to the first knot when ``t[0] == 0``) and stops at the last knot.
  Inner knot velocities are the mean of the two adjacent slopes, or zero where
  the slopes change sign (no overshoot at a turn).
* ``joint_goal`` (lookahead): ``[q...]``. A time-optimal trapezoidal move from
  rest along the straight joint-space line at the velocity and acceleration
  limits (all joints start and stop together). When the part moves too fast
  for that move: the shortest cubic from the current motion that is in the limits. There is no
  jerk limit (Ruckig is not used). Use it for one move. A stream of goals stutters:
  each new goal plans a path that ends at rest.
* ``joint_follow`` (streaming): ``[q...]``. The part follows the latest target.
  Two stages run each tick. (1) A reference moves on a straight line from its
  current value to the new target, over the time since the previous target
  (at most ``FOLLOW_RAMP_S``). So a 40 Hz stair of targets becomes a ramp.
  (2) Each joint moves toward the reference as fast as the velocity and
  acceleration limits allow, and brakes in time to stop at it (``follow_step``).
  A new target starts from the current setpoint and velocity, so the motion
  stays smooth while targets stream in. When the stream stops, the part stops
  at the last target, without overshoot. The joints do not move together on a
  straight line. A target outside the position limits is rejected; the part
  then brakes to rest.

Tick rule: tick ``k`` (k = 1, 2, ...) after receipt sets the sample at
``k * tick_s``; the last tick is clamped to the end of the command.

Limits: position, velocity and acceleration per joint; velocity and
acceleration are multiplied by ``velocity_scale``. A command is checked on
every tick before it is accepted (lookahead: each tick and the stop after the
end; instant: the position and the jump from the current setpoint, which must
not exceed ``velocity * tick_s``). An out-of-limit command is rejected with a
reason. It is never slowed, clipped or smoothed. A malformed command (wrong
shape, not finite, times not increasing) raises ``ValueError``.

Status per part: ``{"mode", "state", "reason", "progress"}`` with ``state`` in
``active | done | rejected`` and ``mode`` ``hold`` before the first command.
"""

from __future__ import annotations

import math
from collections.abc import Mapping, Sequence
from dataclasses import dataclass, field
from typing import Any

import numpy as np

HOLD = "hold"
INSTANT = "joint_position"
TRAJECTORY = "joint_trajectory"
GOAL = "joint_goal"
FOLLOW = "joint_follow"
JOINT_MODES = (INSTANT, TRAJECTORY, GOAL, FOLLOW)
LOOKAHEAD = (TRAJECTORY, GOAL)
BASE_VELOCITY = "velocity"

# Placeholder until the timing calibration measures acceleration limits: the
# acceleration limit of a joint is this factor times its velocity limit (the
# joint reaches its velocity limit in 0.2 s). Used for every joint without a
# measured value, in the sim and on the robot.
ACCELERATION_PER_VELOCITY = 5.0
# Longest time over which joint_follow ramps its reference to a new target (s).
FOLLOW_RAMP_S = 0.1
# Longest trajectory or goal that the executor accepts (s).
MAX_DURATION_S = 600.0
EPS = 1e-9
REL_TOL = 1e-6


def placeholder_acceleration(velocity) -> np.ndarray:
    """Acceleration limits of joints without measured values: ``ACCELERATION_PER_VELOCITY`` x v."""
    return ACCELERATION_PER_VELOCITY * np.asarray(velocity, dtype=float)


@dataclass(frozen=True)
class Limits:
    """Joint limits of one part. ``acceleration=None`` uses the placeholder rule."""

    names: tuple[str, ...]
    lower: np.ndarray
    upper: np.ndarray
    velocity: np.ndarray
    acceleration: np.ndarray | None = None

    def __post_init__(self):
        n = len(self.names)
        set_ = object.__setattr__
        set_(self, "names", tuple(self.names))
        for name in ("lower", "upper", "velocity"):
            set_(self, name, _array(getattr(self, name), n, name))
        if self.acceleration is None:
            set_(self, "acceleration", placeholder_acceleration(self.velocity))
        else:
            set_(self, "acceleration", _array(self.acceleration, n, "acceleration"))
        if np.any(self.velocity <= 0) or np.any(self.acceleration <= 0):
            raise ValueError("velocity and acceleration limits must be positive")

    def scaled(self, scale: float) -> Limits:
        """Velocity and acceleration times ``scale`` (the ``velocity_scale`` launch parameter)."""
        if not (math.isfinite(scale) and scale > 0):
            raise ValueError(f"velocity_scale must be > 0, not {scale!r}")
        return Limits(
            self.names, self.lower, self.upper, self.velocity * scale, self.acceleration * scale
        )


def _array(values, n: int, name: str) -> np.ndarray:
    array = np.asarray(values, dtype=float).reshape(-1)
    if array.shape != (n,):
        raise ValueError(f"{name} needs {n} values")
    return array


# ---------------------------------------------------------------------------- motions


class Hermite:
    """Cubic segments through knots ``(times, knots, velocities)``; holds the ends outside."""

    def __init__(self, times: np.ndarray, knots: np.ndarray, velocities: np.ndarray):
        self.times, self.knots, self.velocities = times, knots, velocities
        self.duration = float(times[-1])

    def sample(self, t: float) -> np.ndarray:
        times = self.times
        if len(times) == 1 or t >= self.duration:
            return self.knots[-1].copy()
        if t <= times[0]:
            return self.knots[0].copy()
        i = min(int(np.searchsorted(times, t, side="right")) - 1, len(times) - 2)
        h = times[i + 1] - times[i]
        s = (t - times[i]) / h
        h00, h10 = 2 * s**3 - 3 * s**2 + 1, s**3 - 2 * s**2 + s
        h01, h11 = -2 * s**3 + 3 * s**2, s**3 - s**2
        return (
            h00 * self.knots[i]
            + h10 * h * self.velocities[i]
            + h01 * self.knots[i + 1]
            + h11 * h * self.velocities[i + 1]
        )


class CubicTrajectory(Hermite):
    """Cubic segments through ``(0, start)`` and the knots ``(t[i], q[i])``.

    When ``t[0] == 0`` the first knot replaces the start (a jump, at rest).
    Else the path leaves ``start`` with ``start_velocity`` (default zero).
    The velocity is zero at the last knot.
    """

    def __init__(self, start, t, q, start_velocity=None):
        start = np.asarray(start, dtype=float).reshape(-1)
        n = start.size
        try:
            times = np.asarray(t, dtype=float).reshape(-1)
            knots = np.asarray(q, dtype=float)
        except (TypeError, ValueError) as error:
            raise ValueError(f"trajectory is not numeric: {error}") from None
        if times.size == 0 or knots.shape != (times.size, n):
            raise ValueError(f"trajectory needs len(t) == len(q) >= 1 and {n} values per knot")
        if not (np.all(np.isfinite(times)) and np.all(np.isfinite(knots))):
            raise ValueError("trajectory has a value that is not finite")
        if times[0] < 0 or np.any(np.diff(times) <= 0):
            raise ValueError("trajectory times must be >= 0 and strictly increasing")
        v0 = np.zeros(n) if start_velocity is None else np.asarray(start_velocity, dtype=float)
        if times[0] > 0:
            times, knots = np.concatenate([[0.0], times]), np.vstack([start, knots])
        else:
            v0 = np.zeros(n)
        velocities = np.zeros_like(knots)
        velocities[0] = v0
        if len(times) > 2:
            slopes = np.diff(knots, axis=0) / np.diff(times)[:, None]
            left, right = slopes[:-1], slopes[1:]
            velocities[1:-1] = np.where(left * right > 0, 0.5 * (left + right), 0.0)
        super().__init__(times, knots, velocities)


class GoalProfile:
    """Time-optimal straight-line move from rest to rest, within per-joint limits.

    The path is ``start + s(t) * (goal - start)``, ``s`` from 0 to 1, with the
    largest trapezoidal ``s(t)`` that keeps each joint in its own limits.
    """

    def __init__(self, start, goal, max_velocity, max_acceleration):
        self.start = np.asarray(start, dtype=float).reshape(-1)
        self.goal = np.asarray(goal, dtype=float).reshape(-1)
        vmax = np.asarray(max_velocity, dtype=float)
        amax = np.asarray(max_acceleration, dtype=float)
        self.delta = self.goal - self.start
        moving = np.abs(self.delta) > 0
        if not np.any(moving):
            self.v = self.a = 1.0
            self.ramp = self.duration = 0.0
            return
        distance = np.abs(self.delta[moving])
        self.v = float(np.min(vmax[moving] / distance))  # path speed, 1/s
        self.a = float(np.min(amax[moving] / distance))  # path acceleration, 1/s^2
        if self.v * self.v / self.a >= 1.0:  # triangle: never reaches v
            self.ramp = math.sqrt(1.0 / self.a)
            self.v = self.a * self.ramp
            self.duration = 2.0 * self.ramp
        else:
            self.ramp = self.v / self.a
            self.duration = 2.0 * self.ramp + (1.0 - self.v * self.ramp) / self.v

    def _s(self, t: float) -> float:
        if t <= 0:
            return 0.0
        if t >= self.duration:
            return 1.0
        if t < self.ramp:
            return 0.5 * self.a * t * t
        if t <= self.duration - self.ramp:
            return 0.5 * self.a * self.ramp**2 + self.v * (t - self.ramp)
        rest = self.duration - t
        return 1.0 - 0.5 * self.a * rest * rest

    def sample(self, t: float) -> np.ndarray:
        if t >= self.duration:
            return self.goal.copy()
        return self.start + self._s(t) * self.delta


def follow_step(position, velocity, target, max_velocity, max_acceleration, dt):
    """One tick of ``joint_follow``: the next ``(position, velocity)`` toward ``target``.

    Per joint. The velocity changes by at most ``max_acceleration * dt`` and stays
    within ``max_velocity``. The joint moves at the largest speed from which it can
    still stop at the target by braking ``max_acceleration * dt`` per tick. It
    lands on the target when that is within the acceleration limit, else it
    passes the target and comes back. The target may change at any tick. A joint
    that follows targets inside the position limits stays inside them.
    ``rigs.controllers.SmoothSetpoints`` uses the same step.
    """
    q = np.asarray(position, dtype=float)
    v = np.asarray(velocity, dtype=float)
    goal = np.asarray(target, dtype=float)
    vmax = np.broadcast_to(np.asarray(max_velocity, dtype=float), q.shape)
    amax = np.broadcast_to(np.asarray(max_acceleration, dtype=float), q.shape)
    dv = amax * dt
    error = goal - q
    land_velocity = error / dt  # the velocity that lands on the target in this tick
    with np.errstate(invalid="ignore", divide="ignore", over="ignore"):
        # From speed n * dv, braking dv per tick covers dv * dt * n (n + 1) / 2.
        # The largest n that still stops at the target:
        n = (np.sqrt(1.0 + 8.0 * np.abs(error) / (dv * dt)) - 1.0) / 2.0
        wanted = np.sign(error) * np.minimum(vmax, n * dv)
        v_next = np.clip(v + np.clip(wanted - v, -dv, dv), -vmax, vmax)
    tol = REL_TOL * dv + EPS
    land = (np.abs(land_velocity - v) <= dv + tol) & (
        np.abs(land_velocity) <= np.minimum(dv, vmax) + tol
    )
    land |= ~np.isfinite(dv) & (np.abs(land_velocity) <= vmax)
    q_next = np.where(land, goal, q + np.where(np.isfinite(v_next), v_next, 0.0) * dt)
    v_next = np.where(land, land_velocity, v_next)
    return q_next, v_next


def follow_reference(command, tick: int) -> np.ndarray:
    """Reference of a ``joint_follow`` command at ``tick``: a ramp from its origin to its target."""
    ramp = command.extra.get("ramp", 0)
    if ramp <= 0 or tick - command.start_tick >= ramp:
        return command.target
    s = max(0.0, (tick - command.start_tick) / ramp)
    origin = command.extra["origin"]
    return origin + s * (command.target - origin)


def brake_step(position, velocity, max_acceleration, dt):
    """One tick of a stop: slow down by ``max_acceleration * dt``, never reverse."""
    q = np.asarray(position, dtype=float)
    v = np.asarray(velocity, dtype=float)
    dv = np.broadcast_to(np.asarray(max_acceleration, dtype=float), q.shape) * dt
    v_next = v - np.sign(v) * np.minimum(np.abs(v), dv)
    return q + v_next * dt, v_next


# ---------------------------------------------------------------------------- checks


def tick_times(duration: float, tick_s: float) -> np.ndarray:
    """Sample times of the ticks after receipt: tick_s, 2 tick_s, ..., clamped to ``duration``."""
    count = max(1, math.ceil(duration / tick_s - EPS))
    return np.minimum(np.arange(1, count + 1) * tick_s, duration)


def check_positions(part: str, q: np.ndarray, limits: Limits, times) -> str | None:
    """Reason when a row of ``q`` is outside the position limits, else None."""
    span = limits.upper - limits.lower
    tol = REL_TOL * np.where(np.isfinite(span), span, 1.0) + EPS
    q = np.atleast_2d(q)
    outside = (q < limits.lower - tol) | (q > limits.upper + tol)
    if not np.any(outside):
        return None
    k, j = np.argwhere(outside)[0]
    return (
        f"{part}: {limits.names[j]} position {q[k, j]:.4g} is outside the limits "
        f"[{limits.lower[j]:.4g}, {limits.upper[j]:.4g}] at t={times[k]:.3f} s"
    )


def _check_bound(part, limits, quantity, values, bound, times) -> str | None:
    over = np.abs(values) > bound * (1 + REL_TOL) + EPS
    if not np.any(over):
        return None
    k, j = np.argwhere(over)[0]
    return (
        f"{part}: {limits.names[j]} {quantity} {abs(values[k, j]):.4g} exceeds the limit "
        f"{bound[j]:.4g} at t={times[k]:.3f} s"
    )


def check_motion(part, motion, start, start_velocity, tick_s, limits: Limits) -> str | None:
    """Check each tick of ``motion`` and the stop after it, as the executor runs it.

    Return the reason of the first violation, or None.
    """
    times = tick_times(motion.duration, tick_s)
    q = np.array([motion.sample(float(t)) for t in times])
    reason = check_positions(part, q, limits, times)
    if reason:
        return reason
    positions = np.vstack([start, q])
    steps = np.diff(positions, axis=0) / tick_s
    velocity = np.vstack([start_velocity, steps, np.zeros_like(start)])
    all_times = np.concatenate([[0.0], times, [times[-1] + tick_s]])
    reason = _check_bound(part, limits, "velocity", velocity[1:-1], limits.velocity, times)
    if reason:
        return reason
    acceleration = np.diff(velocity, axis=0) / tick_s
    return _check_bound(
        part, limits, "acceleration", acceleration, limits.acceleration, all_times[1:]
    )


def check_jump(part, target, setpoint, tick_s, limits: Limits) -> str | None:
    """Check an instant target: position limits, and the jump from the setpoint in one tick."""
    reason = check_positions(part, target, limits, [tick_s])
    if reason:
        return reason
    jump = np.abs(np.asarray(target) - np.asarray(setpoint))
    allowed = limits.velocity * tick_s
    over = jump > allowed * (1 + REL_TOL) + EPS
    if not np.any(over):
        return None
    j = int(np.argmax(over))
    return (
        f"{part}: {limits.names[j]} target jumps {jump[j]:.4g} from the setpoint in one "
        f"{tick_s * 1e3:.4g} ms tick; velocity {jump[j] / tick_s:.4g} exceeds the limit "
        f"{limits.velocity[j]:.4g}. Stream dense targets, or use joint_trajectory or joint_goal"
    )


def check_base_velocity(value, limit=None) -> str | None:
    """Check a base ``velocity`` command ``[vx, vy, wz]``.

    ``limit`` is ``[vx, vy, wz]`` magnitudes, already scaled. The S1 base limits
    are not measured yet, so callers pass None and only finite values are checked.
    """
    if limit is None:
        return None
    v, bound = np.abs(np.asarray(value, dtype=float)), np.asarray(limit, dtype=float)
    over = v > bound * (1 + REL_TOL) + EPS
    if not np.any(over):
        return None
    j = int(np.argmax(over))
    return f"chassis: {('vx', 'vy', 'wz')[j]} {v[j]:.4g} exceeds the limit {bound[j]:.4g}"


def vector(value: Any, n: int, part: str) -> np.ndarray:
    """``value`` as ``n`` finite floats; ``ValueError`` when it is not."""
    try:
        q = np.asarray(value, dtype=float).reshape(-1)
    except (TypeError, ValueError):
        raise ValueError(f"Part {part!r} needs {n} finite values") from None
    if q.shape != (n,) or not np.all(np.isfinite(q)):
        raise ValueError(f"Part {part!r} needs {n} finite values")
    return q


# ---------------------------------------------------------------------------- executor


@dataclass
class Command:
    """The command of one part."""

    mode: str = HOLD
    state: str = "done"  # active | done | rejected
    reason: str | None = None
    motion: Any = None  # Hermite or GoalProfile for lookahead commands
    target: np.ndarray | None = None  # instant target
    start_tick: int = 0
    extra: dict = field(default_factory=dict)

    @property
    def duration(self) -> float:
        return 0.0 if self.motion is None else float(self.motion.duration)

    def status(self, tick: int, tick_s: float) -> dict[str, Any]:
        if self.state == "rejected":
            progress = 0.0
        elif self.state == "done":
            progress = 1.0
        elif self.motion is None or self.duration <= 0:
            progress = 0.0
        else:
            progress = min(1.0, max(0.0, (tick - self.start_tick) * tick_s / self.duration))
        return {"mode": self.mode, "state": self.state, "reason": self.reason, "progress": progress}


class Executor:
    """One command per part; gives the setpoint of each part at each tick.

    Time is in ticks: a command received after tick ``n`` (``now = n``) runs
    from tick ``n + 1``; ``advance(n + k)`` gives the setpoints of tick ``n + k``.
    """

    def __init__(self, limits: Mapping[str, Limits], tick_s: float):
        self.limits = dict(limits)
        self.tick_s = float(tick_s)
        self.setpoints: dict[str, np.ndarray] = {}
        self.velocities: dict[str, np.ndarray] = {}
        self.commands: dict[str, Command] = {}

    def reset(self, setpoints: Mapping[str, Sequence[float]] | None = None) -> None:
        """Hold ``setpoints`` (parts not named have no setpoint); drop every command."""
        self.setpoints = {
            p: np.asarray(q, dtype=float).copy() for p, q in (setpoints or {}).items()
        }
        self.velocities = {p: np.zeros_like(q) for p, q in self.setpoints.items()}
        self.commands = {}

    # --------------------------------------------------------------- commands

    def plan(self, part: str, mode: str, value: Any, now: int, *, start=None) -> Command:
        """Build and check one command; do not apply it.

        ``start`` gives the position of a part that has no setpoint yet (the
        measured position on the robot). Out-of-limit commands come back with
        ``state == "rejected"`` and a reason. Malformed commands raise ``ValueError``.
        """
        if part not in self.limits:
            raise ValueError(f"Unknown part {part!r}")
        if mode not in JOINT_MODES:
            raise ValueError(f"{part} supports modes {list(JOINT_MODES)}, not {mode!r}")
        limits = self.limits[part]
        n = len(limits.names)
        if mode == TRAJECTORY:
            if not isinstance(value, Mapping) or set(value) != {"t", "q"}:
                raise ValueError(f'{part} joint_trajectory needs {{"t": [...], "q": [[...]]}}')
        else:
            target = vector(value, n, part)
        q0 = self.setpoints.get(part)
        v0 = self.velocities.get(part)
        if q0 is None:
            if start is None:
                return Command(mode, "rejected", f"{part}: no current position for this part")
            q0, v0 = vector(start, n, part), np.zeros(n)
        if mode == FOLLOW:
            reason = check_positions(part, target, limits, [0.0])
            if reason:
                # Brake to rest from the current motion (see ``advance``).
                return Command(mode, "rejected", reason, extra={"start": q0, "brake": True})
            # The reference ramps from where it is now to the new target, over the
            # time since the previous target. The first target of a stream has no ramp.
            previous = self.commands.get(part)
            if previous is not None and previous.mode == FOLLOW and previous.state != "rejected":
                origin = follow_reference(previous, now)
                ramp = min(max(now - previous.start_tick, 1), self.ticks_for(FOLLOW_RAMP_S))
            else:
                origin, ramp = target, 0
            return Command(
                mode,
                "active",
                target=target,
                start_tick=now,
                extra={"start": q0, "origin": origin, "ramp": ramp},
            )
        if mode == INSTANT:
            reason = check_jump(part, target, q0, self.tick_s, limits)
            if reason:
                return Command(mode, "rejected", reason)
            return Command(mode, "active", target=target, start_tick=now, extra={"start": q0})
        if mode == TRAJECTORY:
            motion = CubicTrajectory(q0, value["t"], value["q"], v0)
        else:
            reason = check_positions(part, target, limits, [0.0])
            if reason:
                return Command(mode, "rejected", reason)
            motion = GoalProfile(q0, target, limits.velocity, limits.acceleration)
            if np.any(v0 != 0) and check_motion(part, motion, q0, v0, self.tick_s, limits):
                motion = self._goal_from_motion(part, q0, v0, target)
                if isinstance(motion, str):
                    return Command(mode, "rejected", motion)
        if motion.duration > MAX_DURATION_S:
            return Command(mode, "rejected", f"{part}: longer than {MAX_DURATION_S:.0f} s")
        reason = check_motion(part, motion, q0, v0, self.tick_s, limits)
        if reason:
            return Command(mode, "rejected", reason)
        return Command(mode, "active", motion=motion, start_tick=now, extra={"start": q0})

    def apply(self, part: str, command: Command) -> None:
        """Replace the command of ``part``. A rejected command holds the setpoint."""
        if part not in self.setpoints and command.state != "rejected":
            start = command.extra["start"]
            self.setpoints[part] = start.copy()
            self.velocities[part] = np.zeros_like(start)
        self.commands[part] = command

    def command(self, part: str, mode: str, value: Any, now: int, *, start=None) -> Command:
        """``plan`` then ``apply``."""
        command = self.plan(part, mode, value, now, start=start)
        self.apply(part, command)
        return command

    def submit(
        self,
        commands: Mapping[str, tuple[str, Any]],
        now: int,
        *,
        starts: Mapping[str, Sequence[float]] | None = None,
    ) -> dict[str, Command]:
        """Plan ``{part: (mode, value)}``, then apply all. A malformed command changes nothing."""
        starts = starts or {}
        plans = {
            part: self.plan(part, mode, value, now, start=starts.get(part))
            for part, (mode, value) in commands.items()
        }
        for part, command in plans.items():
            self.apply(part, command)
        return plans

    @staticmethod
    def lookahead_s(commands: Mapping[str, Command]) -> float | None:
        """Longest duration of the accepted lookahead commands, or None when there is none."""
        durations = [
            c.duration for c in commands.values() if c.mode in LOOKAHEAD and c.state == "active"
        ]
        return max(durations) if durations else None

    def ticks_for(self, duration: float) -> int:
        """Ticks that run a lookahead command of ``duration`` seconds to its end."""
        return max(1, math.ceil(duration / self.tick_s - EPS))

    def advance(self, tick: int) -> dict[str, np.ndarray]:
        """Setpoints of tick ``tick`` (call once per tick, in order)."""
        for part, q_old in list(self.setpoints.items()):
            command = self.commands.get(part)
            q = q_old
            limits = self.limits[part]
            if command is not None and command.mode == FOLLOW and command.state == "active":
                q, _ = follow_step(
                    q_old,
                    self.velocities[part],
                    follow_reference(command, tick),
                    limits.velocity,
                    limits.acceleration,
                    self.tick_s,
                )
                if np.array_equal(q, command.target) and np.array_equal(q, q_old):
                    command.state = "done"
            elif (
                command is not None and command.extra.get("brake") and np.any(self.velocities[part])
            ):
                q, _ = brake_step(q_old, self.velocities[part], limits.acceleration, self.tick_s)
            elif command is not None and command.state == "active":
                if command.motion is None:
                    q = command.target.copy()
                    command.state = "done"
                else:
                    elapsed = (tick - command.start_tick) * self.tick_s
                    q = command.motion.sample(min(elapsed, command.duration))
                    if elapsed >= command.duration - EPS:
                        command.state = "done"
            self.velocities[part] = (q - q_old) / self.tick_s
            self.setpoints[part] = q
        return self.setpoints

    # ----------------------------------------------------------------- status

    def status(self, part: str, tick: int) -> dict[str, Any]:
        command = self.commands.get(part) or Command()
        return command.status(tick, self.tick_s)

    def remaining_s(self, tick: int) -> float:
        """Longest remaining time of the active lookahead commands (s)."""
        remaining = 0.0
        for command in self.commands.values():
            if command.state == "active" and command.motion is not None:
                elapsed = (tick - command.start_tick) * self.tick_s
                remaining = max(remaining, command.duration - elapsed)
        return remaining

    def _goal_from_motion(self, part, q0, v0, goal):
        """Goal while the part moves: the shortest cubic from (q0, v0) that is in the limits.

        Not time-optimal (a jerk-limited planner such as Ruckig would be). Return
        the motion, or the reason when no such cubic exists.
        """
        limits = self.limits[part]
        rest = GoalProfile(q0, goal, limits.velocity, limits.acceleration)
        duration = max(rest.duration, self.tick_s)
        reason = None
        for _ in range(200):
            motion = Hermite(
                np.array([0.0, duration]), np.vstack([q0, goal]), np.vstack([v0, np.zeros_like(v0)])
            )
            reason = check_motion(part, motion, q0, v0, self.tick_s, limits)
            if reason is None:
                return motion
            duration *= 1.05
        return f"{part}: no goal path from the current motion: {reason}"
