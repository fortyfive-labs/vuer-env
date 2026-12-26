"""Built-in agents, named as in Harbor. Use them wherever a policy file is accepted.

``nop`` leaves the robot where it is. ``oracle`` runs one of the task's own solutions.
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

    Pass a ``PolicyProcess`` to set its inputs or time limits. What it does not name,
    the environment gives, see ``RobotIO.policy_inputs``. Reset ``env`` first: ``nop``
    keeps the robot where the reset put it.
    """
    if not isinstance(policy, PolicyProcess):
        policy = PolicyProcess(policy)
    policy, name = copy(policy), str(policy.file)
    if name == "nop":
        policy.file, policy.inputs = NOP, {"action": stay_action(env)}
        return policy
    if is_agent(name):
        policy.file = solution(env, name.partition(":")[2] or None)
    env = getattr(env, "unwrapped", env)
    give = getattr(getattr(env, "cfg", None), "policy_inputs", None)
    if give is not None:
        policy.inputs = {**give(env), **policy.inputs}
    return policy


def solutions(env) -> dict[str, Path]:
    """The solutions of the current task by name: the Python files in ``oracles/``.

    A task without that folder can keep them in ``solution/``.
    """
    env = getattr(env, "unwrapped", env)
    task = getattr(getattr(env, "task_provider", None), "folder", None)
    if task is None:
        return {}
    folder = task / "oracles" if (task / "oracles").is_dir() else task / "solution"
    return {path.stem: path for path in sorted(folder.glob("*.py"))}


def solution(env, name=None) -> Path:
    """One solution by name. Without a name, the only one or the one called ``policy``."""
    found = solutions(env)
    if not found:
        raise ValueError(
            "This task has no solution, so oracle cannot run. "
            "Add a policy file to the task's oracles/ folder"
        )
    if name is None:
        name = next(iter(found)) if len(found) == 1 else "policy"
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
