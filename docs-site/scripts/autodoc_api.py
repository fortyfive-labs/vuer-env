"""Run autodoc-py for the rigs API reference.

Same arguments as the ``autodoc-py`` command, with additions:

1. A private base class of a public class in the same module (for example
   ``_Wrapped`` in ``vuer_env.wrappers``) is documented on the module page.
   Without this, the generator links the inherited members to a symbol that it
   does not write, and the ``--page-map`` link check stops with
   "Link targets a symbol omitted from its page".
2. ``--module ''`` documents every package in the source directory (here a
   copy of ``packages/rigs/src/rigs`` and ``src/vuer_env``, see gen-api.sh):
   module names start at the package name, and the routes are
   ``/api/<package>/<module>``. The generator at the pinned revision supports
   one package only.
3. The source links of ``vuer_env`` point at ``src``, where
   the ``vuer-env`` distribution keeps it; ``--source-url`` names ``src``.
4. Only modules assigned to a reference page can produce cross-links.
"""

import ast
import inspect
import re
import sys

import autodoc_py
import autodoc_py.grouped as grouped

_exports = autodoc_py.SourceIndex.exports


_depth = [0]


def exports(self, module, seen=None, public=True, *args, **kwargs):
    # ``_exports`` calls ``self.exports`` again for re-exported modules. Add the
    # private bases at the outermost call only: two calls per level grow as 2^depth.
    if _depth[0]:
        return _exports(self, module, seen, public, *args, **kwargs)
    _depth[0] += 1
    try:
        return _exports_with_private_bases(self, module, seen, public, *args, **kwargs)
    finally:
        _depth[0] -= 1


def _exports_with_private_bases(self, module, seen, public, *args, **kwargs):
    result = _exports(self, module, seen, public, *args, **kwargs)
    if not public:
        return result
    private = _exports(self, module, seen, False, *args, **kwargs)
    extra = {}
    for owner, node in result.values():
        if owner != module or not isinstance(node, ast.ClassDef):
            continue
        for base in node.bases:
            name = ast.unparse(base)
            hit = private.get(name)
            if (
                name.startswith("_")
                and hit
                and hit[0] == module
                and isinstance(hit[1], ast.ClassDef)
            ):
                extra[name] = hit
    return {**result, **extra}


autodoc_py.SourceIndex.exports = exports

_render = autodoc_py.render
VUER_ENV_SOURCE = "/src/vuer_env/"


def render(
    path,
    module,
    section="Python API",
    order=0,
    source_url=None,
    index=None,
    url_prefix="/api",
    include=None,
):
    if source_url:
        source_url = source_url.replace("/src/vuer_env/", VUER_ENV_SOURCE)
        source_url = source_url.replace("fortyfive-labs/vuer-env/", "fortyfive-labs/robot-env/") if "/src/rigs/" in source_url else source_url
        source_url = source_url.replace("/src/rigs/", "/packages/rigs/src/rigs/")
    text = _render(path, module, section, order, source_url, index, url_prefix, include)
    tree = ast.parse(path.read_text(encoding="utf-8"))
    classes = {n.name: n for n in tree.body if isinstance(n, ast.ClassDef)}
    added = []
    pending = [
        node
        for node in classes.values()
        if not node.name.startswith("_") and (include is None or node.name in include)
    ]
    while pending:  # private bases, and their private bases
        node = pending.pop(0)
        for base in node.bases:
            name = ast.unparse(base)
            if name.startswith("_") and name in classes and name not in added:
                added.append(name)
                pending.append(classes[name])
    if not added:
        return text
    extra = []
    for name in added:
        extra += autodoc_py.declaration(classes[name], name, source_url, index, module, url_prefix)
    head, sep, tail = text.partition("\n## Public imports")
    return head.rstrip("\n") + "\n" + "\n".join(extra) + ("\n" + sep + tail if sep else "\n")


autodoc_py.render = render


def plain_undocumented_type_links(pages, destinations):
    """Keep type annotations readable when their definitions have no anchor."""
    link = re.compile(r'<a className="py-api-type" href="([^"]+)">([^<]+)</a>')

    def replace(match):
        route, _, fragment = match[1].partition("#")
        if route in destinations and fragment and fragment not in destinations[route]:
            return f'<span className="py-api-type">{match[2]}</span>'
        return match[0]

    return [(path, link.sub(replace, text)) for path, text in pages]


def _multi_package(function):
    """``generate_grouped`` that accepts ``module=''`` (all packages under ``source``)."""
    text = inspect.getsource(function)
    edits = {
        "'.'.join([module, *parts])": "'.'.join([p for p in [module, *parts] if p])",
        "len(module.split('.'))": "(len(module.split('.')) if module else 0)",
        # SourceIndex treats root '' as unset; routes must start at the package.
        "    index = SourceIndex(sources, module)\n": "",
        "    def route(name):": (
            "    index = SourceIndex({name: sources[name] for name in sources if name in assigned},"
            " module)\n"
            "    index.root = module\n"
            "    def route(name):"
        ),
        "    for _, content in pages:\n": (
            "    pages = plain_undocumented_type_links(pages, destinations)\n"
            "    for _, content in pages:\n"
        ),
    }
    for old, new in edits.items():
        if old not in text:
            raise RuntimeError(f"autodoc-py changed; cannot patch {old!r}")
        text = text.replace(old, new)
    namespace = {
        **function.__globals__,
        "plain_undocumented_type_links": plain_undocumented_type_links,
    }
    exec(compile(text, inspect.getsourcefile(function), "exec"), namespace)
    return namespace[function.__name__]


grouped.generate_grouped = _multi_package(grouped.generate_grouped)

if __name__ == "__main__":
    sys.exit(autodoc_py.main())
