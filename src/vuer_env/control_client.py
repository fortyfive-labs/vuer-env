"""Client-side control session: acquire, stream targets, keep the lease, release.

All safety checks run in the robot server's SDK worker. This session only
keeps the lease alive between commands and releases control on exit. The lease
length is a launch parameter of the server (``--idle-timeout-s``); the session
reads it from ``control_status``.
"""

from __future__ import annotations

import asyncio
import time

# Send a keepalive this many times per lease.
KEEPALIVES_PER_LEASE = 5


class ControlSession:
    """``keepalive_s=None`` sends keepalives at 1/5 of the server lease."""

    def __init__(self, env, *, keepalive_s: float | None = None, yielding: bool = False):
        self.env, self.keepalive_s, self.yielding = env, keepalive_s, yielding
        self.idle_timeout_s: float | None = None
        self._task: asyncio.Task | None = None
        self._last = 0.0
        self.error: BaseException | None = None

    async def __aenter__(self):
        if self.yielding:
            status = await self.env.control_acquire(yielding=True)
        else:
            status = await self.env.control_acquire()
        lease = (status or {}).get("idle_timeout_s")
        if isinstance(lease, (int, float)) and lease > 0:
            self.idle_timeout_s = float(lease)
        if self.keepalive_s is None:
            self.keepalive_s = (self.idle_timeout_s or 0.5) / KEEPALIVES_PER_LEASE
        self._last = time.monotonic()
        self._done = asyncio.Event()
        self._task = asyncio.create_task(self._keepalive())
        return self

    async def __aexit__(self, exc_type, exc, tb):
        if self._task is not None:
            # Do not cancel a keepalive in flight: a cancelled request closes the connection.
            self._done.set()
            await asyncio.gather(self._task, return_exceptions=True)
            self._task = None
        await self.env.control_release()

    async def _keepalive(self):
        try:
            while not self._done.is_set():
                try:
                    await asyncio.wait_for(self._done.wait(), self.keepalive_s)
                    return
                except asyncio.TimeoutError:
                    pass
                if time.monotonic() - self._last >= self.keepalive_s:
                    await self.env.control_keepalive()
                    self._last = time.monotonic()
        except asyncio.CancelledError:
            raise
        except Exception as error:  # a latched stop or a lost connection ends the keepalive
            self.error = error

    @property
    def preempted(self) -> bool:
        """True when a yielding session lost control to another viewer."""
        return (
            self.yielding and self.error is not None and "Acquire control first" in str(self.error)
        )

    def _check(self):
        if self.error is not None:
            raise RuntimeError("Control session ended; release and acquire again") from self.error

    async def step(self, action, *, modes=None, dt=None):
        """``env.step`` inside this session: the same result; it also counts as a keepalive."""
        self._check()
        try:
            result = await self.env.step(action, modes=modes, dt=dt)
        except Exception as error:
            if "Acquire control first" in str(error) or "latched" in str(error):
                self.error = error
            raise
        self._last = time.monotonic()
        return result

    async def command(self, targets=None, chassis=None) -> dict:
        """Deprecated: use ``step``. Stream joint targets and a chassis velocity ``[vx, vy, wz]``.

        Parts that are not given keep their last target. The chassis velocity is
        zero when ``chassis`` is omitted. The worker clamps targets to the joint
        limits and reports clamped parts in the result.
        """
        self._check()
        try:
            result = await self.env.control_command(targets=targets, chassis=chassis)
        except Exception as error:
            self.error = error
            raise
        self._last = time.monotonic()
        return result

    async def stop(self) -> dict:
        """Latch a software stop. Release and acquire again to continue."""
        return await self.env.control_stop()

    async def status(self) -> dict:
        return await self.env.control_status()
