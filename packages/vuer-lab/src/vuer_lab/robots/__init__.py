"""The robot owns the policy's action and observation interfaces."""

from collections.abc import Mapping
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


def joint_positions(space: JointSpace) -> RobotIO:
    """Expose measured positions and accept targets in the same joint order."""
    if not isinstance(space, JointSpace) or space.quantity != "position":
        raise ValueError("Expected a joint position space")

    def apply(env, action):
        env.scene.robot.set_joint_positions(action)

    def observe(env):
        return np.array(env.scene.robot.joint_positions, copy=True)

    return RobotIO(
        action_space=space,
        actions=ActionTermCfg(apply),
        observations={"actor": {"qpos": ObservationTermCfg(observe, space)}},
    )
