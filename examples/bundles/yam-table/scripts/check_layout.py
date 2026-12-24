"""Check a bundle's proposed names without importing its code (Python 3.11+)."""
import json
import re
import sys
import tomllib
from pathlib import Path


def check(root, namespace):
    slug = json.loads((root / "bundles.json").read_text())["name"]
    project = root / "pyproject.toml"
    if not project.exists():
        return "asset-only"
    name = f"{namespace}-{slug}"
    if not re.fullmatch(r"[a-z][a-z0-9]*(?:-[a-z0-9]+)*", name):
        raise ValueError("Expected lowercase names separated by single hyphens")
    meta = tomllib.loads(project.read_text())["project"]
    if meta["name"] != name:
        raise ValueError(f"Expected distribution {name}")
    package = name.replace("-", "_")
    if not (root / "src" / package / "__init__.py").is_file():
        raise ValueError(f"Missing import package {package}")
    hooks = meta.get("entry-points", {}).get("vuer_env.envs", {})
    for hook in hooks.values():
        if not hook.startswith(f"{package}.backends."):
            raise ValueError(f"Unexpected backend module {hook}")
    return name


if __name__ == "__main__":
    print(check(Path(sys.argv[1]), sys.argv[2]))
