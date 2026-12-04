"""Env wrappers: change actions or observations without changing the backend.

A wrapper is an env that contains a different env (``self.env``). It has the
same interface (``Env`` or ``AsyncEnv``) and passes every call to the inner env,
except the calls that it changes. Wrappers stack: ``DeltaJointAction(Wrapper(env))``.
The inner env can be any ``Env`` (``Wrapper``) or ``AsyncEnv`` (``AsyncWrapper``):
a simulator, a robot backend, a controller or the remote client.

Each wrapper has one sync class and one async class. The transformation logic
is written once as plain methods (``action``, ``observation``, ``on_reset``,
``on_step``, ``on_modes``), so the two classes always behave the same.

Wrappers and controllers (``vuer_env.controller``) are both ``Layer`` objects:
``unwrapped`` is the innermost env, ``layers`` is the chain from the outside in,
and ``levels`` describes the stack from the inside out.

Included wrappers:

* ``DeltaJointAction``: relative joint targets, per part.
* ``DeltaPoseAction``: relative end-effector poses, in the base frame or the
  tool frame.

Delta actions are relative to the last *commanded* target (``reference="target"``,
the default) or to the last *measured* value (``reference="measured"``). A delta
wrapper changes only the parts whose current mode (from ``step(..., modes=)``) is
position-like; it passes the other parts through unchanged.
"""

from __future__ import annotations

import inspect
from collections.abc import Collection, Sequence
from typing import Any, Literal

import numpy as np

from .interface import AsyncEnv, Env, step_options
from .spaces import Dict, JointSpace, PoseSpace, Space, TensorSpace

Reference = Literal["target", "measured"]

JOINT_POSITION_MODES = ("joint_position",)  # Modes in which DeltaJointAction applies.
POSE_MODES = ("ee_pose",)  # Modes in which DeltaPoseAction applies.


# ---------------------------------------------------------------------------- layers


class Layer:
    """An env that contains an inner env, ``self.env``. Wrappers and controllers are layers.

    Subclasses give ``level`` (their own entry in ``levels``).
    """

    env: Any

    @property
    def unwrapped(self):
        """The innermost env, below every wrapper and controller."""
        env = self.env
        while isinstance(env, Layer):
            env = env.env
        return getattr(env, "unwrapped", env)

    @property
    def layers(self) -> list:
        """This stack from the outside in: this layer first, the innermost env last."""
        chain, env = [self], self.env
        while isinstance(env, Layer):
            chain.append(env)
            env = env.env
        return [*chain, env]

    @property
    def levels(self) -> list[dict[str, Any]]:
        """This stack from the inside out: one entry per env, with name, kind and rate."""
        if isinstance(self.env, Layer):
            below = self.env.levels
        else:
            below = [base_level(self.env, self._inner_rate())]
        return [*below, self.level(below[-1]["rate_hz"])]

    def level(self, inner_rate_hz: float | None) -> dict[str, Any]:
        """This layer's entry in ``levels``."""
        raise NotImplementedError

    def _inner_rate(self) -> float | None:
        return getattr(getattr(self.env, "spec", None), "rate_hz", None)


def base_level(env, rate_hz: float | None) -> dict[str, Any]:
    """The ``levels`` entry of an env that is not a layer (the backend or the client)."""
    return {
        "env": type(env).__name__,
        "kind": "env",
        "rate_hz": rate_hz,
        "action_space": env.action_space,
    }


def is_async_env(env) -> bool:
    """True for an ``AsyncEnv`` or any env whose ``step`` is a coroutine function."""
    return isinstance(env, AsyncEnv) or inspect.iscoroutinefunction(getattr(env, "step", None))


def check_sync_env(env, layer: str) -> None:
    if is_async_env(env):
        raise TypeError(
            f"{layer} needs a sync Env, not {type(env).__name__}: use the async twin of "
            "this layer, or wrap the env with vuer_env.adapters.SyncFromAsync"
        )


def check_async_env(env, layer: str) -> None:
    if not is_async_env(env):
        raise TypeError(
            f"{layer} needs an AsyncEnv, not {type(env).__name__}: use the sync twin of "
            "this layer, or wrap the env with vuer_env.adapters.AsyncFromSync"
        )


# ------------------------------------------------------------------------ base classes


class _Wrapped(Layer):
    """Delegation shared by the sync and async wrappers."""

    def __init__(self, env):
        self.env = env

    @property
    def spec(self):
        return self.env.spec

    @property
    def action_space(self) -> Space:
        return self.env.action_space

    @property
    def observation_space(self) -> Space:
        return self.env.observation_space

    def level(self, inner_rate_hz):
        # A wrapper has no clock: it steps at the rate of the env below it.
        return {
            "env": type(self).__name__,
            "kind": "wrapper",
            "rate_hz": inner_rate_hz,
            "action_space": self.action_space,
        }

    def __getattr__(self, name):
        # Extra methods of the inner env (visualization, streams) stay reachable.
        if name == "env":
            raise AttributeError(name)
        return getattr(self.env, name)

    # Transformation hooks; subclasses override what they change.
    def action(self, action):
        return action

    def observation(self, observation):
        return observation

    def on_modes(self, modes: dict[str, str] | None) -> None:
        """Called with the ``modes`` of each ``step`` before ``action`` maps the action."""

    def on_reset(self, observation, info) -> None:
        """Called with the inner reset result before ``observation`` maps it."""

    def on_step(self, observation, info) -> None:
        """Called with the inner step result before ``observation`` maps it."""


class Wrapper(_Wrapped, Env):
    """Sync wrapper over any ``Env``: override ``action`` and/or ``observation``."""

    def __init__(self, env):
        check_sync_env(env, type(self).__name__)
        super().__init__(env)

    def reset(self, *, seed=None, options=None):
        observation, info = self.env.reset(seed=seed, options=options)
        self.on_reset(observation, info)
        return self.observation(observation), info

    def step(self, action, *, modes=None, dt=None):
        self.on_modes(modes)
        observation, reward, terminated, truncated, info = self.env.step(
            self.action(action), **step_options(modes, dt)
        )
        self.on_step(observation, info)
        return self.observation(observation), reward, terminated, truncated, info

    def close(self):
        self.env.close()


class AsyncWrapper(_Wrapped, AsyncEnv):
    """Async wrapper over any ``AsyncEnv``: same hooks as ``Wrapper``; env calls are awaited."""

    def __init__(self, env):
        check_async_env(env, type(self).__name__)
        super().__init__(env)

    async def reset(self, *, seed=None, options=None):
        observation, info = await self.env.reset(seed=seed, options=options)
        self.on_reset(observation, info)
        return self.observation(observation), info

    async def step(self, action, *, modes=None, dt=None):
        self.on_modes(modes)
        observation, reward, terminated, truncated, info = await self.env.step(
            self.action(action), **step_options(modes, dt)
        )
        self.on_step(observation, info)
        return self.observation(observation), reward, terminated, truncated, info

    async def close(self):
        await self.env.close()


# ------------------------------------------------------------------ math helpers (xyzw)


def _quat_multiply(a, b):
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


def _axis_angle_to_quat(vector):
    vector = np.asarray(vector, dtype=np.float64)
    angle = float(np.linalg.norm(vector))
    if angle < 1e-12:
        return np.array([0.0, 0.0, 0.0, 1.0])
    axis = vector / angle
    return np.concatenate([axis * np.sin(angle / 2), [np.cos(angle / 2)]])


def _rotate(quaternion, vector):
    q = np.asarray(quaternion, dtype=np.float64)
    conjugate = q * np.array([-1.0, -1.0, -1.0, 1.0])
    return _quat_multiply(_quat_multiply(q, np.concatenate([vector, [0.0]])), conjugate)[:3]


# ---------------------------------------------------------------------- delta actions


class _DeltaLogic:
    """Mode tracking and target bookkeeping shared by the delta wrappers.

    A part is *active* while its current mode is one of ``position_modes``. A part
    whose mode was never set is active: the constructor checked its space. Modes
    persist across steps (and across ``reset``), as they do in the inner env.
    """

    parts: tuple[str, ...]
    reference: Reference

    def _setup_modes(self, position_modes: Collection[str]):
        self.position_modes = frozenset(position_modes)
        self._modes: dict[str, str] = {}
        self._targets: dict[str, np.ndarray] = {}
        self._measured: dict[str, np.ndarray] = {}
        self._started = False

    def active(self, part: str) -> bool:
        """True when this wrapper changes the action of ``part`` (its mode is position-like)."""
        mode = self._modes.get(part)
        return mode is None or mode in self.position_modes

    def on_modes(self, modes):
        for part, mode in (modes or {}).items():
            if part in self.parts:
                self._modes[part] = mode
                if not self.active(part):
                    self._targets.pop(part, None)  # restart from the measured value later

    def on_reset(self, observation, info):
        self._read(observation)
        self._targets = {
            part: self._measured[part].copy()
            for part in self.parts
            if self.active(part) and part in self._measured
        }
        self._started = True

    def on_step(self, observation, info):
        self._read(observation)

    def action(self, action):
        if not self._started:
            raise RuntimeError("Call reset() before step(): delta actions need a start value")
        absolute = dict(action)
        for part in self.parts:
            if part not in action or not self.active(part):
                continue
            base = self._targets.get(part) if self.reference == "target" else None
            if base is None:
                base = self._measured[part]
            target = self._apply(base, np.asarray(action[part], dtype=np.float64))
            self._targets[part] = target
            absolute[part] = target
        return absolute

    def _read(self, observation): ...

    def _apply(self, base: np.ndarray, delta: np.ndarray) -> np.ndarray: ...


class _DeltaJointLogic(_DeltaLogic):
    def _setup(self, parts: Sequence[str] | None, reference: Reference, max_delta, modes):
        inner = self.env.action_space
        if not isinstance(inner, Dict):
            raise TypeError("DeltaJointAction needs a Dict action space")
        joint_parts = [p for p, s in inner.items() if isinstance(s, JointSpace)]
        self.parts = tuple(parts) if parts is not None else tuple(joint_parts)
        for part in self.parts:
            space = inner[part]
            if not isinstance(space, JointSpace) or space.quantity != "position":
                raise TypeError(f"Part {part!r} is not a joint-position part")
        self.reference, self.max_delta = reference, max_delta
        self._setup_modes(modes)

    @property
    def action_space(self):
        inner = self.env.action_space
        spaces = dict(inner.spaces)
        for part in self.parts:
            joints = inner[part]
            if not self.active(part) or not isinstance(joints, JointSpace):
                continue
            bound = np.inf if self.max_delta is None else self.max_delta
            spaces[part] = JointSpace(
                joints.names, -bound, bound, quantity="position", unit=joints.unit
            )
        return Dict(spaces, required=inner.required)

    def _read(self, observation):
        joints = observation.get("joints", {})
        for part in self.parts:
            position = joints.get(part, {}).get("position")
            if position is None:
                if self.active(part):
                    raise KeyError(
                        f"DeltaJointAction needs observation['joints'][{part!r}]['position']"
                    )
                continue
            self._measured[part] = np.asarray(position, dtype=np.float64)

    def _apply(self, base, delta):
        return base + delta


class DeltaJointAction(_DeltaJointLogic, Wrapper):
    """Relative joint-position actions for the selected parts (default: every joint part).

    ``max_delta`` (rad) sets the bounds of the delta action space; ``None`` leaves it open.
    Parts whose mode is not in ``position_modes`` pass through unchanged. The wrapper
    needs observations with ``joints/<part>/position``.
    """

    def __init__(
        self,
        env,
        parts=None,
        *,
        reference: Reference = "target",
        max_delta=None,
        position_modes: Collection[str] = JOINT_POSITION_MODES,
    ):
        Wrapper.__init__(self, env)
        self._setup(parts, reference, max_delta, position_modes)


class AsyncDeltaJointAction(_DeltaJointLogic, AsyncWrapper):
    """Async twin of ``DeltaJointAction``."""

    def __init__(
        self,
        env,
        parts=None,
        *,
        reference: Reference = "target",
        max_delta=None,
        position_modes: Collection[str] = JOINT_POSITION_MODES,
    ):
        AsyncWrapper.__init__(self, env)
        self._setup(parts, reference, max_delta, position_modes)


class _DeltaPoseLogic(_DeltaLogic):
    def _setup(self, parts: Sequence[str] | None, frame: Literal["base", "tool"], reference, modes):
        inner = self.env.action_space
        if not isinstance(inner, Dict):
            raise TypeError("DeltaPoseAction needs a Dict action space")
        pose_parts = [p for p, s in inner.items() if isinstance(s, PoseSpace)]
        self.parts = tuple(parts) if parts is not None else tuple(pose_parts)
        for part in self.parts:
            if not isinstance(inner[part], PoseSpace):
                raise TypeError(f"Part {part!r} is not a pose part")
        self.frame, self.reference = frame, reference
        self._setup_modes(modes)

    @property
    def action_space(self):
        inner = self.env.action_space
        spaces = dict(inner.spaces)
        names = ["dx", "dy", "dz", "rx", "ry", "rz"]  # translation (m), axis-angle (rad)
        for part in self.parts:
            if not self.active(part):
                continue
            spaces[part] = TensorSpace(
                (6,),
                names=names,
                unit="m, rad",
                description=f"delta pose in the {self.frame} frame",
            )
        return Dict(spaces, required=inner.required)

    def _read(self, observation):
        poses = observation.get("poses", {})
        for part in self.parts:
            if part not in poses:
                if self.active(part):
                    raise KeyError(f"DeltaPoseAction needs observation['poses'][{part!r}]")
                continue
            self._measured[part] = np.asarray(poses[part], dtype=np.float64)

    def _apply(self, base, delta):
        position, rotation = base[:3], base[3:]
        turn = _axis_angle_to_quat(delta[3:])
        if self.frame == "base":
            position = position + delta[:3]
            rotation = _quat_multiply(turn, rotation)
        else:  # tool frame: the delta is expressed in the current end-effector frame
            position = position + _rotate(rotation, delta[:3])
            rotation = _quat_multiply(rotation, turn)
        rotation = rotation / np.linalg.norm(rotation)
        return np.concatenate([position, rotation])


class DeltaPoseAction(_DeltaPoseLogic, Wrapper):
    """Relative end-effector poses: ``[dx, dy, dz, rx, ry, rz]`` (m, axis-angle rad).

    ``frame="base"`` applies the delta in the robot base frame; ``frame="tool"`` in the
    current end-effector frame. Parts whose mode is not in ``position_modes`` pass
    through unchanged. Needs observations with ``poses/<part>`` as ``x y z qx qy qz qw``.
    """

    def __init__(
        self,
        env,
        parts=None,
        *,
        frame="base",
        reference: Reference = "target",
        position_modes: Collection[str] = POSE_MODES,
    ):
        Wrapper.__init__(self, env)
        self._setup(parts, frame, reference, position_modes)


class AsyncDeltaPoseAction(_DeltaPoseLogic, AsyncWrapper):
    """Async twin of ``DeltaPoseAction``."""

    def __init__(
        self,
        env,
        parts=None,
        *,
        frame="base",
        reference: Reference = "target",
        position_modes: Collection[str] = POSE_MODES,
    ):
        AsyncWrapper.__init__(self, env)
        self._setup(parts, frame, reference, position_modes)


__all__ = [
    "JOINT_POSITION_MODES",
    "POSE_MODES",
    "AsyncDeltaJointAction",
    "AsyncDeltaPoseAction",
    "AsyncWrapper",
    "DeltaJointAction",
    "DeltaPoseAction",
    "Layer",
    "Wrapper",
    "base_level",
    "is_async_env",
]
