# Cartesian options

This page describes the Cartesian options of the high-level env (`vuer_env.option.OptionEnv`): base routes, head aim and end-effector (EE) waypoints. It also describes the `ee` and `head` observations, the composition of options, and the `CartesianController` protocol. It is written in AECMA Simplified Technical English.

The high-level env runs at 50 Hz over the 250 Hz joint env of the S1, in the simulator and on the real robot. RL policies and the high-level controller use it. Make it with `rigs.sim.highlevel.make_option_env(env)`. The `VecEnv` does not have these options (see [VecEnv](#vecenv)).

**Do not use these options on the real robot without Ge at the E-stop.** Agents never command the real robot.

## Quick start

```python
import vuer_env
from rigs.sim.highlevel import make_option_env
from rigs.sim.vec import LAB_ID, high_level_observations

env = make_option_env(vuer_env.make(LAB_ID, observations=high_level_observations()))
obs, _ = env.reset(seed=0)
obs["ee"]["arm_left"]   # [x, y, z, qx, qy, qz, qw] of the left tool, odom frame
obs["head"]             # the same layout: the head camera optical frame

obs, _, _, _, info = env.step([
    {"kind": "base_waypoints", "frame": "odom", "mode": "holonomic",
     "waypoints": [[0.6, 0.0, 0.0], [0.6, 0.5, 0.5], [0.0, 0.5, -0.4], [0.0, 0.0, 0.0]]},
    {"kind": "head_look_at", "frame": "odom", "target": [2.2, -0.4, 1.0], "hold": True},
    {"kind": "ee_waypoints", "frame": "base",
     "arm_left": [[0.48, 0.27, 0.95], [0.48, 0.35, 1.01]]},
])
info["options"]["base"]["reason"]       # "reached", "event:contact", "limit", ...
info["options"]["base"]["waypoint"]     # index of the current waypoint
info["options"]["arm_left"]["status"]   # errors and arrivals per waypoint
```

`examples/cartesian_options_demo.py` runs this sequence in the lab sim and writes a video, the head aim error and the per-waypoint errors.

## Option kinds

One `step` sends one option (a dict) or a list of options. Each option uses one or more **body groups**: `base`, `head`, `torso`, `arm_left`, `arm_right`. The options of one list must use different groups.

| Kind | Fields | Groups | Ends with |
|---|---|---|---|
| `base_waypoints` | `frame="odom"`, `waypoints`: `[[x, y, yaw], ...]` or `{"pose", "mode", "goal_tolerance", "yaw_tolerance", "stop"}`; `mode`: `holonomic` or `heading`; `goal_tolerance` (m), `yaw_tolerance` (rad), `stop`; `face_target`: `[x, y]` (odom, optional) | `base` | `reached` after the last waypoint |
| `base_goto` | `goal`: `[x, y, yaw]` (odom) | `base` | `reached` |
| `head_look_at` | `frame`: `odom` or `base`, `target`: `[x, y, z]`, `tolerance` (rad, default 1°), `hold` | `head` | `reached`, `unreachable`; with `hold=True` it does not end |
| `head_goto` | `frame`, `quaternion`: `[qx, qy, qz, qw]` of the optical frame, `tolerance`, `hold` | `head` | `reached`, `unreachable` |
| `ee_goto` | `frame`, `arm_left` / `arm_right`: a pose `[x, y, z, qx, qy, qz, qw]` or a position `[x, y, z]`; `position_tolerance` (m, default 0.01), `orientation_tolerance` (rad, default 3°), `duration` (s) or `speed` (m/s), `allow=["torso"]` | the arms (+ `torso`) | `reached`, `unreachable` |
| `ee_waypoints` | as `ee_goto`, with a list per arm; each waypoint can be `{"pose", "position_tolerance", "orientation_tolerance", "duration", "speed", "stop"}` | the arms (+ `torso`) | `reached` after the last waypoint of each arm, `unreachable` |
| `joint_target`, `joint_trajectory`, `base_velocity` | as before | the named parts (+ `base` with `chassis`) | as before |

`base_goto` is a `base_waypoints` of one waypoint: the same parser, the same controller and the same end reason. A `base_goto` without `frame` is in `odom`.

All options also take `max_s` (default 10 s), `max_steps` and `until` (events). The base kinds stop on a contact of the chassis with any body (`until={"contact": [["chassis_base", "*"]]}`) when the env has a contact probe. The real S1 has no contact source yet: there, the default contact stop is off, and an explicit `contact` event is an error.

### End reasons

`info["options"][group]["reason"]` is one of:

| Reason | Meaning |
|---|---|
| `""` | The option runs. |
| `reached` | The goal is in tolerance: position and yaw (base), position and orientation (EE), angle of the optical axis (head). |
| `unreachable` | The IK has no solution in the joint limits (EE), or the head target is out of the head range. The group holds (EE) or stays at the joint limit (head). |
| `event:contact`, `event:force`, `event:reached` | An event of `until`. |
| `limit` | `max_s` or `max_steps`. |
| `truncated` | The episode time limit of the inner env. |
| `replaced` | A new option took a group of this option. |
| `done` | The joint kinds are complete. |

The reason codes of `vuer_env.option.REASONS` keep their values; `reached`, `unreachable` and `replaced` are new codes at the end.

### Waypoints: stop and pass-through

Base routes: the last waypoint is always a stop. An intermediate base waypoint is **pass-through** by default (`stop=False`). The next leg starts when the base is within 0.25 m of the waypoint (`pass_radius_m`) or past it along the leg. The base does not brake and does not wait for the yaw tolerance there. In `holonomic` mode the yaw turns toward the heading of each waypoint while the base moves, then toward the next heading. In `heading` mode the base drives on and turns in place only at a corner sharper than 0.5 rad. Set `stop=True` on an intermediate waypoint to make it a stop. With `face_target`, every heading-mode waypoint stays a stop: the base drives each leg on the straight line, forward or backward, so the target stays in the range of the head.

At a **stop** waypoint the group must be in the tolerance before the next segment starts. The base brakes to zero. An arm must also be slower than `settle_velocity` (0.05 rad/s). EE waypoints are stops by default (`stop=True`).

At an EE **pass-through** waypoint (`stop=False`) the next segment starts when the arm is in the tolerance. The EE path is not eased at that waypoint.

The base modes are the modes of studio navigation. `holonomic`: the base moves straight to the waypoint and turns at the same time. `heading`: the base turns to face the waypoint, drives forward (vy = 0) and turns to the waypoint yaw at the end.

### Heading mode and a head target

In heading mode the base faces its direction of travel. On a leg that goes away from a `head_look_at` target, the target can go out of the head yaw range (±90°). Then the head stays at its yaw limit and the head status is `unreachable` (with `hold=True` the head option continues and aims again when the target comes back into range).

To keep the target in range, give `face_target` (the target `[x, y]` in odom) to `base_waypoints`. Then each heading-mode leg drives forward or backward (vx < 0), whichever keeps the target nearer to the front of the base at the start and at the end of the leg (`vuer_env.base_route.drive_direction`). The turns in place at the waypoints still go to the waypoint yaw. `face_target` has no effect on holonomic legs (their yaw comes from the waypoints).

## Frames

| Frame | Definition |
|---|---|
| `base` | `base_link`: the `chassis_base` body of the S1. |
| `odom` | The planar frame of the chassis odometry, `obs["odometry"]["pose"] = [x, y, yaw]`. `T_odom_base = (x, y, 0, yaw)`, so a height is the same in both frames. |

A pose is 7 numbers, `[x, y, z, qx, qy, qz, qw]` (the `vuer_env.spaces.PoseSpace` layout): metres and a unit quaternion.

A target in `odom` stays fixed in the room while the base moves: the controller follows it. A target in `base` moves with the base.

The base pose comes from `vuer_env.cartesian.base_pose(obs)`: the odometry of the chassis state (`obs["odometry"]["pose"]`), on every backend. In the simulator the odometry is clean (it is equal to the true pose to about 1 mm); on the real S1 it is the wheel odometry.

## Observations

`make_option_env` adds three keys to the high-level observation:

| Key | Value |
|---|---|
| `ee` | `{"arm_left": pose, "arm_right": pose}`: the tool sites `arm_left_tool` / `arm_right_tool`. |
| `head` | The optical frame of `head_rgbd` (x right, y down, z forward: the ROS `*_optical_frame` convention). |
| `odometry` | `{"pose": [x, y, yaw], "velocity": [vx, vy, wz]}`: the `odom` frame. |

The poses are forward kinematics (FK) of the measured joints, in `frame` (`make_option_env(frame="odom")`, default; `"base"`; or `None` to leave them out). The same function (`rigs.cartesian.S1Kinematics`) runs on the simulator, the real S1 and a replay.

## Composition

A list of options runs together, one option per body group. Each group has its own end reason in `info["options"]`. `info["option"]` is the record of the first option of the list (the old single-option field).

`return_on` sets when `step` returns:

| `return_on` | `step` returns |
|---|---|
| `"option"` (default, also `"any"`) | when one option of the step ends. The other options continue in the next steps. |
| `"all"` | when all options of the step end. |
| `"ticks"` | after `ticks` inner ticks. A new action is read only when `info["ready"]` is true. |

Options with `hold=True` do not count. When only `hold` options run, `step` returns after one period. A group without an option holds its joints, and the base velocity is zero.

A new option on a group replaces the running option of that group (reason `replaced`). A `joint_target` on `head` ends a `head_look_at` with `hold=True`.

## The CartesianController protocol

The Cartesian options do not contain IK. They give their goals to a **controller**. The controller returns a **trajectory chunk**. The env runs the chunk through the joint setpoint path of `JointTargetEnv` (velocity limit per tick) and the executor of the inner env (250 Hz on the S1). Thus, the safety layer does not change.

```python
class CartesianController(Protocol):
    def reset(self, obs) -> None: ...
    def plan(self, goals, obs) -> Plan: ...
    def status(self) -> dict[str, GroupStatus]: ...
```

Select the controller with `make_option_env(env, controller=...)`:

| `controller` | Result |
|---|---|
| `"ik"` (default) | `rigs.cartesian.IKController`: damped least-squares IK plus interpolation. |
| `"base"` | `vuer_env.cartesian.BaseRouteController`: the base kinds only. |
| an object | Any object with the protocol, for example a learned (RL) policy. |

**Inputs of `plan`.**

| Input | Content |
|---|---|
| `goals` | `{group: goal}` for each active Cartesian group: `"base"` → `BaseGoal`, `"head"` → `HeadGoal`, `"arm_left"` / `"arm_right"` → `EEGoal` (an `EEGoal` of two arms is under both groups, the same object). The goal is the same object on each call until its option ends. A new object is a new goal. |
| `obs` | The full observation of the inner env at the start of the period (`joints`, `chassis`, `odometry`, `time`, ...), plus `setpoints` (`{part: q}`, the commanded joints, rad) and `setpoint_velocity` (`{part: dq}`, rad/s). |

**Output of `plan`: `Plan(chunk, status)`.**

| Field | Content |
|---|---|
| `chunk.t` | Shape `(K,)`, seconds from the start of the period, `t[0] > 0`, strictly increasing. Default: `K = CHUNK_KNOTS = 10` knots at `CHUNK_DT = 0.02` s (0.2 s). |
| `chunk.q` | `{part: (K, n)}` absolute joint positions (rad) for the parts that the controller moves. Parts not in `q` hold. |
| `chunk.chassis` | `(K, 3)` base velocity `[vx, vy, wz]` in `base_link` (m/s, rad/s), held from one knot to the next; or `None` (zero). |
| `status` | `{group: GroupStatus}`: `state` (`running`, `reached`, `unreachable`), `waypoint` (index), `position_error` (m), `angle_error` (rad), `message`, and extra fields (`arrivals`, `residual_rad`, ...). |

**Timing.** The env calls `plan` once per high-level period (20 ms at 50 Hz), at the start of the period, while a Cartesian option runs. It runs the first period of the chunk as a cubic path from the current setpoints (with their velocity) through the knots, then calls `plan` again (receding horizon). Each tick moves a setpoint by at most `max_velocity * tick_s`; the executor checks every setpoint. A Cartesian option ends at the start of a period, when the status says `reached` or `unreachable`.

A learned policy that outputs N future knots at 50 Hz fits this protocol without changes: put the knots in `chunk.q` with `t = 0.02 * [1..N]`. `tests/test_cartesian_options.py` runs a scripted (stub) controller through the same path.

## The IK controller

`rigs.cartesian.IKController` plans per group:

- **Base**: `vuer_env.base_route.RouteFollower` with `GoToPose`, the go-to-pose controller of studio navigation (`rigs.navigation` imports it from there), on the odometry pose. There is no obstacle avoidance: the high-level observation has no LiDAR. Obstacle-aware routes stay with the LiDAR SLAM navigation.
- **Head**: closed-loop and predictive aim. `S1Kinematics.solve_head` gives the head joints that point the optical axis at the target: a 2-DoF damped Gauss-Newton on the model FK, with a grid start for a far target (the camera is off the joint axes, so the closed form of a pan-tilt head is only approximate). The controller solves for now, for the first knot and for the last knot, with the base pose predicted from the odometry twist. The command is:
  - the desired joints along the chunk;
  - plus a feed-forward of the servo lag: the rate of the desired joints (from the base twist) times the servo lag. The controller estimates the lag online from the commanded and the measured head joints (first-order model, start value `head_lead_s` = 0.2 s);
  - plus a PI correction of the error between the desired joints and the *measured* joints (`head_gains` = (1.0, 6.0)). The integral runs only when the error is less than 0.05 rad and the command is not at a joint limit.

  The knots stay within the head velocity and acceleration limits. For `head_goto` the head aligns the optical axis and reports the remaining rotation as `residual_rad` (the head has no roll).
- **Arms**: a Cartesian path per arm (a straight line in position, a geodesic in rotation, eased at stop waypoints) at `speed` (0.15 m/s), `angular_speed` (0.8 rad/s) or the waypoint `duration`. For each knot, damped least-squares IK (`S1Kinematics.solve_ee`) from the previous knot, with a nullspace bias to the nominal posture. Before each segment a full IK solve (two starts) checks the target. The torso joins the IK only with `allow=["torso"]`; the chassis never does.

All knots stay in the joint limits and move at most at `velocity_fraction` (0.5) of the joint velocity and acceleration limits (`vuer_env.executor.follow_step`, the `joint_follow` rule). The IK seeds from the commanded setpoints, so the servo lag does not feed back into the plan. The status uses the measured joints.

## One FK path and the calibration seam

`rigs.cartesian.kinematics.kinematic_calibration(record, backend)` is the only function that turns the record into the FK calibration. `S1Kinematics` applies it. The options, the `ee` / `head` observation, the head aim and the server `describe()["kinematics"]` use it. `rigs.calibration` owns the record layout (`joint_offsets`, `mount_residual`); only `kinematic_calibration` calls those readers.

The server sends the resolved values for its backend: `describe()["kinematics"] = {"source", "joint_offsets": {joint: rad}, "mounts": {frame: {"translation_m", "rotation_row_major"}}}`. The studio uses only this field (`studio/src/kinematics.ts`): it adds the joint offsets to the measured joints before its FK, and it applies the mount residuals to the sensor poses (frusta, depth, sensor axes). The "Apply head calibration" toggle turns both off for the display. The studio never reads the `kinematics` section of the record. `tests/test_fk_single_path.py` fails when another module reads the record section, applies joint offsets, or places a sensor without the residuals.

The calibration record (`rigs/calibration/astribot_s1.json`) can have a `kinematics` section:

```json
"kinematics": {
  "joint_offsets": {"applies_to": ["robot"], "radians": {"astribot_head_joint_1": 0.0}},
  "mounts": {"head_rgbd": {"applies_to": ["robot"],
                           "translation_m": [0, 0, 0],
                           "rotation_row_major": [[1, 0, 0], [0, 1, 0], [0, 0, 1]]}}
}
```

- A joint offset adds to the measured joint: `q_true = q_measured + offset`.
- A mount residual multiplies the model frame on the right: `T = T_model @ T_residual` (frames `head_rgbd`, `arm_left_tool`, `arm_right_tool`).
- `applies_to` lists the env backends (`env.spec.backend`). An entry without `applies_to` applies to no backend. The sim does not use the real offsets; the real S1 uses them without a code change.
- For a camera, the residual is in its optical frame (x right, y down, z forward).

Record 2026-11-22.2 (#60) has head joint offsets for the real S1: `astribot_head_joint_1` +0.140251 rad and `astribot_head_joint_2` +0.100532 rad, `applies_to: ["robot"]`. It has no mount residuals yet.

## Sim and real

The options, the controller, the FK and the base pose use the observation only: `joints` (measured), `odometry` and `time`. There is no `if sim`. `tests/conformance/test_cartesian.py` checks that:

- (CI) the backend contract and the recorded traces (real replay and sim) serve the FK inputs with one layout: the four joint-state topics with the joint names of the FK model, and the chassis odometry topic. The real space-scan recording has head and torso joints but no arm joints and no odometry topic (they were not recorded);
- the live MuJoCo env and a replay of its observations give the same `ee`, `head` and base pose, and the same first plan of a composed option;
- the FK agrees with the simulator (tool sites and head camera, 1e-6 m);
- the robot observation space has the same `joints`, `chassis` and `odometry` layout as the sim.

## VecEnv

The S1 option `VecEnv` (`rigs.sim.warp_option_vec`) runs `joint_target`, `joint_trajectory`, `base_velocity` and `base_goto`. Its `base_goto` is the straight move of `vuer_env.option.GOTO` (end reason `done`), not the `GoToPose` route of the single env. The other Cartesian kinds raise `NotImplementedError` there. The goal-conditioned training on the `VecEnv` is a separate task.

## Results in the lab sim

`examples/cartesian_options_demo.py` (private in-process MuJoCo lab env, 2026-11-22): one composed step with a 4-waypoint base route (odom, tolerance 20 mm / 0.03 rad), `head_look_at` on a fixed point (odom, `hold=True`) and 4 left-arm waypoints (base, tolerance 5 mm). Three runs: `holonomic`, `heading`, and `heading-face` (heading with `face_target` on the look-at point).

| Mode | Base waypoints (position error, yaw error, time) | Total |
|---|---|---|
| holonomic | 19.3 mm 0.00° 3.2 s · 19.5 mm 0.94° 6.3 s · 19.6 mm 1.49° 9.4 s · 19.8 mm 0.70° 12.5 s | 12.7 s |
| heading | 19.3 mm 0.00° 3.2 s · 6.5 mm 1.69° 12.1 s · 2.4 mm 1.70° 25.8 s · 5.8 mm 1.70° 34.9 s | 35.1 s |
| heading-face | 19.3 mm 0.00° 3.2 s · 4.5 mm 1.66° 14.0 s · 3.3 mm 1.68° 20.2 s · 5.7 mm 1.63° 29.5 s | 29.7 s |

Left arm (all runs): 2.1 mm 0.08° at 1.0 s · 0.9 mm 0.06° at 2.0 s · 0.7 mm 0.09° at 2.9 s · 0.1 to 0.3 mm 0.05° at 3.9 s.

Head aim (measured joints, after the first second, while the target is in the head range):

| Mode | Mean | Max | Target out of the head range |
|---|---|---|---|
| holonomic | 0.15° | 0.91° | 0% |
| heading | 0.25° | 20.3° (when the target comes back into range) | 39% (`unreachable`) |
| heading-face | 0.16° | 1.24° | 0% |

Before the closed loop (open-loop aim), the holonomic run had 1.95° mean and 8.7° max: the head servo of the sim lags by about 0.2 s (kp 100, kd 10 and joint damping 10 in the MJCF). `tests/test_head_tracking.py` keeps the bounds (mean < 0.5°, max < 2°) with a first-order servo lag of 0.1 s, 0.2 s and 0.35 s.

Evidence: `docs/evidence/cartesian-options/` has the three videos (chase camera and the `head_rgbd` image with the target marker at the optical axis), the head aim error over time (`head_aim_*.csv`, `head_aim_error.png`) and the summaries (`summary_*.json`).

## Tests

| File | Content |
|---|---|
| `tests/test_cartesian_options.py` | Base routes (sequence, tolerances, pass-through and stop, heading mode, contact stop, `base_goto` = one waypoint), the stub controller, composition, `hold`, `replaced`, parsing. Runs in CI. |
| `tests/test_cartesian_kinematics.py` | IK round trip (1 mm, 0.5°), joint and velocity limits, `unreachable`, EE waypoint sequence, head aim on the principal point (0.5°), head saturation, head tracking while the base drives and turns, `head_goto` residual, calibration. |
| `tests/test_head_tracking.py` | Closed-loop head aim with a lagging servo (0.1, 0.2, 0.35 s): mean < 0.5°, max < 2°; heading mode reports `unreachable`, and `face_target` keeps the target in range. |
| `tests/conformance/test_cartesian.py` | Part of the backend conformance suite (#57): the contract and the traces serve the FK inputs (CI); sim and replay give the same answers; FK agrees with the simulator. |
| `tests/test_fk_single_path.py` | One FK-with-calibration path for every consumer; the FK reads the record of the repository. |
| `studio/src/head-calibration.test.ts` | The studio applies joint offsets and mount residuals from `describe()["kinematics"]` only. |
