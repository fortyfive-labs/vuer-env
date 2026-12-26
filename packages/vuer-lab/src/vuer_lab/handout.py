"""Make the folder of a task that a coding agent may see: what to do and where, not how it is judged."""

import json
import re
import shutil
from pathlib import Path
from urllib.parse import unquote

from .bundles import _read_bundle, task_env, task_folder, task_name

# A file or folder with such a name tells how the task is judged, in any case.
HIDDEN = re.compile(r"(verifier|answer).*|score\.py|oracles", re.IGNORECASE | re.DOTALL)
CLEAN = ("__pycache__", ".git", "bundle-index.json", "MUJOCO_LOG.TXT")

README = """# Your task

Read `{instruction}`. Write `policy.py` with a class `Policy`:

```python
class Policy:
    def __init__(self, ...):          # once per episode, with what the environment gives
        ...

    def __call__(self, observation):  # at every step
        return ...                    # one action
```

The simulation is in `{env}`. Its `RobotIO` says what the policy is built from, what it
observes and which actions it can take.

You do not get the code that scores you. To try your policy, write your own `score.py` and
`verifier.py` in a folder, from the instruction. The documentation of `vuer-lab` shows how.

```bash
pip install 'vuer-lab[eval]'
vuer-lab --bundle . --task {task} evaluate policy.py --scoring my-scoring
```

Your score comes from starts that you have not seen.
"""


def hidden(path: Path) -> bool:
    """Whether a file, or a folder it is in, is never for the agent."""
    return any(HIDDEN.fullmatch(part) for part in path.parts)


def linked_files(folder: Path) -> list[Path]:
    """The files in the task's folder that ``instruction.md`` links, relative to it."""
    text = (folder / "instruction.md").read_text(encoding="utf-8")
    text = re.sub(r"(```|~~~).*?\1|`[^`\n]*`", "", text, flags=re.DOTALL)  # not code
    links = re.findall(r"\]\(\s*(<[^>\n]+>|[^)\s]+)", text)
    links += re.findall(r"^ {0,3}\[[^\]]+\]:\s*(<[^>\n]+>|\S+)", text, re.MULTILINE)
    links += re.findall(r"""<[^>]*\s(?:src|href)\s*=\s*["']([^"']+)""", text)
    found = []
    for link in links:
        link = link.strip("<>")
        if re.match(r"[a-zA-Z][a-zA-Z0-9+.-]*:|//|#", link):
            continue  # on the web, or in the text itself
        written = Path(unquote(re.split(r"[#?]", link)[0]))
        source = (folder / written).resolve()
        if not source.is_relative_to(folder):
            raise ValueError(f"instruction.md links a file outside the task: {link}")
        inside = source.relative_to(folder)
        # The name as written counts too: it may be a link to a file with another name.
        if hidden(inside) or hidden(written) or inside.parts[:1] == ("solution",):
            raise ValueError(
                f"instruction.md links {link}, which the agent must not see"
            )
        if not source.is_file():
            raise FileNotFoundError(f"instruction.md links {link}, which is not a file")
        found.append(inside)
    return found


def make_handout(root, task: str | None, out, *, env: str | None = None) -> list[str]:
    """Copy the instruction, the files it links and the environment to a new folder.

    Returns the files it holds. Look through them before you hand them out: only you
    know whether something in the environment gives the rule away.
    """
    root, _, entries = _read_bundle(root)
    task, folder = task_folder(root, task)
    env = env or task_env(root, task)
    if env is None:
        envs = [name for name, entry in entries.items() if entry["kind"] == "env"]
        if len(envs) != 1:
            raise ValueError(f"Name the env of {task!r}: {', '.join(envs)}")
        env = envs[0]
    if entries.get(env, {}).get("kind") != "env":
        raise ValueError(f"The bundle has no env {env!r}")
    out = Path(out).resolve()
    if out.exists():
        raise FileExistsError(f"{out} exists. Choose a new folder")
    if out.is_relative_to(folder):
        raise ValueError("Choose a folder outside the task")
    out.mkdir(parents=True)
    try:
        _fill(root, entries, task, folder, env, out)
        files = [path.relative_to(out) for path in out.rglob("*") if path.is_file()]
        own = folder.relative_to(root)  # its links are checked, and its name is free
        rest = [path for path in files if not path.is_relative_to(own)]
        if told := [str(path) for path in rest if hidden(path)]:
            raise ValueError(
                f"The environment holds files that the agent must not see: {told}"
            )
    except BaseException:
        shutil.rmtree(out)
        raise
    return sorted(map(str, files))


def _fill(root, entries, task, folder, env, out):
    told = out / folder.relative_to(root)
    told.mkdir(parents=True)
    # Only what it links: a picture of a failed attempt would give the rule away.
    for file in (Path("instruction.md"), *linked_files(folder)):
        (told / file).parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(folder / file, told / file)

    # The env, and the backends that run it. Not the pictures of tasks it may use.
    kept = {env: dict(entries[env])}
    for backend in entries[env].get("backends", {}).values():
        if isinstance(backend, str) and backend.removeprefix("#") in entries:
            kept[backend.removeprefix("#")] = entries[backend.removeprefix("#")]
    for entry in kept.values():
        uses = [*entry.get("uses", ()), *([entry["path"]] if "path" in entry else ())]
        for use in uses:
            _copy_use(root, use, out)
    for name in _refs(root, kept.values()):
        shutil.copytree(
            root / ".dreamlake/refs" / name,
            out / ".dreamlake/refs" / name,
            ignore=shutil.ignore_patterns(*CLEAN),
        )
    kept[env].pop("readme", None)
    name = task_name(root, task)
    use = f"{folder.relative_to(root).as_posix()}/"
    kept[name] = {"kind": "task", "uses": [use], "deps": {f"#{env}": {}}}
    manifest = {"name": "handout", "entries": kept}
    (out / "bundles.json").write_text(json.dumps(manifest, indent=2) + "\n")
    where = next((u for u in entries[env].get("uses", ()) if u.endswith("/")), env)
    (out / "README.md").write_text(
        README.format(instruction=f"{use}instruction.md", env=where, task=name)
    )


def _copy_use(root, use, out):
    """Copy a file, a folder or a pattern, but nothing from the folder of a task."""

    def of_a_task(path):
        folders = (path, *path.parents)
        return any((f / "instruction.md").is_file() for f in folders if f != root)

    def skip(folder, names):
        ignored = set(shutil.ignore_patterns(*CLEAN)(folder, names))
        return ignored | {name for name in names if of_a_task(Path(folder, name))}

    found = [root / use] if (root / use).exists() else sorted(root.glob(use))
    for path in found:
        path = path.resolve()
        if path == root or not path.is_relative_to(root):
            raise ValueError(f"The env must use folders inside the bundle, not {use!r}")
        if of_a_task(path):
            continue
        target = out / path.relative_to(root)
        if path.is_dir():
            shutil.copytree(path, target, ignore=skip, dirs_exist_ok=True)
        else:
            target.parent.mkdir(parents=True, exist_ok=True)
            shutil.copyfile(path, target)


def _refs(root, entries):
    """The other bundles that these entries need, also through each other."""
    found, todo = set(), [dep for entry in entries for dep in entry.get("deps", ())]
    while todo:
        name, _, _ = todo.pop().partition("#")
        folder = root / ".dreamlake/refs" / name
        if not name or name in found or not folder.is_dir():
            continue
        found.add(name)
        for manifest in folder.glob("bundle*.json"):
            for entry in json.loads(manifest.read_text()).get("entries", {}).values():
                todo += entry.get("deps", ())
    return sorted(found)
