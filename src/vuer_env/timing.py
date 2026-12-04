"""Fixed-rate loop timing that accounts for inference time (the default of ``step``).

The loop keeps absolute deadlines ``start + k * period``. Each ``sleep()`` waits
only for the rest of the current period, so the time a policy spends on
inference is part of the period, and drift does not accumulate. When a
period is overrun, the missed ticks are skipped (no burst of catch-up steps)
and counted in ``Tick.late_ticks``.

``Rate`` is the blocking version and ``AsyncRate`` the asyncio version; they
share the same arithmetic and the same ``Tick`` result.
"""

from __future__ import annotations

import asyncio
import math
import time
from collections.abc import Callable
from dataclasses import dataclass


@dataclass(frozen=True)
class Tick:
    """Result of one ``sleep()``."""

    index: int  # number of the tick that starts now (skipped ticks included)
    late_ticks: int  # ticks skipped because the work overran its period
    slack_s: float  # time left in the period when sleep() was called; negative when late
    deadline_s: float  # clock time of the tick that starts now


class _Schedule:
    def __init__(self, hz: float, clock: Callable[[], float]):
        if not (math.isfinite(hz) and hz > 0):
            raise ValueError("hz must be a positive finite number")
        self.period = 1.0 / hz
        self.clock = clock
        self.reset()

    def reset(self) -> None:
        """Start a new schedule: the first deadline is one period from now."""
        self._index = 0
        self._deadline = self.clock() + self.period

    def plan(self) -> tuple[float, Tick]:
        """Return (seconds to wait, tick) and advance to the next deadline."""
        now = self.clock()
        slack = self._deadline - now
        late = 0
        if slack < 0:
            late = int(-slack // self.period) + 1  # deadlines already passed, this one included
            self._deadline += late * self.period
            self._index += late
        tick = Tick(self._index + 1, late, slack, self._deadline)
        wait = max(0.0, self._deadline - now)
        self._index += 1
        self._deadline += self.period
        return wait, tick


class Rate:
    """Blocking fixed-rate timer. Call ``sleep()`` once per loop iteration."""

    def __init__(
        self,
        hz: float,
        *,
        clock: Callable[[], float] = time.monotonic,
        sleep: Callable[[float], None] = time.sleep,
    ):
        self._schedule = _Schedule(hz, clock)
        self._sleep = sleep

    @property
    def period(self) -> float:
        return self._schedule.period

    @property
    def clock(self) -> Callable[[], float]:
        """The clock of the schedule (``time.monotonic``, or a sim clock)."""
        return self._schedule.clock

    def reset(self) -> None:
        self._schedule.reset()

    def sleep(self) -> Tick:
        wait, tick = self._schedule.plan()
        if wait > 0:
            self._sleep(wait)
        return tick


class AsyncRate:
    """Asyncio fixed-rate timer. ``await rate.sleep()`` once per loop iteration."""

    def __init__(self, hz: float, *, clock: Callable[[], float] = time.monotonic, sleep=None):
        self._schedule = _Schedule(hz, clock)
        self._sleep = sleep or asyncio.sleep

    @property
    def period(self) -> float:
        return self._schedule.period

    def reset(self) -> None:
        self._schedule.reset()

    async def sleep(self) -> Tick:
        wait, tick = self._schedule.plan()
        if wait > 0:
            await self._sleep(wait)
        return tick
