"""Async API. Mirrors ``vuer_env`` (sync) name for name: ``await make(...)``."""

from . import registry
from .client import AsyncRobotEnv
from .client import make as _connect
from .control_client import ControlSession
from .sync import _local_options, _remote_options, is_remote


async def make(target="ws://127.0.0.1:8767", *, token=None, timeout=None, **overrides):
    """Make an async env: local by registry id, or remote by ``ws://``/``wss://`` URL.

    ``await make("fortyfive/s1-tabletop-mujoco-v0", **overrides)`` builds the env
    in this process (it runs on its own thread). ``await make("ws://host:8767",
    token=...)`` connects to an env server (``timeout`` in seconds, default 2) and
    returns ``AsyncRobotEnv``. Both return an ``AsyncEnv``.
    """
    if not is_remote(target):
        options = _local_options(target, token, timeout, overrides)
        return await registry.make_async(target, **options)
    return await _connect(target, **_remote_options(target, token, timeout, overrides))


__all__ = ["AsyncRobotEnv", "ControlSession", "make"]
