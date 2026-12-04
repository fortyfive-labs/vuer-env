"""Blocking mirror of the async API: same names, arguments and return values.

Each environment owns one private event loop on a daemon thread. Every sync
method submits the matching coroutine to that loop and waits for its result,
so keepalives, control leases and the sensor reader keep running while caller
code blocks between calls. Methods are generated from ``AsyncRobotEnv`` and
``ControlSession``; adding an async method adds its sync twin automatically.
"""

import asyncio
import functools
import inspect
import threading

from . import registry
from .client import AsyncRobotEnv
from .client import make as _connect_async
from .control_client import ControlSession as AsyncControlSession
from .interface import Env

# Upper bound on how long a sync call waits for its coroutine beyond the
# request's own timeout handling; prevents a wedged loop hanging the caller.
_RESULT_GRACE_S = 30.0


class _LoopThread:
    def __init__(self):
        self.loop = asyncio.new_event_loop()
        self._thread = threading.Thread(target=self._run, name="robot-env-loop", daemon=True)
        self._thread.start()

    def _run(self):
        asyncio.set_event_loop(self.loop)
        self.loop.run_forever()

    def call(self, coroutine, timeout=None):
        if threading.current_thread() is self._thread:
            coroutine.close()
            raise RuntimeError("Sync vuer_env API called from its own event loop")
        future = asyncio.run_coroutine_threadsafe(coroutine, self.loop)
        try:
            return future.result(timeout)
        except BaseException:
            # KeyboardInterrupt or a timeout: cancel the coroutine so its own
            # cleanup (stop/release) runs on the loop instead of being abandoned.
            future.cancel()
            raise

    def close(self):
        if self.loop.is_closed():
            return
        self.loop.call_soon_threadsafe(self.loop.stop)
        self._thread.join(5)
        if not self._thread.is_alive():
            self.loop.close()


def _public_coroutines(cls):
    return {
        name: member
        for name, member in inspect.getmembers(cls, inspect.iscoroutinefunction)
        if not name.startswith("_")
    }


def _mirror(async_cls):
    """Class decorator: add a blocking twin for every public coroutine method."""

    def decorate(cls):
        for name, member in _public_coroutines(async_cls).items():
            if name in cls.__dict__:
                continue

            def method(self, *args, __name=name, **kwargs):
                return self._call(getattr(self._async, __name)(*args, **kwargs))

            functools.update_wrapper(method, member)
            method.__wrapped__ = member
            setattr(cls, name, method)
        return cls

    return decorate


@_mirror(AsyncControlSession)
class ControlSession:
    """Blocking ``env.control(...)`` context; see ``vuer_env.aio`` for semantics."""

    def __init__(self, env, async_session):
        self._env, self._async = env, async_session

    def _call(self, coroutine):
        return self._env._call(coroutine)

    def __getattr__(self, name):
        return getattr(self._async, name)

    def __enter__(self):
        self._call(self._async.__aenter__())
        return self

    def __exit__(self, exc_type, exc, tb):
        return self._call(self._async.__aexit__(exc_type, exc, tb))


@_mirror(AsyncRobotEnv)
class RobotEnv(Env):
    """Blocking remote env; mirrors ``vuer_env.aio.AsyncRobotEnv``."""

    def __init__(self, async_env, loop_thread):
        self._async, self._loop = async_env, loop_thread

    def _call(self, coroutine):
        return self._loop.call(coroutine, self._async._timeout + _RESULT_GRACE_S)

    def __getattr__(self, name):
        # Plain attributes (role, session_token, buffer, ...) read through.
        return getattr(self._async, name)

    @property
    def spec(self):
        return self._async.spec

    @property
    def action_space(self):
        return self._async.action_space

    @property
    def observation_space(self):
        return self._async.observation_space

    @functools.wraps(AsyncRobotEnv.reset)
    def reset(self, *, seed=None, options=None):
        return self._call(self._async.reset(seed=seed, options=options))

    @functools.wraps(AsyncRobotEnv.step)
    def step(self, action, *, modes=None, dt=None):
        # A step can wait for its dt or its trajectories: wait as long as the request may.
        timeout = self._async._step_timeout(action, modes, dt) + _RESULT_GRACE_S
        return self._loop.call(self._async.step(action, modes=modes, dt=dt), timeout)

    @functools.wraps(AsyncRobotEnv.control)
    def control(self, **kwargs):
        return ControlSession(self, self._async.control(**kwargs))

    @functools.wraps(AsyncRobotEnv.close)
    def close(self):
        try:
            if not self._loop.loop.is_closed():
                self._call(self._async.close())
        finally:
            self._loop.close()

    def __enter__(self):
        return self

    def __exit__(self, *_):
        self.close()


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
        return registry.make(target, **_local_options(target, token, timeout, overrides))
    options = _remote_options(target, token, timeout, overrides)
    loop_thread = _LoopThread()
    try:
        async_env = loop_thread.call(_connect_async(target, **options))
    except BaseException:
        loop_thread.close()
        raise
    return RobotEnv(async_env, loop_thread)
