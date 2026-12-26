# S1 chassis and body state

The S1 publishes the state of its chassis and body on 19 ROS topics: the
wheel motors, the chassis odometry, the centre of mass (CoM), the battery, the
robot mode and the error codes. The simulator publishes the same topics with
the same names, types, layouts and rates. Thus the sim and the robot share one
env API and one viewer.

The table of the topics is `rigs.chassis_state.STATE_TOPICS`. The spec names
are `chassis/...`, `body/...` and `status/...` in `rigs.astribot_s1.ROS_TOPICS`;
`ros_topics(["status"])` selects a whole group.

## Evidence

We sampled the robot read-only on 2026-11-22: a ROS 2 node with
subscriptions only, in the `astribot2` container on lucid, robot at rest in the
normal UI-started state, 30 s window. We did not acquire control, call a
service or create a publisher. The probe is
`scripts/probe_chassis_state_readonly.py`. The samples, statistics and notes
are in `docs/evidence/chassis-state-real-samples.json`.

- **verified**: measured on the robot.
- **inferred**: the topic has a publisher on the robot, but no sample reached
  the workstation while the robot was at rest. The layout comes from the
  `astribot_msgs` definitions and the vendor topic document; the rate comes
  from the same publisher node (the head motor and endpoint topics run at
  250 Hz in a robot-side MCAP of 2026-11-20).
- **unknown**: the meaning is not documented.

| Spec name | Topic | Type | Rate | Layout | Evidence |
|---|---|---|---:|---|---|
| `chassis/motor_states` | `/astribot_chassis/motor_states` | `RobotJointState` | 250 Hz | 4 wheel motors (RF, LF, RR, LR): angle, rate, acceleration, torque | inferred |
| `chassis/motor_to_joint_states` | `/astribot_chassis/motor_to_joint_states` | `RobotJointState` | 250 Hz | joints `[x, y, z_rot]` from the motors | inferred |
| `chassis/endpoint_state` | `/astribot_chassis/endpoint_current_states` | `RobotCartesianState` | 250 Hz | odometry pose (z = 0, yaw quaternion), twist, drive wrench. Not the odometry stream: that is the chassis `joint_space_states` (`describe()["odometry"]`) | inferred |
| `chassis/odometry_desired` | `/astribot_chassis/endpoint_desired_states` | `RobotCartesianState` | 250 Hz | pose integrated from the velocity command | inferred |
| `chassis/odometry_wbc` | `/astribot_chassis/endpoint_wbc_states` | `RobotCartesianState` | 250 Hz | whole-body-control state (sim: the odometry) | inferred |
| `body/com_pos` | `/astribot_whole_body/com_pos` | `DoubleArray` | 250 Hz | `[x, y, z]` m, chassis frame, header stamp 0 | **verified** |
| `body/com_vel`, `com_acc` | `/astribot_whole_body/com_vel`, `com_acc` | `DoubleArray` | 250 Hz | `[x, y, z]` m/s, m/s² | inferred |
| `body/com_force` | `/astribot_whole_body/com_force` | `DoubleArray` | 250 Hz | `[x, y, z]` N (sim: support force m(a − g)) | unknown |
| `body/com_dsc` | `/astribot_whole_body/com_dsc` | `DoubleArray` | 250 Hz | 2 values (sim: xy + v_xy / ω) | layout **verified**, meaning unknown |
| `body/com_rot_moment_rate` | `/astribot_whole_body/com_rot_moment_rate` | `DoubleArray` | 250 Hz | `[x, y, z]` N·m | inferred |
| `status/soc` | `/astribot_error_code/soc` | `std_msgs/Int32` | 30 Hz | battery % (robot: 77) | **verified** |
| `status/voltage` | `/astribot_error_code/voltage` | `std_msgs/Int32` | 30 Hz | battery V (robot: 52) | **verified** |
| `status/pmu_other_status` | `/astribot_error_code/pmu_other_status` | `std_msgs/Int32` | 30 Hz | status word (robot: 2) | unknown |
| `status/mode` | `/astribot_mode` | `std_msgs/Int32` | 30 Hz | robot mode (robot: 1) | unknown |
| `status/errors/camera_driver` | `/astribot_error_code/camera_driver` | `Int32MultiArray` | 5 Hz | active codes | **verified** |
| `status/errors/control_driver` | `/astribot_error_code/control_driver` | `Int32MultiArray` | 46.8 Hz | active codes | **verified** |
| `status/errors/device_driver` | `/astribot_error_code/device_driver` | `Int32MultiArray` | 30 Hz | active codes; layout dim `error_code/device` | **verified** |
| `status/errors/motion_server` | `/astribot_error_code/motion_server` | `Int32MultiArray` | 2 Hz | SDK heartbeat codes | inferred |

`/astribot_chassis/joint_space_states` (`[x, y, z_rot]`) was already simulated.
`/astribot_error_code/volatge` (misspelled) has a subscriber and no publisher.

Error codes: the vendor SDK reads the third digit of a code: 2 is an error,
1 is a warning, 0 is information. The healthy codes are 12000000 (hardware),
13000000 (control), 14000000 (cameras) and 16000000 (motion server). On the day
of the probe the camera driver sent 14120004 and 14120003 (both wrist cameras
disconnected: warnings).

**Not verified:** the chassis motor count, order, gear ratio and current;
the frame of the chassis endpoint twist; `com_force`, `com_dsc`, `mode` and
`pmu_other_status` semantics. Checking them needs a moving base, and we did
not command the robot. The robot reads the CoM at z = 0.457 m; the sim model
gives 0.807 m above the ground in the same posture. Thus the frame height or
the mass model differs.

## The simulated values

`rigs.sim.chassis_state.ChassisStateSim` computes the values for every S1 sim
backend (MuJoCo CPU, MuJoCo Warp, Newton, Isaac Sim). It needs only the joint
and chassis state of the env and the velocity command. The sim values are
clean ground truth: add noise and drift with the
[perturbation wrappers](guide-perturbations.md).

- **Odometry.** Four virtual wheel encoders see the true chassis twist (the
  omni-wheel geometry of the vendor URDF; radius 0.081 m from the model mesh).
  The odometry integrates the wheel forward kinematics at every tick, with the
  integrator of the simulators. Thus it equals the true pose: the test
  `test_odometry_follows_the_true_pose_while_driving` drives three segments and
  finds an error below 1e-9 m. The true pose stays in `obs["chassis"]["pose"]`;
  the sim server also publishes it on `/sim/chassis_ground_truth` (sim only).
- **Motors.** The MJCF drives the chassis with velocity servos on the planar
  x, y and yaw joints. The servo force `gain * (command - rate)` maps to the
  wheel torques through the wheel Jacobian. Current = torque /
  `MOTOR_TORQUE_CONSTANT_NM_PER_A` (0.12 N·m/A, an assumed placeholder).
- **Centre of mass.** A host MuJoCo model of the same MJCF gives
  `subtree_com`, `subtree_linvel` and `subtree_angmom` of the robot root.
  Acceleration and the angular-momentum rate are differences between two
  observations. All vectors are in the chassis frame (origin on the ground).
- **Battery.** `Battery`: linear state of charge, voltage linear in the
  charge (13-cell pack, 44.2 V to 54.6 V, assumed). The default holds the robot
  reading constant: 77 % and 52 V. Set `battery_soc_pct` and
  `battery_discharge_pct_per_h` on the env config.
- **Mode and error codes.** The healthy robot values: mode 1, PMU status 2 and
  the healthy code of each component.

### Observation entries

| Key | Content |
|---|---|
| `odometry` | `pose` `[x, y, yaw]` (yaw unwrapped), `velocity` `[vx, vy, wz]` (chassis frame) |
| `motors/chassis` | `position`, `velocity`, `torque`, `current` of the 4 wheels |
| `com` | `pos`, `vel`, `acc`, `force`, `dsc`, `rot_moment_rate` |
| `status` | `soc`, `voltage`, `pmu_other_status`, `mode` (int32) and `errors/<component>` (8 codes, zero padded) |

### Fault injection (sim only)

Use these calls to test the viewer alarms:

```python
env.inject_fault("device_driver", [12000000, 12205000])  # PMU board disconnection
env.set_status(mode=3, soc_pct=15)
env.clear_faults()
```

The sim-s1 server has the same control as the `sim_status` operation:

```python
with rigs.make("ws://127.0.0.1:8857", token=token) as viewer:
    viewer.sim_status(faults={"device_driver": [12205000]}, soc_pct=15)
    viewer.sim_status(clear_faults=True)
```

## Studio

The minimap shows the battery charge and voltage, the mode and the most
severe active code (errors in red, warnings in amber; the tooltip lists all
codes). The studio subscribes the status topics automatically when the
server has them. The **Odometry** toggle on the minimap draws the odometry
trail (dashed) and, in the simulator, the ground-truth trail. Both trails are
on the minimap only.

<figure>
  <img className="only-light" src="/media/chassis-minimap-light.png" alt={"Minimap with the odometry and ground-truth trails of a sim base turn, a device-driver error alarm, battery 77 %, 52 V and mode 1"} />
  <img className="only-dark" src="/media/chassis-minimap-dark.png" alt={"Minimap with the odometry and ground-truth trails of a sim base turn, a device-driver error alarm, battery 77 %, 52 V and mode 1"} />
  <figcaption>Sim base on a 0.35 m/s, 0.35 rad/s curve with an injected device-driver error (12205000). The odometry and the ground truth agree (error below 1e-15 m).</figcaption>
</figure>

`studio/scripts/verify_chassis_state.py` makes this check against a live sim
server and saves the screenshots.
