"""Read a task from a folder: ``instruction.md`` and the code of its verifier."""

import importlib.util
from pathlib import Path

from .providers import Task, TaskProvider

VERIFIER = "tests/verifier.py"  # inside a task folder


def load_module(path: Path):
    """Run a trusted Python file and return it as a module."""
    spec = importlib.util.spec_from_file_location(f"_vuer_lab_{path.stem}", path)
    if spec is None or spec.loader is None:
        raise ValueError(f"Cannot load {path}")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def load_task(folder, *, verifier=None):
    """Return the ``(provider, verifier)`` pair of a task folder.

    The folder is laid out like a Harbor task. ``instruction.md`` is the text
    the policy receives. ``tests/verifier.py`` defines ``Verifier``, the code
    written from ``verifier.md``. Pass ``verifier`` to use a file kept
    elsewhere, for example one that a benchmark pins.
    ``Verifier.requires`` names the entities the task needs. ``task.py`` is
    optional. It defines ``build(instruction)`` and returns a ``Task`` with
    rewards, stopping rules or reset events. ``solution/`` is optional too. Only
    the ``oracle`` agent reads it, never the verifier.
    """
    folder = Path(folder).resolve(strict=True)
    instruction = (folder / "instruction.md").read_text(encoding="utf-8").strip()
    if not instruction:
        raise ValueError(f"{folder / 'instruction.md'} is empty")
    code = Path(verifier) if verifier is not None else folder / VERIFIER
    if not code.is_file():
        raise ValueError(
            f"No verifier code at {code}. Write it from {folder / 'verifier.md'}"
        )
    checks = getattr(load_module(code.resolve()), "Verifier", None)
    if not callable(checks):
        raise TypeError(f"{code} must define Verifier")
    custom = folder / "task.py"
    build = load_module(custom).build if custom.is_file() else Task.instruction
    return (
        TaskProvider(
            frozenset(getattr(checks, "requires", ())),
            lambda: build(instruction),
            folder,
        ),
        checks(),
    )
