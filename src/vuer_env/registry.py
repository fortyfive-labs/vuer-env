"""Env registry: register an env id once, then make the env by its id.

An entry is an id, an entry point and default keyword arguments. The entry
point is an import string (``"package.module:Class"``) or a callable, so
registering an id imports no simulator. ``make(id, **kw)`` builds the env::

    env = vuer_env.registry.make("fortyfive/s1-tabletop-mujoco-v0")              # Env
    env = await vuer_env.registry.make_async("fortyfive/s1-tabletop-mujoco-v0")  # AsyncEnv

The entry point may build a sync ``Env`` or an ``AsyncEnv``; ``make`` and
``make_async`` adapt it with ``vuer_env.adapters`` when needed.

Two calling conventions:

* Plain: ``register(id, entry_point, **defaults)``. ``make`` calls
  ``entry_point(**{**defaults, **kw})``.
* Typed config: use ``register`` as a decorator on an ``EnvConfig`` subclass.
  ``make`` calls ``entry_point(config(**{**defaults, **kw}), entry=entry)``.

Packages add entries through the entry-point group ``vuer_env.envs``. Each
entry point is a module (importing it registers its ids) or a function (called
with no arguments). The group loads lazily, on the first ``get``, ``list`` or
``make``.
"""

import importlib
import importlib.metadata
import inspect
import warnings
from collections.abc import Callable, Mapping
from dataclasses import dataclass, field, replace
from functools import lru_cache
from typing import Any

from .interface import AsyncEnv, Env, EnvConfig

__all__ = [
    "ENTRY_POINT_GROUP",
    "EnvEntry",
    "get",
    "list",
    "make",
    "make_async",
    "register",
    "spec",
]

ENTRY_POINT_GROUP = "vuer_env.envs"
SIM_BACKEND_GROUP = "vuer_env.sim_backends"


@dataclass(frozen=True)
class EnvEntry:
    """One registry entry."""

    id: str
    entry_point: str | Callable[..., Any]  # "module:attr" or a callable
    kind: str = "sim"  # "sim" | "library" | "robot"
    config: type[EnvConfig] | None = None  # typed config; None for plain entries
    source: str | None = None  # where the entry comes from (package, library asset)
    defaults: dict[str, Any] = field(default_factory=dict)

    @property
    def version(self) -> str | None:
        _, _, suffix = self.id.rpartition("-v")
        return f"v{suffix}" if suffix.isdigit() else None

    def describe(self) -> dict[str, Any]:
        entry_point = self.entry_point
        if not isinstance(entry_point, str):
            entry_point = f"{entry_point.__module__}:{entry_point.__qualname__}"
        return {
            "id": self.id,
            "kind": self.kind,
            "source": self.source,
            "version": self.version,
            "entry_point": entry_point,
        }

    def load(self) -> Callable[..., Any]:
        """Import and return the entry point."""
        if not isinstance(self.entry_point, str):
            return self.entry_point
        module, _, attribute = self.entry_point.partition(":")
        target = importlib.import_module(module)
        for name in attribute.split(".") if attribute else ():
            target = getattr(target, name)
        return target

    def build(self, **overrides) -> Any:
        """Call the entry point; the result is an ``Env``, an ``AsyncEnv`` or an awaitable."""
        factory = self.load()
        kwargs = {**self.defaults, **overrides}
        if self.config is None:
            return factory(**kwargs)
        return factory(self.config(**kwargs), entry=self)


_REGISTRY: dict[str, EnvEntry] = {}
_PLUGINS_LOADED = False


class _Registration:
    """Return value of ``register``: the entry, usable once as a config-class decorator."""

    def __init__(self, entry: EnvEntry):
        self.entry = entry

    def __call__(self, config: type[EnvConfig]) -> type[EnvConfig]:
        entry = self.entry
        current = _REGISTRY.get(entry.id)
        if current is not None and current.config not in (None, config):
            raise ValueError(f"env id already registered: {entry.id}")
        source = entry.source if entry.source is not None else config.__module__
        _REGISTRY[entry.id] = replace(entry, config=config, source=source)
        return config


def register(
    env_id: str,
    entry_point: str | Callable[..., Any],
    *,
    kind: str = "sim",
    source: str | None = None,
    **defaults,
) -> _Registration:
    """Register ``env_id``. Keyword arguments other than ``kind``/``source`` are defaults.

    The result also works as a class decorator on an ``EnvConfig`` subclass,
    which then becomes the entry's typed config.
    """
    current = _REGISTRY.get(env_id)
    if current is not None and current.entry_point != entry_point:
        raise ValueError(f"env id already registered: {env_id}")
    if source is None and not isinstance(entry_point, str):
        source = getattr(entry_point, "__module__", None)
    entry = EnvEntry(
        env_id,
        entry_point,
        kind=kind,
        config=current.config if current else None,
        source=source if source is not None else (current.source if current else None),
        defaults=defaults,
    )
    _REGISTRY[env_id] = entry
    return _Registration(entry)


def _load_plugins() -> None:
    """Load the ``vuer_env.envs`` entry points once."""
    global _PLUGINS_LOADED
    if _PLUGINS_LOADED:
        return
    _PLUGINS_LOADED = True
    plugins = importlib.metadata.entry_points(group=ENTRY_POINT_GROUP)
    for plugin in sorted(plugins, key=lambda plugin: plugin.name):
        try:
            loaded = plugin.load()
            if callable(loaded) and not inspect.ismodule(loaded):
                loaded()
        except Exception as error:  # one broken package must not hide the others
            warnings.warn(
                f"vuer_env: env plugin {plugin.name!r} ({plugin.value}) failed: {error!r}",
                RuntimeWarning,
                stacklevel=2,
            )


def get(env_id: str) -> EnvEntry:
    """Return the entry of ``env_id``."""
    _load_plugins()
    try:
        return _REGISTRY[env_id]
    except KeyError:
        known = ", ".join(sorted(_REGISTRY)) or "none"
        raise KeyError(f"unknown env id {env_id!r}; registered: {known}") from None


def list(kind: str | None = None) -> list[dict[str, Any]]:  # noqa: A001 - registry API name
    """Ids, kinds and sources of the registered entries."""
    _load_plugins()
    return [entry.describe() for entry in _REGISTRY.values() if kind in (None, entry.kind)]


def spec(env_id: str, **overrides):
    """Return the typed config of ``env_id`` with overrides, without building the env."""
    entry = get(env_id)
    if entry.config is None:
        raise TypeError(f"env id {env_id!r} has no typed config")
    return entry.config(**{**entry.defaults, **overrides})


def make(env_id: str, **overrides) -> Env:
    """Build the env of ``env_id`` as a sync ``Env``. Keywords override the defaults."""
    entry = _runtime_entry(get(env_id))
    if _is_async_entry(entry):
        from .adapters import SyncFromAsync

        return SyncFromAsync.create(lambda: entry.build(**overrides))
    return entry.build(**overrides)


async def make_async(env_id: str, **overrides) -> AsyncEnv:
    """Build the env of ``env_id`` as an ``AsyncEnv``.

    A sync env is built and run on its own worker thread (``AsyncFromSync``).
    """
    entry = _runtime_entry(get(env_id))
    if _is_async_entry(entry):
        env = entry.build(**overrides)
        return await env if inspect.isawaitable(env) else env

    from .adapters import AsyncFromSync

    return await AsyncFromSync.create(lambda: entry.build(**overrides))


@lru_cache(maxsize=1)
def _sim_backends() -> dict[str, str | None]:
    """Load provider manifests. Factory modules remain unloaded until selected."""
    backends = {}
    for plugin in importlib.metadata.entry_points(group=SIM_BACKEND_GROUP):
        try:
            factories = plugin.load()
            if not isinstance(factories, Mapping):
                raise TypeError("expected a mapping of environment IDs to factories")
        except Exception as error:
            warnings.warn(
                f"vuer_env: simulation provider {plugin.name!r} failed: {error!r}",
                RuntimeWarning,
                stacklevel=2,
            )
            continue
        for env_id, factory in factories.items():
            if not isinstance(env_id, str):
                warnings.warn(
                    f"vuer_env: simulation provider {plugin.name!r} has a non-string environment ID",
                    RuntimeWarning,
                    stacklevel=2,
                )
                continue
            if env_id in backends or not isinstance(factory, str) or ":" not in factory:
                backends[env_id] = None
            else:
                backends[env_id] = factory
    return backends


def _runtime_entry(entry: EnvEntry) -> EnvEntry:
    if entry.kind != "sim":
        return entry
    backends = _sim_backends()
    if entry.id not in backends:
        return entry
    alternate = backends[entry.id]
    if alternate is None:
        raise ValueError(f"Invalid or multiple installed simulation providers for {entry.id!r}")
    return replace(entry, entry_point=alternate)


def _is_async_entry(entry: EnvEntry) -> bool:
    """True when the entry point builds an ``AsyncEnv`` (a subclass or a coroutine function)."""
    factory = entry.load()
    if inspect.isclass(factory):
        return issubclass(factory, AsyncEnv)
    return inspect.iscoroutinefunction(factory)
