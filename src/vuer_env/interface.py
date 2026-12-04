"""The ``vuer_env`` interface: the ``Env`` / ``AsyncEnv`` ABCs and their config types.

Every backend implements this contract: a simulator, a robot driver, or the
remote client. The ABCs are gym-like and minimal::

    obs, info = env.reset(seed=None, options=None)
    obs, reward, terminated, truncated, info = env.step(action, modes=None, dt=None)
    env.close()
    env.spec, env.action_space, env.observation_space

``Env`` (sync) and ``AsyncEnv`` (async) declare the same core with the same
signatures; ``tests/test_interface.py`` keeps them in lockstep.
``vuer_env.adapters`` converts one into the other.

``EnvSpec`` describes a constructed env. ``EnvSpec.to_dict`` / ``from_dict``
and ``describe_env`` turn it into plain data for the wire and for UIs.

The config types (``Actions``, ``Observations``, ``Camera``, ``Lidar``, ``Imu``,
``Reset``, ``EnvConfig``) are ``@proto`` classes for robot-shaped envs. Make
instances with keyword overrides (``Reset(pose="home")``); do not assign on the
class, which changes the defaults globally. Robot packages subclass them and
re-apply ``@proto`` to add fields.
"""

from abc import ABC, abstractmethod
from collections.abc import Mapping
from typing import Any, Literal

from params_proto import proto

Observation = dict[str, Any]
Info = dict[str, Any]
Action = dict[str, Any]
StepResult = tuple[Observation, float, bool, bool, Info]


# --------------------------------------------------------------------------- actions


@proto
class Actions:
    """How each body part is commanded; fixes the action space for the env's lifetime.

    The base class only carries settings shared by every robot. Robot packages
    subclass it and add one field per body part holding that part's mode.
    """

    smoothing: Literal["filter", "direct"] = "filter"  # Backend smoothing of position-like targets.

    def parts(self) -> dict[str, str]:
        """Return ``{part: mode}`` for every body-part field (all fields but shared settings)."""
        shared = Actions.__proto_annotations__
        return {
            name: getattr(self, name)
            for name in type(self).__proto_annotations__
            if name not in shared
        }


# ---------------------------------------------------------------------- observations


@proto
class Camera:
    """One camera stream."""

    modes: tuple[str, ...] = ("rgb",)  # Any of rgb, depth, pointcloud; depth is registered to RGB.
    resolution: tuple[int, int] = (640, 480)  # Width, height in pixels.
    rate_hz: float = 30.0  # Requested rate; the backend reports what it delivers.
    enabled: bool = True  # Disabled cameras are absent from the observation space.


@proto
class Lidar:
    """One lidar stream."""

    mode: Literal["points", "range_image", "off"] = "points"
    max_points: int = 20_000  # Downsampling cap per frame.
    rate_hz: float = 10.0  # Native rate of most lidars; repeats are flagged, never upsampled.


@proto
class Imu:
    """One inertial measurement unit: specific force, angular rate and orientation."""

    rate_hz: float = 200.0  # Native rate of the sensor; step() returns the newest sample.
    enabled: bool = True  # Disabled IMUs are absent from the observation space.


@proto
class Observations:
    """What each observation contains and how samples are aligned to the step tick."""

    joints_rate_hz: float = 250.0  # Joint-state sampling; step() returns the newest sample.
    joint_quantities: tuple[str, ...] = ("position", "velocity")  # Add "effort" for torque.
    cameras: dict[str, Camera] | None = None  # Name -> Camera; None means the robot default.
    lidars: dict[str, Lidar] | None = None  # Name -> Lidar; None means the robot default.
    imus: dict[str, Imu] | None = None  # Name -> Imu; None means the robot default.
    alignment: Literal["nearest_to_tick", "latest", "hardware_sync"] = "nearest_to_tick"
    max_skew_s: float = 0.05  # Samples further than this from the step time are flagged stale.
    frame: Literal["base_link", "world", "sensor"] = "base_link"  # Frame for clouds and poses.


# ----------------------------------------------------------------------------- reset


@proto
class Reset:
    """Default reset behavior; ``env.reset(options=...)`` overrides any field for one call.

    ``pose`` is "current" (no motion), "home", "gravity_compensation", or
    ``{part: [targets]}``. The final list of named poses comes from the robot's
    user manual; robot packages may narrow it.
    """

    pose: Any = "current"
    duration_s: float | None = 5.0  # Time to reach the pose; None = backend minimum.
    timeout_s: float = 30.0  # Raise if the pose is not reached and settled by then.
    settle_s: float = 0.5  # Stay still this long after arrival before returning obs.


# ------------------------------------------------------------------------ make / spec


@proto
class EnvConfig:
    """Everything ``make`` accepts. Remote mode sets ``url``; direct mode sets ``backend``."""

    robot: str | None = None  # Robot identifier checked against the backend.
    backend: Literal["sim", "robot"] | None = None  # Direct mode only.
    url: str | None = None  # Remote mode only, e.g. "ws://192.168.0.10:8767".
    token: str | None = None  # Remote mode access token.
    rate_hz: float = 30.0  # step() cadence; clamped to what the backend supports.
    # step() timing: "fixed_rate" waits for the next deadline, so inference time is part of
    # the period; "free" never waits (sim training); "manual" never waits (use timing.Rate).
    timing: Literal["fixed_rate", "free", "manual"] = "fixed_rate"
    supervised: bool = False  # Operator confirms a stationary robot and a reachable stop.
    actions: Actions | None = None  # None means the robot package's default.
    observations: Observations | None = None
    reset: Reset | None = None

    def __post_init__(self):
        if (self.url is None) == (self.backend is None):
            raise ValueError("Pass url (remote mode) or backend (direct mode), not both or neither")
        if self.url is not None and not self.token:
            raise ValueError("Remote mode needs an access token")

    @property
    def connection(self) -> Literal["direct", "remote"]:
        return "remote" if self.url is not None else "direct"


@proto
class EnvSpec:
    """What a constructed env reports about itself; identical across backends."""

    robot: str | None = None
    backend: Literal["sim", "robot"] | None = None
    connection: Literal["direct", "remote"] | None = None
    rate_hz: float = 30.0
    groups: dict[str, tuple[str, ...]] | None = None  # Part -> joint names.
    actions: Actions | None = None
    observations: Observations | None = None
    reset: Reset | None = None
    registry: dict[str, Any] | None = None  # {id, kind, source, version, simulator} if made by id
    # Base limits of this backend {version, kind, axes, velocity, acceleration, jerk,
    # stop_deceleration, to_measure}; each [vx, vy, wz], not scaled by the velocity scale.
    base_limits: dict[str, Any] | None = None

    def to_dict(self) -> dict[str, Any]:
        """Return this spec as plain data (JSON and MessagePack safe).

        Nested config types become dicts of all their fields, including the
        fields that robot subclasses add. Tuples become lists.
        """
        return {name: _plain(value) for name, value in _fields(self).items()}

    @classmethod
    def from_dict(cls, data: Mapping[str, Any]) -> "EnvSpec":
        """Rebuild a spec from ``to_dict`` output, without the robot package.

        ``actions``, ``observations`` and ``reset`` come back as instances of
        ``Actions``, ``Observations`` and ``Reset``. Fields that a robot subclass
        added are kept on a generated subclass, so ``spec.actions.parts()``
        still works. Lists become tuples. Unknown top-level keys are ignored.
        """
        known = cls.__proto_annotations__
        values = {name: _tupled(value) for name, value in data.items() if name in known}
        if values.get("groups") is not None:
            values["groups"] = {part: tuple(names) for part, names in values["groups"].items()}
        if values.get("actions") is not None:
            values["actions"] = _rebuild(Actions, values["actions"])
        if values.get("observations") is not None:
            observations = dict(values["observations"])
            for name, stream in (("cameras", Camera), ("lidars", Lidar), ("imus", Imu)):
                if observations.get(name) is not None:
                    observations[name] = {
                        key: _rebuild(stream, item) for key, item in observations[name].items()
                    }
            values["observations"] = _rebuild(Observations, observations)
        if values.get("reset") is not None:
            values["reset"] = _rebuild(Reset, values["reset"])
        if values.get("registry") is not None:
            values["registry"] = dict(values["registry"])
        if values.get("base_limits") is not None:
            values["base_limits"] = dict(values["base_limits"])
        return cls(**values)


def describe_env(env: "Env | AsyncEnv") -> dict[str, Any]:
    """Describe any env as plain data: its spec and both spaces.

    Remote servers send this for the ``describe`` op; clients rebuild the
    spaces with ``vuer_env.spaces.from_description``.
    """
    spec = env.spec
    return {
        "spec": None if spec is None else spec.to_dict(),
        "action_space": _describe_space(env.action_space),
        "observation_space": _describe_space(env.observation_space),
    }


def _describe_space(space: Any) -> dict[str, Any] | None:
    return None if space is None else space.describe()


def _fields(config: Any) -> dict[str, Any]:
    return {name: getattr(config, name) for name in type(config).__proto_annotations__}


def _plain(value: Any) -> Any:
    if hasattr(type(value), "__proto_annotations__"):
        return {name: _plain(item) for name, item in _fields(value).items()}
    if isinstance(value, Mapping):
        return {str(key): _plain(item) for key, item in value.items()}
    if isinstance(value, (list, tuple)):
        return [_plain(item) for item in value]
    if hasattr(value, "tolist"):  # numpy arrays and scalars
        return value.tolist()
    return value


def _tupled(value: Any) -> Any:
    if isinstance(value, Mapping):
        return {key: _tupled(item) for key, item in value.items()}
    if isinstance(value, (list, tuple)):
        return tuple(_tupled(item) for item in value)
    return value


def _rebuild(base: type, data: Mapping[str, Any]) -> Any:
    """Make a ``base`` instance from plain data; extra fields go on a generated subclass."""
    known = base.__proto_annotations__
    extra = {name: value for name, value in data.items() if name not in known}
    cls = base
    if extra:
        namespace = {"__annotations__": dict.fromkeys(extra, Any), "__module__": __name__}
        namespace.update(extra)
        cls = proto(type(f"Described{base.__name__}", (base,), namespace))
    return cls(**{name: value for name, value in data.items() if name in known})


def step_options(modes: dict[str, str] | None, dt: float | None) -> dict[str, Any]:
    """Keyword arguments for an inner ``step``: ``dt`` only when it is set.

    Layers pass ``dt`` on like this, so inner envs written before ``dt`` still work.
    """
    return {"modes": modes} if dt is None else {"modes": modes, "dt": dt}


# ------------------------------------------------------------------------------ ABCs


class Env(ABC):
    """Blocking environment. Subclasses implement the abstract core; extras go elsewhere."""

    @property
    def unwrapped(self) -> "Env":
        """The innermost env; wrappers override this."""
        return self

    @property
    @abstractmethod
    def spec(self) -> EnvSpec: ...

    @property
    @abstractmethod
    def action_space(self) -> Any: ...

    @property
    @abstractmethod
    def observation_space(self) -> Any: ...

    @abstractmethod
    def reset(
        self, *, seed: int | None = None, options: dict[str, Any] | None = None
    ) -> tuple[Observation, Info]: ...

    @abstractmethod
    def step(
        self, action: Action, *, modes: dict[str, str] | None = None, dt: float | None = None
    ) -> StepResult:
        """Apply one action and return the Gymnasium five-tuple.

        ``modes`` sets the form of some parts for this action, for example
        ``{"arm_left": "joint_trajectory"}``. Parts not in ``modes`` use the
        default mode of the spec.

        ``dt`` is the env time to advance, in seconds. ``None`` advances one base
        tick, or, when the action holds a trajectory or a goal, until its end.
        With ``dt`` the env holds instant actions for each tick in ``dt``; the
        remainder carries to the next step, so the mean rate is exact.
        ``info["ticks"]`` gives the number of ticks advanced.
        """

    @abstractmethod
    def close(self) -> None: ...

    def __enter__(self):
        return self

    def __exit__(self, *_):
        self.close()


class AsyncEnv(ABC):
    """Asyncio twin of ``Env``: same members and signatures, coroutine methods."""

    @property
    def unwrapped(self) -> "AsyncEnv":
        """The innermost env; wrappers override this."""
        return self

    @property
    @abstractmethod
    def spec(self) -> EnvSpec: ...

    @property
    @abstractmethod
    def action_space(self) -> Any: ...

    @property
    @abstractmethod
    def observation_space(self) -> Any: ...

    @abstractmethod
    async def reset(
        self, *, seed: int | None = None, options: dict[str, Any] | None = None
    ) -> tuple[Observation, Info]: ...

    @abstractmethod
    async def step(
        self, action: Action, *, modes: dict[str, str] | None = None, dt: float | None = None
    ) -> StepResult:
        """Apply one action and return the Gymnasium five-tuple.

        ``modes`` sets the form of some parts for this action, for example
        ``{"arm_left": "joint_trajectory"}``. Parts not in ``modes`` use the
        default mode of the spec.

        ``dt`` is the env time to advance, in seconds. ``None`` advances one base
        tick, or, when the action holds a trajectory or a goal, until its end.
        With ``dt`` the env holds instant actions for each tick in ``dt``; the
        remainder carries to the next step, so the mean rate is exact.
        ``info["ticks"]`` gives the number of ticks advanced.
        """

    @abstractmethod
    async def close(self) -> None: ...

    async def __aenter__(self):
        return self

    async def __aexit__(self, *_):
        await self.close()
