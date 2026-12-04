"""``vuer_env.perturb`` items on batched high-level observations (NumPy or torch, any device).

A ``VecEnv`` takes the same perturbation items as the ``vuer_env.perturb.Perturb``
wrapper (``SensorNoise``, ``OdometryDrift``, ...; a list, a preset name or a
config). ``SyncVecEnv`` wraps each env in a ``Perturb`` wrapper, so env ``i``
gives exactly the values of ``Perturb(env, items, seed=s + i)``. Native GPU
envs use ``BatchedPerturb`` instead: the same rules on batched tensors.

``BatchedPerturb`` gives the same deterministic changes as the wrapper (for
example the scale errors and the yaw-rate bias of ``OdometryDrift``) and random
changes with the same distributions. The random values come from a
counter-based hash of ``(episode seed, step, item, leaf, element)``: each env
has its own stream (seed ``s + i``), the values do not depend on ``num_envs``,
and NumPy and torch give the same values. They are not the values of the NumPy
generator of the wrapper.

Items on high-level data:

* ``SensorNoise``: additive and multiplicative noise and ``dropout`` (the sample
  repeats the previous one) on float leaves, for example ``joints/*/position``
  and ``chassis/velocity``. ``point_dropout`` acts only on point clouds and
  depth images, which high-level observations do not have.
* ``OdometryDrift``: drift of ``chassis/pose`` and ``chassis/velocity``; the
  clean values go to ``ground_truth/chassis``.
* ``ImuBias`` and ``SystematicMisalignment`` act on IMUs, LiDARs and cameras.
  High-level observations do not have them, so these items change nothing.
"""

from __future__ import annotations

import math
import secrets
import zlib
from collections.abc import Mapping
from typing import Any

import numpy as np

from .perturb import (
    PRESETS,
    ImuBias,
    OdometryDrift,
    Perturbation,
    SensorNoise,
    SystematicMisalignment,
    _items,
    _match,
)

__all__ = [
    "BatchedPerturb",
    "episode_seed",
    "gaussian",
    "perturb_items",
    "random_seed",
    "uniform",
]

# splitmix64 constants as signed 64-bit integers (the same bits as the unsigned values).
_GOLDEN = -7046029254386353131  # 0x9E3779B97F4A7C15
_MIX1 = -4658895280553007687  # 0xBF58476D1CE4E5B9
_MIX2 = -7723592293110705685  # 0x94D049BB133111EB
_EPISODE = 4
_MASK64 = (1 << 64) - 1


def _int64(value: int) -> int:
    """A Python int as the signed value of its low 64 bits."""
    value &= _MASK64
    return value - (1 << 64) if value >= 1 << 63 else value


def _shr(x, k: int):
    """Logical right shift of int64 values (NumPy and torch shift arithmetically)."""
    return (x >> k) & ((1 << (64 - k)) - 1)


def _mix(x):
    """splitmix64 finalizer on int64 arrays (NumPy or torch); multiplication wraps."""
    z = x + _GOLDEN
    z = (z ^ _shr(z, 30)) * _MIX1
    z = (z ^ _shr(z, 27)) * _MIX2
    return z ^ _shr(z, 31)


def _mix_int(x: int) -> int:
    x = _int64(x + _GOLDEN)
    x = _int64((x ^ ((x & _MASK64) >> 30)) * _MIX1)
    x = _int64((x ^ ((x & _MASK64) >> 27)) * _MIX2)
    return _int64(x ^ ((x & _MASK64) >> 31))


def random_seed() -> int:
    """A fresh seed from the OS, for ``reset()`` without a seed."""
    return secrets.randbits(63)


def episode_seed(seed: int, episode: int) -> int:
    """The seed of episode ``episode`` (0, 1, ...) after ``reset(seed=seed)``."""
    return _mix_int(_mix_int(_int64(seed) ^ _EPISODE) + episode)


def _bits(seeds, step, key: str, size: int, xp, device=None):
    """int64 hash of shape ``(len(seeds), size)`` for the stream ``key``."""
    if xp is np:
        element = np.arange(size, dtype=np.int64)
        seeds = np.asarray(seeds, dtype=np.int64)
        step = np.asarray(step, dtype=np.int64)
    else:
        element = xp.arange(size, dtype=xp.int64, device=device)
    salt = _mix_int(zlib.crc32(key.encode()))
    with np.errstate(over="ignore"):
        h = _mix(seeds ^ salt)
        h = _mix(h + step)
        return _mix(h[:, None] + element[None, :])


def _unit(bits, xp):
    """Uniform floats in (0, 1) from the top 53 bits (float64)."""
    top = _shr(bits, 11)
    if xp is np:
        return (top.astype(np.float64) + 0.5) / float(1 << 53)
    return (top.to(xp.float64) + 0.5) / float(1 << 53)


def uniform(seeds, step, key: str, size: int, xp=np, device=None):
    """Uniform values in (0, 1), shape ``(N, size)``, float64."""
    return _unit(_bits(seeds, step, key, size, xp, device), xp)


def gaussian(seeds, step, key: str, size: int, xp=np, device=None):
    """Standard normal values (Box-Muller), shape ``(N, size)``, float64."""
    u1 = uniform(seeds, step, key + "#1", size, xp, device)
    u2 = uniform(seeds, step, key + "#2", size, xp, device)
    return xp.sqrt(-2.0 * xp.log(u1)) * xp.cos(2.0 * math.pi * u2)


def perturb_items(perturb) -> list[Perturbation]:
    """Perturbation items from a list (items or dicts), a preset name or a config dict."""
    if perturb is None:
        return []
    if isinstance(perturb, str):
        if perturb not in PRESETS:
            raise ValueError(f"unknown preset {perturb!r}; one of {sorted(PRESETS)}")
        return _items(PRESETS[perturb])
    if isinstance(perturb, Mapping):
        if "preset" in perturb:
            return perturb_items(perturb["preset"]) + _items(perturb.get("items", []))
        return _items(perturb.get("items", []))
    if isinstance(perturb, Perturbation):
        return [perturb]
    return _items(perturb)


def _leaves(tree, prefix=""):
    for key, value in tree.items():
        path = f"{prefix}{key}"
        if isinstance(value, Mapping):
            yield from _leaves(value, path + "/")
        else:
            yield path, value


def _set(tree, path, value):
    *head, last = path.split("/")
    for key in head:
        tree = tree[key]
    tree[last] = value


def _copy_tree(tree):
    return {k: _copy_tree(v) if isinstance(v, Mapping) else v for k, v in tree.items()}


class BatchedPerturb:
    """Apply perturbation items to batched observations; see the module docstring.

    ``observation(obs, seeds, steps, reset_rows, dt, rows)`` returns a perturbed copy.
    ``seeds`` are the episode seeds ``(N,)``, ``steps`` the step in the episode
    ``(N,)``, ``reset_rows`` a bool ``(N,)`` mask of the rows that start an episode
    (their item states restart), ``dt`` the env time since the last call (s).
    ``rows`` (bool ``(N,)``, default all) are the rows whose item states advance;
    the output of the other rows is not defined (a partial reset merges rows).
    """

    def __init__(self, items, num_envs: int, *, xp=np, device=None):
        self.items = perturb_items(items)
        self.num_envs, self.xp, self.device = num_envs, xp, device
        for item in self.items:
            if not isinstance(item, (SensorNoise, OdometryDrift, ImuBias, SystematicMisalignment)):
                raise NotImplementedError(f"BatchedPerturb does not support {type(item).__name__}")
        self._held: list[dict[str, Any]] = [{} for _ in self.items]
        self._odometry: list[dict[str, Any] | None] = [None for _ in self.items]

    @property
    def active(self) -> bool:
        return bool(self.items)

    def observation_space(self, space):
        for item in self.items:
            space = item.observation_space(space)
        return space

    def observation(self, obs, seeds, steps, reset_rows, dt: float, rows=None):
        out = _copy_tree(obs)
        self._rows = None if rows is None else _as_bool(rows, self.xp, self.device)
        for k, item in enumerate(self.items):
            if isinstance(item, SensorNoise):
                out = self._sensor_noise(k, item, out, seeds, steps, reset_rows)
            elif isinstance(item, OdometryDrift):
                out = self._odometry_drift(k, item, out, seeds, steps, reset_rows, dt)
        return out

    def _advance(self, new, old):
        """The next state: ``new`` in the advancing rows, ``old`` elsewhere."""
        if self._rows is None or old is None:
            return new
        mask = self._rows.reshape((-1,) + (1,) * (len(new.shape) - 1))
        return self.xp.where(mask, new, old)

    # ------------------------------------------------------------------ items

    def _sensor_noise(self, k, item: SensorNoise, obs, seeds, steps, reset_rows):
        xp = self.xp
        held = self._held[k]
        for path, value in list(_leaves(obs)):
            if path.startswith(("stamps/", "time", "ground_truth/")):
                continue
            noise = _match(item.streams, path)
            if noise is None or not _is_float(value, xp):
                continue
            shape = tuple(value.shape)
            size = int(np.prod(shape[1:], dtype=np.int64))
            key = f"{k}/{path}"
            out = value
            if noise.multiplicative_std:
                draw = gaussian(seeds, steps, key + "/mul", size, xp, self.device)
                out = out * (1 + _cast(draw.reshape(shape), value, xp) * noise.multiplicative_std)
            additive = np.broadcast_to(
                np.asarray(noise.additive_std, dtype=float), shape[-1:] if len(shape) > 1 else ()
            )
            if np.any(additive):
                draw = gaussian(seeds, steps, key + "/add", size, xp, self.device).reshape(shape)
                scale = additive if xp is np else xp.as_tensor(additive, device=self.device)
                out = out + _cast(draw * scale, value, xp)
            if noise.dropout:
                drop = (
                    uniform(seeds, steps, key + "/drop", 1, xp, self.device)[:, 0] < noise.dropout
                )
                previous = held.get(path)
                valid = ~_as_bool(reset_rows, xp, self.device)
                if previous is not None:
                    drop = drop & valid
                    mask = drop.reshape((-1,) + (1,) * (len(shape) - 1))
                    out = xp.where(mask, previous, out)
                held[path] = self._advance(out, previous)
            _set(obs, path, out)
        return obs

    def _odometry_drift(self, k, item: OdometryDrift, obs, seeds, steps, reset_rows, dt):
        xp = self.xp
        names = (item.key, "chassis")
        key = next((name for name in names if name in obs and "pose" in obs[name]), None)
        if key is None:
            return obs
        entry = obs[key]
        clean = _f64(entry["pose"], xp)
        truth = obs.setdefault("ground_truth", {})
        truth.setdefault(key, dict(entry))
        state = self._odometry[k]
        reset = _as_bool(reset_rows, xp, self.device)
        if state is None:
            state = {"clean": clean, "drifted": clean}
        else:
            mask = reset[:, None]
            state = {
                "clean": xp.where(mask, clean, state["clean"]),
                "drifted": xp.where(mask, clean, state["drifted"]),
            }
        previous, drifted = state["clean"], state["drifted"]
        c, s = xp.cos(previous[:, 2]), xp.sin(previous[:, 2])
        dx, dy = clean[:, 0] - previous[:, 0], clean[:, 1] - previous[:, 1]
        forward, left = c * dx + s * dy, -s * dx + c * dy
        dyaw = clean[:, 2] - previous[:, 2]
        step_dt = xp.where(reset, 0.0 * dyaw, 0.0 * dyaw + max(0.0, dt))
        yaw = drifted[:, 2] + dyaw * (1 + item.yaw_scale) + item.yaw_rate_bias * step_dt
        if item.yaw_walk:
            draw = gaussian(seeds, steps, f"{k}/yaw_walk", 1, xp, self.device)[:, 0]
            yaw = yaw + draw * item.yaw_walk * xp.sqrt(step_dt)
        c, s = xp.cos(drifted[:, 2]), xp.sin(drifted[:, 2])
        scale = 1 + item.scale
        x = drifted[:, 0] + scale * (c * forward - s * left)
        y = drifted[:, 1] + scale * (s * forward + c * left)
        if item.position_walk:
            draw = gaussian(seeds, steps, f"{k}/position_walk", 2, xp, self.device)
            walk = draw * item.position_walk * xp.sqrt(step_dt)[:, None]
            x, y = x + walk[:, 0], y + walk[:, 1]
        drifted = xp.stack([x, y, yaw], 1) if xp is not np else np.stack([x, y, yaw], 1)
        old = self._odometry[k]
        self._odometry[k] = {
            "clean": self._advance(clean, None if old is None else old["clean"]),
            "drifted": self._advance(drifted, None if old is None else old["drifted"]),
        }
        new = dict(entry)
        new["pose"] = _cast(drifted, entry["pose"], xp)
        if "velocity" in entry:
            v = _f64(entry["velocity"], xp)
            columns = [
                v[:, 0] * scale,
                v[:, 1] * scale,
                v[:, 2] * (1 + item.yaw_scale) + item.yaw_rate_bias,
            ]
            stacked = xp.stack(columns, 1) if xp is not np else np.stack(columns, 1)
            new["velocity"] = _cast(stacked, entry["velocity"], xp)
        obs[key] = new
        return obs


def _is_float(value, xp) -> bool:
    if xp is np:
        return isinstance(value, np.ndarray) and np.issubdtype(value.dtype, np.floating)
    return hasattr(value, "is_floating_point") and value.is_floating_point()


def _cast(values, like, xp):
    return values.astype(like.dtype) if xp is np else values.to(like.dtype)


def _f64(values, xp):
    return np.asarray(values, dtype=np.float64) if xp is np else values.to(xp.float64)


def _as_bool(mask, xp, device):
    if xp is np:
        return np.asarray(mask, dtype=bool)
    return xp.as_tensor(mask, dtype=xp.bool, device=device)
