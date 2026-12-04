"""Cartesian goals and the ``CartesianController`` protocol of ``OptionEnv``.

The Cartesian options of ``vuer_env.option.OptionEnv`` (``base_goto``,
``base_waypoints``, ``head_look_at``, ``head_goto``, ``ee_goto``,
``ee_waypoints``) do not contain kinematics. Each option gives a goal (the
dataclasses below) to a controller. The controller turns the goals into a
trajectory chunk: joint knots per part and base velocities, a short time ahead.
``OptionEnv`` runs the chunk through the joint setpoint path of
``JointTargetEnv`` (velocity limit per tick) and the executor of the inner env
(250 Hz on the S1), so the safety layer does not change.

Two controllers fit the protocol:

* ``rigs.cartesian.IKController`` (classic): damped least-squares IK and
  Cartesian interpolation on the S1 model;
* a learned policy (RL) that outputs a chunk of joint trajectory.

Both give the same kind of output, so ``OptionEnv`` runs them the same way.
``BaseRouteController`` (here) does only the base goals: it is the default when
the env has no kinematic controller.

**Protocol** (``CartesianController``)::

    reset(obs) -> None
    plan(goals, obs) -> Plan
    status() -> dict[group, GroupStatus]

``plan`` runs once per high-level period (``OptionEnv`` period, 20 ms at 50 Hz),
at the start of the period, while at least one Cartesian option is active.

* ``goals``: ``{group: goal}``, one goal per active body group. Groups are
  ``"base"``, ``"head"``, ``"arm_left"`` and ``"arm_right"``. An ``EEGoal`` that
  moves both arms is given under each arm group (the same object). A goal is
  the same object on each call until the option ends or is replaced: a new
  object is a new goal (reset the per-goal state).
* ``obs``: the full observation of the inner env at the start of the period
  (``joints``, ``chassis``, ``odometry``, ``time``, ...) plus two keys from
  ``OptionEnv``: ``setpoints`` (``{part: q}``, the commanded joint positions,
  rad) and ``setpoint_velocity`` (``{part: dq}``, rad/s). The base pose in the
  odometry frame is ``base_pose(obs)``.
* ``Plan.chunk``: a ``TrajectoryChunk``. ``t`` (s, shape ``(K,)``) is time
  from the start of the period, strictly increasing, ``t[0] > 0``. The default
  knot spacing is one period (``CHUNK_DT`` = 0.02 s) and the default length is
  ``CHUNK_KNOTS`` = 10 knots (0.2 s). ``q[part]`` is ``(K, n)`` absolute joint
  positions (rad) for the parts that the controller moves; other parts hold.
  ``chassis`` is ``(K, 3)`` base velocity ``(vx, vy, wz)`` in ``base_link``
  (m/s, rad/s), held from one knot to the next, or ``None`` (zero).
  ``OptionEnv`` runs only the first period of a chunk and then plans again
  (receding horizon); the rest of the chunk shapes the cubic path.
* ``Plan.status``: ``{group: GroupStatus}``. ``state`` is ``running``,
  ``reached`` (the goal is in tolerance) or ``unreachable`` (no joint
  solution in the limits). ``OptionEnv`` ends the option of the group with that
  reason. ``waypoint`` is the index of the current (or last reached) waypoint;
  ``errors`` are the position error (m) and the angle error (rad) at ``obs``.

**Frames.** ``base`` is ``base_link`` (the ``chassis_base`` body of the S1).
``odom`` is the planar odometry frame of ``obs["odometry"]["pose"]`` (else
``obs["chassis"]["pose"]``): ``T_odom_base = (x, y, 0, yaw)``, so a height is
the same in both frames. Poses are 7 values ``[x, y, z, qx, qy, qz, qw]``
(``vuer_env.spaces.PoseSpace`` layout, metres, unit quaternion).
"""

from __future__ import annotations

import math
from collections.abc import Mapping
from dataclasses import dataclass, field
from typing import Any, Protocol, runtime_checkable

import numpy as np

from .base_route import MAX_WAYPOINTS, MODES, GoToPoseConfig, RouteFollower, Waypoint, wrap

FRAMES = ("odom", "base")
FRAME_NAMES = {"odom": "odom", "base": "base_link"}
GROUPS = ("base", "head", "arm_left", "arm_right")
ARMS = ("arm_left", "arm_right")
CHUNK_DT = 0.02  # s, one 50 Hz period
CHUNK_KNOTS = 10
STATES = ("running", "reached", "unreachable")

# Defaults of the end-effector options.
EE_POSITION_TOLERANCE = 0.01  # m
EE_ORIENTATION_TOLERANCE = math.radians(3.0)  # rad
EE_SPEED = 0.15  # m/s along the Cartesian path
EE_ANGULAR_SPEED = 0.8  # rad/s
# Defaults of the head options.
HEAD_TOLERANCE = math.radians(1.0)  # rad, angle between the optical axis and the target


# ---------------------------------------------------------------------------- poses


def quat_to_matrix(q) -> np.ndarray:
    """Rotation matrix of a unit quaternion ``[qx, qy, qz, qw]``."""
    x, y, z, w = np.asarray(q, float) / np.linalg.norm(q)
    return np.array(
        [
            [1 - 2 * (y * y + z * z), 2 * (x * y - z * w), 2 * (x * z + y * w)],
            [2 * (x * y + z * w), 1 - 2 * (x * x + z * z), 2 * (y * z - x * w)],
            [2 * (x * z - y * w), 2 * (y * z + x * w), 1 - 2 * (x * x + y * y)],
        ]
    )


def matrix_to_quat(r) -> np.ndarray:
    """Unit quaternion ``[qx, qy, qz, qw]`` of a rotation matrix (``qw >= 0``)."""
    r = np.asarray(r, float)
    trace = np.trace(r)
    if trace > 0:
        s = 2.0 * math.sqrt(trace + 1.0)
        q = [(r[2, 1] - r[1, 2]) / s, (r[0, 2] - r[2, 0]) / s, (r[1, 0] - r[0, 1]) / s, s / 4]
    elif r[0, 0] > r[1, 1] and r[0, 0] > r[2, 2]:
        s = 2.0 * math.sqrt(1.0 + r[0, 0] - r[1, 1] - r[2, 2])
        q = [s / 4, (r[0, 1] + r[1, 0]) / s, (r[0, 2] + r[2, 0]) / s, (r[2, 1] - r[1, 2]) / s]
    elif r[1, 1] > r[2, 2]:
        s = 2.0 * math.sqrt(1.0 + r[1, 1] - r[0, 0] - r[2, 2])
        q = [(r[0, 1] + r[1, 0]) / s, s / 4, (r[1, 2] + r[2, 1]) / s, (r[0, 2] - r[2, 0]) / s]
    else:
        s = 2.0 * math.sqrt(1.0 + r[2, 2] - r[0, 0] - r[1, 1])
        q = [(r[0, 2] + r[2, 0]) / s, (r[1, 2] + r[2, 1]) / s, s / 4, (r[1, 0] - r[0, 1]) / s]
    q = np.asarray(q)
    q /= np.linalg.norm(q)
    return -q if q[3] < 0 else q


def rotation_log(r) -> np.ndarray:
    """Axis-angle vector of a rotation matrix (angle in [0, pi])."""
    r = np.asarray(r, float)
    cos = max(-1.0, min(1.0, (np.trace(r) - 1.0) / 2.0))
    angle = math.acos(cos)
    vee = np.array([r[2, 1] - r[1, 2], r[0, 2] - r[2, 0], r[1, 0] - r[0, 1]])
    if angle < 1e-7:
        return 0.5 * vee
    if math.pi - angle < 1e-4:  # near pi: the axis from the diagonal
        axis = np.sqrt(np.maximum((np.diag(r) + 1.0) / 2.0, 0.0))
        k = int(np.argmax(axis))
        axis[[i for i in range(3) if i != k]] *= np.sign(r[k][[i for i in range(3) if i != k]])
        return angle * axis / np.linalg.norm(axis)
    return angle / (2.0 * math.sin(angle)) * vee


def rotation_exp(w) -> np.ndarray:
    """Rotation matrix of an axis-angle vector (Rodrigues)."""
    w = np.asarray(w, float)
    angle = float(np.linalg.norm(w))
    if angle < 1e-12:
        return np.eye(3)
    k = w / angle
    kx = np.array([[0, -k[2], k[1]], [k[2], 0, -k[0]], [-k[1], k[0], 0]])
    return np.eye(3) + math.sin(angle) * kx + (1 - math.cos(angle)) * kx @ kx


def pose_to_matrix(pose) -> np.ndarray:
    """4x4 transform of a pose ``[x, y, z, qx, qy, qz, qw]``."""
    pose = np.asarray(pose, float).reshape(7)
    m = np.eye(4)
    m[:3, :3] = quat_to_matrix(pose[3:])
    m[:3, 3] = pose[:3]
    return m


def matrix_to_pose(m) -> np.ndarray:
    m = np.asarray(m, float)
    return np.concatenate([m[:3, 3], matrix_to_quat(m[:3, :3])])


def planar_matrix(base_pose) -> np.ndarray:
    """``T_odom_base`` of a planar base pose ``[x, y, yaw]``."""
    x, y, yaw = (float(v) for v in base_pose)
    c, s = math.cos(yaw), math.sin(yaw)
    m = np.eye(4)
    m[:2, :2] = [[c, -s], [s, c]]
    m[:2, 3] = [x, y]
    return m


def base_pose(obs: Mapping[str, Any]) -> np.ndarray:
    """Pose ``[x, y, yaw]`` of ``base_link`` in the odometry frame.

    The odometry of the chassis state (``obs["odometry"]["pose"]``) when the env
    has it, else ``obs["chassis"]["pose"]``. The same rule on every backend.
    """
    odometry = obs.get("odometry")
    if isinstance(odometry, Mapping) and "pose" in odometry:
        return np.asarray(odometry["pose"], float).reshape(3)
    return np.asarray(obs["chassis"]["pose"], float).reshape(3)


def base_twist(obs: Mapping[str, Any]) -> np.ndarray:
    """Twist ``[vx, vy, wz]`` of ``base_link`` in ``base_link`` (zero when unknown)."""
    odometry = obs.get("odometry")
    if isinstance(odometry, Mapping) and "velocity" in odometry:
        return np.asarray(odometry["velocity"], float).reshape(3)
    chassis = obs.get("chassis") or {}
    if "velocity" in chassis:
        return np.asarray(chassis["velocity"], float).reshape(-1)[:3]
    return np.zeros(3)


def predict_base_pose(pose, twist, dt: float) -> np.ndarray:
    """Base pose after ``dt`` seconds at a constant base-frame twist."""
    x, y, yaw = (float(v) for v in pose)
    vx, vy, wz = (float(v) for v in twist)
    mid = yaw + 0.5 * wz * dt
    c, s = math.cos(mid), math.sin(mid)
    return np.array([x + (c * vx - s * vy) * dt, y + (s * vx + c * vy) * dt, yaw + wz * dt])


def to_base(matrix, frame: str, pose3) -> np.ndarray:
    """A 4x4 transform given in ``frame`` (``odom`` or ``base``), in ``base_link``."""
    if frame == "base":
        return np.asarray(matrix, float)
    return np.linalg.inv(planar_matrix(pose3)) @ np.asarray(matrix, float)


def from_base(matrix, frame: str, pose3) -> np.ndarray:
    """A 4x4 transform in ``base_link``, in ``frame`` (``odom`` or ``base``)."""
    if frame == "base":
        return np.asarray(matrix, float)
    return planar_matrix(pose3) @ np.asarray(matrix, float)


def pose_errors(current, target) -> tuple[float, float]:
    """(position error m, rotation angle error rad) between two 4x4 transforms."""
    current, target = np.asarray(current, float), np.asarray(target, float)
    position = float(np.linalg.norm(target[:3, 3] - current[:3, 3]))
    angle = float(np.linalg.norm(rotation_log(target[:3, :3] @ current[:3, :3].T)))
    return position, angle


# ---------------------------------------------------------------------------- goals


@dataclass(frozen=True)
class EEWaypoint:
    """One end-effector waypoint: a pose and how the tool gets there.

    ``pose`` is a 4x4 transform in the goal frame. ``orientation=False`` leaves
    the orientation free (a position-only waypoint). ``duration`` (s) or
    ``speed`` (m/s) times the segment to this waypoint; else ``EE_SPEED`` and
    ``EE_ANGULAR_SPEED``. ``stop=False`` makes it a pass-through waypoint.
    """

    pose: np.ndarray
    orientation: bool = True
    position_tolerance: float = EE_POSITION_TOLERANCE
    orientation_tolerance: float = EE_ORIENTATION_TOLERANCE
    duration: float | None = None
    speed: float | None = None
    stop: bool = True


@dataclass(frozen=True, eq=False)
class EEGoal:
    """Waypoints per arm (``ee_goto`` is one waypoint). ``allow``: extra parts for IK."""

    frame: str
    waypoints: Mapping[str, tuple[EEWaypoint, ...]]
    allow: tuple[str, ...] = ()
    settle_velocity: float = 0.05  # rad/s: a stop waypoint needs the arm slower than this

    @property
    def arms(self) -> tuple[str, ...]:
        return tuple(self.waypoints)


@dataclass(frozen=True, eq=False)
class HeadGoal:
    """Aim the head colour camera: at a point (``look_at``) or to an orientation.

    ``point`` is ``[x, y, z]`` in ``frame``; ``orientation`` is a 3x3 rotation of
    the camera optical frame in ``frame`` (``head_goto``). The S1 head has two
    joints (yaw, pitch): ``head_goto`` aligns the optical axis and reports the
    remaining rotation as ``residual_rad``. ``hold=True`` keeps the head on the
    target until another head option replaces it.
    """

    frame: str
    point: np.ndarray | None = None
    orientation: np.ndarray | None = None
    tolerance: float = HEAD_TOLERANCE
    hold: bool = False


@dataclass(frozen=True, eq=False)
class BaseGoal:
    """A route of base waypoints in the odometry frame (``base_goto`` is one waypoint).

    ``face_target`` (optional ``(x, y)`` in odom): heading-mode legs drive forward
    or backward so that the target stays nearer to the front of the base.
    """

    frame: str
    waypoints: tuple[Waypoint, ...]
    face_target: tuple[float, float] | None = None


@dataclass
class GroupStatus:
    """What the controller reports for one group; see the module docstring."""

    state: str = "running"
    waypoint: int = 0
    position_error: float | None = None
    angle_error: float | None = None
    message: str | None = None
    extra: dict = field(default_factory=dict)

    def to_dict(self) -> dict:
        return {
            "state": self.state,
            "waypoint": self.waypoint,
            "position_error": self.position_error,
            "angle_error": self.angle_error,
            "message": self.message,
            **self.extra,
        }


@dataclass
class TrajectoryChunk:
    """Joint knots per part and base velocities, ``t`` seconds after the plan."""

    t: np.ndarray
    q: dict[str, np.ndarray] = field(default_factory=dict)
    chassis: np.ndarray | None = None

    def __post_init__(self):
        self.t = np.asarray(self.t, float).reshape(-1)
        if self.t.size == 0 or self.t[0] <= 0 or np.any(np.diff(self.t) <= 0):
            raise ValueError("chunk times must be > 0 and strictly increasing")
        self.q = {part: np.asarray(v, float).reshape(self.t.size, -1) for part, v in self.q.items()}
        if self.chassis is not None:
            self.chassis = np.asarray(self.chassis, float).reshape(self.t.size, 3)
        for part, knots in self.q.items():
            if not np.all(np.isfinite(knots)):
                raise ValueError(f"chunk knots of {part} are not finite")

    def chassis_at(self, t: float) -> np.ndarray:
        """The base velocity at ``t`` (held from the previous knot; the first knot at t <= t[0])."""
        if self.chassis is None:
            return np.zeros(3)
        i = int(np.searchsorted(self.t, t - 1e-12, side="left"))
        return self.chassis[min(i, len(self.t) - 1)].copy()


@dataclass
class Plan:
    chunk: TrajectoryChunk
    status: dict[str, GroupStatus] = field(default_factory=dict)


@runtime_checkable
class CartesianController(Protocol):
    """See the module docstring for the contract."""

    def reset(self, obs: Mapping[str, Any]) -> None: ...

    def plan(self, goals: Mapping[str, Any], obs: Mapping[str, Any]) -> Plan: ...

    def status(self) -> dict[str, GroupStatus]: ...


def chunk_times(knots: int = CHUNK_KNOTS, dt: float = CHUNK_DT) -> np.ndarray:
    return dt * np.arange(1, int(knots) + 1)


# ---------------------------------------------------------------------------- base


class BaseRouteController:
    """``CartesianController`` for base goals only: ``RouteFollower`` on the odometry pose.

    ``config`` (``GoToPoseConfig``) gives the base speed and acceleration limits.
    Other goals raise ``NotImplementedError``: they need a kinematic controller
    (``rigs.cartesian.IKController``).
    """

    def __init__(self, config: GoToPoseConfig | None = None, *, knots: int = CHUNK_KNOTS):
        self.config = config or GoToPoseConfig()
        self.knots = int(knots)
        self._goal: BaseGoal | None = None
        self._follower: RouteFollower | None = None
        self._time: float | None = None
        self._status: dict[str, GroupStatus] = {}

    def reset(self, obs) -> None:
        self._goal, self._follower, self._time, self._status = None, None, None, {}

    def status(self) -> dict[str, GroupStatus]:
        return dict(self._status)

    def base_velocity(self, goal: BaseGoal, obs) -> tuple[np.ndarray, GroupStatus]:
        """One period of the base route: the velocity and the status of the base group."""
        pose = base_pose(obs)
        now = float(obs.get("time", 0.0))
        if goal is not self._goal:
            self._goal = goal
            self._follower = RouteFollower(
                goal.waypoints, tuple(pose), self.config, face_target=goal.face_target
            )
            self._time = None
        dt = CHUNK_DT if self._time is None else max(0.0, now - self._time)
        self._time = now
        follower = self._follower
        velocity = follower.update(tuple(pose), dt)
        distance, yaw_error = follower.errors(pose)
        status = GroupStatus(
            state="reached" if follower.state == "reached" else "running",
            waypoint=follower.index,
            position_error=distance,
            angle_error=abs(yaw_error),
            extra={
                "arrivals": list(follower.arrivals),
                "phase": follower.leg.phase,
                "direction": follower.leg.direction,
            },
        )
        return velocity, status

    def plan(self, goals, obs) -> Plan:
        times = chunk_times(self.knots)
        status: dict[str, GroupStatus] = {}
        chassis = None
        for group, goal in goals.items():
            if group != "base" or not isinstance(goal, BaseGoal):
                raise NotImplementedError(
                    f"{type(goal).__name__} needs a kinematic controller "
                    "(rigs.cartesian.IKController; make_option_env(controller='ik'))"
                )
            velocity, status["base"] = self.base_velocity(goal, obs)
            chassis = np.repeat(velocity[None], len(times), axis=0)
        self._status = status
        return Plan(TrajectoryChunk(times, {}, chassis), status)


# ---------------------------------------------------------------------------- parsing


def _frame(action: dict, kind: str) -> str:
    if "frame" not in action:
        raise ValueError(f"{kind} needs frame = 'odom' or 'base'")
    frame = action.pop("frame")
    if frame not in FRAMES:
        raise ValueError(f"{kind} frame must be one of {list(FRAMES)}, not {frame!r}")
    return frame


def _number(value, name: str, *, positive: bool = False) -> float:
    try:
        number = float(value)
    except (TypeError, ValueError):
        raise ValueError(f"{name} must be a number") from None
    if not math.isfinite(number) or (positive and number <= 0):
        raise ValueError(f"{name} must be a {'positive' if positive else 'finite'} number")
    return number


def parse_pose(value, name: str) -> tuple[np.ndarray, bool]:
    """A 4x4 transform from ``[x, y, z]`` (position only) or ``[x, y, z, qx, qy, qz, qw]``."""
    array = np.asarray(value, float).reshape(-1)
    if array.size not in (3, 7) or not np.all(np.isfinite(array)):
        raise ValueError(f"{name} must be [x, y, z] or [x, y, z, qx, qy, qz, qw]")
    m = np.eye(4)
    m[:3, 3] = array[:3]
    if array.size == 3:
        return m, False
    norm = float(np.linalg.norm(array[3:]))
    if abs(norm - 1.0) > 1e-3:
        raise ValueError(f"{name} quaternion must be a unit quaternion (norm {norm:.4f})")
    m[:3, :3] = quat_to_matrix(array[3:])
    return m, True


def parse_base_goal(kind: str, action: dict, defaults: Mapping[str, Any]) -> BaseGoal:
    """``base_goto`` (``goal`` = ``[x, y, yaw]``) or ``base_waypoints`` as a ``BaseGoal``.

    ``base_goto`` is a route of one waypoint. ``frame`` must be ``odom`` (a
    ``base_goto`` without ``frame`` is in ``odom``, as before).
    """
    if kind == "base_goto":
        frame = action.pop("frame", "odom")
        if "goal" not in action:
            raise ValueError("base_goto needs goal = [x, y, yaw]")
        goal = np.asarray(action.pop("goal"), float).reshape(-1)
        if goal.shape != (3,) or not np.all(np.isfinite(goal)):
            raise ValueError("base_goto goal must be three finite values [x, y, yaw]")
        entries = [{"pose": goal}]
    else:
        frame = _frame(action, kind)
        entries = action.pop("waypoints", None)
        if not isinstance(entries, (list, tuple)) or not 1 <= len(entries) <= MAX_WAYPOINTS:
            raise ValueError(f"{kind} needs waypoints: a list of 1 to {MAX_WAYPOINTS} entries")
    if frame != "odom":
        raise ValueError(f"{kind} frame must be 'odom' (the base moves in the odometry frame)")
    mode = action.pop("mode", "holonomic")
    if mode not in MODES:
        raise ValueError(f"{kind} mode must be one of {list(MODES)}, not {mode!r}")
    position_tolerance = _number(
        action.pop("goal_tolerance", defaults["goal_tolerance"]), "goal_tolerance", positive=True
    )
    yaw_tolerance = _number(
        action.pop("yaw_tolerance", defaults["yaw_tolerance"]), "yaw_tolerance", positive=True
    )
    # Base routes: an intermediate waypoint is pass-through unless stop=True; the
    # last waypoint always stops (``base_route.is_stop``).
    stop = bool(action.pop("stop", False))
    face_target = action.pop("face_target", None)
    if face_target is not None:
        face_target = np.asarray(face_target, float).reshape(-1)
        if face_target.size not in (2, 3) or not np.all(np.isfinite(face_target)):
            raise ValueError(f"{kind} face_target must be [x, y] or [x, y, z] in odom")
        face_target = (float(face_target[0]), float(face_target[1]))
    waypoints = []
    for i, entry in enumerate(entries):
        if not isinstance(entry, Mapping):
            entry = {"pose": entry}
        entry = dict(entry)
        unknown = set(entry) - {"pose", "mode", "goal_tolerance", "yaw_tolerance", "stop"}
        if unknown:
            raise ValueError(f"{kind} waypoint {i} has unknown fields {sorted(unknown)}")
        pose = np.asarray(entry["pose"], float).reshape(-1)
        if pose.shape != (3,) or not np.all(np.isfinite(pose)):
            raise ValueError(f"{kind} waypoint {i} pose must be [x, y, yaw]")
        leg_mode = entry.get("mode", mode)
        if leg_mode not in MODES:
            raise ValueError(f"{kind} waypoint {i} mode must be one of {list(MODES)}")
        waypoints.append(
            Waypoint(
                float(pose[0]),
                float(pose[1]),
                wrap(float(pose[2])),
                leg_mode,
                _number(
                    entry.get("goal_tolerance", position_tolerance), "goal_tolerance", positive=True
                ),
                _number(entry.get("yaw_tolerance", yaw_tolerance), "yaw_tolerance", positive=True),
                bool(entry.get("stop", stop)),
            )
        )
    return BaseGoal(frame, tuple(waypoints), face_target)


def parse_head_goal(kind: str, action: dict) -> HeadGoal:
    """``head_look_at`` (``target`` = ``[x, y, z]``) or ``head_goto`` (``pose`` orientation)."""
    frame = _frame(action, kind)
    tolerance = _number(action.pop("tolerance", HEAD_TOLERANCE), "tolerance", positive=True)
    hold = bool(action.pop("hold", False))
    if kind == "head_look_at":
        if "target" not in action:
            raise ValueError("head_look_at needs target = [x, y, z]")
        point = np.asarray(action.pop("target"), float).reshape(-1)
        if point.shape != (3,) or not np.all(np.isfinite(point)):
            raise ValueError("head_look_at target must be three finite values [x, y, z]")
        return HeadGoal(frame, point=point, tolerance=tolerance, hold=hold)
    if "quaternion" not in action:
        raise ValueError("head_goto needs quaternion = [qx, qy, qz, qw] (optical frame)")
    m, _ = parse_pose(
        [0, 0, 0, *np.asarray(action.pop("quaternion"), float).reshape(-1)], "head_goto"
    )
    return HeadGoal(frame, orientation=m[:3, :3], tolerance=tolerance, hold=hold)


def parse_ee_goal(kind: str, action: dict) -> EEGoal:
    """``ee_goto`` (``{arm: pose}``) or ``ee_waypoints`` (``{arm: [waypoint, ...]}``)."""
    frame = _frame(action, kind)
    defaults = {
        "position_tolerance": _number(
            action.pop("position_tolerance", EE_POSITION_TOLERANCE),
            "position_tolerance",
            positive=True,
        ),
        "orientation_tolerance": _number(
            action.pop("orientation_tolerance", EE_ORIENTATION_TOLERANCE),
            "orientation_tolerance",
            positive=True,
        ),
        "stop": bool(action.pop("stop", True)),
    }
    for name in ("duration", "speed"):
        value = action.pop(name, None)
        defaults[name] = None if value is None else _number(value, name, positive=True)
    allow = tuple(action.pop("allow", ()) or ())
    unknown = set(allow) - {"torso"}
    if unknown:
        raise ValueError(
            f"{kind} allow supports 'torso' only; {sorted(unknown)} stay fixed "
            "(move the base with a base option in the same step)"
        )
    settle = _number(action.pop("settle_velocity", 0.05), "settle_velocity", positive=True)
    waypoints: dict[str, tuple[EEWaypoint, ...]] = {}
    for arm in ARMS:
        if arm not in action:
            continue
        value = action.pop(arm)
        entries = [value] if kind == "ee_goto" else value
        if kind == "ee_waypoints" and (
            not isinstance(entries, (list, tuple)) or not 1 <= len(entries) <= MAX_WAYPOINTS
        ):
            raise ValueError(f"ee_waypoints {arm} must be a list of 1 to {MAX_WAYPOINTS} waypoints")
        parsed = []
        for i, entry in enumerate(entries):
            if not isinstance(entry, Mapping):
                entry = {"pose": entry}
            entry = dict(entry)
            unknown = set(entry) - {"pose", *defaults}
            if unknown:
                raise ValueError(f"{kind} {arm} waypoint {i} has unknown fields {sorted(unknown)}")
            pose, orientation = parse_pose(entry["pose"], f"{kind} {arm} waypoint {i}")
            values = {**defaults, **{k: v for k, v in entry.items() if k != "pose"}}
            parsed.append(
                EEWaypoint(
                    pose,
                    orientation,
                    _number(values["position_tolerance"], "position_tolerance", positive=True),
                    _number(
                        values["orientation_tolerance"], "orientation_tolerance", positive=True
                    ),
                    None
                    if values["duration"] is None
                    else _number(values["duration"], "duration", positive=True),
                    None
                    if values["speed"] is None
                    else _number(values["speed"], "speed", positive=True),
                    bool(values["stop"]),
                )
            )
        waypoints[arm] = tuple(parsed)
    if not waypoints:
        raise ValueError(f"{kind} needs a pose for arm_left and/or arm_right")
    return EEGoal(frame, waypoints, allow, settle)


def goal_groups(goal) -> tuple[str, ...]:
    if isinstance(goal, BaseGoal):
        return ("base",)
    if isinstance(goal, HeadGoal):
        return ("head",)
    if isinstance(goal, EEGoal):
        return goal.arms + (("torso",) if "torso" in goal.allow else ())
    raise TypeError(f"not a Cartesian goal: {goal!r}")


def controller_groups(goal) -> tuple[str, ...]:
    """The groups under which ``plan`` gets the goal (torso is not a goal group)."""
    return tuple(g for g in goal_groups(goal) if g in GROUPS)


__all__ = [
    "ARMS",
    "CHUNK_DT",
    "CHUNK_KNOTS",
    "FRAMES",
    "FRAME_NAMES",
    "GROUPS",
    "STATES",
    "BaseGoal",
    "BaseRouteController",
    "CartesianController",
    "EEGoal",
    "EEWaypoint",
    "GroupStatus",
    "HeadGoal",
    "Plan",
    "TrajectoryChunk",
    "base_pose",
    "base_twist",
    "chunk_times",
    "controller_groups",
    "from_base",
    "goal_groups",
    "matrix_to_pose",
    "matrix_to_quat",
    "parse_base_goal",
    "parse_ee_goal",
    "parse_head_goal",
    "parse_pose",
    "planar_matrix",
    "pose_errors",
    "pose_to_matrix",
    "predict_base_pose",
    "quat_to_matrix",
    "rotation_exp",
    "rotation_log",
    "to_base",
]
