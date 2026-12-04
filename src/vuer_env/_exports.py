"""Resolve public re-exports on first access."""

from importlib import import_module


def resolve(namespace, exports, name):
    if name not in exports:
        raise AttributeError(f"module {namespace['__name__']!r} has no attribute {name!r}")
    module_name, _, attribute = exports[name].partition(":")
    module = import_module(module_name, "vuer_env")
    value = getattr(module, attribute) if attribute else module
    namespace[name] = value
    return value
