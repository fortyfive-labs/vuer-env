"""``OptionEnv``: high-level actions of variable length (options).

One ``step`` sends one option, or a list of options for different body groups
(composition). Each option runs on the 250 Hz ticks of the inner env and ends
at the first of these conditions (checked after each tick, in this order):

1. ``done`` / ``reached`` / ``unreachable``: the option is complete, or its
   Cartesian goal has no solution (see the kinds below);
2. an event of ``until``: ``contact``, ``force``, ``reached``;
3. ``limit``: ``max_steps`` high-level periods or ``max_s`` seconds of env time;
4. ``truncated``: the episode time limit of the inner env.

A new option on a group that a running option uses ends the running option
with ``replaced``.

**Body groups.** ``base`` (the chassis), ``head``, ``torso``, ``arm_left``,
``arm_right`` (the joint parts of the env). Each option uses some groups; the
options of one step must use different groups. Options on other groups
continue between steps.

Option kinds (``action["kind"]``):

* ``joint_target``: absolute joint targets per part (+ optional ``chassis``
  base velocity). Done when every joint is within ``tolerance`` (rad) of its
  target and slower than ``settle_velocity`` (rad/s). Groups: the named parts
  (+ ``base`` with ``chassis``).
* ``joint_trajectory``: ``{"t": [s...], "q": {part: [[...], ...]}}`` (cubic, as
  ``vuer_env.executor.CubicTrajectory``); parts not in ``q`` hold. Done when the
  trajectory is at its end and the setpoints are at the last knot.
* ``base_velocity``: ``chassis`` = ``[vx, vy, wz]`` in ``base_link``. Never done;
  only an event or the limit ends it.
* ``base_waypoints``: ``waypoints`` = ``[[x, y, yaw], ...]`` (or
  ``{"pose", "mode", "goal_tolerance", "yaw_tolerance", "stop"}`` per waypoint)
  in ``frame="odom"``; ``mode`` = ``holonomic`` | ``heading`` (as studio
  navigation); ``stop=False`` passes through a waypoint. The controller is
  ``vuer_env.base_route.GoToPose`` (the studio fallback controller) on the
  odometry pose. Ends with ``reached`` after the last waypoint.
  ``info["options"]["base"]["waypoint"]`` is the current waypoint index.
* ``base_goto``: ``goal`` = ``[x, y, yaw]``: a ``base_waypoints`` of one waypoint
  (the same code). Both stop on a contact of the chassis with any body by
  default (``until={"contact": [["chassis_base", "*"]]}``) when the env has a
  probe. There is no obstacle avoidance (that is the LiDAR navigation).
* ``head_look_at``: ``target`` = ``[x, y, z]`` in ``frame`` (``odom`` or
  ``base``): the head camera optical axis points at the target and follows it
  while the base moves. Ends with ``reached`` (angle < ``tolerance``) or
  ``unreachable`` (out of the head range: the head saturates at the limits).
  ``hold=True``: it never ends by itself; it keeps aiming until another head
  option (or a joint option on ``head``) replaces it, also across steps.
* ``head_goto``: ``quaternion`` = ``[qx, qy, qz, qw]`` of the optical frame in
  ``frame``. The 2-DoF head aligns the optical axis; ``residual_rad`` in the
  status is the rotation that it cannot make.
* ``ee_goto``: ``arm_left`` / ``arm_right`` = a pose ``[x, y, z, qx, qy, qz, qw]``
  (or ``[x, y, z]``, position only) of the tool site in ``frame``.
  ``position_tolerance`` (m), ``orientation_tolerance`` (rad), ``duration`` (s)
  or ``speed`` (m/s); ``allow=["torso"]`` lets the IK move the torso.
* ``ee_waypoints``: per arm a list of poses or ``{"pose", "position_tolerance",
  "orientation_tolerance", "duration", "speed", "stop"}``. Ends with
  ``reached`` after the last waypoint of each arm, or ``unreachable``.

The Cartesian kinds (``base_*`` except ``base_velocity``, ``head_*``, ``ee_*``)
call the ``controller`` (``vuer_env.cartesian.CartesianController``) once per
high-level period. The controller gives a chunk of joint knots and base
velocities; the env runs it as a cubic path from the current setpoints, then
plans again. The default controller (``BaseRouteController``) does only the
base kinds; ``rigs.sim.highlevel.make_option_env(controller="ik")`` gives the
S1 IK controller.

An action without ``kind`` is a v1 action: ``joint_target`` with ``max_steps=1``
and ``stop_when_done=False`` (exactly one 50 Hz period); it uses the ``base``
group, and an omitted chassis keeps its last velocity.

The joint setpoints move toward the targets by at most ``max_velocity * tick_s``
per tick (as ``JointTargetEnv``), so the executor of the inner env accepts every
setpoint. A group without a running option holds: the setpoints stay, the base
velocity is zero.

``return_on``: ``"option"`` (default; also ``"any"``) returns when an option of
the step ends; ``"all"`` when all options end; ``"ticks"`` after ``ticks`` inner
ticks (default one period) whether the options ended or not. Options with
``hold=True`` do not count: when only they run, the step returns after one
period. In ``"ticks"`` mode a new action is read only when ``info["ready"]`` was
true (no option runs, ``hold`` options excepted); else it is ignored and the
running options continue. This is the rule of the ``VecEnv``
(``rigs.sim.warp_option_vec``).

Events need a ``probe`` that reads the simulator (``rigs.sim.option_probe``):
``contact(pairs)``, ``effort(part)``, ``body_position(name)``. ``contact`` is
simulation only until the S1 has a contact source.

``info["option"]`` = ``{"kind", "reason", "ticks", "elapsed_s"}`` of the first
option of the action; ``reason`` is ``"done"``, ``"reached"``, ``"unreachable"``,
``"event:contact"``, ``"event:force"``, ``"event:reached"``, ``"limit"``,
``"truncated"`` or ``"replaced"`` (empty while it runs). ``info["options"]``
gives the same record per group (with ``waypoint`` and ``status`` for the
Cartesian kinds).

``observer`` (optional) adds keys to the observation: ``rigs.cartesian.
CartesianObserver`` adds ``ee`` and ``head`` (FK poses).
"""

from __future__ import annotations

import math
from collections.abc import Mapping, Sequence
from dataclasses import dataclass, field
from typing import Any, Protocol

import numpy as np

from .cartesian import (
    BaseRouteController,
    TrajectoryChunk,
    controller_groups,
    goal_groups,
    parse_base_goal,
    parse_ee_goal,
    parse_head_goal,
)
from .executor import CubicTrajectory
from .highlevel import JointTargetEnv
from .spaces import Dict

KINDS = (
    "joint_target",
    "joint_trajectory",
    "base_velocity",
    "base_goto",
    "base_waypoints",
    "head_look_at",
    "head_goto",
    "ee_goto",
    "ee_waypoints",
)
KIND_CODES = {kind: i + 1 for i, kind in enumerate(KINDS)}
JOINT_KINDS = ("joint_target", "joint_trajectory")
CARTESIAN_KINDS = (
    "base_goto",
    "base_waypoints",
    "head_look_at",
    "head_goto",
    "ee_goto",
    "ee_waypoints",
)
BASE_KINDS = ("base_goto", "base_waypoints")
# New reasons are appended: the codes of the VecEnv stay the same.
REASONS = (
    "",
    "done",
    "event:contact",
    "event:force",
    "event:reached",
    "limit",
    "truncated",
    "reached",
    "unreachable",
    "replaced",
)
REASON_CODES = {reason: i for i, reason in enumerate(REASONS)}
EVENTS = ("contact", "force", "reached", "timeout")

DEFAULT_MAX_S = 10.0
DEFAULT_TOLERANCE = 0.01  # rad
DEFAULT_SETTLE_VELOCITY = 0.05  # rad/s
DEFAULT_GOAL_TOLERANCE = 0.05  # m
DEFAULT_YAW_TOLERANCE = 0.05  # rad
# The straight base move of the VecEnv base_goto (rigs.sim.warp_option_vec); the
# single env runs base_goto with vuer_env.base_route.GoToPose.
GOTO = {"kp": 1.0, "max_speed": 0.5, "kp_yaw": 1.5, "max_yaw_rate": 0.8}  # SI units
GOTO_CONTACT = (("chassis_base", "*"),)


class Probe(Protocol):
    """What events read from the simulator (or the robot)."""

    def contact(self, pairs: Sequence[tuple[str, str]]) -> bool: ...

    def effort(self, part: str) -> np.ndarray: ...

    def body_position(self, name: str) -> np.ndarray: ...


@dataclass
class Option:
    """One parsed option; see the module docstring."""

    kind: str = "joint_target"
    targets: dict[str, np.ndarray] = field(default_factory=dict)
    chassis: np.ndarray | None = None
    goal: np.ndarray | None = None
    trajectory: dict | None = None
    cartesian: Any = None  # BaseGoal | HeadGoal | EEGoal
    contact: tuple[tuple[str, str], ...] = ()
    default_contact: bool = False  # the contact stop of the base kinds (needs a probe)
    force: dict[str, float] = field(default_factory=dict)
    reached: dict | None = None
    max_steps: int | None = None
    max_s: float | None = DEFAULT_MAX_S
    tolerance: float = DEFAULT_TOLERANCE
    settle_velocity: float = DEFAULT_SETTLE_VELOCITY
    goal_tolerance: float = DEFAULT_GOAL_TOLERANCE
    yaw_tolerance: float = DEFAULT_YAW_TOLERANCE
    stop_when_done: bool = True
    keep_base: bool = False  # v1 actions: an omitted chassis keeps its last velocity
    hold: bool = False
    groups: tuple[str, ...] = ()

    def max_ticks(self, ticks_per_step: int, tick_s: float) -> int:
        limits = [2**31 - 1]
        if self.max_steps is not None:
            limits.append(int(self.max_steps) * ticks_per_step)
        if self.max_s is not None:
            limits.append(int(math.floor(float(self.max_s) / tick_s + 1e-9)))
        return max(1, min(limits))


def parse_option(
    action: Mapping[str, Any], joint_parts: Sequence[str], base_part: str | None = "chassis"
) -> Option:
    """An ``Option`` from an action dict (a v1 action without ``kind`` too)."""
    action = dict(action or {})
    if "kind" not in action:
        option = Option(max_steps=1, max_s=None, stop_when_done=False, keep_base=True)
        option.targets = {p: np.asarray(v, float) for p, v in action.items() if p in joint_parts}
        if "chassis" in action:
            option.chassis = np.asarray(action["chassis"], float).reshape(3)
        unknown = set(action) - set(joint_parts) - {"chassis"}
        if unknown:
            raise KeyError(f"unknown action parts {sorted(unknown)}")
        option.groups = (*option.targets, "base")
        return option
    kind = action.pop("kind")
    if kind not in KINDS:
        raise ValueError(f"unknown option kind {kind!r}; one of {KINDS}")
    until = dict(action.pop("until", {}) or {})
    unknown = set(until) - set(EVENTS)
    if unknown:
        raise ValueError(f"unknown events {sorted(unknown)}; one of {EVENTS}")
    option = Option(kind=kind)
    for name in (
        "max_steps",
        "max_s",
        "tolerance",
        "settle_velocity",
        "goal_tolerance",
        "yaw_tolerance",
        "stop_when_done",
    ):
        if name in action and not (kind in CARTESIAN_KINDS and name in _CARTESIAN_FIELDS):
            setattr(option, name, action.pop(name))
    if "timeout" in until:
        timeout = float(until["timeout"])
        option.max_s = timeout if option.max_s is None else min(option.max_s, timeout)
    option.contact = tuple(tuple(pair) for pair in until.get("contact", ()))
    if kind in BASE_KINDS and "contact" not in until:
        option.contact, option.default_contact = GOTO_CONTACT, True
    option.force = {part: float(limit) for part, limit in until.get("force", {}).items()}
    if "reached" in until:
        reached = dict(until["reached"])
        option.reached = {
            "body": str(reached["body"]),
            "point": np.asarray(reached["point"], float).reshape(3),
            "distance": float(reached["distance"]),
        }
    if kind in BASE_KINDS:
        defaults = {
            "goal_tolerance": DEFAULT_GOAL_TOLERANCE,
            "yaw_tolerance": DEFAULT_YAW_TOLERANCE,
        }
        option.cartesian = parse_base_goal(kind, action, defaults)
        first = option.cartesian.waypoints[0]
        option.goal = np.array([first.x, first.y, first.yaw])
    elif kind in ("head_look_at", "head_goto"):
        option.cartesian = parse_head_goal(kind, action)
        option.hold = option.cartesian.hold
    elif kind in ("ee_goto", "ee_waypoints"):
        option.cartesian = parse_ee_goal(kind, action)
    else:
        option.targets = {
            p: np.asarray(action.pop(p), float) for p in list(action) if p in joint_parts
        }
        if "chassis" in action:
            option.chassis = np.asarray(action.pop("chassis"), float).reshape(3)
        if "trajectory" in action:
            option.trajectory = dict(action.pop("trajectory"))
    if action:
        raise KeyError(f"unknown option fields {sorted(action)}")
    if option.hold and "max_s" not in _given(option) and "timeout" not in until:
        option.max_s = None  # a hold option runs until it is replaced
    if kind == "joint_trajectory" and option.trajectory is None:
        raise ValueError('joint_trajectory needs trajectory = {"t": [...], "q": {part: ...}}')
    if kind == "base_velocity" and option.chassis is None:
        raise ValueError("base_velocity needs chassis = [vx, vy, wz]")
    option.groups = _groups(option, base_part)
    return option


_CARTESIAN_FIELDS = ("goal_tolerance", "yaw_tolerance", "tolerance", "settle_velocity")


def _given(option: Option) -> set[str]:
    return {"max_s"} if option.max_s not in (None, DEFAULT_MAX_S) else set()


def _groups(option: Option, base_part: str | None) -> tuple[str, ...]:
    if option.cartesian is not None:
        return goal_groups(option.cartesian)
    if option.kind == "base_velocity":
        return ("base",)
    parts = list(option.targets)
    if option.kind == "joint_trajectory":
        parts = list(dict(option.trajectory.get("q", {})))
    if option.chassis is not None:
        parts.append("base")
    return tuple(parts)


def parse_options(
    action, joint_parts: Sequence[str], base_part: str | None = "chassis"
) -> list[Option]:
    """The options of one step: a dict (one option) or a list of option dicts.

    The options of a list must use different body groups.
    """
    actions = list(action) if isinstance(action, (list, tuple)) else [action]
    if not actions:
        raise ValueError("an action list needs at least one option")
    options = [parse_option(a, joint_parts, base_part) for a in actions]
    used: dict[str, str] = {}
    for option in options:
        for group in option.groups:
            if group in used:
                raise ValueError(
                    f"two options of one step use the group {group!r} "
                    f"({used[group]} and {option.kind})"
                )
            used[group] = option.kind
    return options


def wrap_angle(angle):
    return (angle + math.pi) % (2 * math.pi) - math.pi


def goto_velocity(pose, goal) -> np.ndarray:
    """Base-frame velocity of the straight move of the VecEnv ``base_goto`` (``GOTO``)."""
    x, y, yaw = (float(v) for v in pose)
    dx, dy = float(goal[0]) - x, float(goal[1]) - y
    vx, vy = GOTO["kp"] * dx, GOTO["kp"] * dy
    speed = math.hypot(vx, vy)
    if speed > GOTO["max_speed"]:
        vx, vy = vx * GOTO["max_speed"] / speed, vy * GOTO["max_speed"] / speed
    wz = GOTO["kp_yaw"] * wrap_angle(float(goal[2]) - yaw)
    wz = max(-GOTO["max_yaw_rate"], min(GOTO["max_yaw_rate"], wz))
    c, s = math.cos(yaw), math.sin(yaw)
    return np.array([c * vx + s * vy, -s * vx + c * vy, wz])


def trajectory_motion(option: Option, setpoint: np.ndarray, slices: Mapping[str, slice]):
    """The ``CubicTrajectory`` of a ``joint_trajectory`` option over the full joint vector.

    Joints of parts that the option does not name hold their setpoint.
    """
    times = np.asarray(option.trajectory["t"], float).reshape(-1)
    knots = np.repeat(setpoint[None], len(times), axis=0)
    for part, values in dict(option.trajectory["q"]).items():
        if part not in slices:
            raise KeyError(f"unknown trajectory part {part!r}")
        knots[:, slices[part]] = np.asarray(values, float).reshape(len(times), -1)
    return CubicTrajectory(setpoint, times, knots)


@dataclass
class _Slot:
    """One running (or ended) option."""

    option: Option
    active: bool = True
    reason: str = ""
    ticks: int = 0
    max_ticks: int = 1
    targets: dict[str, np.ndarray] = field(default_factory=dict)
    motion: Any = None
    final: np.ndarray | None = None
    status: dict = field(default_factory=dict)
    ended_in_step: bool = False

    def record(self, tick_s: float) -> dict:
        record = {
            "kind": self.option.kind,
            "reason": self.reason,
            "ticks": self.ticks,
            "elapsed_s": self.ticks * tick_s,
        }
        if self.option.cartesian is not None:
            groups = controller_groups(self.option.cartesian)
            record["status"] = {g: s for g, s in self.status.items() if g in groups}
            indices = [s.get("waypoint", 0) for s in record["status"].values()]
            record["waypoint"] = indices[0] if len(indices) == 1 else indices
        return record


class OptionEnv(JointTargetEnv):
    """Options (variable-length high-level actions) over a fast joint env; see the module."""

    def __init__(
        self,
        inner,
        *,
        max_velocity: Mapping[str, Sequence[float]],
        rate_hz: float = 50.0,
        probe: Probe | None = None,
        return_on: str = "option",
        ticks: int | None = None,
        controller=None,
        observer=None,
        **options,
    ):
        super().__init__(inner, max_velocity=max_velocity, rate_hz=rate_hz, **options)
        if return_on == "any":
            return_on = "option"
        if return_on not in ("option", "all", "ticks"):
            raise ValueError("return_on is 'option', 'all' or 'ticks'")
        self.probe, self.return_on = probe, return_on
        self.controller = controller if controller is not None else BaseRouteController()
        self.observer = observer
        if observer is not None:
            spaces = dict(self._observation_space.spaces)
            spaces.update(observer.spaces())
            self._observation_space = Dict(spaces)
            self.observation_keys = tuple(self._observation_space.spaces)
        self.ticks_per_step = self.inner_steps
        self.return_ticks = int(ticks or self.inner_steps)
        sizes = [len(self.lower[p]) for p in self.parts]
        starts = np.cumsum([0, *sizes])
        self.slices = {
            p: slice(int(a), int(b))
            for p, a, b in zip(self.parts, starts, starts[1:], strict=False)
        }
        self._clear()

    def _clear(self) -> None:
        self.option: Option | None = None
        self._main: _Slot | None = None
        self.owner: dict[str, _Slot] = {}
        self._step_slots: list[_Slot] = []
        self._counted: list[_Slot] = []
        self.ready = True
        self._chunk: TrajectoryChunk | None = None
        self._chunk_motion: dict[str, CubicTrajectory] = {}
        self._chunk_ticks = 0
        self._replan = False
        self._velocity = {p: np.zeros(len(self.lower[p])) for p in self.parts}

    # ---------------------------------------------------------------- properties (v1 view)

    @property
    def active(self) -> bool:
        return any(s.active and not s.option.hold for s in self._slots())

    @property
    def reason(self) -> str:
        return self._main.reason if self._main else ""

    @property
    def option_ticks(self) -> int:
        return self._main.ticks if self._main else 0

    def _slots(self) -> list[_Slot]:
        seen, slots = set(), []
        for slot in self.owner.values():
            if id(slot) not in seen:
                seen.add(id(slot))
                slots.append(slot)
        for slot in self._step_slots:
            if id(slot) not in seen:
                seen.add(id(slot))
                slots.append(slot)
        return slots

    # ---------------------------------------------------------------- reset

    def on_reset(self, inner_obs, info) -> None:
        super().on_reset(inner_obs, info)
        self._clear()
        self.controller.reset(inner_obs)

    def observe(self, inner_obs, window) -> dict[str, Any]:
        obs = {key: inner_obs[key] for key in self.observation_keys if key in inner_obs}
        if self.observer is not None:
            obs.update(self.observer.observe(inner_obs))
        return obs

    # ---------------------------------------------------------------- step

    def step(self, action, *, modes=None, dt=None):
        if self._inner_obs is None:
            raise RuntimeError("Call reset() before step()")
        if modes or dt is not None:
            raise NotImplementedError("OptionEnv takes no modes and no dt")
        ignored = self.return_on == "ticks" and not self.ready
        for slot in self._slots():
            slot.ended_in_step = False
        self._counted = [s for s in self._slots() if s.active and not s.option.hold]
        if not ignored:
            self._start(parse_options(action, self.parts, self.base_part))
        reward, terminated, truncated, last_info, ticks = 0.0, False, False, {}, 0
        while True:
            if self._replan or (
                self._chunk is not None and self._chunk_ticks >= self.ticks_per_step
            ):
                self._plan()
            inner_action = self._tick_action()
            obs, r, terminated, truncated, last_info = self.inner.step(
                inner_action, modes=dict(self._modes)
            )
            self._inner_obs = obs
            reward += float(r)
            ticks += 1
            self._chunk_ticks += 1
            for slot in self._slots():
                if not slot.active:
                    continue
                slot.ticks += 1
                reason = self._end_reason(slot, obs, truncated)
                if reason:
                    self._end(slot, reason)
            self.ready = not self.active
            if terminated or truncated:
                break
            if self._should_return(ticks):
                break
        self.outer_step_count += 1
        main = self._main
        info = {
            "ticks": ticks,
            "ready": self.ready,
            "ignored": ignored,
            "option": main.record(self.tick_s) if main else {},
            "options": {group: slot.record(self.tick_s) for group, slot in self.owner.items()},
            "levels": [last_info],
        }
        return self.observe(self._inner_obs, None), reward, terminated, truncated, info

    def _should_return(self, ticks: int) -> bool:
        if self.return_on == "ticks":
            return ticks >= self.return_ticks
        counted = self._counted
        if not any(s.active for s in counted):
            return True if counted else ticks >= self.ticks_per_step
        if self.return_on == "option":
            return any(s.ended_in_step for s in counted)
        return False

    # ---------------------------------------------------------------- options

    def _end(self, slot: _Slot, reason: str) -> None:
        slot.active, slot.reason, slot.ended_in_step = False, reason, True

    def _start(self, options: list[Option]) -> None:
        started = []
        for option in options:
            slot = _Slot(option, max_ticks=option.max_ticks(self.ticks_per_step, self.tick_s))
            started.append(slot)
            for group in option.groups:
                previous = self.owner.get(group)
                if previous is not None and previous.active and previous is not slot:
                    self._end(previous, "replaced")
                    previous.ended_in_step = False  # a replaced option does not end the step
                if group in self.parts or group == "base":
                    self.owner[group] = slot
            self._setup(slot)
        self.option, self._main, self._step_slots = options[0], started[0], started
        for group, slot in list(self.owner.items()):
            if not slot.active and slot.reason == "replaced":
                del self.owner[group]  # a group of a replaced option that the new one does not use
        self._counted = [s for s in self._counted if s.active] + [
            s for s in started if not s.option.hold
        ]
        self.ready = not self.active

    def _setup(self, slot: _Slot) -> None:
        option = slot.option
        for part, value in option.targets.items():
            target = np.asarray(value, float).reshape(-1)
            if target.shape != self.targets[part].shape or not np.all(np.isfinite(target)):
                raise ValueError(f"{part} needs {self.targets[part].size} finite values")
            slot.targets[part] = np.clip(target, self.lower[part], self.upper[part])
            self.targets[part] = slot.targets[part]
        if option.kind == "joint_trajectory":
            setpoint = np.concatenate([self.setpoints[p] for p in self.parts])
            slot.motion = trajectory_motion(option, setpoint, self.slices)
            slot.final = np.concatenate(
                [
                    np.clip(slot.motion.knots[-1][i], self.lower[p], self.upper[p])
                    for p, i in self.slices.items()
                ]
            )
        if option.chassis is not None:
            self.base_velocity = np.asarray(option.chassis, float)
        elif not option.keep_base:
            self.base_velocity = np.zeros(3)
        if option.cartesian is not None:
            self._replan = True

    # ---------------------------------------------------------------- Cartesian plan

    def _cartesian_slots(self) -> list[_Slot]:
        return [s for s in self._slots() if s.active and s.option.cartesian is not None]

    def _plan(self) -> None:
        """Ask the controller for a chunk (once per period while a Cartesian option runs)."""
        self._replan = False
        slots = self._cartesian_slots()
        if not slots:
            self._chunk, self._chunk_motion = None, {}
            return
        goals = {}
        for slot in slots:
            for group in controller_groups(slot.option.cartesian):
                goals[group] = slot.option.cartesian
        obs = dict(self._inner_obs)
        obs["setpoints"] = {p: self.setpoints[p].copy() for p in self.parts}
        obs["setpoint_velocity"] = {p: self._velocity[p].copy() for p in self.parts}
        plan = self.controller.plan(goals, obs)
        statuses = {g: s.to_dict() for g, s in plan.status.items()}
        for slot in slots:
            groups = controller_groups(slot.option.cartesian)
            slot.status = {g: statuses[g] for g in groups if g in statuses}
            states = [slot.status[g]["state"] for g in groups if g in slot.status]
            if slot.option.hold:
                continue
            if "unreachable" in states:
                self._end(slot, "unreachable")
            elif states and len(states) == len(groups) and all(s == "reached" for s in states):
                self._end(slot, "reached")
        self._chunk, self._chunk_ticks, self._chunk_motion = plan.chunk, 0, {}
        for part, knots in plan.chunk.q.items():
            if part not in self.setpoints:
                raise KeyError(f"the controller planned an unknown part {part!r}")
            self._chunk_motion[part] = CubicTrajectory(
                self.setpoints[part], plan.chunk.t, knots, start_velocity=self._velocity[part]
            )

    # ---------------------------------------------------------------- tick

    def _free(self, part: str, slot: _Slot) -> bool:
        """True when ``part`` belongs to ``slot`` or to no running option."""
        owner = self.owner.get(part)
        return owner is None or owner is slot or not owner.active

    def _part_target(self, part: str) -> np.ndarray:
        """The target of ``part`` on this tick.

        A part of a running option follows that option. A part of no running
        option follows its last joint target while a joint option runs (the v1
        rule: the targets of a part stay until a new target replaces them), and
        holds otherwise.
        """
        slot = self.owner.get(part)
        setpoint = self.setpoints[part]
        if slot is None or not slot.active:
            joint_option = any(
                s.active and s.option.cartesian is None and s.option.kind in JOINT_KINDS
                for s in self._slots()
            )
            return self.targets[part] if joint_option else setpoint
        option = slot.option
        if option.cartesian is not None:
            motion = self._chunk_motion.get(part)
            if motion is None:
                return setpoint
            return np.clip(
                motion.sample((self._chunk_ticks + 1) * self.tick_s),
                self.lower[part],
                self.upper[part],
            )
        return slot.targets.get(part, self.targets[part])

    def _tick_action(self) -> dict[str, Any]:
        for slot in self._slots():
            if slot.active and slot.option.kind == "joint_trajectory":
                sample = slot.motion.sample((slot.ticks + 1) * self.tick_s)
                for part, index in self.slices.items():
                    if self._free(part, slot):  # parts not in "q" hold their start setpoint
                        target = np.clip(sample[index], self.lower[part], self.upper[part])
                        slot.targets[part] = self.targets[part] = target
        action = {}
        for part in self.parts:
            setpoint = self.setpoints[part]
            target = self._part_target(part)
            step = np.clip(target - setpoint, -self.max_step[part], self.max_step[part])
            self.setpoints[part] = setpoint + step
            self._velocity[part] = step / self.tick_s
            action[part] = self.setpoints[part].copy()
        if self.base_part:
            slot = self.owner.get("base")
            if slot is None or not slot.active:
                velocity = np.zeros(3)
            elif slot.option.kind in BASE_KINDS:
                velocity = (
                    self._chunk.chassis_at((self._chunk_ticks + 1) * self.tick_s)
                    if self._chunk is not None
                    else np.zeros(3)
                )
            else:
                velocity = self.base_velocity
            action[self.base_part] = np.asarray(velocity, float).copy()
        return action

    def _end_reason(self, slot: _Slot, obs, truncated: bool) -> str:
        option = slot.option
        if option.stop_when_done and self._done(slot, obs):
            return "done"
        probe = self.probe
        if option.contact and not (option.default_contact and probe is None):
            if probe is None:
                raise RuntimeError("the contact event needs a probe")
            if probe.contact(option.contact):
                return "event:contact"
        for part, limit in option.force.items():
            if probe is None:
                raise RuntimeError("the force event needs a probe")
            if np.max(np.abs(probe.effort(part))) > limit:
                return "event:force"
        if option.reached is not None:
            if probe is None:
                raise RuntimeError("the reached event needs a probe")
            position = probe.body_position(option.reached["body"])
            if np.linalg.norm(position - option.reached["point"]) < option.reached["distance"]:
                return "event:reached"
        if slot.ticks >= slot.max_ticks:
            return "limit"
        if truncated:
            return "truncated"
        return ""

    def _done(self, slot: _Slot, obs) -> bool:
        option = slot.option
        # Joints of this option and the joints that no other running option moves.
        parts = [p for p in self.parts if self._free(p, slot)]
        if option.kind == "joint_target":
            joints = obs["joints"]
            for part in parts:
                q = np.asarray(joints[part]["position"], float)
                dq = np.asarray(joints[part]["velocity"], float)
                if np.any(
                    np.abs(q - slot.targets.get(part, self.targets[part])) >= option.tolerance
                ):
                    return False
                if np.any(np.abs(dq) >= option.settle_velocity):
                    return False
            return True
        if option.kind == "joint_trajectory":
            if slot.ticks * self.tick_s < slot.motion.duration - 1e-9:
                return False
            return all(
                np.all(np.abs(self.setpoints[p] - slot.final[self.slices[p]]) <= 1e-6)
                for p in parts
            )
        return False  # Cartesian kinds end from the controller status (_plan)


def reason_names(codes) -> list[str]:
    """Reason names of integer codes (the ``VecEnv`` gives codes)."""
    return [REASONS[int(code)] for code in np.asarray(codes).reshape(-1)]


__all__ = [
    "BASE_KINDS",
    "CARTESIAN_KINDS",
    "EVENTS",
    "GOTO",
    "KINDS",
    "KIND_CODES",
    "REASONS",
    "REASON_CODES",
    "Option",
    "OptionEnv",
    "Probe",
    "goto_velocity",
    "parse_option",
    "parse_options",
    "reason_names",
    "trajectory_motion",
    "wrap_angle",
]
