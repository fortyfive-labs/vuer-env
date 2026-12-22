"""Task selection for a composed simulation."""

from .cube_lift import cube_lift
from .pick_place import pick_place
from .providers import Task, TaskProvider, TaskRegistry

__all__ = ["Task", "TaskProvider", "TaskRegistry", "cube_lift", "pick_place"]
