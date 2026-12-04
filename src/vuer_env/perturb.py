"""Perturbation wrappers: seeded sensor noise, mount errors, odometry drift and IMU bias.

Simulators give clean ground truth. Noise, drift and systematic errors are env
wrappers, so the same code adds them to a simulator, to the real robot (for
robustness tests on real data) and to the remote client. They change only
observations, never actions.

Four perturbations, each a config object:

* ``SensorNoise``: additive and multiplicative noise and dropout per stream
  (joints, IMU vectors, LiDAR ranges, depth images, odometry, any float leaf);
* ``SystematicMisalignment``: a fixed mount error per sensor (SE(3) for LiDARs
  and camera point clouds, a rotation for IMUs), a clock offset and a latency;
* ``OdometryDrift``: translation and yaw scale errors, a yaw-rate bias and a random
  walk on the chassis odometry; the clean values stay in ``obs["ground_truth"]``;
* ``ImuBias``: gyro and accelerometer bias (initial draw and random walk) and scale.

Use one wrapper with a list (applied in list order)::

    env = Perturb(env, [SensorNoise(...), OdometryDrift(...)], seed=0)
    env = Perturb.from_preset(env, "s1-measured", seed=0)
    env = Perturb.from_config(env, {"seed": 0, "items": [{"kind": "ImuBias", ...}]})

or each perturbation on its own: called with an env first, a perturbation class
returns the wrapper, so ``OdometryDrift(SensorNoise(env, ..., seed=0), ..., seed=0,
index=1)`` gives the same values as ``Perturb(env, [SensorNoise(...),
OdometryDrift(...)], seed=0)``. Item ``i`` of a list draws from
``SeedSequence(seed, spawn_key=(i,))``; ``index`` sets ``i`` for a single wrapper.

The wrappers pick the sync (``Perturb``) or async (``AsyncPerturb``) form from the
inner env. ``describe()`` and ``info["perturb"]`` report every item and its
current state (for example the drawn biases).

Streams are addressed by the ``/``-joined path of an observation leaf, with
``fnmatch`` patterns: ``joints/*/position``, ``imus/chassis_imu/angular_velocity``,
``lidars/lidar_front``, ``images/head_rgbd_depth``, ``odometry/pose``. A point
cloud (``{"points", "valid"}``) is one leaf.
"""

from __future__ import annotations

import copy
import fnmatch
import json
import math
from collections.abc import Mapping, Sequence
from dataclasses import asdict, dataclass, field, fields
from typing import Any, ClassVar

import numpy as np

from .spaces import Dict
from .wrappers import AsyncWrapper, Wrapper, is_async_env

# ---------------------------------------------------------------------------- helpers


def _is_env(value) -> bool:
    return (
        not isinstance(value, (Mapping, str, Perturbation))
        and callable(getattr(value, "step", None))
        and callable(getattr(value, "reset", None))
    )


def _copy(value):
    if isinstance(value, Mapping):
        return {k: _copy(v) for k, v in value.items()}
    if isinstance(value, np.ndarray):
        return value.copy()
    if isinstance(value, list):
        return [_copy(v) for v in value]
    return value


def _is_cloud(value) -> bool:
    return isinstance(value, Mapping) and set(value) == {"points", "valid"}


def leaves(obs: Mapping, prefix: str = ""):
    """``(path, value)`` of each leaf; a point cloud is one leaf."""
    for key, value in obs.items():
        path = f"{prefix}{key}"
        if isinstance(value, Mapping) and not _is_cloud(value):
            yield from leaves(value, path + "/")
        else:
            yield path, value


def _get(obs, path: str):
    node = obs
    for key in path.split("/"):
        node = node[key]
    return node


def _set(obs, path: str, value) -> None:
    *head, last = path.split("/")
    node = obs
    for key in head:
        node = node[key]
    node[last] = value


def _match(patterns: Mapping[str, Any], path: str):
    for pattern, value in patterns.items():
        if fnmatch.fnmatchcase(path, pattern):
            return value
    return None


def _stamp_key(obs: Mapping, path: str) -> str | None:
    """The ``obs["stamps"]`` key of the sensor that gives ``path``, if any."""
    stamps = obs.get("stamps")
    parts = path.split("/")
    if not isinstance(stamps, Mapping) or len(parts) < 2:
        return None
    name = parts[1]
    while name:
        if name in stamps:
            return name
        name = name.rpartition("_")[0]
    return None


def _vector(value, n=3) -> np.ndarray:
    array = np.asarray(value, dtype=float).reshape(-1)
    return np.broadcast_to(array, (n,)).copy() if array.size in (1, n) else array


def _rotation(rpy_deg=(0.0, 0.0, 0.0), rotvec_deg=None) -> np.ndarray:
    """Rotation matrix of a rotation vector (deg) or of roll, pitch, yaw (deg, R = Rz Ry Rx)."""
    if rotvec_deg is not None:
        v = np.radians(np.asarray(rotvec_deg, dtype=float))
        angle = float(np.linalg.norm(v))
        if angle < 1e-15:
            return np.eye(3)
        k = v / angle
        K = np.array([[0, -k[2], k[1]], [k[2], 0, -k[0]], [-k[1], k[0], 0]])
        return np.eye(3) + math.sin(angle) * K + (1 - math.cos(angle)) * K @ K
    r, p, y = np.radians(np.asarray(rpy_deg, dtype=float))
    cr, sr, cp, sp, cy, sy = (
        math.cos(r),
        math.sin(r),
        math.cos(p),
        math.sin(p),
        math.cos(y),
        math.sin(y),
    )
    return np.array(
        [
            [cy * cp, cy * sp * sr - sy * cr, cy * sp * cr + sy * sr],
            [sy * cp, sy * sp * sr + cy * cr, sy * sp * cr - cy * sr],
            [-sp, cp * sr, cp * cr],
        ]
    )


def _matrix_quat_xyzw(m: np.ndarray) -> np.ndarray:
    w = math.sqrt(max(0.0, 1.0 + m[0, 0] + m[1, 1] + m[2, 2])) / 2
    x = math.copysign(math.sqrt(max(0.0, 1.0 + m[0, 0] - m[1, 1] - m[2, 2])) / 2, m[2, 1] - m[1, 2])
    y = math.copysign(math.sqrt(max(0.0, 1.0 - m[0, 0] + m[1, 1] - m[2, 2])) / 2, m[0, 2] - m[2, 0])
    z = math.copysign(math.sqrt(max(0.0, 1.0 - m[0, 0] - m[1, 1] + m[2, 2])) / 2, m[1, 0] - m[0, 1])
    return np.array([x, y, z, w])


def _quat_multiply(a, b) -> np.ndarray:
    ax, ay, az, aw = a
    bx, by, bz, bw = b
    return np.array(
        [
            aw * bx + ax * bw + ay * bz - az * by,
            aw * by - ax * bz + ay * bw + az * bx,
            aw * bz + ax * by - ay * bx + az * bw,
            aw * bw - ax * bx - ay * by - az * bz,
        ]
    )


def _plain(value):
    if isinstance(value, np.ndarray):
        return value.tolist()
    if isinstance(value, np.generic):
        return value.item()
    if isinstance(value, Mapping):
        return {k: _plain(v) for k, v in value.items()}
    if isinstance(value, (list, tuple)):
        return [_plain(v) for v in value]
    return value


# ---------------------------------------------------------------------------- base


class Perturbation:
    """Base of the perturbation configs. Called with an env first, it returns the wrapper.

    Subclasses are dataclasses and implement ``reset`` and ``apply``. ``notes``
    says where each value comes from (``"measured: ..."`` or ``"assumed"``).
    """

    kind: ClassVar[str] = "perturbation"
    registry: ClassVar[dict[str, type[Perturbation]]] = {}

    def __init_subclass__(cls, **kwargs):
        super().__init_subclass__(**kwargs)
        Perturbation.registry[cls.__name__] = cls

    def __new__(cls, *args, **kwargs):
        if args and _is_env(args[0]):
            seed = kwargs.pop("seed", 0)
            index = kwargs.pop("index", 0)
            item = cls(*args[1:], **kwargs)
            return wrap(args[0], [item], seed=seed, index=index)
        return super().__new__(cls)

    # Hooks ---------------------------------------------------------------------

    def observation_space(self, space):
        """The observation space after this perturbation (most leave it unchanged)."""
        return space

    def reset(self, obs: dict, rng: np.random.Generator) -> dict:
        """Per-episode state (for example drawn biases)."""
        return {}

    def apply(self, obs: dict, state: dict, rng: np.random.Generator, dt: float) -> dict:
        raise NotImplementedError

    def state_info(self, state: dict) -> dict:
        """The part of the state that ``info["perturb"]`` reports."""
        return {}

    def params(self) -> dict[str, Any]:
        return {"kind": type(self).__name__, **_plain(asdict(self))}

    @classmethod
    def from_dict(cls, data: Mapping[str, Any]) -> Perturbation:
        data = dict(data)
        kind = data.pop("kind")
        if kind not in Perturbation.registry:
            raise ValueError(
                f"unknown perturbation {kind!r}; one of {sorted(Perturbation.registry)}"
            )
        return Perturbation.registry[kind](**data)


# ---------------------------------------------------------------------------- SensorNoise


@dataclass
class Noise:
    """Noise of one stream: ``x * (1 + m) + a`` per element, plus dropout.

    LiDAR clouds: noise on the range from ``origin`` (in the cloud frame);
    depth images (uint16 mm): the std values are in metres, zero pixels stay zero.
    ``dropout``: probability that the whole sample repeats the previous one (with its
    stamp). ``point_dropout``: fraction of cloud points marked invalid or depth
    pixels set to 0 (no return).
    """

    additive_std: float | Sequence[float] = 0.0
    multiplicative_std: float = 0.0
    dropout: float = 0.0
    point_dropout: float = 0.0
    origin: Sequence[float] = (0.0, 0.0, 0.0)


@dataclass
class SensorNoise(Perturbation):
    """Per-stream noise and dropout; ``streams`` maps a path pattern to a ``Noise``."""

    streams: dict[str, Noise] = field(default_factory=dict)
    notes: dict[str, str] = field(default_factory=dict)

    def __post_init__(self):
        self.streams = {
            k: v if isinstance(v, Noise) else Noise(**v) for k, v in self.streams.items()
        }
        for pattern, noise in self.streams.items():
            for name in ("dropout", "point_dropout"):
                if not 0.0 <= getattr(noise, name) <= 1.0:
                    raise ValueError(f"{pattern}: {name} must be in [0, 1]")

    def reset(self, obs, rng):
        return {"held": {}}

    def apply(self, obs, state, rng, dt):
        held = state["held"]
        dropped: dict[str, bool] = {}  # one draw per sensor sample (its stamp), else per leaf
        for path, value in list(leaves(obs)):
            if path.startswith(("stamps/", "time", "ground_truth/")):
                continue
            noise = _match(self.streams, path)
            if noise is None:
                continue
            stamp_key = _stamp_key(obs, path)
            group = stamp_key or path
            if group not in dropped:
                dropped[group] = bool(noise.dropout) and rng.random() < noise.dropout
            if dropped[group] and path in held:
                value, stamp = held[path]
                _set(obs, path, _copy(value))
                if stamp_key is not None and stamp is not None:
                    obs["stamps"][stamp_key] = stamp
                continue
            new = self._perturb(path, value, noise, rng)
            _set(obs, path, new)
            stamp = obs["stamps"][stamp_key] if stamp_key is not None else None
            held[path] = (_copy(new), stamp)
        return obs

    @staticmethod
    def _perturb(path, value, noise: Noise, rng):
        if _is_cloud(value):
            points = np.asarray(value["points"], dtype=float).copy()
            valid = np.asarray(value["valid"], dtype=bool).copy()
            origin = np.asarray(noise.origin, dtype=float)
            ray = points[:, :3] - origin
            r = np.linalg.norm(ray, axis=1)
            n = len(r)
            add = rng.normal(0.0, 1.0, n) * float(np.mean(noise.additive_std))
            mul = rng.normal(0.0, 1.0, n) * noise.multiplicative_std
            scale = np.where(r > 1e-9, (r * (1 + mul) + add) / np.maximum(r, 1e-9), 1.0)
            points[valid, :3] = origin + ray[valid] * scale[valid, None]
            if noise.point_dropout:
                valid &= rng.random(n) >= noise.point_dropout
            dtype = np.asarray(value["points"]).dtype
            return {"points": points.astype(dtype), "valid": valid}
        array = np.asarray(value)
        if path.startswith("images/") and path.endswith("_depth") and array.dtype == np.uint16:
            metres = array.astype(float) / 1000.0
            shape = array.shape
            out = metres * (1 + rng.normal(0.0, 1.0, shape) * noise.multiplicative_std)
            out = out + rng.normal(0.0, 1.0, shape) * float(np.mean(noise.additive_std))
            out = np.where(array == 0, 0.0, out)
            if noise.point_dropout:
                out = np.where(rng.random(shape) < noise.point_dropout, 0.0, out)
            return np.clip(np.round(out * 1000.0), 0, 65535).astype(np.uint16)
        if not np.issubdtype(array.dtype, np.floating):
            return value  # integer and boolean leaves (codes, images) pass unchanged
        shape = array.shape
        additive = np.broadcast_to(np.asarray(noise.additive_std, dtype=float), shape[-1:] or ())
        out = array * (1 + rng.normal(0.0, 1.0, shape) * noise.multiplicative_std)
        out = out + rng.normal(0.0, 1.0, shape) * additive
        return out.astype(array.dtype)


# ---------------------------------------------------------------------- misalignment


@dataclass
class Mount:
    """A fixed mount error of one sensor, as seen in the observation frame.

    ``rpy_deg`` (or ``rotvec_deg``) and ``xyz_m``: points ``p`` of the sensor become
    ``R (p - origin) + origin + t``; IMU vectors become ``R^T v`` and the orientation
    ``q * R``. ``time_offset_s`` shifts the sensor stamp; ``latency_s`` delays the
    data and its stamp.
    """

    rpy_deg: Sequence[float] = (0.0, 0.0, 0.0)
    rotvec_deg: Sequence[float] | None = None
    xyz_m: Sequence[float] = (0.0, 0.0, 0.0)
    origin: Sequence[float] = (0.0, 0.0, 0.0)
    time_offset_s: float = 0.0
    latency_s: float = 0.0

    def matrix(self) -> np.ndarray:
        return _rotation(self.rpy_deg, self.rotvec_deg)


@dataclass
class SystematicMisalignment(Perturbation):
    """Fixed extrinsic error, clock offset and latency per sensor (``sensors``: name -> Mount).

    The sensor name selects ``lidars/<name>``, ``images/<name>_pointcloud`` and
    ``imus/<name>/*``. RGB and depth images are not re-rendered: their mount error is
    reported in ``info["perturb"]`` only; their time offset and latency apply.
    """

    sensors: dict[str, Mount] = field(default_factory=dict)
    notes: dict[str, str] = field(default_factory=dict)

    def __post_init__(self):
        self.sensors = {
            k: v if isinstance(v, Mount) else Mount(**v) for k, v in self.sensors.items()
        }
        for name, mount in self.sensors.items():
            if mount.latency_s < 0:
                raise ValueError(f"{name}: latency_s must be >= 0")

    def _paths(self, obs, name):
        out = []
        for path, _ in leaves(obs):
            parts = path.split("/")
            if len(parts) < 2 or parts[0] == "ground_truth":
                continue
            if parts[0] in ("lidars", "imus") and parts[1] == name:
                out.append(path)
            elif parts[0] == "images" and parts[1].startswith(f"{name}_"):
                out.append(path)
        return out

    def reset(self, obs, rng):
        return {"history": {name: [] for name in self.sensors}}

    def apply(self, obs, state, rng, dt):
        t = float(obs.get("time", 0.0))
        for name, mount in self.sensors.items():
            paths = self._paths(obs, name)
            if not paths:
                continue
            rotation = mount.matrix()
            translation = np.asarray(mount.xyz_m, dtype=float)
            origin = np.asarray(mount.origin, dtype=float)
            for path in paths:
                value = _get(obs, path)
                if _is_cloud(value):
                    points = np.asarray(value["points"], dtype=float).copy()
                    points[:, :3] = (points[:, :3] - origin) @ rotation.T + origin + translation
                    dtype = np.asarray(value["points"]).dtype
                    _set(obs, path, {"points": points.astype(dtype), "valid": value["valid"]})
                elif path.startswith("imus/"):
                    leaf = path.rsplit("/", 1)[1]
                    array = np.asarray(value, dtype=float)
                    if leaf in ("linear_acceleration", "angular_velocity"):
                        _set(obs, path, array @ rotation)  # R^T v for each row vector
                    elif leaf == "orientation":
                        q_err = _matrix_quat_xyzw(rotation)
                        rows = array.reshape(-1, 4)
                        _set(
                            obs,
                            path,
                            np.stack([_quat_multiply(q, q_err) for q in rows]).reshape(array.shape),
                        )
            stamp_key = _stamp_key(obs, paths[0])
            stamps = obs.get("stamps") if stamp_key is not None else None
            if stamps is not None:
                stamps[stamp_key] = float(stamps[stamp_key]) + mount.time_offset_s
            if mount.latency_s > 0:
                history = state["history"][name]
                history.append(
                    (
                        t,
                        {p: _copy(_get(obs, p)) for p in paths},
                        None if stamps is None else stamps[stamp_key],
                    )
                )
                # The newest sample at least latency_s old; the oldest one before that.
                ready = [h for h in history if h[0] <= t - mount.latency_s + 1e-12]
                chosen = ready[-1] if ready else history[0]
                while len(history) > 1 and history[1][0] <= t - mount.latency_s + 1e-12:
                    history.pop(0)
                for path, value in chosen[1].items():
                    _set(obs, path, _copy(value))
                if stamps is not None and chosen[2] is not None:
                    stamps[stamp_key] = chosen[2]
        return obs


# ---------------------------------------------------------------------- odometry drift


@dataclass
class OdometryDrift(Perturbation):
    """Drift of the planar odometry ``obs[key]`` (``pose`` [x, y, yaw], ``velocity`` [vx, vy, wz]).

    Each step integrates the clean increments with ``(1 + scale)`` on translation,
    ``(1 + yaw_scale)`` and ``yaw_rate_bias`` (rad/s) on yaw, plus random walks of
    ``position_walk`` (m/sqrt(s)) and ``yaw_walk`` (rad/sqrt(s)). With no
    ``odometry`` entry it drifts ``chassis`` (the real robot's chassis joint state).
    The clean values go to ``obs["ground_truth"][key]`` (first wrapper wins).
    """

    scale: float = 0.0
    yaw_scale: float = 0.0
    yaw_rate_bias: float = 0.0
    position_walk: float = 0.0
    yaw_walk: float = 0.0
    key: str = "odometry"
    notes: dict[str, str] = field(default_factory=dict)

    def _key(self, obs) -> str | None:
        for key in (self.key, "chassis"):
            if isinstance(obs.get(key), Mapping) and "pose" in obs[key]:
                return key
        return None

    def observation_space(self, space):
        if not isinstance(space, Dict):
            return space
        key = next((k for k in (self.key, "chassis") if k in space.spaces), None)
        if key is None:
            return space
        truth = space.spaces.get("ground_truth")
        inner = dict(truth.spaces) if isinstance(truth, Dict) else {}
        inner.setdefault(key, space[key])
        return Dict({**space.spaces, "ground_truth": Dict(inner)})

    def reset(self, obs, rng):
        key = self._key(obs)
        pose = np.asarray(obs[key]["pose"], dtype=float).copy() if key else np.zeros(3)
        return {"clean": pose.copy(), "drifted": pose.copy(), "key": key}

    def apply(self, obs, state, rng, dt):
        key = state["key"] or self._key(obs)
        if key is None:
            return obs
        entry = obs[key]
        clean = np.asarray(entry["pose"], dtype=float).copy()
        truth = obs.setdefault("ground_truth", {})
        truth.setdefault(key, _copy(entry))
        previous = state["clean"]
        # Clean increment in the previous clean heading frame.
        c, s = math.cos(previous[2]), math.sin(previous[2])
        dx, dy = clean[0] - previous[0], clean[1] - previous[1]
        forward, left = c * dx + s * dy, -s * dx + c * dy
        dyaw = clean[2] - previous[2]
        drifted = state["drifted"]
        dt = max(0.0, dt)
        yaw = drifted[2] + dyaw * (1 + self.yaw_scale) + self.yaw_rate_bias * dt
        if self.yaw_walk and dt:
            yaw += rng.normal() * self.yaw_walk * math.sqrt(dt)
        c, s = math.cos(drifted[2]), math.sin(drifted[2])
        k = 1 + self.scale
        x = drifted[0] + k * (c * forward - s * left)
        y = drifted[1] + k * (s * forward + c * left)
        if self.position_walk and dt:
            x, y = np.array([x, y]) + rng.normal(size=2) * self.position_walk * math.sqrt(dt)
        state["drifted"] = np.array([x, y, yaw])
        state["clean"] = clean
        pose_dtype = np.asarray(entry["pose"]).dtype
        entry["pose"] = state["drifted"].astype(pose_dtype if pose_dtype.kind == "f" else float)
        if "velocity" in entry:
            v = np.asarray(entry["velocity"], dtype=float).copy()
            if v.shape == (3,):
                v[:2] *= k
                v[2] = v[2] * (1 + self.yaw_scale) + self.yaw_rate_bias
                entry["velocity"] = v.astype(np.asarray(entry["velocity"]).dtype)
        return obs

    def state_info(self, state):
        return {"pose_error": _plain(state["drifted"] - state["clean"])}


# ---------------------------------------------------------------------------- IMU bias


@dataclass
class ImuBias(Perturbation):
    """Gyro (rad/s) and accelerometer (g) bias and scale per IMU (``imus``: name pattern).

    At reset each IMU draws a bias ``gyro_bias + N(0, gyro_bias_std)``; then the bias
    walks by ``gyro_walk`` (rad/s/sqrt(s)) per step. The reading is
    ``(1 + scale) * v + bias``. The same fields with ``accel_`` act on the accelerometer.
    """

    imus: str = "*"
    gyro_bias: float | Sequence[float] = 0.0
    gyro_bias_std: float = 0.0
    gyro_walk: float = 0.0
    gyro_scale: float = 0.0
    accel_bias: float | Sequence[float] = 0.0
    accel_bias_std: float = 0.0
    accel_walk: float = 0.0
    accel_scale: float = 0.0
    notes: dict[str, str] = field(default_factory=dict)

    def _names(self, obs):
        imus = obs.get("imus")
        if not isinstance(imus, Mapping):
            return []
        return [n for n in imus if fnmatch.fnmatchcase(n, self.imus)]

    def reset(self, obs, rng):
        biases = {}
        for name in self._names(obs):
            biases[name] = {
                "gyro": _vector(self.gyro_bias) + rng.normal(size=3) * self.gyro_bias_std,
                "accel": _vector(self.accel_bias) + rng.normal(size=3) * self.accel_bias_std,
            }
        return {"bias": biases}

    def apply(self, obs, state, rng, dt):
        for name in self._names(obs):
            bias = state["bias"].setdefault(
                name, {"gyro": _vector(self.gyro_bias), "accel": _vector(self.accel_bias)}
            )
            sample = obs["imus"][name]
            for quantity, leaf, walk, scale in (
                ("gyro", "angular_velocity", self.gyro_walk, self.gyro_scale),
                ("accel", "linear_acceleration", self.accel_walk, self.accel_scale),
            ):
                if walk and dt > 0:
                    bias[quantity] = bias[quantity] + rng.normal(size=3) * walk * math.sqrt(dt)
                if leaf in sample:
                    value = np.asarray(sample[leaf], dtype=float)
                    sample[leaf] = ((1 + scale) * value + bias[quantity]).astype(
                        np.asarray(sample[leaf]).dtype
                    )
        return obs

    def state_info(self, state):
        return {"bias": _plain(state["bias"])}


# ---------------------------------------------------------------------------- presets

# Values measured on the reference robot by read-only sampling, or assumed; ``notes`` says which.
PRESETS: dict[str, list[dict[str, Any]]] = {
    "s1-measured": [
        {
            "kind": "SensorNoise",
            "streams": {
                "joints/*/position": {"additive_std": 7e-6},
                "joints/*/velocity": {"additive_std": 5e-4},
                "imus/chassis_imu/angular_velocity": {"additive_std": [1.43e-3, 1.25e-3, 1.17e-3]},
                "imus/chassis_imu/linear_acceleration": {"additive_std": [4.2e-4, 4.3e-4, 5.1e-4]},
                "imus/lidar_*_imu/angular_velocity": {"additive_std": [1.36e-3, 8.5e-4, 9.7e-4]},
                "imus/lidar_*_imu/linear_acceleration": {"additive_std": 5e-4},
                "lidars/*": {"additive_std": 0.02},
                "images/*_depth": {"multiplicative_std": 0.01},
            },
            "notes": {
                "joints": "measured: std at rest of joint-state stream, "
                "400 samples, 2026-11-22 (position 2e-6..1e-5 rad, velocity 2e-4..9e-4 rad/s)",
                "chassis_imu": "measured: std at rest, 830 samples, 2026-11-22 "
                "(docs/evidence/imu-real-samples.json)",
                "lidar imu gyro": "measured: front LiDAR IMU std at rest, 663 samples",
                "lidar imu accel": "assumed",
                "lidars": "assumed: 2 cm range accuracy class",
                "depth": "assumed: 1 % of range",
            },
        },
        {
            "kind": "SystematicMisalignment",
            "sensors": {
                "lidar_rear": {
                    "rotvec_deg": [0.2658, -0.4136, -1.5487],
                    "xyz_m": [-0.0007, 0.0044, -0.0007],
                }
            },
            "notes": {
                "lidar_rear": "measured: rear LiDAR residual against the front, 1.62 deg, "
                "2026-11-20 (studio/src/lidar-alignment.json); the error is applied, not removed",
            },
        },
        {
            "kind": "ImuBias",
            "imus": "lidar_front_imu",
            "gyro_bias": [-0.0331, 0.00411, -0.0067],
            "gyro_walk": 1e-5,
            "notes": {
                "gyro_bias": "measured: front LiDAR IMU mean at rest, 2026-11-22",
                "gyro_walk": "assumed",
            },
        },
        {
            "kind": "OdometryDrift",
            "scale": 0.01,
            "yaw_scale": 0.01,
            "yaw_rate_bias": 0.001,
            "position_walk": 0.002,
            "yaw_walk": 0.001,
            "notes": {"all": "assumed: S1 odometry drift is not measured yet"},
        },
    ],
}


# ---------------------------------------------------------------------------- wrapper


def _items(items) -> list[Perturbation]:
    out = []
    for item in items:
        if isinstance(item, Perturbation):
            out.append(item)
        elif isinstance(item, Mapping):
            out.append(Perturbation.from_dict(item))
        else:
            raise TypeError(f"not a perturbation: {item!r}")
    return out


class _PerturbLogic:
    """Item states, seeds and ``info["perturb"]``, shared by ``Perturb`` and ``AsyncPerturb``."""

    def _setup(self, items, seed, index):
        self.items = _items(items)
        self.seed, self.index = int(seed), int(index)
        self._rngs = [
            np.random.default_rng(np.random.SeedSequence(self.seed, spawn_key=(self.index + i,)))
            for i in range(len(self.items))
        ]
        self._states: list[dict] | None = None
        self._reset_pending = False
        self._time: float | None = None
        self._info: dict | None = None

    @property
    def observation_space(self):
        space = self.env.observation_space
        for item in self.items:
            space = item.observation_space(space)
        return space

    def describe(self) -> dict[str, Any]:
        """Seed, first index and every item with its parameters."""
        return {
            "seed": self.seed,
            "index": self.index,
            "items": [item.params() for item in self.items],
        }

    def level(self, inner_rate_hz):
        return {**super().level(inner_rate_hz), "perturb": self.describe()}

    def on_reset(self, observation, info):
        self._reset_pending, self._info = True, info

    def on_step(self, observation, info):
        self._info = info

    def observation(self, observation):
        obs = _copy(observation)
        t = obs.get("time") if isinstance(obs, Mapping) else None
        t = float(t) if t is not None else None
        if self._reset_pending or self._states is None:
            self._states = [
                item.reset(obs, rng) for item, rng in zip(self.items, self._rngs, strict=False)
            ]
            dt = 0.0
            self._reset_pending = False
        else:
            dt = 0.0 if t is None or self._time is None else t - self._time
        self._time = t
        for item, state, rng in zip(self.items, self._states, self._rngs, strict=False):
            obs = item.apply(obs, state, rng, dt)
        if isinstance(self._info, dict):
            self._info["perturb"] = {
                **self.describe(),
                "state": [
                    item.state_info(s) for item, s in zip(self.items, self._states, strict=False)
                ],
            }
        return obs

    @classmethod
    def from_preset(cls, env, name: str, *, seed: int = 0):
        if name not in PRESETS:
            raise ValueError(f"unknown preset {name!r}; one of {sorted(PRESETS)}")
        return cls(env, copy.deepcopy(PRESETS[name]), seed=seed)

    @classmethod
    def from_config(cls, env, config):
        """``{"seed": int, "items": [{"kind": ..., ...}], "preset": name}`` or its JSON text."""
        if isinstance(config, str):
            config = json.loads(config)
        items = list(copy.deepcopy(PRESETS[config["preset"]])) if config.get("preset") else []
        items += list(config.get("items", ()))
        return cls(env, items, seed=config.get("seed", 0))


class Perturb(_PerturbLogic, Wrapper):
    """Apply a list of perturbations, in order, to the observations of a sync env."""

    def __init__(
        self, env, items: Sequence[Perturbation | Mapping], *, seed: int = 0, index: int = 0
    ):
        Wrapper.__init__(self, env)
        self._setup(items, seed, index)


class AsyncPerturb(_PerturbLogic, AsyncWrapper):
    """Async twin of ``Perturb``."""

    def __init__(
        self, env, items: Sequence[Perturbation | Mapping], *, seed: int = 0, index: int = 0
    ):
        AsyncWrapper.__init__(self, env)
        self._setup(items, seed, index)


def wrap(env, items, *, seed: int = 0, index: int = 0):
    """``Perturb`` or ``AsyncPerturb``, whichever fits ``env``."""
    cls = AsyncPerturb if is_async_env(env) else Perturb
    return cls(env, items, seed=seed, index=index)


def config_fields(kind: str) -> list[str]:
    """Field names of one perturbation kind (for UIs and JSON configs)."""
    return [f.name for f in fields(Perturbation.registry[kind])]
