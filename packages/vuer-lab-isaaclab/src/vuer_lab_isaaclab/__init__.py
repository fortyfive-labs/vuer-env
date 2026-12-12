"""Run Vuer Lab tasks on Isaac Lab physics. Importing this does not import Isaac Lab."""

from .backends import TaskBackend, vec_registrar
from .scene import IsaacLabOptions, IsaacLabScene
from .thread import IsaacLabEnv, isaac_thread, on_isaac_thread
from .vec_env import IsaacLabVecEnv, make_task_vec_env, register_task

__all__ = [
    "IsaacLabEnv",
    "IsaacLabOptions",
    "IsaacLabScene",
    "IsaacLabVecEnv",
    "isaac_thread",
    "make_task_env",
    "make_task_vec_env",
    "on_isaac_thread",
    "register_task",
    "TaskBackend",
    "vec_registrar",
]


def make_task_env(cfg) -> IsaacLabEnv:
    """Build a Vuer Lab task env on Isaac Lab physics, safe to use from any thread."""
    from vuer_lab.envs import ManagerBasedRLEnv

    return IsaacLabEnv(lambda: ManagerBasedRLEnv(cfg, IsaacLabScene))
