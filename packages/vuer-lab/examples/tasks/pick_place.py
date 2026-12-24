"""Pick up the cube and place it in the tray."""

from vuer_lab.tasks import Task, TaskProvider


def pick_place(*, max_steps=None):
    def build():
        return Task.instruction(
            "Pick up the cube and place it in the tray.", max_steps=max_steps
        )

    return TaskProvider(frozenset({"cube", "tray"}), build)
