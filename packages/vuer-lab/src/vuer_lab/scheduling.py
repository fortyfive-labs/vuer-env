"""Nonblocking, cycle-based dispatch for fixed-step simulations with absolute targets."""

from collections.abc import Mapping
from copy import deepcopy
from dataclasses import dataclass, field
from itertools import combinations
from math import gcd
from types import MappingProxyType
from typing import Any

import numpy as np
from vuer_env.spaces import Box, JointSpace, from_wire


def _valid_target(space, value):
    array = np.asarray(value)
    return (
        array.dtype.kind in "iuf" and np.isfinite(array).all() and space.contains(value)
    )


@dataclass(frozen=True)
class Schedule:
    """Request a target on cycles phase, phase + period, ... starting at zero."""

    period: int
    phase: int = 0

    def __post_init__(self):
        if (
            type(self.period) is not int
            or type(self.phase) is not int
            or not 0 <= self.phase < self.period
        ):
            raise ValueError("Use integer cycles with 0 <= phase < period")

    def due(self, cycle):
        return cycle % self.period == self.phase


@dataclass(frozen=True, eq=False)
class Request:
    """A local handle. Send only the copied observation to the worker."""

    robot: str
    cycle: int
    observation: Any


@dataclass(frozen=True)
class Tick:
    """The result of one world step. Reward and info are for the host's scoring."""

    cycle: int
    status: dict[str, str]
    terminated: bool
    truncated: bool
    reward: Any = 0.0
    info: Mapping[str, Any] = field(default_factory=dict)


class MissedDeadline(TimeoutError):
    def __init__(self, cycle, robots):
        self.cycle = cycle
        self.robots = frozenset(robots)
        super().__init__(f"Missing targets at cycle {cycle}: {sorted(robots)}")


class ScheduledWorld:
    """One host-owned simulation clock. The host calls step at its chosen cutoff.

    All calls must run serially on the owner thread. Submit results as workers
    finish. Targets must be safe to repeat for a fixed simulation interval.
    """

    def __init__(
        self, env, *, schedules, initial_actions, fallback_actions=None, sync_groups=()
    ):
        if (
            getattr(getattr(env, "spec", None), "backend", None) == "robot"
            or getattr(env, "backend_kind", None) == "robot"
        ):
            raise ValueError("ScheduledWorld supports simulation only")
        self._env = env
        self._spaces = getattr(env.action_space, "spaces", None)
        self._schedules = dict(schedules)
        if (
            not isinstance(self._spaces, Mapping)
            or not self._schedules
            or self._schedules.keys() != self._spaces.keys()
            or not all(isinstance(s, Schedule) for s in self._schedules.values())
        ):
            raise ValueError("Supply one Schedule per Dict action channel")
        actions = getattr(getattr(env, "spec", None), "actions", None)
        modes = actions.parts() if actions is not None else {}
        for key, space in self._spaces.items():
            # Goals and deltas can share the exact same shape and bounds as
            # position targets. A plain Box needs an explicit control mode.
            mode = modes.get(key)
            if modes and mode != "joint_position":
                raise ValueError(f"Expected joint_position mode for {key}")
            if isinstance(space, JointSpace):
                supported = space.quantity == "position"
            else:
                supported = isinstance(space, Box) and mode == "joint_position"
            if not supported:
                raise ValueError("Use repeatable absolute position targets")
        self._initial = deepcopy(dict(initial_actions))
        if (
            self._initial.keys() != self._spaces.keys()
            or not all(
                _valid_target(self._spaces[key], target)
                for key, target in self._initial.items()
            )
            or not env.action_space.contains(self._initial)
        ):
            raise ValueError("Supply a valid initial action for every robot")
        self._fallback = deepcopy(dict(fallback_actions or {}))
        for key, target in self._fallback.items():
            if key not in self._spaces or not _valid_target(self._spaces[key], target):
                raise ValueError(f"Invalid fallback action for {key}")

        self._groups = [frozenset(group) for group in sync_groups]
        for group in self._groups:
            if len(group) < 2 or not group <= self._spaces.keys():
                raise ValueError("A sync group must name at least two known robots")
            # Two periodic schedules intersect iff their phase difference
            # is divisible by the greatest common divisor of their periods.
            for a, b in combinations((self._schedules[key] for key in group), 2):
                if (a.phase - b.phase) % gcd(a.period, b.period):
                    raise ValueError("Sync group has no common release cycle")
        self._cycle = 0
        self._close_cycle()

    @property
    def cycle(self) -> int:
        return self._cycle

    @property
    def due(self) -> Mapping[str, Request]:
        return MappingProxyType(self._requests)

    def _close_cycle(self):
        self._active = False
        self._requests = {}
        self._pending = {}

    def _open_cycle(self, obs):
        keys = [
            key for key, schedule in self._schedules.items() if schedule.due(self.cycle)
        ]
        if keys and (not isinstance(obs, Mapping) or not set(keys) <= obs.keys()):
            raise ValueError("Missing observation for a scheduled robot")
        self._requests = {
            key: Request(key, self.cycle, deepcopy(obs[key])) for key in keys
        }
        self._active = True

    def reset(self, *, seed=None):
        self._close_cycle()
        self._cycle = 0
        self._held = deepcopy(self._initial)
        observation, _ = self._env.reset(seed=seed)
        self._open_cycle(observation)

    def submit(self, request: Request, action) -> bool:
        """Accept the first valid reply, ignoring stale, foreign and duplicate replies."""
        key = request.robot
        if self._requests.get(key) is not request or key in self._pending:
            return False
        if not _valid_target(self._spaces[key], action):
            raise ValueError(f"Invalid target for {key}")
        self._pending[key] = deepcopy(action)
        return True

    def step(self) -> Tick:
        """Commit one complete action immediately, or abort before advancing physics."""
        if not self._active:
            raise RuntimeError("Reset the simulation before stepping")
        requests, pending = self._requests, self._pending
        self._close_cycle()
        missing = requests.keys() - pending.keys()
        required = missing - self._fallback.keys()
        for group in self._groups:
            if group <= requests.keys():
                required.update(group & missing)
        if required:
            raise MissedDeadline(self.cycle, required)

        targets = self._held.copy()
        status = dict.fromkeys(targets, "scheduled_hold")
        for key, action in pending.items():
            targets[key] = action
            status[key] = "applied"
        for key in missing:
            targets[key] = self._fallback[key]
            status[key] = "missed_deadline"
        if not self._env.action_space.contains(targets):
            raise ValueError("Invalid combined targets")
        # Local environments receive the same arrays that a remote server builds.
        action = from_wire(deepcopy(targets), self._env.action_space)
        obs, reward, terminated, truncated, info = self._env.step(action)
        tick = Tick(
            self.cycle, status, bool(terminated), bool(truncated), reward, deepcopy(info)
        )
        self._held = targets
        self._cycle += 1
        if not (terminated or truncated):
            self._open_cycle(obs)
        return tick
