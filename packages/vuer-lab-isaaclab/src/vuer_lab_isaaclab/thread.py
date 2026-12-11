"""Keep every Isaac Lab call on one thread for the life of the process.

Isaac Sim's runtime (Kit) ties its internal locks to the thread that first used
it; a simulation built later on another thread crashes the process. The Vuer Env
servers build and step each session's env on a new worker thread, so there the
adapter runs the task env on its own thread instead. Rendering hangs off the
main thread, so a task that renders must start on the main thread.
"""

import threading
from collections.abc import Callable
from concurrent.futures import Future
from queue import SimpleQueue
from typing import Any

from vuer_env import Env

__all__ = ["IsaacLabEnv", "isaac_thread", "on_isaac_thread"]


class _IsaacThread:
    def __init__(self):
        self._queue: SimpleQueue = SimpleQueue()
        # A daemon thread, so it never blocks interpreter exit.
        self.thread = threading.Thread(target=self._run, name="isaaclab", daemon=True)
        self.thread.start()

    def _run(self):
        while True:
            fn, future = self._queue.get()
            if not future.set_running_or_notify_cancel():
                continue
            try:
                future.set_result(fn())
            except BaseException as error:  # noqa: BLE001 - re-raised in the caller
                future.set_exception(error)

    def call(self, fn: Callable[[], Any]) -> Any:
        if threading.current_thread() is self.thread:
            return fn()
        future: Future = Future()
        self._queue.put((fn, future))
        return future.result()


_THREAD: _IsaacThread | None = None
_LOCK = threading.Lock()


def isaac_thread() -> threading.Thread:
    """The thread that runs Isaac Lab, started on first use."""
    global _THREAD
    with _LOCK:
        if _THREAD is None:
            _THREAD = _IsaacThread()
    return _THREAD.thread


def on_isaac_thread(fn: Callable[[], Any]) -> Any:
    """Call ``fn`` on the thread that runs Isaac Lab and return its result.

    Isaac Lab runs on the thread that started it. Before it starts, a call from
    the main thread runs there, so rendering works in scripts and training.
    A call from another thread starts a dedicated Isaac Lab thread, as in a
    server session. Once Isaac Lab runs on the main thread, calls from other
    threads raise an error, because they cannot reach it.
    """
    from .runtime import IsaacLabRuntime

    here, owner = threading.current_thread(), IsaacLabRuntime.owner()
    if owner is here or (owner is None and here is threading.main_thread()):
        return fn()
    if owner is None or (_THREAD is not None and owner is _THREAD.thread):
        isaac_thread()
        return _THREAD.call(fn)
    raise RuntimeError(
        f"Isaac Lab runs on thread {owner.name!r} and cannot be used from {here.name!r}"
    )


class IsaacLabEnv(Env):
    """Build a task env with ``factory`` and run all its calls on the Isaac Lab thread.

    Task terms run inside ``reset`` and ``step``, so they run on that thread too.
    Other attributes, such as ``scene``, pass through to the wrapped env.
    """

    def __init__(self, factory: Callable[[], Env]):
        self.env = on_isaac_thread(factory)

    @property
    def unwrapped(self):
        return self.env.unwrapped

    @property
    def spec(self):
        return self.env.spec

    @property
    def action_space(self):
        return self.env.action_space

    @property
    def observation_space(self):
        return self.env.observation_space

    def reset(self, *, seed=None, options=None):
        return on_isaac_thread(lambda: self.env.reset(seed=seed, options=options))

    def step(self, action, *, modes=None, dt=None):
        return on_isaac_thread(lambda: self.env.step(action, modes=modes, dt=dt))

    def close(self):
        return on_isaac_thread(self.env.close)

    def __getattr__(self, name):
        if name == "env":
            raise AttributeError(name)
        return getattr(self.env, name)
