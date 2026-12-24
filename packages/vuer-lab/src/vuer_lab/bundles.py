"""Register a task from a materialized DreamLake bundle checkout."""

import importlib.util
import json
import os
from pathlib import Path


def register_bundle(root: Path, task: str | None = None) -> tuple[str, str]:
    root = root.resolve(strict=True)
    index_path = root / ".dreamlake" / "bundle-index.json"
    index = json.loads(index_path.read_text()) if index_path.is_file() else {}
    manifest_path = root / "bundles.json"
    if not manifest_path.is_file():
        manifest_path = root / "bundle.json"
    entries = json.loads(manifest_path.read_text())["entries"]
    candidates = [name for name, entry in entries.items() if entry["kind"] == "task"]
    task = task or index.get("entry")
    if task is None and len(candidates) == 1:
        task = candidates[0]
    if task not in candidates:
        raise ValueError(f"Select a task entry from: {', '.join(candidates)}")

    task_entry = entries[task]
    backends = task_entry.get("backends", {})
    backend = index.get("backend") if task == index.get("entry") else None
    if isinstance(backend, dict):
        backend = backend.get("name")
    backend = (
        backend
        or os.getenv("VUER_ENV_BACKEND")
        or os.getenv("DL_ENV_BACKEND")
        or task_entry.get("defaultBackend")
    )
    if isinstance(backend, str) and backend not in backends:
        raise ValueError(
            f"Unknown backend {backend!r} for task {task!r}. Choose from {', '.join(backends)}"
        )
    backend_ref = backends.get(backend) if isinstance(backend, str) else None
    if not isinstance(backend_ref, str) or not backend_ref.startswith("#"):
        raise ValueError(f"Task {task!r} needs a local backend registration entry")
    executable = entries[backend_ref[1:]]
    if executable["kind"] != "backend":
        raise ValueError(f"Entry {backend_ref!r} must be a backend")
    path = (root / executable["path"]).resolve(strict=True)
    if not path.is_relative_to(root):
        raise ValueError(f"Backend registration path must be inside the bundle: {path}")

    spec = importlib.util.spec_from_file_location(f"_vuer_lab_bundle_{path.stem}", path)
    if spec is None or spec.loader is None:
        raise ValueError(f"Cannot load backend registration from {path}")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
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
