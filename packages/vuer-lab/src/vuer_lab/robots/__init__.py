"""The robot owns the policy's action and observation interfaces."""

from collections.abc import Callable, Mapping
from typing import Any
from dataclasses import dataclass

import numpy as np
from vuer_env.spaces import JointSpace, Space

from ..envs import ActionTermCfg, ObservationTermCfg


@dataclass(frozen=True)
class RobotIO:
    action_space: Space
    actions: ActionTermCfg
    # The "actor" group is all that a policy may see. Every other group, such as
    # "critic", stays with the host.
    observations: Mapping[str, Mapping[str, ObservationTermCfg]]
    # policy_inputs(env) returns what a policy file's Policy is built from, such as
    # {"model": env.scene.model}.
    policy_inputs: Callable[[Any], Mapping[str, Any]] | None = None


def joint_positions(space: JointSpace) -> RobotIO:
    """Expose measured positions and accept targets in the same joint order."""
    if not isinstance(space, JointSpace) or space.quantity != "position":
        raise ValueError("Expected a joint position space")

    def apply(env, action):
        env.scene.robot.set_joint_positions(action)

    def observe(env):
        return np.array(env.scene.robot.joint_positions, copy=True)

    def stay(env):
        # A measurement can lie just outside the limits, but a target must not.
        return np.clip(observe(env), space.low, space.high)

    return RobotIO(
        action_space=space,
        actions=ActionTermCfg(apply, stay=stay),
        observations={"actor": {"qpos": ObservationTermCfg(observe, space)}},
    )
