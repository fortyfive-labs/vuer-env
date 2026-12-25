# S1 IMUs

The S1 chassis has three inertial measurement units (IMUs). The chassis has no
range, ultrasonic, time-of-flight or cliff sensors. Its other sensors are the
two Livox Mid-360 LiDARs. The simulator now gives the three IMUs with the same
topic names, message types, frame ids, units and rates as the real robot.

| Spec name | ROS topic | Type | Rate | Site in the model |
| --- | --- | --- | ---: | --- |
| `chassis_imu` | `/astribot_whole_body/chassis_imu` | `std_msgs/msg/Float64MultiArray` | 250 Hz | `astribot_chassis_imu_site` |
| `lidar_front_imu` | `/livox/imu_front` | `sensor_msgs/msg/Imu` | 200 Hz | `lidar_imu_site` |
| `lidar_rear_imu` | `/livox/imu_back` | `sensor_msgs/msg/Imu` | 200 Hz | `lidar_back_imu_site` |

`rigs.astribot_s1.IMUS` is the one table for these values. `ROS_TOPICS` maps
each spec name to its topic, so `ros_topics(["imus"])` or
`ros_topics(["chassis_imu"])` selects the topics on the robot and in the sim.

## Message layouts on the real robot

We read the real robot read-only on 2026-11-22 (`ros2 topic echo` and
`ros2 topic hz` in the `astribot2` container; no control, no service call).
The raw values are in `docs/evidence/imu-real-samples.json`.

**Chassis IMU.** `std_msgs/msg/Float64MultiArray` without a header (no time
stamp, no frame id). The vendor document
(`06_02_ROS_Topic_Interface_Descriptions.md`) gives the order but not the units:

| Index | Value | Unit | Status |
| --- | --- | --- | --- |
| 0, 1, 2 | Angle around x, y, z (roll, pitch, yaw) | rad | Inferred. At rest, roll and pitch agree with the tilt from the accelerometer to 0.003 rad. In degrees they would be 57 times larger. |
| 3, 4, 5 | Angular velocity around x, y, z | rad/s | Inferred from the noise (std 0.0012) and the zero mean. Not verified with motion. |
| 6, 7, 8 | Linear acceleration along x, y, z | g | Verified. At rest the norm is 0.997. |

The robot publishes at 250.0 Hz (`ros2 topic hz`, window of 2000 samples).
These points are not verified: the Euler convention (roll and pitch are near
zero at rest), the reference of the yaw angle (it reads −0.603 rad at rest),
and the sign of the yaw rate during a real base turn.

**Livox IMUs.** `sensor_msgs/msg/Imu` from the node `livox_lidar_publisher`,
200.0 Hz each, QoS reliable and volatile. Both topics use the frame id
`livox_frame`. The Mid-360 gives the linear acceleration in units of **g**, not
m/s² (verified: z is 0.992 at rest). It does not estimate the orientation: the
orientation is always the identity quaternion, and all covariances are zero.

The graph also has `/astribot_whole_body/imu_sensor/astribot_chassis_imu_site`
(`sensor_msgs/msg/Imu`) with no publisher. It is not the chassis IMU.

## Simulation

`rigs.sim.imu.load_model` compiles the MJCF with three MuJoCo sensors at each
IMU site: an accelerometer, a gyro and a framequat. The model file does not
change. The MuJoCo accelerometer measures the specific force, so a robot at rest
reads +1 g along the site z axis, as on the real robot. The sim divides by the
standard gravity (9.80665 m/s²) to give g.

The MuJoCo CPU env (`fortyfive/s1-tabletop-mujoco-v0`) and the MuJoCo Warp env
give the IMUs. Newton and Isaac Sim do not give them yet; their observation
space has no IMU entries.

The live sim server (`robot-viewer --backend sim-s1`) publishes the three topics
with the layouts above. The chassis message has no header, so its sample has no
source stamp. The Livox messages have `frame_id` `livox_frame`, the identity
orientation and zero covariances.

## Observation

`S1Observations.imus` holds one `vuer_env.Imu` (`rate_hz`, `enabled`) per IMU.
The default enables all three at the real rates. `obs["imus"][name]` has:

| Key | Space | Unit |
| --- | --- | --- |
| `linear_acceleration` | `TensorSpace((3,))`, names x y z | g |
| `angular_velocity` | `TensorSpace((3,))`, names x y z | rad/s |
| `orientation` | `RotationSpace(1, "quaternion_xyzw")` | in the world frame |

Vectors are in the sensor frame (the site). The chassis IMU gives its
orientation from the framequat sensor. The Livox IMUs give the identity, as the
real driver does. Each IMU samples at its own rate; `obs["stamps"][name]` is
the sim time of the newest sample.

```python
from vuer_env import registry
from vuer_env.interface import Imu
from rigs.astribot_s1 import default_imus
from rigs.sim.tabletop import sim_observations

env = registry.make("fortyfive/s1-tabletop-mujoco-v0")
obs, _ = env.reset(seed=0)
obs, *_ = env.step({"chassis": [0.0, 0.0, 0.5]}, dt=1.0)  # turn the base for 1 s
obs["imus"]["chassis_imu"]["angular_velocity"]   # about [0, 0, 0.5] rad/s
obs["imus"]["lidar_front_imu"]["linear_acceleration"]  # about [0, 0, 1] g

# Turn one IMU off (the dict replaces the default, so start from it):
imus = {**default_imus(), "lidar_rear_imu": Imu(enabled=False)}
env = registry.make("fortyfive/s1-tabletop-mujoco-v0", observations=sim_observations(imus=imus))
```

`tests/test_sim_imu.py` checks that a static robot reads 1 g up (±0.01 g) and a
gyro of zero (±0.001 rad/s), and that a base turn at 0.5 rad/s gives a gyro z of
0.5 rad/s (±0.01) at all three IMUs and a matching yaw change.

## Studio

Switch an IMU on or off in the **Sensors** list or the **Topics** tree.
While an IMU is on, the left rail shows its current x, y, z values and a compact
chart (`EpisodeLineChart`) of the last 10 s (the chart panel itself has no switches). The
**Accel / Gyro** button group selects the quantity. The chart gets the samples
at the viewer rate (at most 60 Hz), not at the full IMU rate.

<figure className="doc-figure">
  <img className="only-light" src="/media/imu-panel.png" alt={"The studio with the chassis IMU gyro (0.4 rad/s yaw rate during a sim base turn) and the front LiDAR IMU acceleration (1 g up)"} />
  <img className="only-dark" src="/media/imu-panel-dark.png" alt={"The studio with the chassis IMU gyro (0.4 rad/s yaw rate during a sim base turn) and the front LiDAR IMU acceleration (1 g up)"} />
  <figcaption>The sim base turns at 0.4 rad/s. The chassis IMU gyro z reads 0.400 rad/s; the front LiDAR IMU reads 1.000 g up.</figcaption>
</figure>

To run it (sim only):

```bash
robot-viewer --port 8831 --backend sim-s1 --enable-control True \
  --admin-token-file /path/to/auth/admin-token --allowed-origin http://127.0.0.1:3031
cd studio && ROBOT_ENV_PORT=3031 pnpm dev
uv run --with playwright python studio/scripts/verify_imus.py \
  http://127.0.0.1:3031/ ws://127.0.0.1:8831 /path/to/auth/admin-token studio/evidence light
```
