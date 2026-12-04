"""The ``Slam`` interface: goal-pose navigation with a localizer and a map, as a wrapper.

Two implementations, peers of this one interface:

* ``DummySlam`` (``vuer_env.slam.dummy``): the pose comes from a source (sim
  ground truth, odometry, a callable; optional drift); the map is a static grid
  (rasterised scene geometry) or a grid integrated from scans with that pose.
  No scan matching, no ray casting.
* ``LidarSlam`` (``vuer_env.slam.lidar``): lidar-slam's ``NavigationWrapper``:
  the pose is estimated from the LiDAR scans and a motion prior; the map is its
  live grid (rebuilt after loop closures).

They differ only in pose estimation and map source. The rest is the same:

Action (``action_space``, through ``env.step``): the inner action without ``chassis``
(the wrapper owns the base velocity), plus the navigation parts (``vuer_env.slam.route``):

* ``goal`` = ``{"x", "y", "yaw", "mode"}`` or ``[x, y, yaw]``: a route of one stop;
* ``route`` = ``[{"x", "y", "yaw", "mode", "stop"}, ...]``: it replaces the current
  route; the base passes every point and brakes only at a ``stop`` point and at the end;
* ``frame`` = ``"map"`` (default) or ``"odom"``: the frame of the goal or route; the
  wrapper moves an ``odom`` pose to the map frame with ``map_to_odom``;
* ``cancel`` = 1: the route ends and the base brakes.

``mode`` is ``holonomic`` or ``heading``. Other parts pass through.

Observation: the inner observation plus ``obs["nav"]``:

===============  =============================================================
``pose``         float64 (3,), the estimated base pose (x, y, yaw), map frame
``goal``         float64 (3,), the current route point, NaN without one
``status``       one of ``NAV_STATUSES`` (of the whole route)
``ready``        1 when the pose is usable
``frame_id``     int, increments when the map frame is replaced (a lost frame)
``map_to_odom``  float64 (3,), map -> odom (x, y, yaw); the odometry is the one
                 odometry stream of the observation (``obs["odometry"]["pose"]``,
                 else ``obs["chassis"]["pose"]``); NaN without both poses
``route``        ``[{"x", "y", "yaw", "mode", "stop"}, ...]``, map frame
``index``        int, the current route point
``plan``         ``{"poses" (N, 3), "t" (N,), "v" (N, 3)}``: the whole route, map frame
``map``          (``include_map``) ``{"cells", "origin", "resolution", "revision"}``
===============  =============================================================

``info["nav"]``: ``status``, ``command`` (the base velocity sent), ``goal_error``
(a refused goal or route), ``reason`` (why a route failed), ``scans_processed``.

Map and history: ``map_tiles(since)`` (the tiles of ``vuer_env.occupancy.GridGeometry``),
``map()``, ``trajectory(since_s)``, ``loop_events(since)``, ``map_status()``,
``save_map()``, ``load_map(data)``. ``methods`` declares the methods that a remote
client may call (``describe_wrapper()``); ``capabilities`` says what an implementation
does (loop closures, scan input, ...), so callers check a capability, never the class.
"""

from __future__ import annotations

import math
from abc import abstractmethod
from collections.abc import Sequence
from dataclasses import asdict, dataclass
from typing import Any

import numpy as np

from ..base_route import MAX_WAYPOINTS
from ..spaces import Dict, Discrete, Space, TensorSpace
from ..wrappers import Wrapper
from .route import FRAMES, NAV_ACTION_KEYS, RoutePoint, empty_plan, parse_nav_action

NAV_STATUSES = ("idle", "planning", "moving", "arrived", "blocked", "lost")
TERMINAL = ("arrived", "blocked", "lost")
DRIVE_MODES = ("holonomic", "heading")
# The arrival tolerance of every goal (both implementations; the studio waypoints).
POSITION_TOLERANCE_M = 0.03
YAW_TOLERANCE_RAD = 0.03
DEFAULT_MAX_VELOCITY = (0.5, 0.3, 0.6)  # vx, vy m/s, wz rad/s


def wrap(angle: float) -> float:
    """Angle in (-pi, pi]."""
    return math.atan2(math.sin(angle), math.cos(angle))


def compose(a, b) -> tuple[float, float, float]:
    """a * b for planar poses (x, y, yaw)."""
    c, s = math.cos(a[2]), math.sin(a[2])
    return (a[0] + c * b[0] - s * b[1], a[1] + s * b[0] + c * b[1], wrap(a[2] + b[2]))


def _inverse(a) -> tuple[float, float, float]:
    c, s = math.cos(a[2]), math.sin(a[2])
    return (-c * a[0] - s * a[1], s * a[0] - c * a[1], wrap(-a[2]))


def between(a, b) -> tuple[float, float, float]:
    """The planar pose of b in the frame of a: inverse(a) * b."""
    c, s = math.cos(a[2]), math.sin(a[2])
    dx, dy = float(b[0] - a[0]), float(b[1] - a[1])
    return (c * dx + s * dy, -s * dx + c * dy, wrap(float(b[2] - a[2])))


def parse_goal(goal) -> tuple[float, float, float, str | None]:
    """``(x, y, yaw, mode)`` of a goal action; ``ValueError`` for a bad goal."""
    mode = None
    if isinstance(goal, dict):
        values = (goal["x"], goal["y"], goal.get("yaw", 0.0))
        mode = goal.get("mode")
        if mode is not None and mode not in DRIVE_MODES:
            raise ValueError(f"goal mode must be one of {DRIVE_MODES}, not {mode!r}")
    else:
        values = tuple(np.asarray(goal, dtype=float).reshape(3))
    x, y, yaw = (float(v) for v in values)
    if not all(math.isfinite(v) for v in (x, y, yaw)):
        raise ValueError("goal needs finite x, y, yaw")
    return x, y, yaw, mode


# ---------------------------------------------------------------------------- spaces


class NavStatusSpace(Space):
    """One status string of ``NAV_STATUSES``."""

    kind = "vuer_env.nav_status"

    def __init__(self, values: Sequence[str] = NAV_STATUSES):
        self.values = tuple(values)

    def contains(self, value) -> bool:
        return isinstance(value, str) and value in self.values

    def sample(self, rng=None):
        rng = rng if isinstance(rng, np.random.Generator) else np.random.default_rng(rng)
        return self.values[int(rng.integers(len(self.values)))]

    def describe(self):
        return {"kind": self.kind, "values": list(self.values)}

    @classmethod
    def from_description(cls, data):
        return cls(data.get("values", NAV_STATUSES))

    def to_gymnasium(self):
        import gymnasium

        return gymnasium.spaces.Discrete(len(self.values))


class NavPathSpace(Space):
    """A variable-length planar path: float array (n, 2) of x, y in ``frame``."""

    kind = "vuer_env.nav_path"

    def __init__(self, frame: str = "map"):
        self.frame = frame

    def contains(self, value) -> bool:
        path = np.asarray(value)
        return path.ndim == 2 and path.shape[1] == 2 and bool(np.all(np.isfinite(path)))

    def sample(self, rng=None):
        return np.zeros((0, 2), np.float32)

    def describe(self):
        return {"kind": self.kind, "frame": self.frame}

    @classmethod
    def from_description(cls, data):
        return cls(data.get("frame", "map"))

    def to_gymnasium(self):
        raise NotImplementedError("A variable-length path has no fixed Gymnasium shape")


class NavGridSpace(Space):
    """A growing 2-D occupancy grid: ``{"cells" uint8 (h, w), "origin" (2,), "resolution",
    "revision"}``; 255 unknown, else occupancy percent; row 0 at ``origin[1]``."""

    kind = "vuer_env.nav_grid"

    def __init__(self, frame: str = "map"):
        self.frame = frame

    def contains(self, value) -> bool:
        if not isinstance(value, dict) or set(value) != {
            "cells",
            "origin",
            "resolution",
            "revision",
        }:
            return False
        cells = np.asarray(value["cells"])
        return cells.ndim == 2 and cells.dtype == np.uint8 and np.shape(value["origin"]) == (2,)

    def sample(self, rng=None):
        return {
            "cells": np.full((4, 4), 255, np.uint8),
            "origin": np.zeros(2),
            "resolution": 0.05,
            "revision": 0,
        }

    def describe(self):
        return {"kind": self.kind, "frame": self.frame}

    @classmethod
    def from_description(cls, data):
        return cls(data.get("frame", "map"))

    def to_gymnasium(self):
        raise NotImplementedError("A growing grid has no fixed Gymnasium shape")


class NavGoalSpace(TensorSpace):
    """The current goal (x, y, yaw): three finite values, or all NaN without a goal."""

    kind = "vuer_env.nav_goal"

    def contains(self, value) -> bool:
        v = np.asarray(value, dtype=float)
        if v.shape != (3,):
            return False
        return bool(np.all(np.isnan(v))) or super().contains(value)


class NavRouteSpace(Space):
    """A route: a list of up to ``MAX_WAYPOINTS`` points ``{"x", "y", "yaw", "mode", "stop"}``."""

    kind = "vuer_env.nav_route"

    def __init__(self, frame: str = "map"):
        self.frame = frame

    def contains(self, value) -> bool:
        if not isinstance(value, (list, tuple)) or len(value) > MAX_WAYPOINTS:
            return False
        for point in value:
            if not isinstance(point, dict) or not {"x", "y"} <= set(point):
                return False
            if not all(math.isfinite(float(point.get(k, 0.0))) for k in ("x", "y", "yaw")):
                return False
            if point.get("mode", "holonomic") not in DRIVE_MODES:
                return False
        return True

    def sample(self, rng=None):
        return []

    def describe(self):
        return {"kind": self.kind, "frame": self.frame, "max_points": MAX_WAYPOINTS}

    @classmethod
    def from_description(cls, data):
        return cls(data.get("frame", "map"))

    def to_gymnasium(self):
        raise NotImplementedError("A variable-length route has no fixed Gymnasium shape")


class NavPlanSpace(Space):
    """The plan of a route: ``{"poses" (N, 3), "t" (N,), "v" (N, 3)}``, map frame."""

    kind = "vuer_env.nav_plan"

    def __init__(self, frame: str = "map"):
        self.frame = frame

    def contains(self, value) -> bool:
        if not isinstance(value, dict) or set(value) != {"poses", "t", "v"}:
            return False
        poses, t, v = (np.asarray(value[k], float) for k in ("poses", "t", "v"))
        n = len(poses)
        return (
            poses.ndim == 2
            and poses.shape[1:] == (3,)
            and t.shape == (n,)
            and v.shape == (n, 3)
            and bool(np.all(np.isfinite(poses)))
            and bool(np.all(np.isfinite(t)))
        )

    def sample(self, rng=None):
        return empty_plan()

    def describe(self):
        return {"kind": self.kind, "frame": self.frame}

    @classmethod
    def from_description(cls, data):
        return cls(data.get("frame", "map"))

    def to_gymnasium(self):
        raise NotImplementedError("A variable-length plan has no fixed Gymnasium shape")


class NavGoalActionSpace(Space):
    """A goal action: ``{"x", "y", "yaw"?, "mode"?, "frame"?}`` or ``[x, y, yaw]``."""

    kind = "vuer_env.nav_goal_action"

    def contains(self, value) -> bool:
        try:
            parse_nav_action({"goal": value}, map_to_odom=(0.0, 0.0, 0.0))
        except (ValueError, KeyError, TypeError):
            return False
        return True

    def sample(self, rng=None):
        return {"x": 0.0, "y": 0.0, "yaw": 0.0, "mode": "holonomic"}

    def describe(self):
        return {"kind": self.kind, "modes": list(DRIVE_MODES), "frames": list(FRAMES)}

    @classmethod
    def from_description(cls, data):
        return cls()

    def to_gymnasium(self):
        raise NotImplementedError("A goal action is a map; it has no Gymnasium shape")


class NavFrameSpace(NavStatusSpace):
    """The frame of a goal or route: ``map`` or ``odom``."""

    kind = "vuer_env.nav_frame"

    def __init__(self, values: Sequence[str] = FRAMES):
        super().__init__(values)

    @classmethod
    def from_description(cls, data):
        return cls(data.get("values", FRAMES))


def nav_space(include_map: bool, *, batched: bool = False) -> Dict:
    """The ``obs["nav"]`` space of every ``Slam`` implementation.

    ``batched``: the keys of the batched training core (``VecDummySlam``: one goal,
    ``path``; no route).
    """
    pose = dict(names=("x", "y", "yaw"), unit="m, m, rad", dtype=np.float64)
    nav = {
        "pose": TensorSpace((3,), **pose),
        "goal": NavGoalSpace((3,), **pose),
        "status": NavStatusSpace(),
        "ready": Discrete(2),
        "frame_id": Discrete(2**31),
    }
    if batched:
        nav["path"] = NavPathSpace()
    else:
        nav["map_to_odom"] = NavGoalSpace((3,), **pose)
        nav["route"] = NavRouteSpace()
        nav["index"] = Discrete(MAX_WAYPOINTS)
        nav["plan"] = NavPlanSpace()
    if include_map:
        nav["map"] = NavGridSpace()
    return Dict(nav)


NAV_KEYS = ("pose", "goal", "status", "ready", "frame_id", "map_to_odom", "route", "index", "plan")
# The wrapper methods that a remote client may call (the server ``call`` op).
SLAM_METHODS = ("map_tiles", "map_status", "trajectory", "loop_events", "save_map", "load_map")
# Of those, the methods that change the map (the control owner only, no route running).
SLAM_MUTATING = ("load_map",)


def odometry_of(observation) -> tuple[float, float, float] | None:
    """The one odometry stream of an observation: ``odometry.pose``, else ``chassis.pose``."""
    if not isinstance(observation, dict):
        return None
    for key in ("odometry", "chassis"):
        entry = observation.get(key)
        pose = entry.get("pose") if isinstance(entry, dict) else None
        if pose is None:
            continue
        p = np.asarray(pose, float).reshape(-1)
        if p.size >= 3 and np.all(np.isfinite(p[:3])):
            return (float(p[0]), float(p[1]), float(p[2]))
    return None


# ---------------------------------------------------------------------------- interface


@dataclass(frozen=True)
class SlamCapabilities:
    """What a ``Slam`` implementation does (callers branch on these, never on the class)."""

    scans: bool  # it needs LiDAR clouds in the observation
    loop_closure: bool  # it corrects its trajectory (loop events, keyframes)
    relocalization: bool  # a lost frame starts a new segment that relocalizes
    ground_truth_pose: bool  # its pose may be the sim ground truth (no estimation error)


@dataclass
class SlamConfig:
    """Settings that every ``Slam`` implementation takes (same names, same meaning)."""

    initial_pose: tuple[float, float, float] | None = None  # None: the implementation's default
    mode: str | None = None  # default drive mode of goals without one; None: holonomic
    include_map: bool = True  # obs["nav"]["map"]
    persistent: bool = False  # keep the map across reset()
    max_velocity: tuple[float, float, float] = DEFAULT_MAX_VELOCITY
    # The planner's acceleration limit (the env spec's base limits); None: the default.
    max_acceleration: tuple[float, float, float] | None = None
    position_tolerance_m: float = POSITION_TOLERANCE_M
    yaw_tolerance_rad: float = YAW_TOLERANCE_RAD


class Slam(Wrapper):
    """The interface (see the module docs). Subclasses implement the pose and the map."""

    kind: str = "slam"  # the registry key: "dummy", "lidar"
    capabilities: SlamCapabilities
    methods: tuple[str, ...] = SLAM_METHODS
    mutating: tuple[str, ...] = SLAM_MUTATING

    @property
    def action_space(self):
        inner = self.env.action_space
        spaces = {k: v for k, v in inner.spaces.items() if k != "chassis"}
        spaces["goal"] = NavGoalActionSpace()
        spaces["route"] = NavRouteSpace()
        spaces["frame"] = NavFrameSpace()
        spaces["cancel"] = Discrete(2)
        return Dict(spaces, required=False)

    @classmethod
    def describe_wrapper(cls) -> dict:
        """``{"implementation", "capabilities", "methods", "mutating"}`` for ``describe()``."""
        return {
            "implementation": cls.kind,
            "capabilities": asdict(cls.capabilities),
            "methods": list(cls.methods),
            "mutating": list(cls.mutating),
        }

    # ---------------------------------------------------------------- routes (shared)

    def _init_route(self) -> None:
        self._route: list[RoutePoint] = []
        self._index = 0
        self._map_to_odom: tuple[float, float, float] | None = None
        self._goal_error: str | None = None

    def _nav_action(self, action) -> dict:
        """Apply the navigation parts of ``action``; return the other parts.

        A bad goal or route leaves the state as it is and sets ``goal_error``. A cancel
        comes first, so ``{"cancel": 1, "route": ...}`` replaces the route.
        """
        action = dict(action or {})
        if "chassis" in action:
            raise ValueError(f"{type(self).__name__} owns the chassis; send a goal instead")
        self._goal_error = None
        try:
            cancel, route = parse_nav_action(
                action, map_to_odom=self._map_to_odom, default_mode=self.config.mode
            )
        except (ValueError, KeyError, TypeError) as error:
            cancel, route, self._goal_error = False, None, str(error)
        for key in NAV_ACTION_KEYS:
            action.pop(key, None)
        if cancel:
            self._cancel_route()
        if route is not None:
            self._start_route(route)
        return action

    def _cancel_route(self) -> None:
        """The route ends; the base brakes (each implementation)."""
        self._route, self._index = [], 0

    def _start_route(self, route: list[RoutePoint]) -> None:
        """A new route replaces the current one (each implementation)."""
        self._route, self._index = list(route), 0

    def _route_plan(self) -> dict:
        """``obs["nav"]["plan"]`` of the current route (each implementation)."""
        return empty_plan()

    def _nav_keys(self, nav: dict, observation) -> dict:
        """The shared keys of ``obs["nav"]``: ``map_to_odom``, ``route``, ``index``, ``plan``."""
        pose = np.asarray(nav.get("pose", (np.nan,) * 3), float).reshape(3)
        odometry = odometry_of(observation)
        relation = None
        if odometry is not None and np.all(np.isfinite(pose)):
            relation = compose(tuple(pose), _inverse(odometry))
        self._map_to_odom = relation
        route = self._route
        out = {k: nav[k] for k in ("pose", "goal", "status", "ready", "frame_id") if k in nav}
        out["map_to_odom"] = np.array(relation if relation is not None else (np.nan,) * 3)
        out["route"] = [p.to_dict() for p in route]
        out["index"] = int(min(self._index, max(len(route) - 1, 0)))
        active = route and out.get("status") in ("planning", "moving")
        out["plan"] = self._route_plan() if active else empty_plan()
        if "map" in nav:
            out["map"] = nav["map"]
        return out

    @property
    def observation_space(self):
        inner = self.env.observation_space
        return Dict(
            {**inner.spaces, "nav": nav_space(self.config.include_map)}, required=inner.required
        )

    def level(self, inner_rate_hz):
        return {
            "env": type(self).__name__,
            "kind": "wrapper",
            "rate_hz": inner_rate_hz,
            "action_space": self.action_space,
        }

    @property
    def status(self) -> str:
        """The status of the newest observation."""
        return self._status

    @property
    def stamp_offset_s(self) -> float:
        """Offset of the trajectory stamps from the observation times (0 unless resumed)."""
        return 0.0

    def navigate(self, goal, *, timeout_s: float = 120.0, on_step=None):
        """Step until the goal is arrived, blocked or lost, or ``timeout_s`` of env time passes."""
        observation, _, terminated, truncated, info = self.step({"goal": goal})
        if info["nav"]["goal_error"]:
            return observation, info
        elapsed, period = 0.0, self._period()
        while observation["nav"]["status"] not in TERMINAL and elapsed < timeout_s:
            if terminated or truncated:
                break
            observation, _, terminated, truncated, info = self.step({})
            elapsed += period * info.get("ticks", 1)
            if on_step is not None:
                on_step(observation, info)
        return observation, info

    def _period(self) -> float:
        rate = float(getattr(self.env.spec, "rate_hz", 0.0) or 0.0)
        return 1.0 / rate if rate > 0 else 0.0

    # The map and its history (each implementation).
    @abstractmethod
    def map_tiles(self, since: int = 0) -> dict[str, Any]: ...

    @abstractmethod
    def map(self) -> dict[str, Any]: ...

    @abstractmethod
    def trajectory(self, since_s: float | None = None) -> dict[str, Any]: ...

    @abstractmethod
    def loop_events(self, since: int = 0) -> list[dict[str, Any]]: ...

    @abstractmethod
    def map_status(self) -> dict[str, Any]: ...

    @abstractmethod
    def save_map(self, path: str | None = None) -> bytes: ...

    @abstractmethod
    def load_map(self, data: bytes | str) -> int: ...


__all__ = [
    "DEFAULT_MAX_VELOCITY",
    "DRIVE_MODES",
    "NAV_KEYS",
    "NAV_STATUSES",
    "SLAM_METHODS",
    "SLAM_MUTATING",
    "POSITION_TOLERANCE_M",
    "TERMINAL",
    "YAW_TOLERANCE_RAD",
    "NavFrameSpace",
    "NavGoalActionSpace",
    "NavGridSpace",
    "NavPathSpace",
    "NavPlanSpace",
    "NavRouteSpace",
    "NavStatusSpace",
    "Slam",
    "SlamCapabilities",
    "SlamConfig",
    "between",
    "compose",
    "nav_space",
    "odometry_of",
    "parse_goal",
    "wrap",
]
