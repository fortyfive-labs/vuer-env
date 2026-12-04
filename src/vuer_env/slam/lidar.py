"""``LidarSlam``: the ``Slam`` interface with live LiDAR SLAM (lidar-slam's ``NavigationWrapper``).

The pose is estimated from the LiDAR clouds of the observation (``lidars``,
``stamps``, ``time``) and a motion prior (the ``chassis``/``odometry`` pose,
optional IMU); the map is lidar-slam's live grid, rebuilt after loop closures.
Planning and tracking run in lidar-slam's core. ``lidar_slam`` is imported when
a ``LidarSlam`` is built (``unavailable_reason`` says why it cannot be).

Everything else is the ``Slam`` interface: the action, ``obs["nav"]``,
``info["nav"]``, the map tiles and the history (``vuer_env.slam.base``).

Routes: ``route_adapter(nav)`` is the one seam between a ``Slam`` route and
lidar-slam. A lidar-slam with whole routes (``NavigationWrapper`` takes a ``route``
action: one path and one speed profile, brake only at stops; lidar-slam#9) gets
``WholeRoute``: the route goes to the core at once, and ``index`` and ``plan`` come
from the core. An older lidar-slam (one goal at a time) gets ``PerLegRoute``: the
goal of the current leg, the next one when the base passes a point
(``waypoint_passed``) or stands at a stop, and a plan estimated here.
"""

from __future__ import annotations

from dataclasses import dataclass, field, fields
from typing import Any

import numpy as np

from ..base_route import GoToPoseConfig, waypoint_passed
from .base import DEFAULT_MAX_VELOCITY, Slam, SlamCapabilities, SlamConfig
from .route import RoutePoint, plan_headings, route_plan


def unavailable_reason() -> str | None:
    """None when lidar-slam can run here, else the reason."""
    try:
        import lidar_slam.nav  # noqa: F401
    except Exception as error:  # ImportError, or a core library that does not load
        return f"lidar_slam is not importable ({type(error).__name__})"
    return None


@dataclass
class LidarSlamConfig(SlamConfig):
    """``SlamConfig`` plus the inputs of lidar-slam (``lidar_slam.nav.NavConfig`` fields)."""

    lidars: tuple[str, ...] | None = None  # None: every point LiDAR of the observation
    extrinsics: Any = None  # lidar_slam.nav.LidarExtrinsics; None: the S1 calibration record
    prior: str = "auto"
    imu: str | None = "auto"
    live: dict[str, Any] = field(default_factory=dict)  # lidar-slam LiveConfig overrides
    map: bytes | str | None = None  # a saved map to load at the first reset
    nav: dict[str, Any] = field(default_factory=dict)  # other NavConfig fields
    # Base limits: the env spec's ``base_limits`` shape (unscaled velocity with
    # ``base_velocity_scale``) or an already scaled block; None: ``env.spec.base_limits``.
    # The planner gets velocity, acceleration, stop deceleration and ``adaptive`` (never jerk).
    limits: dict[str, Any] | None = None


def nav_limits(config: LidarSlamConfig, source: dict | None) -> dict[str, Any]:
    """The ``NavConfig.limits`` of lidar-slam from the base limits ``source``.

    Velocity: ``config.max_velocity`` (the caller's scaled cap; ``LidarSlam`` fills it
    from ``source`` when it is the env spec's). Acceleration: ``config.max_acceleration``,
    else ``source``. Stop deceleration and ``adaptive`` from ``source``; ``adaptive`` only
    when this lidar-slam knows the speed rule (an older one keeps it off). Never jerk:
    SafetyCore limits jerk.
    """
    source = source or {}
    out: dict[str, Any] = {"velocity": [float(v) for v in config.max_velocity]}
    values = {
        "acceleration": config.max_acceleration or source.get("acceleration"),
        "stop_deceleration": source.get("stop_deceleration"),
    }
    for key, value in values.items():
        if isinstance(value, (list, tuple)) and len(value) == 3:  # not None, not "TBD"
            out[key] = [float(v) for v in value]
    adaptive = source.get("adaptive")
    if isinstance(adaptive, dict):
        try:
            from lidar_slam.nav.wrapper import ADAPTIVE_KEYS
        except ImportError:  # a lidar-slam without the speed rule
            ADAPTIVE_KEYS = ()
        if ADAPTIVE_KEYS:
            out["adaptive"] = {k: v for k, v in adaptive.items() if k in ADAPTIVE_KEYS}
    return out


def _merge(base: dict, override: dict) -> dict:
    out = dict(base)
    for key, value in override.items():
        if isinstance(value, dict) and isinstance(out.get(key), dict):
            out[key] = _merge(out[key], value)
        else:
            out[key] = value
    return out


SETTLED = 0.02  # a base command below this (norm) stands at a stop point
SETTLE_STEPS = 50  # at most this many steps of standing at a stop point


def _goal(point: RoutePoint) -> dict:
    return {"goal": {"x": point.x, "y": point.y, "yaw": point.yaw, "mode": point.mode}}


class PerLegRoute:
    """A ``Slam`` route over lidar-slam's single goal (the adapter; see the module docs).

    ``start(route, pose)``, ``cancel()``; ``action()`` is the core action of this step
    (a goal or a cancel, once); ``update(status, pose)`` follows the core status and
    advances the leg, and returns the status of the route; ``plan(path, pose, ...)``
    is ``obs["nav"]["plan"]``.
    """

    def __init__(self, pass_radius_m: float = GoToPoseConfig.pass_radius_m):
        self.pass_radius_m = float(pass_radius_m)
        self.route: list[RoutePoint] = []
        self.index = 0
        self.state = "idle"
        self._previous: tuple[float, float] | None = None
        self._action: dict | None = None
        self._settle = 0

    def start(self, route: list[RoutePoint], pose) -> None:
        self.route, self.index, self.state = list(route), 0, "planning"
        self._previous = None if pose is None else (float(pose[0]), float(pose[1]))
        self._action = _goal(route[0])

    def cancel(self) -> None:
        self.route, self.index, self.state = [], 0, "idle"
        self._action = {"cancel": 1}

    def action(self) -> dict:
        action, self._action = self._action or {}, None
        return action

    def update(self, nav: dict, pose, command=None) -> str:
        status = str(nav["status"])
        if not self.route or self.state not in ("planning", "moving", "settling"):
            return self.state if self.route else status
        if status in ("blocked", "lost"):
            self.state, self._action = status, {"cancel": 1}
            return status
        if self.state == "settling":
            # Arrived at a stop point: the next leg starts when the base stands.
            still = command is None or float(np.linalg.norm(command)) < SETTLED
            self._settle -= 1
            if still or self._settle <= 0:
                self._next()
            return "moving"
        target = self.route[self.index]
        finite = pose is not None and bool(np.all(np.isfinite(np.asarray(pose, float))))
        passed = (
            not target.stop
            and finite
            and self._previous is not None
            and waypoint_passed(self._previous, target, pose, self.pass_radius_m)
        )
        if status == "arrived" or passed:
            if self.index + 1 >= len(self.route):
                self.state = "arrived"
                return "arrived"
            if target.stop:
                self.state, self._settle = "settling", SETTLE_STEPS
            else:
                self._next()
            return "moving"
        self.state = "moving" if status == "moving" else "planning"
        return self.state

    def _next(self) -> None:
        target = self.route[self.index]
        self._previous = (target.x, target.y)
        self.index += 1
        self._action = _goal(self.route[self.index])
        self.state = "planning"

    def plan(self, nav: dict, pose, max_velocity, max_acceleration) -> dict:
        """The core path of the current leg, then straight legs to the later points."""
        target = self.route[self.index]
        xy = np.asarray(nav.get("path", np.zeros((0, 2))), float).reshape(-1, 2)
        start = np.asarray(pose, float).reshape(3)
        if len(xy) < 2:
            xy = np.array([start[:2], [target.x, target.y]])
        poses = [plan_headings(xy, float(start[2]), target.yaw, target.mode)]
        stops = [np.zeros(len(poses[0]), bool)]
        stops[0][-1] = target.stop
        previous = target
        for point in self.route[self.index + 1 :]:
            leg = plan_headings(
                [[previous.x, previous.y], [point.x, point.y]], previous.yaw, point.yaw, point.mode
            )[1:]
            leg_stops = np.zeros(len(leg), bool)
            leg_stops[-1] = point.stop
            poses.append(leg)
            stops.append(leg_stops)
            previous = point
        return route_plan(
            np.concatenate(poses), np.concatenate(stops), max_velocity, max_acceleration
        )


class WholeRoute:
    """A ``Slam`` route given to lidar-slam at once (``NavigationWrapper`` ``route``).

    The core plans one path and one speed profile through every point and brakes only
    at the stops; its ``obs["nav"]`` has ``index`` (the next point; ``len(route)``
    after the arrival) and ``plan`` (``poses``, ``t``, ``v``, ...), map frame.
    """

    def __init__(self):
        self.route: list[RoutePoint] = []
        self.index = 0
        self.state = "idle"
        self._action: dict | None = None

    def start(self, route: list[RoutePoint], pose) -> None:
        self.route, self.index, self.state = list(route), 0, "planning"
        self._action = {"route": [p.to_dict() for p in route], "frame": "map"}

    def cancel(self) -> None:
        self.route, self.index, self.state = [], 0, "idle"
        self._action = {"cancel": 1}

    def action(self) -> dict:
        action, self._action = self._action or {}, None
        return action

    def update(self, nav: dict, pose, command=None) -> str:
        status = str(nav["status"])
        if not self.route:
            return status
        if self.state in ("arrived", "blocked", "lost"):
            return self.state
        index = int(nav.get("index", self.index) or 0)
        self.index = min(max(index, 0), len(self.route) - 1)
        if status in ("arrived", "blocked", "lost"):
            self.state = status
        else:
            self.state = "moving" if status == "moving" else "planning"
        return self.state

    def plan(self, nav: dict, pose, max_velocity, max_acceleration) -> dict:
        plan = nav.get("plan") or {}
        poses = np.asarray(plan.get("poses", np.zeros((0, 3))), float).reshape(-1, 3)
        if not len(poses):
            return PerLegRoute.plan(
                self, {"path": nav.get("path", [])}, pose, max_velocity, max_acceleration
            )
        t = np.asarray(plan.get("t", np.zeros(len(poses))), float).reshape(-1)
        v = np.asarray(plan.get("v", np.zeros((len(poses), 3))), float).reshape(-1, 3)
        return {"poses": poses, "t": t, "v": v}


def takes_routes(nav) -> bool:
    """True when lidar-slam's ``NavigationWrapper`` takes a whole ``route`` action."""
    spaces = getattr(getattr(nav, "action_space", None), "spaces", {}) or {}
    return "route" in spaces


def route_adapter(nav):
    """The one seam to lidar-slam's routes: ``WholeRoute`` or ``PerLegRoute``."""
    return WholeRoute() if takes_routes(nav) else PerLegRoute()


class LidarSlam(Slam):
    """``Slam`` with live LiDAR SLAM (see the module docs).

    ``LidarSlam(env, LidarSlamConfig(...))`` or ``LidarSlam(env, lidars=..., live=...)``.
    """

    kind = "lidar"
    capabilities = SlamCapabilities(
        scans=True, loop_closure=True, relocalization=True, ground_truth_pose=False
    )

    def __init__(self, env, config: LidarSlamConfig | None = None, **options):
        from lidar_slam.nav import NavConfig, NavigationWrapper

        super().__init__(env)
        config = config or LidarSlamConfig()
        for key, value in options.items():
            if not hasattr(config, key):
                raise TypeError(f"Unknown LidarSlam option {key!r}")
            setattr(config, key, value)
        self.config = config
        source = config.limits
        if source is None:
            source = getattr(getattr(env, "spec", None), "base_limits", None)
            if source and tuple(config.max_velocity) == tuple(DEFAULT_MAX_VELOCITY):
                # The planner reads the env spec: velocity x base_velocity_scale.
                scale = float(source.get("base_velocity_scale", 1.0))
                config.max_velocity = tuple(float(v) * scale for v in source["velocity"])
        # The SlamConfig fields that lidar-slam reads from its LiveConfig.
        live = _merge(
            {
                "controller": {
                    "goal_tolerance_m": float(config.position_tolerance_m),
                    "goal_tolerance_rad": float(config.yaw_tolerance_rad),
                    "max_velocity": [float(v) for v in config.max_velocity],
                }
            },
            config.live,
        )
        extra = dict(config.nav)
        names = {f.name for f in fields(NavConfig)}
        if "limits" in names and "limits" not in extra:
            # lidar-slam with whole routes plans inside the base limits (no jerk: SafetyCore).
            extra["limits"] = nav_limits(config, source)
        self.nav = NavigationWrapper(
            env,
            NavConfig(
                lidars=config.lidars,
                extrinsics=config.extrinsics,
                mode=config.mode,
                prior=config.prior,
                imu=config.imu,
                initial_pose=tuple(config.initial_pose or (0.0, 0.0, 0.0)),
                live=live,
                include_map=config.include_map,
                persistent=config.persistent,
                map=config.map,
                **extra,
            ),
        )
        self._status = "idle"
        self._init_route()
        self.legs = route_adapter(self.nav)
        self._pose = None
        self._core_nav: dict = {}

    # ---------------------------------------------------------------- inputs of the map

    @property
    def extrinsics(self):
        return self.nav.extrinsics

    @property
    def lidars(self) -> tuple[str, ...]:
        return tuple(self.nav.lidars)

    @property
    def stamp_offset_s(self) -> float:
        """Offset of the session stamps from the source stamps (it grows at each resume)."""
        return getattr(self.nav, "_stamp_offset_ns", 0) * 1e-9

    # ---------------------------------------------------------------- env API

    def _out(self, observation, info):
        nav = observation["nav"]
        pose = np.asarray(nav["pose"], float).reshape(3)
        self._pose = pose if np.all(np.isfinite(pose)) else None
        command = (info.get("nav") or {}).get("command") if isinstance(info, dict) else None
        self._core_nav = nav
        self._status = self.legs.update(nav, self._pose, command)
        self._index = self.legs.index
        nav = {**nav, "status": self._status}
        if self._status not in ("planning", "moving"):
            nav["goal"] = np.full(3, np.nan)
        if isinstance(info, dict) and isinstance(info.get("nav"), dict):
            out = info["nav"]
            out["status"] = self._status
            out.setdefault("reason", None)
            if self._goal_error:
                out["goal_error"] = self._goal_error
        return {**observation, "nav": self._nav_keys(nav, observation)}

    def _cancel_route(self) -> None:
        super()._cancel_route()
        self.legs.cancel()

    def _start_route(self, route: list[RoutePoint]) -> None:
        super()._start_route(route)
        self.legs.start(route, self._pose)

    def _route_plan(self) -> dict:
        if self._pose is None or not self.legs.route:
            return super()._route_plan()
        return self.legs.plan(
            self._core_nav,
            self._pose,
            self.config.max_velocity,
            self.config.max_acceleration or GoToPoseConfig.max_acceleration,
        )

    def reset(self, *, seed=None, options=None):
        observation, info = self.nav.reset(seed=seed, options=options)
        self._init_route()
        self.legs = route_adapter(self.nav)
        return self._out(observation, info), info

    def step(self, action=None, *, modes=None, dt=None):
        action = self._nav_action(action)
        action.update(self.legs.action())
        observation, reward, terminated, truncated, info = self.nav.step(action, modes=modes, dt=dt)
        return self._out(observation, info), reward, terminated, truncated, info

    def close(self):
        self.nav.close()

    # ---------------------------------------------------------------- map and history

    def map_tiles(self, since: int = 0) -> dict[str, Any]:
        return self.nav.map_tiles(since)

    def map(self) -> dict[str, Any]:
        return self.nav.map()

    def trajectory(self, since_s: float | None = None) -> dict[str, Any]:
        return self.nav.trajectory(since_s)

    def loop_events(self, since: int = 0) -> list[dict[str, Any]]:
        return self.nav.loop_events(since)

    def map_status(self) -> dict[str, Any]:
        return self.nav.map_status()

    def save_map(self, path: str | None = None) -> bytes:
        return self.nav.save_map(path)

    def load_map(self, data: bytes | str) -> int:
        return self.nav.load_map(data)

    def __getattr__(self, name):
        # lidar-slam extras (navigate helpers, session internals) stay reachable.
        if name in ("env", "nav"):
            raise AttributeError(name)
        nav = self.__dict__.get("nav")
        if nav is not None and hasattr(nav, name):
            return getattr(nav, name)
        return getattr(self.env, name)


__all__ = [
    "LidarSlam",
    "LidarSlamConfig",
    "PerLegRoute",
    "WholeRoute",
    "route_adapter",
    "takes_routes",
    "unavailable_reason",
]
