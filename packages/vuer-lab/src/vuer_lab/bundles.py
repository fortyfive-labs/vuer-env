"""Open an environment or register a task from a DreamLake bundle checkout."""

import json
import os
import re
from pathlib import Path

from .tasks import TaskRegistry, load_task
from .tasks.folders import has_scoring, load_module


def _read_bundle(root: Path):
    root = Path(root).resolve(strict=True)
    index_path = root / ".dreamlake" / "bundle-index.json"
    index = json.loads(index_path.read_text()) if index_path.is_file() else {}
    manifest_path = root / "bundles.json"
    if not manifest_path.is_file():
        manifest_path = root / "bundle.json"
    return root, index, json.loads(manifest_path.read_text())["entries"]


def _select(entries, index, kind, name):
    candidates = [key for key, entry in entries.items() if entry["kind"] == kind]
    name = name or (index.get("entry") if index.get("entry") in candidates else None)
    if name is None and len(candidates) == 1:
        name = candidates[0]
    if name not in candidates:
        raise ValueError(f"Select a {kind} entry from: {', '.join(candidates)}")
    return name


def _load_backend(root, index, entries, name):
    """Run the backend file that the manifest or the environment selects."""
    entry = entries[name]
    kind = entry["kind"]
    backends = entry.get("backends", {})
    backend = index.get("backend") if name == index.get("entry") else None
    if isinstance(backend, dict):
        backend = backend.get("name")
    backend = (
        backend
        or os.getenv("VUER_ENV_BACKEND")
        or os.getenv("DL_ENV_BACKEND")
        or entry.get("defaultBackend")
    )
    if isinstance(backend, str) and backend not in backends:
        raise ValueError(
            f"Unknown backend {backend!r} for {kind} {name!r}. Choose from {', '.join(backends)}"
        )
    backend_ref = backends.get(backend) if isinstance(backend, str) else None
    if not isinstance(backend_ref, str) or not backend_ref.startswith("#"):
        raise ValueError(
            f"{kind.capitalize()} {name!r} needs a local backend registration entry"
        )
    executable = entries[backend_ref[1:]]
    if executable["kind"] != "backend":
        raise ValueError(f"Entry {backend_ref!r} must be a backend")
    path = (root / executable["path"]).resolve(strict=True)
    if not path.is_relative_to(root):
        raise ValueError(f"Backend registration path must be inside the bundle: {path}")
    return path, load_module(path)


def _folder(root, entry, file):
    """The first folder in the entry's ``uses`` that holds the file, or ``None``."""
    for item in entry.get("uses", []):
        folder = (root / item).resolve()
        if folder.is_relative_to(root) and (folder / file).is_file():
            return folder
    return None


def _task_folders(root, entries):
    """The task entries written as text, by task ID. ``cube-lift`` becomes ``cube_lift``."""
    return {
        _task_id(name): folder
        for name, entry in entries.items()
        if entry["kind"] == "task"
        and (folder := _folder(root, entry, "instruction.md"))
    }


def _load_env(root, index, entries, name):
    """Run the ``env.py`` in the env's folder, or the backend file it names."""
    if entries[name].get("backends"):
        return _load_backend(root, index, entries, name)
    folder = _folder(root, entries[name], "env.py")
    if folder is None:
        raise ValueError(f"Env {name!r} needs an env.py in a folder of its uses")
    return folder / "env.py", load_module(folder / "env.py")


def _task_id(name):
    return re.sub(r"[-.]", "_", name)


def task_folder(root, task: str | None = None) -> tuple[str, Path]:
    """The ID and the folder of a task written as text."""
    root, _, entries = _read_bundle(root)
    folders = _task_folders(root, entries)
    task = task and _task_id(task)
    if task is None and len(folders) == 1:
        task = next(iter(folders))
    if task not in folders:
        raise ValueError(f"Select a task from: {', '.join(folders)}")
    return task, folders[task]


def task_name(root, task: str) -> str:
    """The name of a task's entry, such as ``cube-lift`` for the ID ``cube_lift``."""
    _, _, entries = _read_bundle(root)
    for name, entry in entries.items():
        if entry["kind"] == "task" and _task_id(name) == _task_id(task):
            return name
    return task


def task_env(root, task: str) -> str | None:
    """The env entry that a task's entry depends on, or ``None`` if it names none."""
    _, _, entries = _read_bundle(root)
    found = [
        name
        for key, entry in entries.items()
        if entry["kind"] == "task" and _task_id(key) == _task_id(task)
        for name in (dep.removeprefix("#") for dep in entry.get("deps", ()))
        if entries.get(name, {}).get("kind") == "env"
    ]
    if len(found) > 1:
        raise ValueError(f"Task {task!r} runs in several envs: {', '.join(found)}")
    return found[0] if found else None


def open_env(root, env: str | None = None, *, task: str | None = None, tasks=None):
    """Open an ``env`` entry of a bundle checkout, with its tasks ready to select.

    ``tasks`` maps a task ID to a folder, or to a ``(provider, verifier)`` pair.
    It adds to the task entries in the bundle and wins over one with the same
    ID. ``task`` selects the first one, and its entry's ``deps`` name the env unless
    you do. The env's folder has an ``env.py`` that
    defines ``make_scene()``, which returns the scene and its ``RobotIO``. An env
    that runs in several simulators names a file for each in ``backends``.

    This runs Python code from the bundle. Open only bundles you trust.
    """
    root, index, entries = _read_bundle(root)
    env = _select(entries, index, "env", env or (task and task_env(root, task)))
    given = dict(tasks or {})
    sources = {
        key: folder
        for key, folder in _task_folders(root, entries).items()
        # Text without verifier code cannot run yet. Selecting it says so.
        if key not in given and (key == task or has_scoring(folder))
    } | given
    if task is None and len(sources) == 1:
        task = next(iter(sources))
    if task not in sources:
        raise ValueError(f"Select a task from: {', '.join(sources)}")
    registry, verifiers = TaskRegistry(), {}
    for key, source in sources.items():
        provider, verifiers[key] = (
            source if isinstance(source, tuple) else load_task(source)
        )
        registry.register(key, provider)
    path, module = _load_env(root, index, entries, env)
    make_scene = getattr(module, "make_scene", None)
    if not callable(make_scene):
        raise TypeError(f"{path} must define make_scene()")
    scene, robot = make_scene()
    try:
        return registry.make(
            {"task": task}, scene=scene, robot=robot, verifiers=verifiers
        )
    except Exception:
        scene.close()
        raise


def open_task(root, task: str | None = None, *, env: str | None = None, scoring=None):
    """Open a task of a bundle checkout, written as text or built by a backend.

    ``scoring`` is a folder with the ``score.py`` and ``verifier.py`` to use instead of
    the task's own.
    """
    _, _, entries = _read_bundle(root)
    if any(entry["kind"] == "env" for entry in entries.values()):
        given = {}
        if scoring is not None:
            task, folder = task_folder(root, task)
            given[task] = load_task(folder, scoring=scoring)
        return open_env(root, env, task=task and _task_id(task), tasks=given)
    if scoring is not None:
        raise ValueError("Only a task written as text can take another scoring")
    from .training import open_env as open_registered

    return open_registered(register_bundle(root, task)[0])


def register_bundle(root: Path, task: str | None = None) -> tuple[str, str]:
    """Register the environment that a task entry's backend builds."""
    root, index, entries = _read_bundle(root)
    task = _select(entries, index, "task", task)
    path, module = _load_backend(root, index, entries, task)
    register = getattr(module, "register_tasks", None) or getattr(
        module, "register", None
    )
    if not callable(register):
        raise TypeError(f"{path} must expose register_tasks() or register()")
    result = register()
    target = (
        result
        if isinstance(result, str)
        else getattr(getattr(result, "entry", None), "id", None)
    )
    if not isinstance(target, str) or not target:
        raise ValueError(f"{path} must return the registered environment ID")
    bundle_ref = index.get("ref", "") if task == index.get("entry") else ""
    return target, bundle_ref
