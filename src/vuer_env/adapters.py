"""Turn a sync ``Env`` into an ``AsyncEnv`` and back.

``AsyncFromSync`` runs every call of a sync env on one private worker thread.
Simulators and their GL/CUDA contexts are bound to the thread that created
them, so ``AsyncFromSync.create(factory)`` also builds the env on that thread.

``SyncFromAsync`` owns an event loop on a daemon thread and runs every
coroutine of an async env there, so background tasks of the env (readers,
keepalives) keep running while the caller blocks between calls. Build the async
env on that loop with ``SyncFromAsync.create(factory)`` when it binds to the
running loop at construction.
"""

import asyncio
import inspect
import threading
from collections.abc import Awaitable, Callable
from concurrent.futures import ThreadPoolExecutor
from typing import Any

from .interface import (
    Action,
    AsyncEnv,
    Env,
    EnvSpec,
    Info,
    Observation,
    StepResult,
    step_options,
)

__all__ = ["AsyncFromSync", "SyncFromAsync"]


class AsyncFromSync(AsyncEnv):
    """Async view of a sync env; all calls run on one worker thread."""

    def __init__(self, env: Env, *, executor: ThreadPoolExecutor | None = None):
        self._env = env
        self._executor = executor or _worker()
        self._closed = False

    @classmethod
    async def create(cls, factory: Callable[[], Env]) -> "AsyncFromSync":
        """Build the env with ``factory()`` on the worker thread, then wrap it."""
        executor = _worker()
        try:
            env = await asyncio.get_running_loop().run_in_executor(executor, factory)
        except BaseException:
            executor.shutdown(wait=False)
            raise
        return cls(env, executor=executor)

    async def _run(self, function, *args, **kwargs):
        if self._closed:
            raise RuntimeError("Environment is closed")
        return await asyncio.get_running_loop().run_in_executor(
            self._executor, lambda: function(*args, **kwargs)
        )

    @property
    def env(self) -> Env:
        """The wrapped sync env."""
        return self._env

    @property
    def unwrapped(self) -> Env:
        return self._env.unwrapped

    @property
    def spec(self) -> EnvSpec:
        return self._env.spec

    @property
    def action_space(self) -> Any:
        return self._env.action_space

    @property
    def observation_space(self) -> Any:
        return self._env.observation_space

    async def reset(
        self, *, seed: int | None = None, options: dict[str, Any] | None = None
    ) -> tuple[Observation, Info]:
        return await self._run(self._env.reset, seed=seed, options=options)

    async def step(
        self, action: Action, *, modes: dict[str, str] | None = None, dt: float | None = None
    ) -> StepResult:
        return await self._run(self._env.step, action, **step_options(modes, dt))

    async def call(self, name: str, *args, **kwargs) -> Any:
        """Run any other method of the sync env (for example ``render``) on the worker thread."""
        return await self._run(getattr(self._env, name), *args, **kwargs)

    async def close(self) -> None:
        if self._closed:
            return
        try:
            await self._run(self._env.close)
        finally:
            self._closed = True
            self._executor.shutdown(wait=True)


class SyncFromAsync(Env):
    """Blocking view of an async env; all coroutines run on a private event loop thread."""

    def __init__(self, env: AsyncEnv, *, timeout: float | None = None, _loop=None):
        self._env = env
        self._loop = _loop or _LoopThread()
        self._timeout = timeout

    @classmethod
    def create(
        cls,
        factory: Callable[[], AsyncEnv | Awaitable[AsyncEnv]],
        *,
        timeout: float | None = None,
    ) -> "SyncFromAsync":
        """Build the async env on the private loop, then wrap it.

        ``factory`` returns an ``AsyncEnv`` or an awaitable of one (for example
        ``lambda: vuer_env.aio.make(url, token=token)``).
        """
        loop = _LoopThread()

        async def build():
            env = factory()
            return await env if inspect.isawaitable(env) else env

        try:
            env = loop.call(build(), timeout)
        except BaseException:
            loop.close()
            raise
        return cls(env, timeout=timeout, _loop=loop)

    def _call(self, coroutine):
        return self._loop.call(coroutine, self._timeout)

    @property
    def env(self) -> AsyncEnv:
        """The wrapped async env."""
        return self._env

    @property
    def unwrapped(self) -> AsyncEnv:
        return self._env.unwrapped

    @property
    def spec(self) -> EnvSpec:
        return self._env.spec

    @property
    def action_space(self) -> Any:
        return self._env.action_space

    @property
    def observation_space(self) -> Any:
        return self._env.observation_space

    def reset(
        self, *, seed: int | None = None, options: dict[str, Any] | None = None
    ) -> tuple[Observation, Info]:
        return self._call(self._env.reset(seed=seed, options=options))

    def step(
        self, action: Action, *, modes: dict[str, str] | None = None, dt: float | None = None
    ) -> StepResult:
        return self._call(self._env.step(action, **step_options(modes, dt)))

    def call(self, name: str, *args, **kwargs) -> Any:
        """Run any other coroutine method of the async env and wait for its result."""
        return self._call(getattr(self._env, name)(*args, **kwargs))

    def close(self) -> None:
        if self._loop.loop.is_closed():
            return
        try:
            self._call(self._env.close())
        finally:
            self._loop.close()


def _worker() -> ThreadPoolExecutor:
    return ThreadPoolExecutor(max_workers=1, thread_name_prefix="vuer-env-worker")


class _LoopThread:
    """One asyncio event loop running forever on a daemon thread."""

    def __init__(self):
        self.loop = asyncio.new_event_loop()
        self._thread = threading.Thread(target=self._run, name="vuer-env-loop", daemon=True)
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
            # KeyboardInterrupt or a timeout: cancel so the coroutine's own cleanup runs.
            future.cancel()
            raise

    def close(self):
        if self.loop.is_closed():
            return
        self.loop.call_soon_threadsafe(self.loop.stop)
        self._thread.join(5)
        if not self._thread.is_alive():
            self.loop.close()
