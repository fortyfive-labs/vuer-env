"""Built-in agents, named as in Harbor. Use them wherever a policy file is accepted.

``nop`` leaves the robot where it is. ``oracle`` runs the task's own solution.
"""

from copy import copy
from pathlib import Path

import numpy as np
from vuer_env.spaces import Dict, JointSpace, TwistSpace
from vuer_env.wrappers import DeltaJointAction, DeltaPoseAction, Wrapper

from .policy_process import PolicyProcess

NOP = Path(__file__).with_name("nop.py")


def is_agent(name) -> bool:
    """Whether this names a built-in agent: ``nop``, ``oracle`` or ``oracle:<solution>``."""
    return str(name) in ("nop", "oracle") or str(name).startswith("oracle:")


def policy_for(env, policy) -> PolicyProcess:
    """Turn a policy file or the name of an agent into a policy to run in ``env``.

    Pass a ``PolicyProcess`` to set its inputs or time limits. Reset ``env`` first:
    ``nop`` keeps the robot where the reset put it.
    """
    if not isinstance(policy, PolicyProcess):
        policy = PolicyProcess(policy)
    name = str(policy.file)
    if not is_agent(name):
        return policy
    policy = copy(policy)
    if name == "nop":
        policy.file, policy.files = NOP, {}
        policy.inputs = {"action": stay_action(env)}
    else:
        policy.file = solution(env, name.partition(":")[2] or "policy")
    return policy


def solutions(env) -> dict[str, Path]:
    """The solutions of the current task by name: the Python files in its ``solution/``."""
    env = getattr(env, "unwrapped", env)
    folder = getattr(getattr(env, "task_provider", None), "folder", None)
    if folder is None:
        return {}
    return {path.stem: path for path in sorted((folder / "solution").glob("*.py"))}


def solution(env, name="policy") -> Path:
    found = solutions(env)
    if not found:
        raise ValueError(
            "This task has no solution, so oracle cannot run. "
            "Add solution/policy.py to the task folder"
        )
    if name not in found:
        names = ", ".join(f"oracle:{key}" for key in found)
        raise ValueError(f"This task has no solution named {name!r}. Choose {names}")
    return found[name]


def stay_action(env):
    """The action that keeps the robot where it is now.

    A class with its own ``stay_action`` method decides. ``ManagerBasedRLEnv`` asks
    the robot's ``ActionTermCfg.stay``. Otherwise only an action that is zero motion
    in its control mode is a safe default.
    """
    action = _stay(env)
    if not env.action_space.contains(action):
        raise ValueError(
            "The action that keeps the robot still is outside the action space"
        )
    return action


def _stay(env):
    space = env.action_space
    # Looked up on the class: a wrapper forwards attributes, but not the meaning of
    # an action, so the answer of the environment inside it could be wrong.
    if callable(getattr(type(env), "stay_action", None)):
        action = env.stay_action()
        return _zero_motion(space) if action is None else action
    if isinstance(env, (DeltaJointAction, DeltaPoseAction)):
        relative = {part for part in env.parts if env.active(part)}
        return {
            part: np.zeros(child.shape) if part in relative else _zero_motion(child)
            for part, child in space.items()
        }
    if (
        isinstance(env, Wrapper)
        and type(env).action is Wrapper.action
        and type(env).step is Wrapper.step
    ):
        return _stay(env.env)
    return _zero_motion(space)


def _zero_motion(space):
    if isinstance(space, Dict):
        if not space.required:
            return {}  # parts left out hold their position
        return {name: _zero_motion(child) for name, child in space.items()}
    if isinstance(space, TwistSpace) or (
        isinstance(space, JointSpace) and space.quantity == "velocity"
    ):
        return np.zeros(space.shape)
    raise ValueError(
        f"nop does not know which {type(space).__name__} action keeps this robot still. "
        "Set stay on the robot's ActionTermCfg, or define stay_action() on the environment"
    )
