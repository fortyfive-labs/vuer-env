"""Lift the cube."""

from vuer_lab.tasks import Task, TaskProvider


def cube_lift(*, max_steps=None):
    def build():
        return Task.instruction("Lift the cube.", max_steps=max_steps)

    return TaskProvider(frozenset({"cube"}), build)
