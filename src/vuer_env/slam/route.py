"""Routes of the ``Slam`` wrapper: the navigation actions, the frames and the plan.

One module for both implementations (``DummySlam``, ``LidarSlam``):

* ``parse_nav_action(action, ...)``: the ``goal`` / ``route`` / ``cancel`` parts of a
  ``Slam`` action as a list of ``RoutePoint`` in the map frame. A goal is a route of
  one stop. ``frame`` is ``map`` (default) or ``odom``; an ``odom`` pose is moved to
  the map frame with ``map_to_odom`` here, so a client does no frame math.
* ``plan_headings(path, yaw, goal_yaw, mode)``: the heading of a mode along a planner
  path ``(N, 2)``.
* ``time_profile(poses, stops, max_velocity, max_acceleration)``: the time stamps and
  velocities of a planned route (one speed profile; zero speed only at the stops).
* ``empty_plan()``: the ``obs["nav"]["plan"]`` without a route.

A route has at most ``MAX_WAYPOINTS`` points. Only a point with ``stop`` and the last
point stop the base; the others are passed. The plan passes exactly through the stop
points and the last point; it may round a pass-through point, within
``PASS_THROUGH_TOLERANCE_M`` (0.1 m).
"""

from __future__ import annotations

import math
from collections.abc import Mapping, Sequence
from dataclasses import asdict, dataclass

import numpy as np

from ..base_route import MAX_WAYPOINTS

FRAMES = ("map", "odom")
DRIVE_MODES = ("holonomic", "heading")
NAV_ACTION_KEYS = ("goal", "route", "frame", "cancel")
# Largest distance of a route point from the map origin (m): a typo must not send the base away.
MAX_POINT_M = 100.0
# The plan rule of every implementation: the plan may round a pass-through point (one
# path through the corner) and passes within this distance of it; a stop point and the
# last point are exact.
PASS_THROUGH_TOLERANCE_M = 0.1


def _wrap(angle: float) -> float:
    return math.atan2(math.sin(angle), math.cos(angle))


def _compose(a, b) -> tuple[float, float, float]:
    c, s = math.cos(a[2]), math.sin(a[2])
    return (a[0] + c * b[0] - s * b[1], a[1] + s * b[0] + c * b[1], _wrap(a[2] + b[2]))


@dataclass(frozen=True)
class RoutePoint:
    """One route point in the map frame; ``mode`` is the mode of the leg to it."""

    x: float
    y: float
    yaw: float
    mode: str = "holonomic"
    stop: bool = False

    def to_dict(self) -> dict:
        return asdict(self)


def _number(value, key: str) -> float:
    if isinstance(value, bool):
        raise ValueError(f"{key} must be a finite number")
    try:
        number = float(value)
    except (TypeError, ValueError):
        raise ValueError(f"{key} must be a finite number") from None
    if not math.isfinite(number):
        raise ValueError(f"{key} must be a finite number")
    return number


def _point(value, frame: str, mode: str | None, map_to_odom, *, stop: bool | None) -> RoutePoint:
    if isinstance(value, Mapping):
        unknown = set(value) - {"x", "y", "yaw", "mode", "stop", "frame"}
        if unknown:
            raise ValueError(f"a route point has unknown fields: {sorted(unknown)}")
        if value.get("frame", frame) != frame:
            raise ValueError(f"a route point frame must be the route frame {frame!r}")
        missing = {"x", "y"} - set(value)
        if missing:
            raise ValueError(f"a route point needs x and y (missing {sorted(missing)})")
        x, y = _number(value["x"], "x"), _number(value["y"], "y")
        yaw = _number(value.get("yaw", 0.0), "yaw")
        mode = value.get("mode", mode)
        flag = value.get("stop", False)
        if not isinstance(flag, (bool, np.bool_)):
            raise ValueError("a route point stop must be true or false")
        stop = bool(flag) if stop is None else stop
    else:
        values = np.asarray(value, dtype=float).reshape(-1)
        if values.size != 3:
            raise ValueError("a route point is {x, y, yaw, ...} or [x, y, yaw]")
        x, y, yaw = (_number(v, k) for v, k in zip(values, ("x", "y", "yaw"), strict=True))
        stop = bool(stop)
    mode = mode or "holonomic"
    if mode not in DRIVE_MODES:
        raise ValueError(f"mode must be one of {DRIVE_MODES}, not {mode!r}")
    if frame == "odom":
        if map_to_odom is None or not np.all(np.isfinite(np.asarray(map_to_odom, float))):
            raise ValueError("an odom-frame pose needs map_to_odom (no localization yet)")
        x, y, yaw = _compose(tuple(float(v) for v in map_to_odom), (x, y, yaw))
    if math.hypot(x, y) > MAX_POINT_M:
        raise ValueError(f"a route point is more than {MAX_POINT_M:.0f} m from the map origin")
    return RoutePoint(float(x), float(y), _wrap(float(yaw)), mode, bool(stop))


def has_nav_action(action) -> bool:
    """True when ``action`` has a navigation part (``goal``, ``route``, ``cancel``)."""
    if not isinstance(action, Mapping):
        return False
    return (
        action.get("goal") is not None
        or action.get("route") is not None
        or bool(action.get("cancel") or 0)
    )


def parse_nav_action(
    action: Mapping, *, map_to_odom=None, default_mode: str | None = None
) -> tuple[bool, list[RoutePoint] | None]:
    """``(cancel, route)`` of the navigation parts of ``action``; ``ValueError`` if bad.

    ``route`` is None when the action sets no route. ``goal`` is a route of one stop;
    ``goal`` and ``route`` together are refused. ``frame`` applies to the goal and to
    every route point.
    """
    cancel = bool(action.get("cancel") or 0)
    goal, route = action.get("goal"), action.get("route")
    frame = action.get("frame", "map")
    if isinstance(goal, Mapping) and "frame" in goal:
        frame = goal["frame"] if "frame" not in action else frame
    if frame not in FRAMES:
        raise ValueError(f"frame must be one of {FRAMES}, not {frame!r}")
    if goal is not None and route is not None:
        raise ValueError("send a goal or a route, not both")
    if goal is not None:
        g = dict(goal) if isinstance(goal, Mapping) else goal
        if isinstance(g, dict):
            g.pop("frame", None)
            g.pop("stop", None)
        return cancel, [_point(g, frame, default_mode, map_to_odom, stop=True)]
    if route is not None:
        if isinstance(route, (str, bytes)) or not isinstance(route, Sequence):
            route = list(np.asarray(route, dtype=float).reshape(-1, 3))
        if not 1 <= len(route) <= MAX_WAYPOINTS:
            raise ValueError(f"a route has 1 to {MAX_WAYPOINTS} points")
        points = [_point(p, frame, default_mode, map_to_odom, stop=None) for p in route]
        last = points[-1]
        points[-1] = RoutePoint(last.x, last.y, last.yaw, last.mode, True)  # the end stops
        return cancel, points
    return cancel, None


# ---------------------------------------------------------------------------- plan


def plan_headings(path, yaw: float, goal_yaw: float, mode: str) -> np.ndarray:
    """``(M, 3)`` poses of a mode along a planner path ``(N, 2)``.

    Holonomic: the yaw blends from ``yaw`` to ``goal_yaw`` along the path length.
    Heading: turn in place at the start, face the path tangent, turn in place to the
    goal yaw at the end.
    """
    xy = np.asarray(path, float).reshape(-1, 2)
    if len(xy) < 2:
        return np.array([[x, y, goal_yaw] for x, y in xy], float).reshape(-1, 3)
    steps = np.linalg.norm(np.diff(xy, axis=0), axis=1)
    if mode == "holonomic":
        s = np.concatenate([[0.0], np.cumsum(steps)]) / max(float(steps.sum()), 1e-9)
        turn = _wrap(goal_yaw - yaw)
        return np.array([[x, y, _wrap(yaw + f * turn)] for (x, y), f in zip(xy, s, strict=True)])
    tangent = [math.atan2(b[1] - a[1], b[0] - a[0]) for a, b in zip(xy[:-1], xy[1:], strict=True)]

    def turn_in_place(x, y, a, b, n=6):
        delta = _wrap(b - a)
        return [[float(x), float(y), _wrap(a + delta * i / n)] for i in range(n + 1)]

    out = turn_in_place(*xy[0], yaw, tangent[0])
    out += [[float(x), float(y), t] for (x, y), t in zip(xy[1:-1], tangent[1:], strict=True)]
    return np.array(out + turn_in_place(*xy[-1], tangent[-1], goal_yaw), float)


def time_profile(poses, stops, max_velocity, max_acceleration) -> tuple[np.ndarray, np.ndarray]:
    """``(t (N,), v (N, 3))`` of a route ``poses (N, 3)`` (map frame) with ``stops (N,)``.

    One speed profile through all poses: the speed is zero at the first pose and at
    every stop; between them it is limited by ``max_velocity`` (vx, vy, wz) and
    ``max_acceleration`` (forward and backward pass). ``v`` is the map-frame velocity
    (vx, vy, wz) at each pose. For display and for a time estimate; the controller of
    the implementation drives the base.
    """
    p = np.asarray(poses, float).reshape(-1, 3)
    n = len(p)
    if n == 0:
        return np.zeros(0), np.zeros((0, 3))
    stop = np.zeros(n, bool)
    stop[: len(stops)] = np.asarray(stops, bool)[:n]
    stop[0] = stop[-1] = True
    vmax = float(max(max_velocity[0], max_velocity[1]))
    wmax = float(max_velocity[2])
    amax = float(max(max_acceleration[0], 1e-6))
    d = np.linalg.norm(np.diff(p[:, :2], axis=0), axis=1)
    dyaw = np.abs(np.array([_wrap(b - a) for a, b in zip(p[:-1, 2], p[1:, 2], strict=True)]))
    speed = np.where(stop, 0.0, vmax)
    for i in range(1, n):  # forward: accelerate from the previous pose
        speed[i] = min(speed[i], math.sqrt(speed[i - 1] ** 2 + 2 * amax * d[i - 1]))
    for i in range(n - 2, -1, -1):  # backward: brake for the next pose
        speed[i] = min(speed[i], math.sqrt(speed[i + 1] ** 2 + 2 * amax * d[i]))
    t = np.zeros(n)
    for i in range(1, n):
        mean = 0.5 * (speed[i - 1] + speed[i])
        # Between two stops: accelerate and brake (a triangle).
        translate = d[i - 1] / mean if mean > 1e-9 else 2 * math.sqrt(d[i - 1] / amax)
        turn = dyaw[i - 1] / wmax if wmax > 0 else 0.0
        t[i] = t[i - 1] + max(translate, turn)
    v = np.zeros((n, 3))
    for i in range(n - 1):
        dt = t[i + 1] - t[i]
        if dt > 1e-9 and speed[i] + speed[i + 1] > 0:
            direction = (p[i + 1, :2] - p[i, :2]) / max(d[i], 1e-9)
            v[i, :2] = direction * speed[i]
            v[i, 2] = _wrap(p[i + 1, 2] - p[i, 2]) / dt if not stop[i] else 0.0
    return t, v


def empty_plan() -> dict:
    """``obs["nav"]["plan"]`` without a route."""
    return {"poses": np.zeros((0, 3)), "t": np.zeros(0), "v": np.zeros((0, 3))}


def route_plan(poses, stops, max_velocity, max_acceleration) -> dict:
    """``obs["nav"]["plan"]``: the poses of the whole route with ``time_profile``."""
    p = np.asarray(poses, float).reshape(-1, 3)
    t, v = time_profile(p, stops, max_velocity, max_acceleration)
    return {"poses": p, "t": t, "v": v}


__all__ = [
    "DRIVE_MODES",
    "FRAMES",
    "MAX_POINT_M",
    "NAV_ACTION_KEYS",
    "PASS_THROUGH_TOLERANCE_M",
    "RoutePoint",
    "empty_plan",
    "has_nav_action",
    "parse_nav_action",
    "plan_headings",
    "route_plan",
    "time_profile",
]
