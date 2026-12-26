"""Fast check of docs-site/api-pages.json against the Python sources (no generation).

``gen-api.sh`` (autodoc-py) stops when a public module has no API page and no
explicit exclusion, when a page pattern matches nothing, when a module is on
two pages, and when a documented module links to an excluded module ("Link
targets an excluded module"). Generation is slow, so this script applies the
same rules (``autodoc_py.grouped.generate_grouped`` at the pinned revision) to
the module list and the module sources only. tests/test_api_pages.py runs it in CI.

Links: autodoc indexes the modules assigned to reference pages. Imports from
excluded modules stay as source names. Check the links in the rendered MDX
sources for missing reference routes and generated anchors.

Staleness: the committed pages (``docs-site/pages/api/<slug>/+Page.mdx``) must
match the sources without a regeneration. Each page must exist and hold an
anchor for exactly the modules mapped to it, and no anchor may name a module
symbol that the source no longer defines. (A new public function without a
regeneration is not detected: which names autodoc-py documents is not only
``__all__``, so this check does not guess.) A PR that
adds, moves or removes a public module, function or class without running
``gen-api.sh`` fails here (the case after #57 and #65: rigs.navigation.replay
still listed the decoders that moved to rigs.rosbag, and the contract page was
missing).

Usage: python docs-site/scripts/check_api_pages.py   (exit 1 with the problems)
"""

import ast
import fnmatch
import html
import json
import re
import sys
from pathlib import Path

REPO = Path(__file__).resolve().parents[2]
# The source roots of the two distributions: rigs (packages/rigs/src/rigs) and vuer-env.
SOURCES = (REPO / "packages" / "rigs" / "src", REPO / "packages" / "vuer-env" / "src")
PAGE_MAP = REPO / "docs-site" / "api-pages.json"
PAGES = REPO / "docs-site" / "pages" / "api"
ANCHOR = re.compile(r'<a id="([^"]+)" />')


def _roots(sources: Path | tuple[Path, ...]) -> tuple[Path, ...]:
    return (sources,) if isinstance(sources, Path) else tuple(sources)


def public_modules(sources: Path | tuple[Path, ...] = SOURCES) -> list[str]:
    """Module names autodoc-py documents: no private (``_``) or hidden parts, no tests."""
    names = []
    for source, path in sorted((s, p) for s in _roots(sources) for p in s.rglob("*.py")):
        parts = list(path.relative_to(source).with_suffix("").parts)
        if any(p.startswith(".") or p in {"tests", "__tests__", "__pycache__"} for p in parts):
            continue
        if parts[-1] == "__init__":
            parts.pop()
        if not parts or any(p.startswith("_") for p in parts):
            continue
        names.append(".".join(parts))
    return names


def _module_path(name: str, sources: Path | tuple[Path, ...]) -> Path | None:
    for source in _roots(sources):
        base = source.joinpath(*name.split("."))
        for path in (base.with_suffix(".py"), base / "__init__.py"):
            if path.is_file():
                return path
    return None


def problems(spec: dict, modules: list[str]) -> list[str]:
    errors, assigned = [], {}
    for page in spec["pages"]:
        for pattern in page["modules"]:
            matched = [name for name in modules if fnmatch.fnmatchcase(name, pattern)]
            if not matched:
                errors.append(f"page {page['slug']!r}: module pattern matches nothing: {pattern}")
            for name in matched:
                if name in assigned:
                    errors.append(f"module on two pages ({assigned[name]}, {page['slug']}): {name}")
                assigned[name] = page["slug"]
    excluded = spec.get("exclude", {})
    for name in modules:
        if name not in assigned and not any(fnmatch.fnmatchcase(name, p) for p in excluded):
            errors.append(f"module needs a page or an explicit exclusion: {name}")
    return errors


def reference_link_problems(spec: dict, pages: Path = PAGES.parent) -> list[str]:
    """Check links to reference pages in authored and generated MDX."""
    destinations = {}
    for page in spec["pages"]:
        slug = page["slug"]
        path = pages / "api" / slug / "+Page.mdx"
        if path.is_file():
            destinations[f"/api/{slug}"] = set(ANCHOR.findall(path.read_text(encoding="utf-8")))

    errors = []
    for path in sorted(pages.rglob("+Page.mdx")):
        text = path.read_text(encoding="utf-8")
        for href in re.findall(r"""(?:\]\(|href=["'])(/api/[^\s)"'<>]+)""", text):
            route, _, anchor = href.partition("#")
            route = route.rstrip("/")
            if route not in destinations:
                errors.append(f"{path.relative_to(pages)} links to missing reference {href}")
            elif "--" in anchor and anchor not in destinations[route]:
                errors.append(f"{path.relative_to(pages)} links to missing reference symbol {href}")
    return errors


def defined_names(
    name: str, source: Path | tuple[Path, ...] = SOURCES
) -> tuple[set[str], set[str]]:
    """(public top-level functions and classes, every name the module defines).

    Imported names are not definitions: autodoc-py lists them under "public imports"
    without an anchor of this module, so an anchor for one is stale.
    """
    path = _module_path(name, source)
    if path is None:
        return set(), set()
    tree = ast.parse(path.read_text(encoding="utf-8"))
    defs, every, exported = set(), set(), None
    for node in tree.body:
        if (
            isinstance(node, ast.Assign)
            and any(isinstance(t, ast.Name) and t.id == "__all__" for t in node.targets)
            and isinstance(node.value, (ast.List, ast.Tuple))
        ):
            exported = {e.value for e in node.value.elts if isinstance(e, ast.Constant)}
        if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef)):
            every.add(node.name)
            if not node.name.startswith("_"):
                defs.add(node.name)
        elif isinstance(node, ast.Assign):
            every.update(t.id for t in node.targets if isinstance(t, ast.Name))
        elif isinstance(node, ast.AnnAssign) and isinstance(node.target, ast.Name):
            every.add(node.target.id)
    if exported is not None:  # autodoc-py documents the names in __all__ only
        defs &= exported
    return defs, every


def module_all(name: str, source: Path | tuple[Path, ...] = SOURCES) -> set[str] | None:
    """The names in the module's ``__all__``, or None when it has none."""
    path = _module_path(name, source)
    if path is None:
        return None
    for node in ast.parse(path.read_text(encoding="utf-8")).body:
        if (
            isinstance(node, ast.Assign)
            and any(isinstance(t, ast.Name) and t.id == "__all__" for t in node.targets)
            and isinstance(node.value, (ast.List, ast.Tuple))
        ):
            return {e.value for e in node.value.elts if isinstance(e, ast.Constant)}
    return None


def symbol_problems(spec: dict, source: Path | tuple[Path, ...] = SOURCES) -> list[str]:
    """A page ``symbols`` list must not hide names of the module's ``__all__``.

    autodoc-py documents ``__all__``; a ``symbols`` list narrows it, which hid
    ``vuer_env.wrappers.base_level`` and the mode constants until #68.
    """
    errors = []
    for page in spec["pages"]:
        for name, symbols in (page.get("symbols") or {}).items():
            exported = module_all(name, source)
            if exported is None or symbols is None:
                continue
            for hidden in sorted(exported - set(symbols)):
                errors.append(
                    f"page {page['slug']!r}: symbols of {name} hide __all__ name {hidden}"
                )
    return errors


def stale_problems(
    spec: dict, modules: list[str], source: Path | tuple[Path, ...] = SOURCES, pages: Path = PAGES
) -> list[str]:
    """Committed API pages that no longer match the sources (see the module docs)."""
    errors = []
    for page in spec["pages"]:
        mapped = {
            name
            for pattern in page["modules"]
            for name in modules
            if fnmatch.fnmatchcase(name, pattern)
        }
        path = pages / page["slug"] / "+Page.mdx"
        if not path.is_file():
            errors.append(f"page {page['slug']!r} is missing: run docs-site/scripts/gen-api.sh")
            continue
        anchors = ANCHOR.findall(path.read_text(encoding="utf-8"))
        documented = {a for a in anchors if "--" not in a}
        for name in sorted(mapped - documented):
            errors.append(f"page {page['slug']!r} has no section for {name}: regenerate")
        for name in sorted(documented - mapped):
            errors.append(f"page {page['slug']!r} documents {name}, not mapped there: regenerate")
        for name in sorted(mapped & documented):
            _, every = defined_names(name, source)
            symbols = {
                html.unescape(a.split("--", 1)[1]) for a in anchors if a.startswith(name + "--")
            }
            # "name-1": the generator's suffix for a second anchor of the same name.
            tops = {re.sub(r"-\d+$", "", sym.split(".", 1)[0]) for sym in symbols}
            known = {n.lower() for n in every} | {"public-imports"}
            for stale in sorted(t for t in tops if t not in known):
                errors.append(f"page {page['slug']!r} lists {name}--{stale}, gone from the source")
    return errors


def main() -> int:
    spec, modules = json.loads(PAGE_MAP.read_text(encoding="utf-8")), public_modules()
    errors = (
        problems(spec, modules)
        + reference_link_problems(spec)
        + stale_problems(spec, modules)
        + symbol_problems(spec)
    )
    for error in errors:
        print(error, file=sys.stderr)
    return 1 if errors else 0


if __name__ == "__main__":
    sys.exit(main())
