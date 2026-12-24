"""MuJoCo backend for the pinned YAM Lift asset checkout."""
import json
from pathlib import Path

from vuer_env import register

def register_tasks():
    register("example/yam-table-v0", build)

def build(*, root):
    from vuer_yam_lift.task import YamCubeLift

    root = Path(root).resolve()
    task = json.loads((root / "tasks/yam-cube-lift/task.json").read_text())
    return YamCubeLift(
        model_path=root / task["model_path"],
        config_path=root / task["simulation_path"],
        separate_critic=True,
    )
