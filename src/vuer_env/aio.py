"""Async API. Mirrors ``vuer_env`` (sync) name for name: ``await make(...)``."""

from typing import TYPE_CHECKING as _TYPE_CHECKING

from ._exports import resolve as _resolve
from .core._factory import _local_options, _remote_options, is_remote

if _TYPE_CHECKING:
    from .client import AsyncRobotEnv as AsyncRobotEnv
    from .control_client import ControlSession as ControlSession


async def make(target="ws://127.0.0.1:8767", *, token=None, timeout=None, **overrides):
    """Make an async env: local by registry id, or remote by ``ws://``/``wss://`` URL.

    ``await make("fortyfive/s1-tabletop-mujoco-v0", **overrides)`` builds the env
    in this process (it runs on its own thread). ``await make("ws://host:8767",
    token=...)`` connects to an env server (``timeout`` in seconds, default 2) and
    returns ``AsyncRobotEnv``. Both return an ``AsyncEnv``.
    """
    if not is_remote(target):
        options = _local_options(target, token, timeout, overrides)
        from .registry import make_async as make_local

        return await make_local(target, **options)

    options = _remote_options(target, token, timeout, overrides)
    from .client import make as connect

    return await connect(target, **options)


_EXPORTS = {
    "AsyncRobotEnv": ".client:AsyncRobotEnv",
    "ControlSession": ".control_client:ControlSession",
}

__all__ = ["AsyncRobotEnv", "ControlSession", "make"]


def __getattr__(name):
    return _resolve(globals(), _EXPORTS, name)


def __dir__():
    return sorted(set(globals()) | _EXPORTS.keys())
