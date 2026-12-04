"""Lower-rate envs over a fast base env: one wrapper for every robot.

The base env of each robot steps at its own fast rate (250 Hz for the S1 and the
Rizon 4s). ``FixedRate(env, rate_hz=30)`` is an env that steps at 30 Hz: each
outer ``step`` holds the action for the inner ticks that fall in 1/30 s, then
returns the last observation. The number of inner ticks per step comes from exact
fractions, so the mean rate is exact even when the rates do not divide (250 / 30
gives 8, 8, 9, 8, 8, 9, ... ticks). ``info["ticks"]`` gives the count for the step.

When the inner ``step`` takes ``dt``, the wrapper makes one inner call with
``dt = ticks / inner_rate``: the inner env runs the ticks (on the server, for a
remote env). Otherwise it calls the inner ``step`` once per tick. ``step(...,
dt=x)`` on the wrapper passes ``dt`` through and does not use the schedule.

The wrapper needs only ``spec.rate_hz`` of the inner env, so it works over any
robot, in the sim and on the robot, local or remote.
"""

from __future__ import annotations

import inspect
from fractions import Fraction
from typing import Any

from .adapters import AsyncFromSync, SyncFromAsync
from .interface import EnvSpec
from .wrappers import AsyncWrapper, Wrapper


def _fraction(rate_hz: float) -> Fraction:
    return Fraction(rate_hz).limit_denominator(1_000_000)


class _RateLogic:
    """Tick scheduling shared by the sync and async wrappers."""

    def _setup_rate(self, rate_hz: float) -> None:
        inner = getattr(getattr(self.env, "spec", None), "rate_hz", None)
        if not inner or inner <= 0:
            raise ValueError("The inner env must give spec.rate_hz")
        if not rate_hz or rate_hz <= 0 or rate_hz > inner:
            raise ValueError(f"rate_hz must be in (0, {inner:g}] Hz, the inner rate")
        self.rate_hz = float(rate_hz)
        self.inner_rate_hz = float(inner)
        self._ratio = _fraction(inner) / _fraction(rate_hz)  # inner ticks per outer step
        self._outer_steps = 0
        self._inner_dt = _takes_dt(self.env)

    def _reset_schedule(self) -> None:
        self._outer_steps = 0

    def next_ticks(self) -> int:
        """Inner ticks for the next outer step (floor of the running total, no drift)."""
        k = self._outer_steps
        return int(self._ratio * (k + 1)) - int(self._ratio * k)

    @property
    def spec(self) -> EnvSpec:
        inner = self.env.spec
        fields = {name: getattr(inner, name, None) for name in EnvSpec.__proto_annotations__}
        fields["rate_hz"] = self.rate_hz
        return EnvSpec(**fields)

    def level(self, inner_rate_hz):
        return {
            "env": type(self).__name__,
            "kind": "wrapper",
            "rate_hz": self.rate_hz,
            "action_space": self.action_space,
        }


def _takes_dt(env) -> bool:
    """True when ``env.step`` takes ``dt``, through pass-through wrappers and adapters."""
    while True:
        try:
            parameters = inspect.signature(env.step).parameters.values()
        except (TypeError, ValueError):
            return False
        if not any(p.name == "dt" or p.kind is p.VAR_KEYWORD for p in parameters):
            return False
        if isinstance(env, (Wrapper, AsyncWrapper)):
            env = env.env
        elif isinstance(env, (AsyncFromSync, SyncFromAsync)):
            env = env._env
        else:
            return True


def _merge(info: dict[str, Any], ticks: int) -> dict[str, Any]:
    return {**info, "ticks": info.get("ticks", ticks)}


class FixedRate(_RateLogic, Wrapper):
    """Sync env at ``rate_hz`` over a faster sync env; the action is held for each tick."""

    def __init__(self, env, rate_hz: float):
        super().__init__(env)
        self._setup_rate(rate_hz)

    def reset(self, *, seed=None, options=None):
        self._reset_schedule()
        return super().reset(seed=seed, options=options)

    def step(self, action, *, modes=None, dt=None):
        self.on_modes(modes)
        inner_action = self.action(action)
        if dt is not None or self._inner_dt:
            ticks = self.next_ticks()
            if dt is None:
                self._outer_steps += 1
            observation, total, terminated, truncated, info = self.env.step(
                inner_action, modes=modes, dt=ticks / self.inner_rate_hz if dt is None else dt
            )
        else:
            ticks, total = self.next_ticks(), 0.0
            for tick in range(ticks):
                observation, reward, terminated, truncated, info = self.env.step(
                    inner_action, modes=modes
                )
                total += float(reward)
                if terminated or truncated:
                    ticks = tick + 1
                    break
            self._outer_steps += 1
        self.on_step(observation, info)
        return self.observation(observation), total, terminated, truncated, _merge(info, ticks)


class AsyncFixedRate(_RateLogic, AsyncWrapper):
    """Async twin of ``FixedRate``."""

    def __init__(self, env, rate_hz: float):
        super().__init__(env)
        self._setup_rate(rate_hz)

    async def reset(self, *, seed=None, options=None):
        self._reset_schedule()
        return await super().reset(seed=seed, options=options)

    async def step(self, action, *, modes=None, dt=None):
        self.on_modes(modes)
        inner_action = self.action(action)
        if dt is not None or self._inner_dt:
            ticks = self.next_ticks()
            if dt is None:
                self._outer_steps += 1
            observation, total, terminated, truncated, info = await self.env.step(
                inner_action, modes=modes, dt=ticks / self.inner_rate_hz if dt is None else dt
            )
        else:
            ticks, total = self.next_ticks(), 0.0
            for tick in range(ticks):
                observation, reward, terminated, truncated, info = await self.env.step(
                    inner_action, modes=modes
                )
                total += float(reward)
                if terminated or truncated:
                    ticks = tick + 1
                    break
            self._outer_steps += 1
        self.on_step(observation, info)
        return self.observation(observation), total, terminated, truncated, _merge(info, ticks)


__all__ = ["AsyncFixedRate", "FixedRate"]
