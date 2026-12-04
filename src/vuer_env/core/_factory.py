"""Dispatch environment creation without loading a backend or transport."""


def is_remote(target):
    """True when ``target`` is a ``ws://`` or ``wss://`` server URL."""
    return isinstance(target, str) and target.startswith(("ws://", "wss://"))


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
    """Make a blocking env: local by registry id, or remote by ``ws://``/``wss://`` URL.

    ``make("fortyfive/s1-tabletop-mujoco-v0", **overrides)`` builds the env in
    this process. ``make("ws://host:8767", token=...)`` connects to an env server
    (``timeout`` in seconds, default 2) and returns ``RobotEnv``. Both return an
    ``Env``. No robot SDK or motion is initialized.
    """
    if not is_remote(target):
        options = _local_options(target, token, timeout, overrides)
        from ..registry import make as make_local

        return make_local(target, **options)

    options = _remote_options(target, token, timeout, overrides)
    from ..sync import _make_remote

    return _make_remote(target, **options)
