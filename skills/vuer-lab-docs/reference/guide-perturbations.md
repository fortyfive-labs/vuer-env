# Perturbation wrappers

The simulators give clean ground truth. Noise, drift and systematic errors are
env wrappers in `vuer_env.perturb`. Thus one wrapper adds them to a simulator,
to the real robot (to test the robustness of a policy on real data) and to the
remote client. The wrappers change observations only, never actions.

## Perturbations

| Perturbation | What it changes |
|---|---|
| `SensorNoise(streams={pattern: Noise(...)})` | Additive and multiplicative noise per element. LiDAR clouds: noise on the range from `origin`. Depth images (uint16 mm): std in metres, zero pixels stay zero. `dropout`: the whole sample repeats the previous one (with its stamp). `point_dropout`: cloud points become invalid, depth pixels become 0. |
| `SystematicMisalignment(sensors={name: Mount(...)})` | A fixed mount error per sensor: points `p` become `R (p - origin) + origin + t` (LiDAR and camera point clouds); IMU vectors become `Rᵀ v` and the orientation `q·R`. `time_offset_s` shifts the stamp; `latency_s` delays the data and its stamp. RGB and depth images are not re-rendered. |
| `OdometryDrift(scale, yaw_scale, yaw_rate_bias, position_walk, yaw_walk)` | Integrates the clean odometry increments with scale errors, a yaw-rate bias (rad/s) and random walks (per √s). The clean values go to `obs["ground_truth"]["odometry"]`. Without an `odometry` entry it drifts `chassis` (the chassis joint state of the real robot). |
| `ImuBias(imus, gyro_bias, gyro_bias_std, gyro_walk, gyro_scale, accel_...)` | Bias drawn at reset, random walk per step and scale, for the gyro (rad/s) and the accelerometer (g). |

Streams are the `/`-joined paths of observation leaves, matched with `fnmatch`
patterns: `joints/*/position`, `imus/chassis_imu/angular_velocity`,
`lidars/lidar_front`, `images/head_rgbd_depth`, `odometry/pose`.

## One wrapper with a list

```python
from vuer_env.perturb import ImuBias, Noise, OdometryDrift, Perturb, SensorNoise

env = Perturb(env, [
    SensorNoise(streams={"joints/*/position": Noise(additive_std=1e-4)}),
    OdometryDrift(scale=0.01, yaw_rate_bias=0.001),
    ImuBias(gyro_bias_std=0.002, gyro_walk=1e-4),
], seed=0)

env = Perturb.from_preset(env, "s1-measured", seed=0)
env = Perturb.from_config(env, '{"seed": 0, "items": [{"kind": "ImuBias", "gyro_bias": 0.01}]}')
```

The items apply in list order. Item `i` draws from its own generator,
`SeedSequence(seed, spawn_key=(i,))`. `Perturb` needs a sync env; use
`AsyncPerturb` over an `AsyncEnv`.

## Single wrappers

Called with an env first, a perturbation class returns the wrapper (sync or
async, as the env). Stacked single wrappers give the same values as the list
when each one has its list `index`:

```python
env = OdometryDrift(SensorNoise(env, streams=..., seed=0), scale=0.01, seed=0, index=1)
# == Perturb(env, [SensorNoise(streams=...), OdometryDrift(scale=0.01)], seed=0)
```

## Reports

`describe()` gives the seed and every item with its parameters and `notes`
(where each value comes from). Each `reset` and `step` adds
`info["perturb"]`: the same description and the state of each item (for
example the drawn IMU biases and the odometry pose error). `levels` lists the
wrapper with its items.

## Preset `s1-measured`

| Item | Value | Source |
|---|---|---|
| joint position noise | 7e-6 rad | measured: std at rest, `/astribot_whole_body/joint_states`, 400 samples, 2026-11-22 |
| joint velocity noise | 5e-4 rad/s | measured: same samples |
| chassis IMU gyro / accel noise | 1.2e-3 to 1.4e-3 rad/s / 4.2e-4 to 5.1e-4 g | measured: 830 samples at rest |
| LiDAR IMU gyro noise | 8.5e-4 to 1.4e-3 rad/s | measured: `/livox/imu_front`, 663 samples |
| LiDAR IMU accel noise | 5e-4 g | assumed |
| LiDAR range noise | 0.02 m | assumed (Mid-360 accuracy class) |
| depth noise | 1 % of range | assumed |
| rear LiDAR mount | rotation vector (0.27, −0.41, −1.55)° (1.62°), (−0.7, 4.4, −0.7) mm | measured: residual against the front LiDAR, 2026-11-20 |
| front LiDAR IMU gyro bias | (−0.0331, 0.0041, −0.0067) rad/s | measured: mean at rest |
| gyro bias walk | 1e-5 rad/s/√s | assumed |
| odometry drift | scale 1 %, yaw scale 1 %, yaw-rate bias 0.001 rad/s, walks 0.002 m/√s and 0.001 rad/√s | assumed: not measured yet |

## Persistent errors in the live sim

The live sim server (`--backend sim-s1`) can apply one preset of perturbations to
the data that it publishes. Use this to test viewers and navigation with sensor
errors. The server keeps the setting: it stays the same after a viewer
reconnects, until a viewer changes it. A server restart sets it to `off`.

The errors apply to:

* the joint state topics;
* the chassis odometry (`/astribot_chassis/endpoint_*_states`);
* the IMU topics (chassis IMU and the two Livox IMUs);
* the two LiDAR clouds (in `livox_frame`);
* the scans and the wheel odometry that live SLAM navigation reads.

The ground truth (`/sim/bodies` and `/sim/chassis_ground_truth`) stays clean.
Each data group has its own random streams, so the errors are the same for the
same seed and the same sequence of samples.

| Preset | Errors |
| --- | --- |
| `off` | none |
| `s1-measured` | the preset above |
| `lidar-rear-2deg` | a 2° yaw error of the rear LiDAR mount, about the rear sensor |
| `odom-drift` | odometry scale 3 %, yaw scale 2 %, yaw-rate bias 0.01 rad/s, random walks |
| `imu-bias` | gyro bias (0.02, −0.015, 0.01) rad/s and accelerometer bias (0.02, −0.02, 0.01) g on every IMU, with a random walk |
| `combined` | the measured sensor noise, and the three large errors above |

The values of the last four presets are assumed (`rigs.sim.errors`).

In the studio, use the **Sim errors** row of the **Controls** panel. All viewers see the
active preset. To change it, acquire control first. When errors are on, a note
shows which perturbations are active.

Over the wire, send the `sim_errors` op:

```python
await env.sim_errors()                           # read the status
await env.sim_errors(preset="lidar-rear-2deg")   # set a preset (the control owner)
await env.sim_errors(items=[{"kind": "ImuBias", "gyro_bias": 0.05}], seed=1)
```

A real-robot server refuses the op.

## Tests

`tests/test_perturb.py` (no simulator; runs in CI): the noise and dropout
statistics match the config, the same seed gives the same values, the single
wrappers stack like the list, the odometry follows the bias, scale and random
walk, the IMU bias and the mount errors are exact, presets and JSON give the
same wrapper, the async twin and the remote client give the same values as a
local env. `tests/test_sim_chassis_state.py` applies the preset to the MuJoCo
S1 env. `tests/test_sim_errors.py`: the `sim_errors` op, persistence after a reconnect,
clean ground truth, and the 2° rotation of the rear cloud.
