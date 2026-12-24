"""``ControllerEnv``: one level of a hierarchical env.

A controller env contains an inner env. Its action space is a high-level
command space; on every inner tick ``control`` turns the current command and
the newest inner observation into one inner action. The outer env is a complete
env (``reset``, ``step``, ``close``, spaces), so a policy can drive any level and
each level can be tested alone.

``ControllerEnv`` runs over any sync ``Env``; ``AsyncControllerEnv`` is its twin
over any ``AsyncEnv`` (for example the remote client). The control logic is
written once; only the calls to the inner env differ. The hooks are sync in
both classes and must not block on I/O.

One inner tick is ``tick()``: apply the command timeout, call ``control`` and
step the inner env once. Execution modes:

* ``"lockstep"`` (implemented; simulator): each outer ``step`` stores the
  command and then calls ``tick()`` exactly ``inner_rate / outer_rate`` times,
  deterministically.
* ``"free_running"`` (robot; not implemented yet): a loop on the inner clock
  calls ``tick()``, and ``step`` only stores the command (``_accept_command``)
  and returns the newest observation.

Hooks for subclasses: ``action_space`` (the command space), ``control``
(required), ``on_command`` (once per outer step, e.g. policy inference),
``observe``, ``on_reset``, ``initial_command`` and ``safe_command``.
``command_timeout_s`` is in seconds of env time. The level counts inner ticks
since the last non-empty command (one tick is ``1 / inner_rate_hz`` of env time);
then ``safe_command`` replaces the command. In lockstep it fires only when the
caller sends empty commands for longer than the timeout.

``step(action, dt=x)`` runs the inner ticks in ``x`` seconds of env time instead
of one outer period. The remainder carries to the next step, so the mean rate is
exact. ``info["ticks"]`` gives the inner ticks of the step.

Controllers are ``Layer`` objects (``vuer_env.wrappers``): ``env`` is the inner
env, and ``unwrapped``, ``layers`` and ``levels`` walk through wrappers and
controllers alike.
"""

from __future__ import annotations

import math
from abc import abstractmethod
from collections.abc import Mapping
from copy import deepcopy
from dataclasses import dataclass, field
from typing import Any, Literal

from .interface import AsyncEnv, Env, EnvSpec
from .spaces import Space
from .wrappers import Layer, check_async_env, check_sync_env

Execution = Literal["lockstep", "free_running"]


@dataclass
class ControlWindow:
    """What happened at the inner level during one outer step."""

    observations: list[dict[str, Any]] = field(default_factory=list)  # after each inner step
    actions: list[dict[str, Any]] = field(default_factory=list)  # sent at each inner step
    infos: list[dict[str, Any]] = field(default_factory=list)

    @property
    def inner_steps(self) -> int:
        return len(self.actions)


@dataclass(frozen=True)
class InnerTick:
    """The result of one ``tick()``: the inner action and the inner step result."""

    action: dict[str, Any]
    observation: dict[str, Any]
    reward: float
    terminated: bool
    truncated: bool
    info: dict[str, Any]


class _ControllerLogic(Layer):
    """Everything of a controller level except the calls to the inner env."""

    def __init__(
        self,
        inner,
        *,
        rate_hz: float = 50.0,
        inner_rate_hz: float | None = None,
        command_timeout_s: float | None = 0.2,
        execution: Execution = "lockstep",
    ):
        if execution != "lockstep":
            raise NotImplementedError(f"execution={execution!r}: only 'lockstep' is implemented")
        inner_rate = inner_rate_hz if inner_rate_hz is not None else _spec_rate(inner)
        ratio = inner_rate / rate_hz
        if ratio < 1 or not math.isclose(ratio, round(ratio), rel_tol=0, abs_tol=1e-9):
            raise ValueError(
                f"inner rate {inner_rate:g} Hz must be an integer multiple of the outer "
                f"rate {rate_hz:g} Hz"
            )
        self.inner = inner
        self.rate_hz = float(rate_hz)
        self.inner_rate_hz = float(inner_rate)
        self.inner_steps = round(ratio)
        self.command_timeout_s = command_timeout_s
        # The timeout fires on the tick that starts this many ticks after the command.
        self.command_timeout_ticks = (
            None
            if command_timeout_s is None
            else max(1, math.ceil(command_timeout_s * self.inner_rate_hz - 1e-9))
        )
        self.execution = execution
        self._command: dict[str, Any] | None = None
        self._inner_obs: dict[str, Any] | None = None
        self._ticks_since_command = 0
        self._carry_s = 0.0
        self.outer_step_count = 0
        self.inner_step_count = 0

    # ------------------------------------------------------------------ hooks

    @property
    @abstractmethod
    def action_space(self) -> Space:
        """The command space of this level."""

    @abstractmethod
    def control(self, command: dict[str, Any], inner_obs: dict[str, Any]) -> dict[str, Any]:
        """Called once per inner tick. Return one inner action. Must not block on I/O."""

    def on_command(self, command: dict[str, Any], inner_obs: dict[str, Any]) -> None:
        """Called once per outer step with the new command, before the inner ticks."""

    def on_reset(self, inner_obs: dict[str, Any], info: dict[str, Any]) -> None:
        """Reset controller state (policy history, filters) after the inner reset."""

    def initial_command(self, inner_obs: dict[str, Any]) -> dict[str, Any]:
        """The command in force after reset and for parts a command omits."""
        return {}

    def safe_command(self, inner_obs: dict[str, Any]) -> dict[str, Any] | None:
        """Command used after ``command_timeout_s`` without a new one; None holds the last."""
        return None

    def observe(self, inner_obs: dict[str, Any], window: ControlWindow) -> dict[str, Any]:
        """Build the outer observation once per outer step (default: the inner one)."""
        return inner_obs

    @property
    def observation_space(self) -> Any:
        return self.inner.observation_space

    # ------------------------------------------------------------- properties

    @property
    def env(self):
        """The inner env (same as ``inner``); the common name of every layer."""
        return self.inner

    @property
    def spec(self) -> EnvSpec:
        """The inner spec, with this level's rate."""
        inner = getattr(self.inner, "spec", None)
        fields = {name: getattr(inner, name, None) for name in EnvSpec.__proto_annotations__}
        fields["rate_hz"] = self.rate_hz
        return EnvSpec(**fields)

    def level(self, inner_rate_hz):
        return {
            "env": type(self).__name__,
            "kind": "controller",
            "rate_hz": self.rate_hz,
            "action_space": self.action_space,
        }

    def _inner_rate(self) -> float:
        return self.inner_rate_hz

    @property
    def command(self) -> dict[str, Any] | None:
        """The command currently in force (after merging omitted parts)."""
        return self._command

    @property
    def ticks_since_command(self) -> int:
        """Inner ticks since the last non-empty command."""
        return self._ticks_since_command

    # ------------------------------------------------------------ loop pieces

    def _owned(self, value):
        # The next inner tick overwrites borrowed observation arrays. Copy the
        # window's frames, and commands that may hold a measured position.
        if getattr(self.unwrapped, "borrows_observations", False):
            return deepcopy(value)
        return value

    def _after_reset(self, inner_obs, info):
        self._inner_obs = inner_obs
        self._command = dict(self._owned(self.initial_command(inner_obs)))
        self._ticks_since_command = 0
        self._carry_s = 0.0
        self.outer_step_count = 0
        self.inner_step_count = 0
        self.on_reset(inner_obs, info)
        window = ControlWindow(observations=[self._owned(inner_obs)], infos=[info])
        return self.observe(inner_obs, window), {"levels": [info]}

    def _accept_command(self, action, modes) -> None:
        """Store a new command. This is all ``step`` does in free-running mode."""
        if self._inner_obs is None:
            raise RuntimeError("Call reset() before step()")
        if modes:
            raise NotImplementedError(f"{type(self).__name__} has a single command mode")
        if action:
            if not self.action_space.contains(action):
                raise ValueError(f"Command not in the action space: {action!r}")
            self._command = {**(self._command or {}), **self._owned(_as_dict(action))}
            self._ticks_since_command = 0

    def _ticks_for(self, dt: float | None) -> int:
        """Inner ticks of one outer step: one period, or ``dt`` seconds with carry."""
        if dt is None:
            return self.inner_steps
        if not dt >= 0:
            raise ValueError(f"dt must be >= 0 seconds, not {dt!r}")
        total = self._carry_s + float(dt)
        ticks = math.floor(total * self.inner_rate_hz + 1e-9)
        self._carry_s = max(0.0, total - ticks / self.inner_rate_hz)
        return ticks

    def _begin_tick(self) -> dict[str, Any]:
        """Apply the command timeout and return the inner action of this tick."""
        if (
            self.command_timeout_ticks is not None
            and self._ticks_since_command >= self.command_timeout_ticks
        ):
            safe = self.safe_command(self._inner_obs)
            if safe is not None:
                self._command = {**self._command, **self._owned(safe)}
        return self.control(self._command, self._inner_obs)

    def _end_tick(self, inner_action, result) -> InnerTick:
        inner_obs, reward, terminated, truncated, info = result
        self._inner_obs = inner_obs
        self.inner_step_count += 1
        self._ticks_since_command += 1
        return InnerTick(inner_action, inner_obs, reward, terminated, truncated, info)

    def _record(self, window: ControlWindow, tick: InnerTick) -> bool:
        """Add one tick to the outer step; return True when the outer step must end."""
        window.actions.append(tick.action)
        window.observations.append(self._owned(tick.observation))
        window.infos.append(tick.info)
        return tick.terminated or tick.truncated

    def _finish_step(self, window: ControlWindow, reward: float, last: InnerTick | None):
        self.outer_step_count += 1
        terminated = last.terminated if last else False
        truncated = last.truncated if last else False
        info = last.info if last else {}
        out_info = {
            "levels": [info, {"inner_steps": window.inner_steps}],
            "inner_steps": window.inner_steps,
            "ticks": window.inner_steps,
        }
        if "reason" in info:
            out_info["reason"] = info["reason"]
        return self.observe(self._inner_obs, window), reward, terminated, truncated, out_info


class ControllerEnv(_ControllerLogic, Env):
    """Base class of a controller level over a sync inner ``Env``."""

    def __init__(self, inner: Env, **options: Any):
        check_sync_env(inner, type(self).__name__)
        super().__init__(inner, **options)

    def reset(self, *, seed=None, options=None):
        inner_obs, info = self.inner.reset(seed=seed, options=options)
        return self._after_reset(inner_obs, info)

    def tick(self) -> InnerTick:
        """Run one inner tick: command timeout, ``control``, one inner ``step``."""
        inner_action = self._begin_tick()
        return self._end_tick(inner_action, self.inner.step(inner_action))

    def step(self, action, *, modes=None, dt=None):
        self._accept_command(action, modes)
        ticks = self._ticks_for(dt)
        self.on_command(self._command, self._inner_obs)
        window, reward, last = ControlWindow(), 0.0, None
        for _ in range(ticks):
            last = self.tick()
            reward += float(last.reward)
            if self._record(window, last):
                break
        return self._finish_step(window, reward, last)

    def close(self) -> None:
        self.inner.close()


class AsyncControllerEnv(_ControllerLogic, AsyncEnv):
    """Async twin of ``ControllerEnv``: the inner env is an ``AsyncEnv``; hooks stay sync."""

    def __init__(self, inner: AsyncEnv, **options: Any):
        check_async_env(inner, type(self).__name__)
        super().__init__(inner, **options)

    async def reset(self, *, seed=None, options=None):
        inner_obs, info = await self.inner.reset(seed=seed, options=options)
        return self._after_reset(inner_obs, info)

    async def tick(self) -> InnerTick:
        """Run one inner tick: command timeout, ``control``, one inner ``step``."""
        inner_action = self._begin_tick()
        return self._end_tick(inner_action, await self.inner.step(inner_action))

    async def step(self, action, *, modes=None, dt=None):
        self._accept_command(action, modes)
        ticks = self._ticks_for(dt)
        self.on_command(self._command, self._inner_obs)
        window, reward, last = ControlWindow(), 0.0, None
        for _ in range(ticks):
            last = await self.tick()
            reward += float(last.reward)
            if self._record(window, last):
                break
        return self._finish_step(window, reward, last)

    async def close(self) -> None:
        await self.inner.close()


def _spec_rate(inner) -> float:
    spec = getattr(inner, "spec", None)
    rate = getattr(spec, "rate_hz", None)
    if rate is None:
        raise ValueError("Pass inner_rate_hz: the inner env does not report spec.rate_hz")
    return float(rate)


def _as_dict(action: Mapping[str, Any]) -> dict[str, Any]:
    return {key: value for key, value in action.items()}


__all__ = ["AsyncControllerEnv", "ControlWindow", "ControllerEnv", "Execution", "InnerTick"]
