"""Run Vuer Lab tasks on Isaac Lab physics. Importing this does not import Isaac Lab."""

from .scene import IsaacLabOptions, IsaacLabScene
from .thread import IsaacLabEnv, isaac_thread, on_isaac_thread

__all__ = [
    "IsaacLabEnv",
    "IsaacLabOptions",
    "IsaacLabScene",
    "isaac_thread",
    "make_task_env",
    "on_isaac_thread",
]


def make_task_env(cfg) -> IsaacLabEnv:
    """Build a Vuer Lab task env on Isaac Lab physics, safe to use from any thread."""
    from vuer_lab.envs import ManagerBasedRLEnv

    return IsaacLabEnv(lambda: ManagerBasedRLEnv(cfg, IsaacLabScene))
