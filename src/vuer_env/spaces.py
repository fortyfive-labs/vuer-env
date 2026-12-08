"""``vuer_env`` spaces: what an env accepts as actions and returns as observations.

Two layers:

* Generic spaces: ``Space`` (abstract), ``Box``, ``Discrete`` and ``Dict``.
  They follow the Gymnasium meaning of ``contains`` and ``sample``.
* Robot spaces built on them: ``JointSpace``, ``JointTrajectorySpace``, ``PoseSpace``,
  ``TwistSpace``,
  ``ImageSpace``, ``PointCloudSpace`` and the physical quantities
  ``RotationSpace``, ``WrenchSpace``, ``FieldSpace`` and the labelled fallback
  ``TensorSpace``. They add the data that a robot needs and Gymnasium does not
  have: names, units, the physical quantity, reference frames, rotation
  representations, image encodings and point validity.

Extend any class in any package: a subclass that sets ``kind`` registers itself,
and ``from_description`` rebuilds it from plain data.

Every space can ``describe()`` itself as plain data (for ``describe_env``, the
registry and remote clients) and convert to Gymnasium with ``to_gymnasium()``
when Gymnasium is installed. Robot packages subclass these classes; they never
need Gymnasium themselves.
"""

from __future__ import annotations

import inspect
import math
from abc import ABC, abstractmethod
from collections.abc import Mapping, Sequence
from typing import Any, Literal

import numpy as np

Frame = str  # a frame name, for example "base_link", "world" or "head_rgbd"


def _gymnasium():
    try:
        import gymnasium
    except ImportError as error:  # pragma: no cover - depends on the environment
        raise ImportError("to_gymnasium() needs the optional package 'gymnasium'") from error
    return gymnasium


_KINDS: dict[str, type[Space]] = {}


def registered_kinds() -> dict[str, type[Space]]:
    """Return ``{kind: class}`` for every registered space, including other packages' spaces."""
    return dict(_KINDS)


def from_description(data: Mapping[str, Any]) -> Space:
    """Rebuild a space from ``describe()`` output, for any registered ``kind``."""
    try:
        cls = _KINDS[data["kind"]]
    except KeyError as error:
        raise ValueError(
            f"Unknown space kind {data.get('kind')!r}; import the package that defines it"
        ) from error
    return cls.from_description(data)


def from_wire(value, space):
    """Turn lists (or binary arrays) into arrays of the space's dtype where it is a Box."""
    if isinstance(space, Dict) and isinstance(value, dict):
        return {
            key: from_wire(item, space.spaces[key]) if key in space.spaces else item
            for key, item in value.items()
        }
    if isinstance(space, Box) and isinstance(value, (list, np.ndarray)):
        try:
            return np.asarray(value, dtype=space.dtype)
        except (TypeError, ValueError):
            return value
    return value


def _decode(name: str, value: Any) -> Any:
    """Undo describe() encodings: None bounds are infinite, lists become tuples or arrays.

    A bound may also be one number (or None) for every element; see ``Box.describe``.
    """
    if name in ("low", "high", "position_low", "position_high") and (
        isinstance(value, list) or value is None
    ):
        fill = -np.inf if "low" in name else np.inf
        if value is None:
            return fill
        return np.array([fill if v is None else v for v in value], dtype=np.float64)
    if isinstance(value, list):
        return tuple(value)
    return value


class Space(ABC):
    """Abstract base: a set of valid values with a sampler and a plain-data description.

    Extend it (or any subclass) in any package. A subclass that sets ``kind``
    registers itself, so ``from_description`` can rebuild it from plain data.
    Keep ``describe()`` keys equal to the ``__init__`` parameter names, or
    override ``from_description``.
    """

    kind: str = "space"

    def __init_subclass__(cls, **kwargs):
        super().__init_subclass__(**kwargs)
        if "kind" not in cls.__dict__:
            return  # inherits the parent's kind; not a new kind
        existing = _KINDS.get(cls.kind)
        same = existing is not None and (existing.__module__, existing.__qualname__) == (
            cls.__module__,
            cls.__qualname__,
        )
        if existing is not None and not same:
            raise ValueError(
                f"Space kind {cls.kind!r} is already registered by "
                f"{existing.__module__}.{existing.__qualname__}"
            )
        _KINDS[cls.kind] = cls

    @classmethod
    def from_description(cls, data: Mapping[str, Any]) -> Space:
        """Default: pass the description keys that match ``__init__`` parameters."""
        parameters = inspect.signature(cls.__init__).parameters
        kwargs = {
            name: _decode(name, data[name])
            for name in parameters
            if name != "self" and name in data
        }
        return cls(**kwargs)

    @abstractmethod
    def contains(self, value: Any) -> bool:
        """Return True when ``value`` is a member of this space."""

    @abstractmethod
    def sample(self, rng: np.random.Generator | None = None) -> Any:
        """Return one random member of this space."""

    @abstractmethod
    def describe(self) -> dict[str, Any]:
        """Return this space as plain data (JSON/YAML/msgpack friendly)."""

    @abstractmethod
    def to_gymnasium(self) -> Any:
        """Return the equivalent Gymnasium space (extra metadata is dropped)."""

    def __contains__(self, value: Any) -> bool:
        return self.contains(value)

    def __eq__(self, other: object) -> bool:
        return type(self) is type(other) and self.describe() == other.describe()

    def __repr__(self) -> str:
        return f"{type(self).__name__}({self.describe()})"


def _rng(rng):
    return rng if rng is not None else np.random.default_rng()


UNIFORM_BOUND_MIN_SIZE = 1024


def _bound(value, shape):
    """Broadcast a bound to ``shape``; a flat list from describe() is reshaped first."""
    array = np.asarray(value, dtype=np.float64)
    if array.shape != shape and array.ndim == 1 and array.size == int(np.prod(shape)):
        array = array.reshape(shape)
    return np.broadcast_to(array, shape).copy()


# --------------------------------------------------------------------- generic spaces


class Box(Space):
    """Fixed-shape array with element-wise bounds; infinite bounds are allowed."""

    kind = "box"

    def __init__(self, low, high, shape: Sequence[int] | None = None, dtype=np.float64):
        self.dtype = np.dtype(dtype)
        if shape is None:
            shape = np.broadcast(np.asarray(low), np.asarray(high)).shape
        self.shape = tuple(int(n) for n in shape)
        self.low = _bound(low, self.shape)
        self.high = _bound(high, self.shape)
        if np.any(self.low > self.high):
            raise ValueError("Box low must not exceed high")

    def contains(self, value) -> bool:
        try:
            array = np.asarray(value, dtype=np.float64)
        except (TypeError, ValueError):
            return False
        return (
            array.shape == self.shape
            and not bool(np.any(np.isnan(array)))
            and bool(np.all(array >= self.low))
            and bool(np.all(array <= self.high))
        )

    def sample(self, rng=None):
        rng = _rng(rng)
        low = np.where(np.isfinite(self.low), self.low, -1.0)
        high = np.where(np.isfinite(self.high), self.high, 1.0)
        low = np.minimum(low, high)
        value = rng.uniform(low, high, size=self.shape)
        if np.issubdtype(self.dtype, np.integer):
            value = np.floor(value)
        return value.astype(self.dtype)

    def describe(self):
        def bound(array):
            values = array.ravel()
            # A large array with one bound everywhere (an image) is described by
            # that bound, so its description stays within a protocol message.
            if values.size > UNIFORM_BOUND_MIN_SIZE and bool((values == values[0]).all()):
                return None if math.isinf(values[0]) else float(values[0])
            return [None if math.isinf(v) else float(v) for v in values]

        return {
            "kind": self.kind,
            "shape": list(self.shape),
            "dtype": self.dtype.name,
            "low": bound(self.low),
            "high": bound(self.high),
        }

    def to_gymnasium(self):
        return _gymnasium().spaces.Box(self.low, self.high, self.shape, self.dtype)


class Discrete(Space):
    """Integers ``start .. start + n - 1``."""

    kind = "discrete"

    def __init__(self, n: int, start: int = 0):
        if n <= 0:
            raise ValueError("Discrete needs n > 0")
        self.n, self.start = int(n), int(start)

    def contains(self, value) -> bool:
        if isinstance(value, bool) or not isinstance(value, (int, np.integer)):
            return False
        return self.start <= int(value) < self.start + self.n

    def sample(self, rng=None):
        return int(_rng(rng).integers(self.start, self.start + self.n))

    def describe(self):
        return {"kind": self.kind, "n": self.n, "start": self.start}

    def to_gymnasium(self):
        return _gymnasium().spaces.Discrete(self.n, start=self.start)


class Dict(Space, Mapping):
    """Named sub-spaces. ``required=False`` lets values omit keys (omitted parts hold)."""

    kind = "dict"

    def __init__(self, spaces: Mapping[str, Space], *, required: bool = True):
        self.spaces = dict(spaces)
        self.required = required

    def __getitem__(self, key):
        return self.spaces[key]

    def __iter__(self):
        return iter(self.spaces)

    def __len__(self):
        return len(self.spaces)

    def contains(self, value) -> bool:
        if not isinstance(value, Mapping) or not set(value) <= set(self.spaces):
            return False
        if self.required and set(value) != set(self.spaces):
            return False
        return all(self.spaces[key].contains(item) for key, item in value.items())

    def sample(self, rng=None):
        rng = _rng(rng)
        return {key: space.sample(rng) for key, space in self.spaces.items()}

    def describe(self):
        return {
            "kind": self.kind,
            "required": self.required,
            "spaces": {key: space.describe() for key, space in self.spaces.items()},
        }

    def to_gymnasium(self):
        return _gymnasium().spaces.Dict(
            {key: space.to_gymnasium() for key, space in self.spaces.items()}
        )

    @classmethod
    def from_description(cls, data):
        spaces = {key: from_description(item) for key, item in data["spaces"].items()}
        return cls(spaces, required=data.get("required", True))

    __eq__ = Space.__eq__
    __hash__ = None


# ----------------------------------------------------------------------- robot spaces


class JointSpace(Box):
    """Named joints of one body part: position, velocity or torque, with units."""

    kind = "joints"

    def __init__(
        self,
        names: Sequence[str],
        low,
        high,
        *,
        quantity: Literal["position", "velocity", "torque"] = "position",
        unit: str = "rad",
    ):
        super().__init__(low, high, shape=(len(names),))
        self.names = tuple(names)
        self.quantity, self.unit = quantity, unit

    def describe(self):
        return {
            **super().describe(),
            "names": list(self.names),
            "quantity": self.quantity,
            "unit": self.unit,
        }


class JointTrajectorySpace(Space):
    """Timed joint knots of one body part: ``{"t": [s, ...], "q": [[rad, ...], ...]}``.

    ``t`` is in seconds from receipt of the step and increases strictly; the
    first value may be 0. ``q`` has one row per time and one value per joint,
    inside ``[low, high]``. The executor starts the motion at the measured
    position, so the knots need not include it.
    """

    kind = "joint_trajectory"

    def __init__(
        self,
        names: Sequence[str],
        low,
        high,
        *,
        max_knots: int = 10000,
        max_duration_s: float = 600.0,
        unit: str = "rad",
    ):
        self.names = tuple(names)
        n = len(self.names)
        self.low, self.high = _bound(low, (n,)), _bound(high, (n,))
        if np.any(self.low > self.high):
            raise ValueError("JointTrajectorySpace low must not exceed high")
        self.max_knots, self.max_duration_s = int(max_knots), float(max_duration_s)
        self.unit = unit

    def contains(self, value) -> bool:
        if not isinstance(value, Mapping) or set(value) != {"t", "q"}:
            return False
        try:
            t = np.asarray(value["t"], dtype=np.float64)
            q = np.asarray(value["q"], dtype=np.float64)
        except (TypeError, ValueError):
            return False
        if t.ndim != 1 or not 1 <= t.size <= self.max_knots:
            return False
        if q.shape != (t.size, len(self.names)):
            return False
        if not (np.all(np.isfinite(t)) and np.all(np.isfinite(q))):
            return False
        return (
            t[0] >= 0
            and t[-1] <= self.max_duration_s
            and bool(np.all(np.diff(t) > 0))
            and bool(np.all(q >= self.low))
            and bool(np.all(q <= self.high))
        )

    def sample(self, rng=None):
        rng = _rng(rng)
        count = int(rng.integers(1, min(self.max_knots, 8) + 1))
        t = np.cumsum(rng.uniform(0.05, 0.5, size=count))
        low = np.where(np.isfinite(self.low), self.low, -1.0)
        high = np.where(np.isfinite(self.high), self.high, 1.0)
        q = rng.uniform(low, high, size=(count, len(self.names)))
        return {"t": t, "q": q}

    def describe(self):
        def bound(array):
            return [None if math.isinf(v) else float(v) for v in array.ravel()]

        return {
            "kind": self.kind,
            "names": list(self.names),
            "low": bound(self.low),
            "high": bound(self.high),
            "max_knots": self.max_knots,
            "max_duration_s": self.max_duration_s,
            "unit": self.unit,
        }

    def to_gymnasium(self):
        spaces = _gymnasium().spaces
        n = len(self.names)
        return spaces.Dict(
            {
                "t": spaces.Sequence(spaces.Box(0.0, self.max_duration_s, (), np.float64)),
                "q": spaces.Sequence(spaces.Box(self.low, self.high, (n,), np.float64)),
            }
        )


class PoseSpace(Box):
    """Position (x, y, z) plus unit quaternion (qx, qy, qz, qw) in a reference frame."""

    kind = "pose"

    def __init__(self, frame: Frame = "base_link", position_low=-np.inf, position_high=np.inf):
        low = np.concatenate([np.broadcast_to(position_low, 3), -np.ones(4)])
        high = np.concatenate([np.broadcast_to(position_high, 3), np.ones(4)])
        super().__init__(low, high, shape=(7,))
        self.frame = frame

    def contains(self, value) -> bool:
        if not super().contains(value):
            return False
        return abs(float(np.linalg.norm(np.asarray(value, dtype=np.float64)[3:])) - 1.0) < 1e-3

    def sample(self, rng=None):
        rng = _rng(rng)
        value = super().sample(rng)
        quaternion = rng.normal(size=4)
        value[3:] = quaternion / np.linalg.norm(quaternion)
        return value

    def describe(self):
        return {**super().describe(), "frame": self.frame, "layout": "x y z qx qy qz qw"}

    @classmethod
    def from_description(cls, data):
        low, high = _decode("low", data["low"]), _decode("high", data["high"])
        return cls(data["frame"], position_low=low[:3], position_high=high[:3])


class TwistSpace(Box):
    """Velocity of a body in a frame: planar (vx, vy, wz) or spatial (vx, vy, vz, wx, wy, wz)."""

    kind = "twist"

    def __init__(
        self, frame: Frame = "base_link", *, planar: bool = True, low=-np.inf, high=np.inf
    ):
        size = 3 if planar else 6
        super().__init__(low, high, shape=(size,))
        self.frame, self.planar = frame, planar

    def describe(self):
        layout = "vx vy wz" if self.planar else "vx vy vz wx wy wz"
        return {
            **super().describe(),
            "frame": self.frame,
            "planar": self.planar,
            "layout": layout,
        }


Encoding = Literal["rgb8", "mono8", "depth16_mm", "depth32f_m"]
_ENCODINGS = {
    "rgb8": (3, np.uint8, 0, 255),
    "mono8": (1, np.uint8, 0, 255),
    "depth16_mm": (1, np.uint16, 0, 65535),
    "depth32f_m": (1, np.float32, 0.0, np.inf),
}


class ImageSpace(Box):
    """One camera image with a fixed encoding and size, in the frame of its camera."""

    kind = "image"

    def __init__(
        self, height: int, width: int, *, encoding: Encoding = "rgb8", frame: Frame = "camera"
    ):
        channels, dtype, low, high = _ENCODINGS[encoding]
        super().__init__(low, high, shape=(height, width, channels), dtype=dtype)
        self.encoding, self.frame = encoding, frame

    def describe(self):
        # Bounds are implied by the encoding; per-pixel bounds would be huge.
        return {
            "kind": self.kind,
            "shape": list(self.shape),
            "dtype": self.dtype.name,
            "encoding": self.encoding,
            "frame": self.frame,
        }

    @classmethod
    def from_description(cls, data):
        height, width, _ = data["shape"]
        return cls(height, width, encoding=data["encoding"], frame=data["frame"])


class PointCloudSpace(Space):
    """Fixed-capacity point cloud: padded points plus a validity mask.

    Value: ``{"points": float array (max_points, len(fields)), "valid": bool array (max_points,)}``.
    Simulators feed policies fixed-size arrays with a validity marker (ManiSkill ``w``,
    Isaac Lab ``inf``); logging formats (ROS PointCloud2, Foxglove, Rerun) are
    variable-length. Fixed capacity plus ``valid`` serves both: drop invalid rows to log.
    """

    kind = "pointcloud"

    def __init__(
        self,
        max_points: int,
        *,
        fields: Sequence[str] = ("x", "y", "z"),
        frame: Frame = "base_link",
        dtype=np.float32,
    ):
        self.max_points, self.fields = int(max_points), tuple(fields)
        self.frame, self.dtype = frame, np.dtype(dtype)

    def contains(self, value) -> bool:
        if not isinstance(value, Mapping) or set(value) != {"points", "valid"}:
            return False
        try:
            points = np.asarray(value["points"], dtype=np.float64)
            valid = np.asarray(value["valid"])
        except (TypeError, ValueError):
            return False
        if points.shape != (self.max_points, len(self.fields)) or valid.shape != (self.max_points,):
            return False
        if valid.dtype != np.bool_:
            return False
        return bool(np.all(np.isfinite(points[valid])))  # padding rows may hold anything

    def sample(self, rng=None):
        rng = _rng(rng)
        points = rng.uniform(-1.0, 1.0, size=(self.max_points, len(self.fields)))
        valid = rng.random(self.max_points) < 0.8
        return {"points": points.astype(self.dtype), "valid": valid}

    def describe(self):
        return {
            "kind": self.kind,
            "max_points": self.max_points,
            "fields": list(self.fields),
            "frame": self.frame,
            "dtype": self.dtype.name,
        }

    def to_gymnasium(self):
        spaces = _gymnasium().spaces
        return spaces.Dict(
            {
                "points": spaces.Box(
                    -np.inf, np.inf, (self.max_points, len(self.fields)), self.dtype
                ),
                "valid": spaces.MultiBinary(self.max_points),
            }
        )


# ------------------------------------------------------------- physical quantities


class TensorSpace(Box):
    """A labelled tensor: the fallback for data without a dedicated space.

    ``names`` labels the last axis (for example SMPL ``betas`` or a feature
    vector); ``unit`` and ``description`` say what the numbers mean.
    """

    kind = "tensor"

    def __init__(
        self,
        shape: Sequence[int],
        *,
        low=-np.inf,
        high=np.inf,
        names: Sequence[str] | None = None,
        unit: str | None = None,
        description: str = "",
        dtype=np.float32,
    ):
        super().__init__(low, high, shape=shape, dtype=dtype)
        if names is not None and len(names) != self.shape[-1]:
            raise ValueError("names must label the last axis")
        self.names = tuple(names) if names is not None else None
        self.unit, self.description = unit, description

    def describe(self):
        return {
            **super().describe(),
            "names": list(self.names) if self.names is not None else None,
            "unit": self.unit,
            "description": self.description,
        }


Rotation = Literal["quaternion_xyzw", "quaternion_wxyz", "axis_angle", "rot6d", "matrix"]
_ROTATION_SIZE = {
    "quaternion_xyzw": (4,),
    "quaternion_wxyz": (4,),
    "axis_angle": (3,),
    "rot6d": (6,),
    "matrix": (3, 3),
}


class RotationSpace(Box):
    """``count`` rotations in one representation, relative to a frame.

    Examples: one IMU orientation (``count=1``, quaternion); SMPL ``body_pose``
    (``count=23``, axis-angle); a policy input in the continuous 6D form.
    """

    kind = "rotation"

    def __init__(
        self,
        count: int = 1,
        *,
        representation: Rotation = "quaternion_xyzw",
        frame: Frame = "world",
    ):
        element = _ROTATION_SIZE[representation]
        bound = np.pi if representation == "axis_angle" else 1.0
        super().__init__(-bound, bound, shape=(int(count), *element))
        self.count, self.representation, self.frame = int(count), representation, frame

    def contains(self, value) -> bool:
        if not super().contains(value):
            return False
        array = np.asarray(value, dtype=np.float64)
        if self.representation.startswith("quaternion"):
            return bool(np.allclose(np.linalg.norm(array, axis=-1), 1.0, atol=1e-3))
        if self.representation == "matrix":
            identity = np.broadcast_to(np.eye(3), array.shape)
            return bool(np.allclose(array @ np.swapaxes(array, -1, -2), identity, atol=1e-3))
        if self.representation == "axis_angle":
            return bool(np.all(np.linalg.norm(array, axis=-1) <= np.pi + 1e-6))
        return True  # rot6d: any two non-parallel columns; normalised by the consumer

    def sample(self, rng=None):
        rng = _rng(rng)
        quaternions = rng.normal(size=(self.count, 4))
        quaternions /= np.linalg.norm(quaternions, axis=-1, keepdims=True)
        x, y, z, w = np.moveaxis(quaternions, -1, 0)
        if self.representation == "quaternion_xyzw":
            return quaternions
        if self.representation == "quaternion_wxyz":
            return np.stack([w, x, y, z], axis=-1)
        matrix = np.stack(
            [
                1 - 2 * (y * y + z * z),
                2 * (x * y - z * w),
                2 * (x * z + y * w),
                2 * (x * y + z * w),
                1 - 2 * (x * x + z * z),
                2 * (y * z - x * w),
                2 * (x * z - y * w),
                2 * (y * z + x * w),
                1 - 2 * (x * x + y * y),
            ],
            axis=-1,
        ).reshape(self.count, 3, 3)
        if self.representation == "matrix":
            return matrix
        if self.representation == "rot6d":
            return matrix[:, :, :2].reshape(self.count, 6)
        # Axis-angle: use the quaternion with w >= 0 so the angle is in [0, pi].
        flipped = np.where(quaternions[:, 3:4] < 0, -quaternions, quaternions)
        angle = 2 * np.arccos(np.clip(flipped[:, 3], -1.0, 1.0))
        axis = flipped[:, :3]
        norm = np.linalg.norm(axis, axis=-1, keepdims=True)
        axis = np.divide(axis, norm, out=np.zeros_like(axis), where=norm > 1e-12)
        return axis * angle[:, None]

    def describe(self):
        return {
            **super().describe(),
            "count": self.count,
            "representation": self.representation,
            "frame": self.frame,
        }


class WrenchSpace(Box):
    """Force and torque on a body: ``fx fy fz tx ty tz`` (N, N*m) in a frame."""

    kind = "wrench"

    def __init__(self, frame: Frame = "base_link", *, low=-np.inf, high=np.inf):
        super().__init__(low, high, shape=(6,))
        self.frame = frame

    def describe(self):
        return {
            **super().describe(),
            "frame": self.frame,
            "layout": "fx fy fz tx ty tz",
            "unit": "N, N*m",
        }


class FieldSpace(Box):
    """A vector field sampled on a grid or at points (tactile force, displacement, flow).

    The value has shape ``(*samples, len(components))``: for example a 16 x 16
    tactile pad with ``components=("dx", "dy", "dz")`` has shape (16, 16, 3).
    """

    kind = "field"

    def __init__(
        self,
        samples: Sequence[int],
        components: Sequence[str],
        *,
        quantity: str = "displacement",
        unit: str = "m",
        frame: Frame = "sensor",
        low=-np.inf,
        high=np.inf,
    ):
        self.samples, self.components = tuple(int(n) for n in samples), tuple(components)
        super().__init__(low, high, shape=(*self.samples, len(self.components)), dtype=np.float32)
        self.quantity, self.unit, self.frame = quantity, unit, frame

    def describe(self):
        return {
            **super().describe(),
            "samples": list(self.samples),
            "components": list(self.components),
            "quantity": self.quantity,
            "unit": self.unit,
            "frame": self.frame,
        }
