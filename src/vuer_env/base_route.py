"""Base route following: the go-to-pose controller and the route of waypoints.

One implementation for two users: the studio navigation (``rigs.navigation``,
the fallback planner) and the base options of ``vuer_env.option.OptionEnv``
(``base_goto`` and ``base_waypoints``). This module is pure (math and numpy). It
does not see obstacles and does not localize: the caller gives the pose of the
base in the frame of the goals (the odometry frame in the options, the map
frame in the studio).

Two modes (the ``mode`` of the goal):

* ``holonomic``: translate straight to the goal and rotate at the same time
  (vx, vy and wz together). The yaw blends from the start yaw to the goal yaw
  along the way and ends at the goal yaw.
* ``heading``: turn in place to face the goal position, drive forward with
  heading correction (vy = 0), then turn in place to the goal yaw.

The command is a base velocity ``(vx, vy, wz)`` in the base frame. The caller
sends it through the safety layer (``SafetyCore``, or the executor of the env)
like any base command.

A route is a list of waypoints. ``RouteFollower`` drives them in order. Only
the last waypoint is a stop: the base brakes to zero there and must be in its
tolerance, heading included. An intermediate waypoint is pass-through by
default: the next leg starts when ``waypoint_passed`` (the base is within
``pass_radius_m`` of it, or past it along the leg), the velocity carries over
and the speed profile brakes only for the last waypoint. A holonomic leg turns
toward the heading of its waypoint while it translates, so the yaw keeps
turning toward the next heading through the route. ``stop=True`` on an
intermediate waypoint makes it a stop (the base brakes and settles there).
"""

from __future__ import annotations

import math
from dataclasses import asdict, dataclass, replace

import numpy as np

MODES = ("holonomic", "heading")
# Largest number of waypoints in one route.
MAX_WAYPOINTS = 50


def wrap(angle: float) -> float:
    """Angle in (-pi, pi]."""
    return math.atan2(math.sin(angle), math.cos(angle))


Pose = tuple[float, float, float]


@dataclass(frozen=True)
class GoToPoseConfig:
    # The S1 base limits are not measured yet; the defaults of the lidar_slam controller.
    max_velocity: tuple[float, float, float] = (0.5, 0.3, 0.6)  # vx, vy (m/s), wz (rad/s)
    max_acceleration: tuple[float, float, float] = (0.6, 0.6, 1.2)
    position_gain: float = 1.2  # 1/s
    yaw_gain: float = 1.8  # 1/s
    position_tolerance_m: float = 0.03
    yaw_tolerance_rad: float = 0.035
    face_tolerance_rad: float = 0.06  # heading mode: end of the first turn
    reface_rad: float = 0.5  # heading mode: turn again when the heading error is larger
    near_m: float = 0.12  # heading mode: no heading correction nearer than this
    min_turn_rad_s: float = 0.08  # smallest yaw rate of a turn in place (no slow tail)
    min_speed_m_s: float = 0.04  # smallest approach speed (no slow tail)
    pass_radius_m: float = 0.25  # a pass-through waypoint is passed within this distance
    # Heading mode after a pass-through waypoint: drive on in an arc while the next
    # waypoint is within this bearing; turn in place only at a sharper corner.
    follow_reface_rad: float = 1.5


def plan_path(start: Pose, goal, *, samples: int = 24) -> list[list[float]]:
    """The planned path ``[[x, y, yaw], ...]`` of the mode of ``goal``, for display.

    Holonomic: a straight line; the yaw blends linearly from the start to the goal.
    Heading: a turn in place at the start, a straight line that faces the
    direction of travel, and a turn in place at the goal.
    """
    x0, y0, yaw0 = start
    dx, dy = goal.x - x0, goal.y - y0
    distance = math.hypot(dx, dy)
    path: list[list[float]] = []
    if goal.mode == "holonomic" or distance < 1e-6:
        turn = wrap(goal.yaw - yaw0)
        for i in range(samples + 1):
            s = i / samples
            path.append([x0 + s * dx, y0 + s * dy, wrap(yaw0 + s * turn)])
        return path
    travel = math.atan2(dy, dx)

    def turn_in_place(x, y, a, b, n=6):
        delta = wrap(b - a)
        return [[x, y, wrap(a + delta * i / n)] for i in range(n + 1)]

    path += turn_in_place(x0, y0, yaw0, travel)
    for i in range(1, samples):
        s = i / samples
        path.append([x0 + s * dx, y0 + s * dy, travel])
    path += turn_in_place(goal.x, goal.y, travel, goal.yaw)
    return path


def bearing_off(position, heading: float, target) -> float:
    """|angle| between ``heading`` and the direction from ``position`` to ``target``."""
    return abs(wrap(math.atan2(target[1] - position[1], target[0] - position[0]) - heading))


def drive_direction(start: Pose, goal, face_target=None) -> int:
    """+1 (forward) or -1 (backward) for a heading-mode leg from ``start`` to ``goal``.

    Without ``face_target``, or in holonomic mode: forward. With it: the direction
    whose travel heading keeps the larger of the two target bearings (at the start
    and at the goal of the leg) smaller.
    """
    if face_target is None or getattr(goal, "mode", "holonomic") != "heading":
        return 1
    dx, dy = goal.x - start[0], goal.y - start[1]
    if math.hypot(dx, dy) < 1e-6:
        return 1
    travel = math.atan2(dy, dx)
    worst = {}
    for direction in (1, -1):
        heading = travel + (math.pi if direction < 0 else 0.0)
        worst[direction] = max(
            bearing_off(start[:2], heading, face_target),
            bearing_off((goal.x, goal.y), heading, face_target),
        )
    return 1 if worst[1] <= worst[-1] + 1e-9 else -1


def waypoint_passed(previous, waypoint, pose, pass_radius_m: float) -> bool:
    """True when the base at ``pose`` has passed the pass-through ``waypoint``.

    ``previous`` is ``(x, y)`` of the start of the leg (the previous waypoint, or
    the start pose). Passed: within ``pass_radius_m`` of the waypoint, or beyond
    it along the leg direction (the base cut the corner or overshot).
    """
    wx, wy = float(waypoint.x), float(waypoint.y)
    dx, dy = float(pose[0]) - wx, float(pose[1]) - wy
    lx, ly = wx - float(previous[0]), wy - float(previous[1])
    length = math.hypot(lx, ly)
    # A short leg passes nearer: never before its middle.
    if math.hypot(dx, dy) < min(pass_radius_m, 0.5 * length):
        return True
    if length < 1e-6:
        return False
    return dx * lx + dy * ly >= 0.0


def is_stop(waypoints, index: int) -> bool:
    """The last waypoint always stops; another one stops only with ``stop=True``."""
    return index + 1 >= len(waypoints) or bool(getattr(waypoints[index], "stop", False))


def _toward(current: float, target: float, step: float) -> float:
    return current + max(-step, min(step, target - current))


class GoToPose:
    """One goal: call ``update(pose, dt)`` once per tick; it returns ``(vx, vy, wz)``.

    ``goal`` has ``x``, ``y``, ``yaw`` and ``mode`` (a ``Waypoint`` or a
    ``rigs.navigation.NavGoal``).

    ``phase`` is ``move`` (holonomic), ``turn``, ``drive``, ``align`` (heading),
    or ``reached``.
    """

    def __init__(
        self, goal, start: Pose, config: GoToPoseConfig | None = None, *, face_target=None
    ):
        self.goal, self.start = goal, tuple(float(v) for v in start)
        self.config = config or GoToPoseConfig()
        self.command = np.zeros(3)
        self.distance0 = max(1e-6, math.hypot(goal.x - start[0], goal.y - start[1]))
        self.phase = "move" if goal.mode == "holonomic" else "turn"
        if goal.mode == "heading" and self.distance0 < self.config.position_tolerance_m:
            self.phase = "align"
        self.path = plan_path(self.start, goal)
        # Distance that the base drives after this goal without a stop (pass-through
        # waypoints): the speed profile brakes for the end of it, not for this goal.
        self.carry_m = 0.0
        # Heading mode: +1 drives forward, -1 drives backward. With ``face_target``
        # (x, y), the leg drives in the direction that keeps the target nearer to
        # the front of the base (the head can see it), else forward.
        self.direction = drive_direction(self.start, goal, face_target)
        # Heading mode: turn in place again when the heading error is larger (a leg
        # after a pass-through waypoint uses ``follow_reface_rad``: ``follow_on``).
        self.reface_rad = self.config.reface_rad

    # -------------------------------------------------------------- errors

    def errors(self, pose: Pose) -> tuple[float, float]:
        """(position error m, yaw error rad) to the goal."""
        return (
            math.hypot(self.goal.x - pose[0], self.goal.y - pose[1]),
            wrap(self.goal.yaw - pose[2]),
        )

    def progress(self, pose: Pose) -> float:
        distance, yaw_error = self.errors(pose)
        if self.distance0 > 1e-3:
            return float(min(1.0, max(0.0, 1.0 - distance / self.distance0)))
        turn = abs(wrap(self.goal.yaw - self.start[2]))
        return float(min(1.0, max(0.0, 1.0 - abs(yaw_error) / turn))) if turn > 1e-3 else 1.0

    def reached(self, pose: Pose) -> bool:
        distance, yaw_error = self.errors(pose)
        c = self.config
        return distance < c.position_tolerance_m and abs(yaw_error) < c.yaw_tolerance_rad

    # -------------------------------------------------------------- control

    def _speed(self, distance: float, limit: float) -> float:
        """Speed that brakes to zero at the goal at the acceleration limit."""
        c = self.config
        if distance <= 0.0:
            return 0.0
        speed = min(
            limit, c.position_gain * distance, math.sqrt(2 * c.max_acceleration[0] * distance)
        )
        return max(speed, min(c.min_speed_m_s, distance / 0.25))

    def _turn_rate(self, error: float) -> float:
        c = self.config
        rate = min(c.max_velocity[2], c.yaw_gain * abs(error))
        return math.copysign(max(rate, c.min_turn_rad_s), error) if abs(error) > 1e-9 else 0.0

    def _desired(self, pose: Pose) -> np.ndarray:
        c = self.config
        x, y, yaw = pose
        dx, dy = self.goal.x - x, self.goal.y - y
        distance = math.hypot(dx, dy)
        yaw_error = wrap(self.goal.yaw - yaw)
        cos, sin = math.cos(yaw), math.sin(yaw)
        if self.reached(pose):
            self.phase = "reached"
            return np.zeros(3)
        if self.phase == "reached":  # pushed off the goal: continue
            self.phase = "move" if self.goal.mode == "holonomic" else "align"

        if self.goal.mode == "holonomic":
            # World velocity straight to the goal, then into the base frame; scale the
            # vector (not each axis) so the direction stays straight.
            speed = self._speed(distance + self.carry_m, max(c.max_velocity[:2]))
            wx, wy = (
                (dx / distance * speed, dy / distance * speed) if distance > 1e-9 else (0.0, 0.0)
            )
            vx, vy = cos * wx + sin * wy, -sin * wx + cos * wy
            scale = max(1.0, abs(vx) / c.max_velocity[0], abs(vy) / c.max_velocity[1])
            vx, vy = vx / scale, vy / scale
            # Blend the yaw: rotate so that it ends at about the same time as the translation.
            remaining = distance / max(math.hypot(vx, vy), 0.05)
            rate = yaw_error / max(remaining, 1.0 / c.yaw_gain)
            wz = max(-c.max_velocity[2], min(c.max_velocity[2], rate))
            if distance < c.position_tolerance_m and abs(yaw_error) >= c.yaw_tolerance_rad:
                wz = self._turn_rate(yaw_error)
            return np.array([vx, vy, wz])

        # Heading-directed: turn, drive (vy = 0), align. Backward legs face away.
        travel = math.atan2(dy, dx) + (math.pi if self.direction < 0 else 0.0)
        heading_error = wrap(travel - yaw)
        along_heading = dx * cos + dy * sin  # signed distance to the goal along the heading
        along = self.direction * along_heading  # distance to go in the drive direction
        if self.phase == "drive" and (distance < c.position_tolerance_m or along <= 0.0):
            self.phase = "align"
        if (
            self.phase in ("drive", "align")
            and distance > max(3 * c.position_tolerance_m, c.near_m)
            and abs(heading_error) > self.reface_rad
        ):
            self.phase = "turn"  # pushed off the line: face the goal again
        if (
            self.phase == "drive"
            and distance <= max(3 * c.position_tolerance_m, c.near_m)
            and abs(heading_error) > c.reface_rad
        ):
            # Near the goal the drive has no heading correction (wz = 0), and a large
            # heading error leaves vx ~ 0: an arc (pass-through) can arrive beside the
            # goal. Face it, drive the short distance, then align.
            self.phase = "turn"
        if (
            self.phase == "align"
            and distance >= c.position_tolerance_m
            and abs(yaw_error) < c.yaw_tolerance_rad
            and abs(along_heading) < 0.5 * c.position_tolerance_m
        ):
            # Aligned, but off to the side: align (vy = 0) cannot close a lateral
            # error. Face the goal, drive the short distance, align again.
            self.phase = "turn"
        if self.phase == "turn":
            if distance < c.position_tolerance_m:
                self.phase = "align"
            elif abs(heading_error) < c.face_tolerance_rad:
                self.phase = "drive"
            else:
                return np.array([0.0, 0.0, self._turn_rate(heading_error)])
        if self.phase == "drive":
            vx = self.direction * (
                self._speed(along + self.carry_m, c.max_velocity[0])
                * max(0.0, math.cos(heading_error))
            )
            wz = 0.0
            if distance > c.near_m:
                wz = max(-c.max_velocity[2], min(c.max_velocity[2], c.yaw_gain * heading_error))
            return np.array([vx, 0.0, wz])
        # align: turn in place; hold the position along the heading only (vy = 0).
        vx = max(-0.1, min(0.1, c.position_gain * along_heading))
        wz = self._turn_rate(yaw_error) if abs(yaw_error) >= c.yaw_tolerance_rad else 0.0
        return np.array([vx, 0.0, wz])

    def update(self, pose: Pose, dt: float) -> np.ndarray:
        """The base velocity for this tick, limited in acceleration."""
        desired = self._desired(tuple(float(v) for v in pose))
        c = self.config
        if self.phase == "reached":
            self.command = np.zeros(3)
            return self.command.copy()
        steps = [a * max(dt, 0.0) for a in c.max_acceleration]
        self.command = np.array(
            [
                _toward(float(v), float(d), s)
                for v, d, s in zip(self.command, desired, steps, strict=True)
            ]
        )
        if self.goal.mode == "heading":
            self.command[1] = 0.0
        return self.command.copy()


# ---------------------------------------------------------------------------- routes


@dataclass(frozen=True)
class Waypoint:
    """One base waypoint: a pose ``(x, y, yaw)`` and how the base gets there.

    ``position_tolerance`` (m) and ``yaw_tolerance`` (rad) define "reached" at a
    stop. ``mode`` is the mode of the leg to this waypoint. An intermediate
    waypoint is pass-through unless ``stop=True``; the last one always stops.
    """

    x: float
    y: float
    yaw: float
    mode: str = "holonomic"
    position_tolerance: float = GoToPoseConfig.position_tolerance_m
    yaw_tolerance: float = GoToPoseConfig.yaw_tolerance_rad
    stop: bool = False

    def to_dict(self) -> dict:
        return asdict(self)


@dataclass(frozen=True)
class Route:
    """The waypoints of a route and the index of the current target."""

    waypoints: tuple
    index: int = 0

    @property
    def target(self):
        return self.waypoints[self.index]

    def to_status(self) -> dict:
        return {
            "route": [w.to_dict() for w in self.waypoints],
            "index": self.index,
            "count": len(self.waypoints),
        }


def route_replace(waypoints) -> Route:
    """A new route: it replaces the current route."""
    if not waypoints:
        raise ValueError("A route needs at least one waypoint")
    return Route(tuple(waypoints))


def route_append(route: Route | None, waypoints, *, running: bool) -> Route:
    """Add waypoints to the end. Without a running route, they start a new route."""
    if route is None or not running:
        return route_replace(waypoints)
    if len(route.waypoints) + len(waypoints) > MAX_WAYPOINTS:
        raise ValueError(f"A route has at most {MAX_WAYPOINTS} waypoints")
    return Route(route.waypoints + tuple(waypoints), route.index)


def route_remove_last(route: Route | None) -> Route:
    """Remove the last pending waypoint; the current target stays."""
    if route is None or len(route.waypoints) - 1 <= route.index:
        raise ValueError("No pending waypoint to remove")
    return Route(route.waypoints[:-1], route.index)


def route_advance(route: Route) -> Route | None:
    """The route with the next target, or None after the last waypoint."""
    if route.index + 1 < len(route.waypoints):
        return Route(route.waypoints, route.index + 1)
    return None


def _leg_config(waypoint, config: GoToPoseConfig) -> GoToPoseConfig:
    tolerance = getattr(waypoint, "position_tolerance", None)
    if tolerance is None:
        return config
    return replace(
        config,
        position_tolerance_m=float(tolerance),
        yaw_tolerance_rad=float(waypoint.yaw_tolerance),
    )


def follow_on(leg: GoToPose, command) -> None:
    """Start ``leg`` from a pass-through waypoint: keep the velocity ``command``.

    A heading-mode leg drives on in an arc (no turn in place) while the waypoint
    is within ``follow_reface_rad`` of the heading; at a sharper corner it turns
    in place as any leg.
    """
    leg.command = np.asarray(command, float).copy()
    if leg.goal.mode == "heading":
        leg.reface_rad = leg.config.follow_reface_rad
        if leg.phase == "turn":
            leg.phase = "drive"


class RouteFollower:
    """Drive a ``Route`` of ``Waypoint``s with ``GoToPose``, one leg at a time.

    ``face_target`` (optional, ``(x, y)`` in the frame of the route): heading-mode
    legs drive forward or backward, whichever keeps the target nearer to the front
    of the base (``drive_direction``), so a head that aims at it stays in range.

    Call ``update(pose, dt)`` once per control period; it returns ``(vx, vy, wz)``
    in the base frame. ``state`` is ``moving`` or ``reached`` (after the last
    waypoint). ``arrivals`` lists ``{index, distance_m, yaw_error_rad, time_s}``
    for each waypoint that the base reached (``time_s`` counts the ``dt`` of the
    updates).
    """

    def __init__(
        self, waypoints, start: Pose, config: GoToPoseConfig | None = None, *, face_target=None
    ):
        self.config = config or GoToPoseConfig()
        self.face_target = None if face_target is None else tuple(float(v) for v in face_target[:2])
        self.route = route_replace(waypoints)
        self._previous = tuple(float(v) for v in start[:2])  # start of the current leg
        self.time_s = 0.0
        self.arrivals: list[dict] = []
        self.state = "moving"
        self._leg = self._make_leg(start)

    @property
    def index(self) -> int:
        return self.route.index

    @property
    def leg(self) -> GoToPose:
        return self._leg

    def _make_leg(self, start: Pose) -> GoToPose:
        target = self.route.target
        leg = GoToPose(
            target, start, _leg_config(target, self.config), face_target=self.face_target
        )
        waypoints, i = self.route.waypoints, self.route.index
        while not self._stops_at(i):
            a, b = waypoints[i], waypoints[i + 1]
            leg.carry_m += math.hypot(b.x - a.x, b.y - a.y)
            i += 1
        return leg

    def _in_tolerance(self, pose: Pose) -> bool:
        distance, yaw_error = self._leg.errors(pose)
        c = self._leg.config
        return distance < c.position_tolerance_m and abs(yaw_error) < c.yaw_tolerance_rad

    def _stops_at(self, i: int) -> bool:
        """The base stops at waypoint ``i``: ``is_stop``, or a ``face_target`` heading leg.

        ``face_target`` keeps a target in front of the base (the head range): each
        heading-mode leg drives forward or backward on the straight line between
        the waypoints, and a heading-mode base must stop to reverse. A pass-through
        arc cuts the corner and turns the base off that line, so with
        ``face_target`` a heading-mode waypoint stays a stop (heading included).
        """
        waypoints = self.route.waypoints
        if is_stop(waypoints, i):
            return True
        return self.face_target is not None and "heading" in (
            waypoints[i].mode,
            waypoints[i + 1].mode,
        )

    def _done(self, pose: Pose) -> bool:
        """The current waypoint is done: in tolerance at a stop, passed otherwise."""
        if self._stops_at(self.route.index):
            return self._in_tolerance(pose)
        return waypoint_passed(self._previous, self.route.target, pose, self.config.pass_radius_m)

    def update(self, pose: Pose, dt: float) -> np.ndarray:
        pose = tuple(float(v) for v in pose)
        self.time_s += max(float(dt), 0.0)
        if self.state == "reached":
            return np.zeros(3)
        while self._done(pose):
            distance, yaw_error = self._leg.errors(pose)
            self.arrivals.append(
                {
                    "index": self.route.index,
                    "distance_m": distance,
                    "yaw_error_rad": yaw_error,
                    "time_s": self.time_s,
                }
            )
            following = route_advance(self.route)
            if following is None:
                self.state = "reached"
                self._leg.phase = "reached"
                self._leg.command = np.zeros(3)
                return np.zeros(3)
            stopped = self._stops_at(self.route.index)
            carried = np.zeros(3) if stopped else self._leg.command
            self._previous = (float(self.route.target.x), float(self.route.target.y))
            self.route = following
            self._leg = self._make_leg(pose)
            if not stopped:
                follow_on(self._leg, carried)
        return self._leg.update(pose, dt)

    def errors(self, pose: Pose) -> tuple[float, float]:
        """(position error m, yaw error rad) to the current waypoint."""
        return self._leg.errors(tuple(float(v) for v in pose))


__all__ = [
    "MAX_WAYPOINTS",
    "MODES",
    "GoToPose",
    "GoToPoseConfig",
    "Route",
    "RouteFollower",
    "Waypoint",
    "bearing_off",
    "drive_direction",
    "follow_on",
    "is_stop",
    "plan_path",
    "route_advance",
    "route_append",
    "route_remove_last",
    "route_replace",
    "waypoint_passed",
    "wrap",
]
