#!/usr/bin/env python3
"""Generate the "Agentic API" tab from the fortyfive-ai/agentic-robotics-api repo.

The script clones the repository with ``gh`` (or uses ``--repo``), reads
the tool contracts, implementation evidence, and cross-engine review at one
commit. Each generated page links to that revision on GitHub.

Relative links to the other documents in this set go to the site pages.
Other relative links go to GitHub at the same commit. Links to the memos of
the Composition tab go to those pages. Code blocks are copied exactly.

Usage::

    python docs-site/scripts/sync_agentic_api.py               # clone the default branch
    python docs-site/scripts/sync_agentic_api.py --ref <sha>
    python docs-site/scripts/sync_agentic_api.py --repo /path/to/checkout

The script updates only its generated pages.
"""

from __future__ import annotations

import argparse
import posixpath
import re
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from sync_composition import PAGES_DIR, SourceConverter, convert, first_sentence, write_page  # noqa: E402

REPO = "fortyfive-ai/agentic-robotics-api"

FILES = [
    ("docs/design.md", "/agentic-api/design", "Tool and event contracts", "Agentic API", 1),
    (
        "docs/composition-design.md",
        "/simulation/composition-design",
        "Cross-engine composition",
        "USD and scene interoperability",
        3,
    ),
    (
        "docs/implementation-status.md",
        "/simulation/interop-status",
        "Scene interoperability status",
        "USD and scene interoperability",
        4,
    ),
]
ROUTES = {path: route for path, route, *_ in FILES}
ROUTES.update(
    {
        "README.md": "/agentic-api",
        "docs/usd-adapter.md": "/simulation/usd-to-mujoco",
        "docs/usd-six-examples.md": "/simulation/usd-six-examples",
    }
)

ENVIRONMENT_BOUNDARY = """## Environment boundary

`vuer_env` defines the environment interface and spaces for observations and
actions. Use `reset` and `step` to run a policy against a backend provided by
`rigs`. The tool protocols below add asynchronous observations, skills, and
execution events. See the [environment interface](/api/interface) and
[hierarchical control guide](/guide/build-hierarchical-control).

- **Observations:** specify each modality, shape, dtype, units, frame, and timestamp.
- **Tasks:** specify initial conditions, goals, success and failure, and evaluation settings.
  Goals can be language, target states, or 3D point flow.
- **Training:** distinguish task termination from external truncation. Preserve native
  discounts when adapting a backend that supplies them. Record any relaxed physics
  used for exploration and evaluate under intended physics.

The prototype's historical dm_control adapter retained the native `dm_env.TimeStep`
and observation/action specs behind a Gym-like training facade. Its example
requires a separate GymDMC build that implements the five-result step contract.
See the [prototype compatibility note][gymdmc].

[gymdmc]: /agentic-api/implementation-status#historical-gymdmc-example
"""


def site_body(path: str, lines: list[str]) -> list[str]:
    text = "\n".join(lines)
    if path == "docs/design.md":
        _, atlas = text.split("The atlas below", 1)
        text = ENVIRONMENT_BOUNDARY + "\nThe atlas below" + atlas
        text = text.replace(
            "### Agentic API — observations, events and physical interaction",
            "## Observations, events, and physical interaction",
        )
        text = text.replace("\n#### ", "\n### ")
        text = text.split("### Research direction", 1)[0].rstrip() + (
            "\n\nSee the [master plan](/agentic-api/master-plan) for the research protocol."
        )
    elif path == "docs/composition-design.md":
        _, review = text.split("## Recommendation", 1)
        text = (
            "Compare how OpenUSD scene definitions reach Isaac Sim, Newton, and MuJoCo."
            "\n\n## Recommendation" + review
        )
        text = text.replace("[working memo]", "[USD adapter and validation]")
        text = text.replace("For Ge’s example of five tasks", "For five tasks").replace(
            "For Ge's example of five tasks", "For five tasks"
        )
    elif path == "docs/implementation-status.md":
        start = text.index("- Standalone async Python tools")
        end = text.index("- TypeScript exposes", start)
        text = text[:start] + text[end:]
        text = text.replace(
            "Verified: 45 Python tests and 9 TypeScript tests, plus all six composition",
            "At the source revision, the full prototype passed 45 Python and 9 TypeScript tests, "
            "plus all six composition",
        )
        text = text.replace(
            "Isaac and\nNewton adapters remain source-reviewed designs, not executed backends.",
            "Isaac Sim and Newton USD adapters in this prototype were reviewed at source level. "
            "The test run covered native USD import in MuJoCo.",
        )
        text += (
            "\n\nSee [Tool runtime status](/agentic-api/implementation-status) "
            "for handler dispatch and control boundaries."
        )
    return text.splitlines()


def git(repo: Path, *args: str) -> str:
    return subprocess.run(
        ["git", *args], cwd=repo, check=True, capture_output=True, text=True
    ).stdout.strip()


class RepoConverter(SourceConverter):
    def __init__(self, source_url: str, file_path: str, sha: str):
        super().__init__(source_url)
        self.file_dir = posixpath.dirname(file_path)
        self.sha = sha

    def _media(self, text: str) -> str:
        def link(m: re.Match) -> str:
            bang, label, target = m.group(1), m.group(2), m.group(3)
            if re.match(r"^[a-z]+:|^#|^/", target):
                return m.group(0)
            path, _, frag = target.partition("#")
            full = posixpath.normpath(posixpath.join(self.file_dir, path))
            if not bang and full in ROUTES:
                return f"[{label}]({ROUTES[full]}{'#' + frag if frag else ''})"
            kind = "raw" if bang else "blob"
            url = f"https://github.com/{REPO}/{kind}/{self.sha}/{full}" + (
                f"#{frag}" if frag else ""
            )
            return f"{bang}[{label}]({url})"

        text = re.sub(r"(!?)\[([^\]]*)\]\(([^)\s]+)\)", link, text)
        return super()._media(text)


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("--repo", type=Path, help="existing checkout (default: clone with gh)")
    ap.add_argument("--ref", help="commit or branch to read (default: the checkout's HEAD)")
    args = ap.parse_args()

    tmp = None
    repo = args.repo
    if repo is None:
        tmp = Path(tempfile.mkdtemp(prefix="agentic-api-"))
        repo = tmp / "repo"
        subprocess.run(["gh", "repo", "clone", REPO, str(repo), "--", "-q"], check=True)
    try:
        sha = git(repo, "rev-parse", args.ref or "HEAD")
        texts = {path: git(repo, "show", f"{sha}:{path}") for path, *_ in FILES}
    finally:
        if tmp:
            shutil.rmtree(tmp, ignore_errors=True)

    pages = []
    for path, route, title, section, order in FILES:
        source = f"https://github.com/{REPO}/blob/{sha}/{path}"
        _, body = convert(texts[path], RepoConverter(source, path, sha))
        try:
            body = site_body(path, body)
        except ValueError as error:
            raise SystemExit(f"Unexpected docs structure in {path} at {sha}: {error}") from error
        pages.append((route, title, section, order, source, body))

    for route, title, section, order, source, body in pages:
        page = PAGES_DIR / route.lstrip("/") / "+Page.mdx"
        write_page(
            page,
            title=title,
            section=section,
            order=order,
            description=first_sentence(body),
            h1=title,
            source_label="Source",
            source_url=source,
            generator="sync_agentic_api.py",
            body=body,
        )
        print(f"{route:40s} {title}")
    print(f"commit {sha}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
