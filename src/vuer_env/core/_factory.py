"""Dispatch environment creation without loading a backend or transport."""

import os


def is_remote(target):
    """True when ``target`` is a ``ws://`` or ``wss://`` server URL."""
    return isinstance(target, str) and target.startswith(("ws://", "wss://"))


def is_shared_memory(target):
    """True when ``target`` is a ``shm:///path/to/socket`` on this machine."""
    return isinstance(target, str) and target.startswith("shm://")


def _env_setting(name):
    return os.getenv(f"VUER_ENV_{name}") or os.getenv(f"DL_ENV_{name}") or None


def _connection_defaults(target, token):
    """Bind an ambient token to the configured URI only."""
    uri = _env_setting("URI")
    if target is None:
        if uri:
            if not (is_remote(uri) or is_shared_memory(uri)):
                raise ValueError("VUER_ENV_URI or DL_ENV_URI must use ws://, wss:// or shm://")
            target = uri
        else:
            key = _env_setting("KEY")
            if key and "://" in key:
                raise ValueError("VUER_ENV_KEY or DL_ENV_KEY must be a registered local ID")
            target = key or "ws://127.0.0.1:8767"
    if token is None and target == uri and (is_remote(target) or is_shared_memory(target)):
        # A token set beside a different URI belongs to that server.
        for prefix in ("VUER_ENV", "DL_ENV"):
            if (os.getenv(f"{prefix}_URI") or uri) == uri:
                token = token or os.getenv(f"{prefix}_TOKEN") or None
    return target, token


def _shared_memory_options(target, token, timeout, overrides):
    if overrides.keys() - {"copy"}:
        raise TypeError(f"shared-memory target {target!r} takes only token, timeout and copy")
    return {"token": token, "timeout": 2.0 if timeout is None else timeout, **overrides}


def _remote_options(target, token, timeout, overrides):
    if overrides:
        raise TypeError(f"remote target {target!r} takes only token and timeout")
    if not token:
        raise TypeError(f"remote target {target!r} needs token=")
    return {"token": token, "timeout": 2.0 if timeout is None else timeout}


def _local_options(target, token, timeout, overrides):
    if token is not None or timeout is not None:
        raise TypeError(f"token and timeout are only for ws:// targets, not {target!r}")
    return overrides


def make(target=None, *, token=None, timeout=None, **overrides):
    """Make a blocking env: local by registry id, remote by ``ws://``/``wss://`` URL,
    or in another process on this machine by ``shm:///path/to/socket``.

    ``make("fortyfive/s1-tabletop-mujoco-v0", **overrides)`` builds the env in
    this process. ``make("ws://host:8767", token=...)`` connects to an env server
    (``timeout`` in seconds, default 2) and returns ``RobotEnv``.
    ``make("shm:///run/vuer-env/sim.sock")`` connects to a shared-memory server
    (``vuer_env.transport.shm_server``; ``token`` only if it requires one,
    borrowed read-only arrays by default, ``copy=True`` to keep a snapshot).
    All return an ``Env``.
    No robot SDK or motion is initialized.

    Omit the target to use VUER_ENV_URI or VUER_ENV_KEY (DL_ENV_ aliases
    accepted). Only the configured URI inherits the environment token.
    """
    target, token = _connection_defaults(target, token)
    if is_shared_memory(target):
        options = _shared_memory_options(target, token, timeout, overrides)
        from ..transport.shm_client import connect

        return connect(target, **options)
    if not is_remote(target):
        options = _local_options(target, token, timeout, overrides)
        from ..registry import make as make_local

        return make_local(target, **options)

    options = _remote_options(target, token, timeout, overrides)
    from ..sync import _make_remote

    return _make_remote(target, **options)
