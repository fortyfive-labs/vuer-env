"""Dispatch environment creation without loading a backend or transport."""


def is_remote(target):
    """True when ``target`` is a ``ws://`` or ``wss://`` server URL."""
    return isinstance(target, str) and target.startswith(("ws://", "wss://"))


def is_shared_memory(target):
    """True when ``target`` is a ``shm:///path/to/socket`` on this machine."""
    return isinstance(target, str) and target.startswith("shm://")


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


def make(target="ws://127.0.0.1:8767", *, token=None, timeout=None, **overrides):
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
    """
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
