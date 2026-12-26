# Backend contract: sim, robot and replay

The goal is that the sim and the real robot are interchangeable in tests. This page describes the three parts that make this possible: the backend contract, the replay backend and the conformance suite. It is written in AECMA Simplified Technical English.

## Why

These bugs came from sim and robot that were different:

- The sim got the rear LiDAR residual a second time.
- On the robot, depth was bound to the frame of the colour camera.
- The studio calculated frustums apart from the data.
- The studio polled the sim-only `sim_errors` op on the real backend.
- Some topics have a zero header stamp.
- The LiDAR clock is about 356 s ahead of the workstation clock.

Each bug was a difference that no test saw. The contract makes each difference a test failure.

## The contract

`packages/rigs/src/rigs/contract/s1.json` is generated. Do not edit it. Generate it with:

```bash
python -m rigs.contract --write   # regenerate
python -m rigs.contract --check   # exit 1 when it is stale (CI does this)
```

The generator reads the tables that the backends use: `rigs.astribot_s1` (`ROS_TOPICS`, `CAMERAS`, `LIDARS`, `IMUS`, `JOINT_STATE_RATE_HZ`), `rigs.chassis_state.STATE_TOPICS`, `rigs.camera_intrinsics` and the calibration record. It compares every topic with the real ROS graph (`docs/evidence/ros-graph.json`). If a type is different, generation stops. It adds the rates that the recorded sessions show (`docs/evidence/recorded-rates.json`, from `scripts/measure_recorded_rates.py`).

For each of the 39 S1 topics the contract gives:

| Field | Meaning |
| --- | --- |
| `name`, `type` | Spec stream name and ROS message type |
| `required` | False for the grippers and the wrist cameras (no frames on the idle robot) |
| `rate_hz`, `rate_band_hz` | Robot rate; a measured rate must be in 0.6 to 1.4 times this rate |
| `frame_id`, `wire_frame_id` | The frame that servers report, and the frame on the wire. The S1 camera driver sends an empty frame; the server reports `<camera>_<color\|depth>_optical_frame` (the S1 driver profile `camera_intrinsics.s1_stream`) |
| `stamp` | `clock` (domain `robot-clock`), `zero` (`ros-header-zero`, the `com_*` topics) or `absent` (no header: `Int32`, `Int32MultiArray`, `Float64MultiArray`) |
| `payload` | Joint names and arrays; IMU layout and units; LiDAR fields; camera `stream_kind`, format, device shape, intrinsics, depth frame and `color_from_depth` |

The contract also holds the calibration record, the capabilities schema and a list of `gaps`: the fields that are not known yet (wrist camera rates and shapes, gripper joint names, torso `color_from_depth`). The checks do not compare a field that is in `gaps`.

### Camera metadata

The contract uses the field names of the studio sensor binding (#53):

- the topic list has `metadata.stream = {kind: color | depth | grey, frame_id, frame_id_source}`;
- each camera preview has `frame_id`, `intrinsics` (for the sent image size) and, for depth, `color_from_depth`;
- intrinsics come from, best first: a ROS `CameraInfo`, the calibration record entry `cameras[<frame_id>]`, then the S1 tables (flagged `calibrated: false` when they are nominal).

### Clock domains

The S1 stamps joints, cameras, IMUs and LiDARs in one robot clock (`robot-clock`): in the recordings, every stamp is 0 to 0.3 s before the robot-side receipt. The workstation clock can be different (the LiDAR stamps were 356 s ahead on 2026-11-22). Use the receipt age for freshness. Use the stamps only for alignment in one domain. The sim stamps in `simulation-time`; the capabilities give the map (`clock.domains`).

## Capabilities

`describe()["capabilities"]`:

```json
{
  "schema": "rigs-capabilities-v1",
  "kind": "robot | sim | replay",
  "contract": {"robot": "astribot-s1", "version": 1, "digest": "..."},
  "clock": {"mode": "live | realtime | fast", "domains": {"robot-clock": "simulation-time"}},
  "control": false, "navigation": false,
  "ops": ["sim_errors", "sim_status"],
  "topics": ["/sim/bodies", "/sim/chassis_ground_truth"],
  "recording": {"path": "...", "duration_s": 532.9, "topics": ["..."]}
}
```

`ops` and `topics` are not empty only on the sim. Sim-only topics are always under `/sim/`. The `auth` reply also has `backend_kind`, `contract` and, on a replay, `read_only: true`. The studio backend switcher (#49) uses these: it shows no sim panel on the robot and no control on a replay.

## Replay backend

```bash
robot-viewer --backend replay \
  --recording ~/astribot_ws/mapping-recordings/space-scan-20261121T010257Z \
  [--replay-clock realtime|fast] [--replay-speed 1.0]
```

The replay backend is the ROS backend on a recording. A replay runtime stands in for rclpy: it lists the recorded topics, and its subscriptions get the recorded messages. `rigs.rosbag` decodes them (the one CDR reader; the navigation replay uses it too). After the subscription callback, all code is the live code: the rate gate, the previews, the intrinsics, the contract frames and clock domains.

- `--recording` takes a session folder (with `bag/`), a bag folder or one `.db3` shard. The S1 recordings are rosbag2 sqlite3. MCAP is not supported.
- `realtime` sends each message at its recorded receipt time. `fast` sends the messages as fast as possible.
- The backend clock is the recording clock: `received_at` is the recorded receipt time. Thus a fast replay has the recorded rates.
- The session repeats. Each repeat moves the receipt times and the header stamps forward by one session length.
- The capabilities say `kind: "replay"`. The server refuses `--enable-control` and `--enable-navigation` with a replay, and the replay has no control worker.

## Conformance suite

`tests/conformance/` checks backends against the contract. `rigs.contract.conformance.capture` selects every contract topic that a backend lists, reads it for some seconds and writes a trace (JSON, no pixels). `check(trace)` gives the violations. `compare(sim, real)` gives the differences.

| Lane | Command | What runs |
| --- | --- | --- |
| CI | `pytest -m "not sim"` | the contract file is current; a replay of a written S1-shaped bag; the recorded traces `traces/replay-space-scan.json` (robot) and `traces/sim-s1.json`; the #53 sensor-stream fixture |
| Local | `pytest -m sim tests/conformance` | the live sim, and the sim against the robot trace |
| Local | `pytest tests/conformance --recording PATH` | a fast replay of a real session |
| Opt-in | `pytest tests/conformance --live-robot` | the robot through the ROS backend, read-only (subscriptions only) |

Each topic is checked for: presence, type, rate band, `frame_id`, stamp domain, preview kind and frame, intrinsics for the sent size, depth frame and `color_from_depth`, joint array lengths and IMU fields. The capabilities are checked too. Any difference between the sim and the robot on a contract topic fails `test_sim_matches_real`.

To record new traces:

```bash
python -m rigs.contract trace --backend replay --recording PATH --out tests/conformance/traces/replay-space-scan.json
python -m rigs.contract trace --backend sim-s1 --out tests/conformance/traces/sim-s1.json
python -m rigs.contract verify tests/conformance/traces/sim-s1.json tests/conformance/traces/replay-space-scan.json
```

## Sim fixes

The first trace of the sim had 22 violations (`traces/sim-s1-before-contract.json`; a test makes sure that the checks still find them):

| Violation | Fix |
| --- | --- |
| Depth on `depth_image` as `sensor_msgs/Image`; the robot uses `depth_compress` (`CompressedImage`, format `raw`) | The sim serves `depth_compress`; the camera table comes from `rigs.astribot_s1.CAMERAS` |
| Depth previews had no `color_from_depth` | Identity (the sim renders depth at the colour camera), declared on each preview |
| Joint states at 45 Hz; the robot sends 250 Hz | 250 Hz (`JOINT_STATE_RATE_HZ`), with a mean-rate schedule |
| Joint `acceleration` and `torque` empty | MuJoCo `qacc` and `qfrc_actuator` |
| `com_*` stamps in sim time; the robot sends zero | The source stamp comes from the message header, with one rule for the sim and the ROS backend |

The ROS backend got one fix: the camera samples report the contract frame (the driver sends an empty `frame_id`), and each stamp has the contract clock domain.
