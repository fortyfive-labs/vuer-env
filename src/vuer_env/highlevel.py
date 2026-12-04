"""``JointTargetEnv``: the high-level env that policies train on and deploy to.

A ``JointTargetEnv`` is a controller level (``vuer_env.controller``) over a base
env that takes ``joint_position`` setpoints at its tick rate (250 Hz on the S1).
Its action is one absolute joint position target per part and, optionally, a
base velocity. On each inner tick it does three things:

1. Clip the target of each joint to the joint limits.
2. Move the setpoint of each joint toward the target by at most
   ``max_velocity * tick_s``.
3. Send the setpoints (and the base velocity) to the inner env.

Step 2 keeps each setpoint inside the jump limit of the executor of the base
env (``vuer_env.executor.check_jump``), so the base env accepts every
setpoint. The base env keeps all low-level checks and all low-level safety.

The observation is the high-level part of the inner observation: by default the
keys ``joints``, ``chassis`` and ``time``. Raw sensor data (images, LiDAR,
stamps, body poses) are not in it.

A ``vuer_env.vector.VecEnv`` of the same robot has the same action and
observation spaces with a leading ``num_envs`` axis, and applies the same rule
with batched arithmetic (the parity contract). Outer rates must divide the
inner rate (lockstep): 25, 50, 125 or 250 Hz over 250 Hz.
"""

from __future__ import annotations

from collections.abc import Mapping, Sequence
from typing import Any

import numpy as np

from .controller import ControllerEnv
from .spaces import Dict, JointSpace

DEFAULT_OBSERVATION_KEYS = ("joints", "chassis", "time")


def high_level_spaces(
    inner_action_space,
    inner_observation_space,
    parts: Sequence[str],
    base_part: str | None = "chassis",
    observation_keys: Sequence[str] = DEFAULT_OBSERVATION_KEYS,
) -> tuple[Dict, Dict]:
    """The action and observation spaces of a ``JointTargetEnv`` over an inner env.

    ``VecEnv`` implementations call this with the inner spaces of the robot, so
    the two kinds of env have equal spaces.
    """
    spaces = {}
    for part in parts:
        joints = inner_action_space[part]
        if not isinstance(joints, JointSpace) or joints.quantity != "position":
            raise TypeError(f"Part {part!r} is not a joint-position part of the inner env")
        spaces[part] = JointSpace(joints.names, joints.low, joints.high, unit=joints.unit)
    if base_part is not None and base_part in getattr(inner_action_space, "spaces", {}):
        spaces[base_part] = inner_action_space[base_part]
    observation = getattr(inner_observation_space, "spaces", {})
    keys = [key for key in observation_keys if key in observation]
    return Dict(spaces, required=False), Dict({key: observation[key] for key in keys})


class JointTargetEnv(ControllerEnv):
    """Absolute joint targets per part (+ base velocity) at ``rate_hz`` over a fast joint env.

    ``max_velocity`` gives the velocity limit (rad/s) of each joint, per part.
    The parts in it are the joint parts of the action; their position bounds
    come from the inner action space. ``base_part`` (default ``"chassis"``) is
    passed through when the inner action space has it. Targets outside the
    joint limits are clipped, not rejected.
    """

    def __init__(
        self,
        inner,
        *,
        max_velocity: Mapping[str, Sequence[float]],
        rate_hz: float = 50.0,
        base_part: str | None = "chassis",
        observation_keys: Sequence[str] = DEFAULT_OBSERVATION_KEYS,
        joint_mode: str = "joint_position",
    ):
        super().__init__(inner, rate_hz=rate_hz, command_timeout_s=None)
        self.parts = tuple(max_velocity)
        self.tick_s = 1.0 / self.inner_rate_hz
        self.joint_mode = joint_mode
        self._action_space, self._observation_space = high_level_spaces(
            inner.action_space, inner.observation_space, self.parts, base_part, observation_keys
        )
        self.base_part = base_part if base_part in self._action_space.spaces else None
        self.observation_keys = tuple(self._observation_space.spaces)
        self.lower, self.upper, self.max_step = {}, {}, {}
        for part in self.parts:
            joints = self._action_space[part]
            velocity = np.asarray(max_velocity[part], dtype=np.float64).reshape(-1)
            if velocity.shape != joints.shape or np.any(velocity <= 0):
                raise ValueError(f"max_velocity[{part!r}] needs {joints.shape[0]} positive values")
            self.lower[part] = np.asarray(joints.low, dtype=np.float64)
            self.upper[part] = np.asarray(joints.high, dtype=np.float64)
            self.max_step[part] = velocity * self.tick_s
        self.setpoints: dict[str, np.ndarray] = {}
        self.targets: dict[str, np.ndarray] = {}
        self._modes = {part: joint_mode for part in self.parts}

    # ------------------------------------------------------------------ spaces

    @property
    def action_space(self) -> Dict:
        return self._action_space

    @property
    def observation_space(self) -> Dict:
        return self._observation_space

    # ------------------------------------------------------------------ hooks

    def on_reset(self, inner_obs, info) -> None:
        """Start the setpoints at the commanded targets of the inner env (else measured)."""
        commanded = info.get("targets") or {}
        joints = inner_obs.get("joints", {})
        for part in self.parts:
            start = commanded.get(part)
            if start is None:
                start = joints[part]["position"]
            self.setpoints[part] = np.asarray(start, dtype=np.float64).copy()
            self.targets[part] = self.setpoints[part].copy()
        self.base_velocity = np.zeros(3)

    def control(self, command, inner_obs) -> dict[str, Any]:
        action = {}
        for part in self.parts:
            setpoint = self.setpoints[part]
            step = np.clip(self.targets[part] - setpoint, -self.max_step[part], self.max_step[part])
            self.setpoints[part] = setpoint + step
            action[part] = self.setpoints[part].copy()
        if self.base_part:
            action[self.base_part] = self.base_velocity.copy()
        return action

    def observe(self, inner_obs, window) -> dict[str, Any]:
        return {key: inner_obs[key] for key in self.observation_keys}

    # ------------------------------------------------------------- command and tick

    def _accept_command(self, action, modes) -> None:
        if self._inner_obs is None:
            raise RuntimeError("Call reset() before step()")
        if modes:
            raise NotImplementedError("JointTargetEnv has a single command mode")
        for part, value in (action or {}).items():
            if part == self.base_part:
                velocity = np.asarray(value, dtype=np.float64).reshape(-1)
                if velocity.shape != (3,) or not np.all(np.isfinite(velocity)):
                    raise ValueError(f"{part} needs three finite values: vx, vy, wz")
                self.base_velocity = velocity
                continue
            if part not in self.targets:
                raise KeyError(f"unknown action part {part!r}")
            target = np.asarray(value, dtype=np.float64).reshape(-1)
            if target.shape != self.targets[part].shape or not np.all(np.isfinite(target)):
                raise ValueError(f"{part} needs {self.targets[part].size} finite values")
            self.targets[part] = np.clip(target, self.lower[part], self.upper[part])
        if action:
            self._ticks_since_command = 0

    def tick(self):
        inner_action = self._begin_tick()
        modes = {part: mode for part, mode in self._modes.items() if part in inner_action}
        return self._end_tick(inner_action, self.inner.step(inner_action, modes=modes))


__all__ = ["DEFAULT_OBSERVATION_KEYS", "JointTargetEnv", "high_level_spaces"]
