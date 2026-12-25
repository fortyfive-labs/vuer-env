# Camera calibration (S1 head and torso RGB-D)

This page tells how the S1 head and torso RGB-D cameras are calibrated against the
LiDARs. It is written in AECMA Simplified Technical English.

## Current result (2026-11-23, multi-pose, record `2026-11-23.1`)

- **Record `2026-11-24.1` (2026-11-24).** The `head_rgbd` `color_from_depth` translation is now the
  factory value of this unit, (−32.79, −0.60, +2.51) mm (Orbbec SDK `depth_to_color` and K4A raw
  calibration, read 2026-11-19), not the nominal (−32, −2, +4) mm. The rotation stays the edge fit
  (the factory rotation is not rigid: determinant 0.9944). The model (bundle `fortyfive/astribot-s1@5`, entry `s1-vendor-aos`) puts the
  colour origin at the CAD RGB lens centre (2.1 mm in image x). On the 12 head poses and the live
  capture the metrics change by noise only (overlap 1.875 → 1.867 cm, RGB-to-LiDAR 5.556 → 5.565 px),
  and a new offset solve moves j1/j2 by +0.025° / −0.029°: the head offsets stay.

- **Head joint offsets: j1 = +7.39°, j2 = +5.67°** (`2026-11-22.2`: +8.04°, +5.76°). The
  solve (`rigs.calibration.multipose`) uses 12 head poses (head j1 −25° to +18°, j2 −9° to
  +16°). The camera pose is `FK(q + offset) · CAD mount · color_from_depth`; the camera
  has no free pose. The 2026-11-22 solve fixed the depth origin at the model without the
  offsets and fitted a rotation only; the two did not agree (16, −1.6, −23 mm; 0.71°).
- The depth intrinsics and `color_from_depth` stay at the 2026-11-22 values. A scene
  split showed that a1 and the depth scale, when free in the multi-pose solve, take up
  kinematic errors and get worse on the other scene.
- A grid start (j1, j2, scale; share of depth points within 5 cm of the LiDAR) is
  necessary: the j1 basin is about ±3°. Three grid starts agree within 0.04°.
  Leave-one-out: 0.03° / 0.02° std.
- Against `2026-11-22.2`: depth-to-LiDAR overlap is better at 11 of 12 poses
  (1.07–2.82 cm), RGB-to-LiDAR edges at 12 of 12 (1.75–11.89 px). P1 and P2 stay above
  8 px with every variant.
- **LiDARs.** The front LiDAR IMU shows 0.08° tilt: the CAD mount stays. The floor in the
  lab is not level (about 1° rise ahead), so floor height and tilt are not limits there.
  A fit before and after a 180° chassis turn (`rigs.calibration.lidars.solve_rear_turn`)
  changes the rear residual by 0.03°: the rear LiDAR is correct. The two LiDAR IMUs differ
  by 0.34° (IMU bias); do not use them for absolute tilt.
- **Torso.** Six torso poses (j4 ±15°, j3 ±6°, height ±) show a torso pitch sum of about
  −1.5°. This explains the extra pitch that the head data want. The head offsets above
  stay better than `2026-11-22.2` at all these torso poses. Torso j1–j3 are not separable
  yet (a height direction of about 2 cm; check the CAD link lengths). The record has no
  torso offsets.
- **Caution.** A torso j1 move alone (+5°) moved the model centre of mass 5 cm forward
  and the vendor controller stopped the robot (13270016, CoM out of the longitudinal
  range). Before torso motion, check the model CoM with the real arm angles.

## Summary (2026-11-22, capture pose0)

- The head depth floor was about 15 cm too high (22 cm at the floor median, 4.5° tilt).
  The main cause was the **depth intrinsics**: the raw Femto Bolt depth stream needs a
  radial undistortion. Without it, the floor bends and the floor-to-wall angle is 76°,
  not 90°.
- After the depth intrinsics, the head depth agrees with the LiDAR only when the head
  turns 9.9° more. Head **joint zero offsets** of j1 = +8.04° and j2 = +5.76° explain this
  rotation (0.7° residual). The RGB image of the head agrees with this result too: the
  depth edges land on the RGB edges (3.2 px) only with these offsets.
- The torso camera needs only a small depth correction. Its values are **preliminary**.
- The kinematics of the studio model, the sim MJCF and the vendor SDK URDF are the same.
  The real path has no mapping bug (names, order, sign, units). A test keeps them the same.

| Metric (depth vs front LiDAR) | Head before | Head after | Torso before | Torso after |
|---|---:|---:|---:|---:|
| Nearest-LiDAR distance, median | 0.140 m | 0.032 m | 0.083 m | 0.041 m |
| Nearest-LiDAR distance, p95 | 0.563 m | 0.361 m | 0.345 m | 0.259 m |
| Depth points within 5 cm | 20 % | 57 % | 33 % | 56 % |
| Overlap median (pairs < 0.3 m) | 0.104 m | 0.027 m | 0.074 m | 0.039 m |
| Floor height (median of floor points) | +0.218 m | +0.015 m | +0.037 m | −0.001 m |
| Floor tilt | 4.46° | 0.90° | 1.05° | 0.41° |
| Depth edges on RGB edges, median | 7.39 px | 3.24 px | 6.53 px | 6.63 px |
| LiDAR edges on RGB edges, median | 10.76 px | 9.45 px | 5.97 px | 5.97 px |

The LiDAR floor itself has a tilt of 0.60° and a height of −0.016 m at the robot. The
p95 values include objects that only the camera sees (table tops, the person at the
desk): the LiDAR is 17 cm above the floor and does not see them.

## Calibration record

The values are in the S1 calibration record `packages/rigs/src/rigs/calibration/astribot_s1.json`
(schema `rigs-calibration-v1`), version `2026-11-22.2`. Per-unit calibration is data in
the record, not a change of the model. One record is the source for all consumers:

| Section | Content | Consumers |
|---|---|---|
| `kinematics.joint_offsets` | `radians` by SDK joint name, `q_true = q_measured + offset`, `applies_to: ["robot"]` | the one S1 FK path: `rigs.cartesian.kinematics.kinematic_calibration` (Cartesian options, `ee` / `head` observations, head aim) and the server `describe()["kinematics"]`, which the studio applies to its forward kinematics (robot, camera frusta, depth). See [Cartesian options](guide-cartesian-options.md). |
| `kinematics.mounts` | optional mount residuals, `T_cal = T_model · T_residual` (none now) | the same |
| `cameras["head_rgbd_depth_optical_frame"]` | `intrinsics` (fx, fy, cx, cy, `radial` [a1, a2], size), `depth_scale_m`, `color_from_depth` (row-major 4×4), metrics, evidence | the server attaches them to each depth sample (`sensor_preview`) |
| `cameras["torso_rgbd_depth_optical_frame"]` | the same, `status: "preliminary"` | the same |

`applies_to` lists the backend kinds. The sim is never in it, so the sim applies no
offset and no camera correction (its cameras are exact, see the RGB-D guide).

Head depth (640×576, the raw Femto Bolt NFOV stream, not registered to colour; the driver
sends an empty `frame_id` and no `CameraInfo`):

| Value | Result | Before (nominal) |
|---|---|---|
| fx, fy | 504.5, 504.5 (device family value, held) | 504.5 |
| cx, cy | 327.5, 333.0 (held) | 327.5, 333.0 |
| radial a1 | 0.4185 ± 0.0009 | 0 |
| depth scale | 0.9900 ± 0.0003 (`depth_scale_m` 0.000990) | 1 |
| `color_from_depth` rotation | nominal 6° tilt + 1.72° | 6° tilt |
| `color_from_depth` translation | (−32, −2, 4) mm, nominal (edges do not fix it) | the same |

The ± values are least-squares 1-sigma at one pose. With the focal free, the focal, the
radial term and the scale trade off: fits from 504 to 642 px have almost the same
residual. For this reason the head focal stays at the device value.

Torso depth (640×480, preliminary): fx = fy = 372.1 px, centred principal point,
a1 = 0.007, scale 0.949. The depth origin is held at the colour origin, so the scale can
absorb an origin offset. The colour mount stays the anchor; the depth-edge solve of the
torso is ambiguous (8° from the start), so it is not used.

Head joint offsets: j1 = +0.14025 rad (+8.04°), j2 = +0.10053 rad (+5.76°), from one
static pose. One pose cannot separate a joint offset from a mount error. The head pose
plan below separates them.

## Method

The base frame is the sim model (MJCF `rigs/sim/assets/s1_tabletop`) with the chassis at
zero: the floor is z = 0. The front LiDAR is the reference. Its points come from 205
sweeps (30 s) in the model mount `lidar_front`. Points of the robot itself and the
no-return origins are removed.

1. **Capture** (`rigs calibrate capture`). Read-only subscription: head and torso colour
   (JPEG), raw depth (`depth_compress`, uint16 mm), both LiDARs, the head, torso and
   chassis joint states. Images are kept every 0.25 s. The robot must be still: the
   capture checks the joint spans (head and torso < 0.002 rad, chassis < 0.01). All S1
   sources use the robot clock (about 356 s ahead of the host). The per-topic offset
   (median of receipt − stamp) is in the report. The robot is static, so all frames
   pair.
2. **Depth median.** The per-pixel temporal median of the 112 depth frames (a pixel needs
   60 % valid frames). This removes the depth noise and moving people.
3. **Stage A, depth to LiDAR.** Unproject each depth pixel:
   `xd = (u − cx)/fx`, `yd = (v − cy)/fy`, `r² = xd² + yd²`,
   `p = (xd·g·z·s, yd·g·z·s, z·s)` with `g = 1 + a1·r² + a2·r⁴`. Move the points with
   `T_base_depth = T_base_colour(model, joints) · color_from_depth · R(ω)`. Then do
   point-to-plane ICP against the LiDAR (normals from 20 neighbours; planar points only):
   minimise `Σ ρ(nᵢ·(pᵢ − qᵢ))` (soft-L1, 1 cm) over ω, a1 and s (and the focal for the
   torso). The gate shrinks from 0.6 m to 3 cm in 25 iterations. The start is the best
   point of a rotation grid (±12°, 3° steps) by the share of points within 5 cm. The depth
   origin stays at the model value: one static view does not separate a translation along
   the view from the scale.
4. **Stage B, depth to colour.** Find the depth discontinuities in the median depth
   (a jump of 6 cm and 4 %, up to 6 pixels away). Unproject them with the stage A values,
   move them with `color_from_depth`, and project them into the colour image (factory K
   and distortion). Minimise the mean truncated distance to the RGB edges (Sobel, top
   10 %, thinned; distance transform), coarse to fine (40, 20, 10, 6 px), over the
   rotation of `color_from_depth`. This stage does not use the robot pose.
5. **Stage C, colour pose.** `T_base_colour = T_base_depth · color_from_depth⁻¹` is the
   colour pose that the data give. Its difference to the model mount is the colour
   residual. The head joint offsets that give the same rotation are the result.
6. **Metrics.** Before and after: the nearest-LiDAR distance, the floor plane of the depth
   points (RANSAC, normal within 25° of vertical), and two edge scores. The "colour
   fixed" variant (the colour mount kept, `color_from_depth` takes all of the
   correction) gives a depth-to-RGB edge median of 9.96 px for the head. This shows that
   the head colour mount itself is wrong at the measured joints.

## Mapping check

Before a joint offset is accepted, the real path must agree with the sim path:

- The vendor URDF (`astribot_whole_body_with_head.urdf`), the sim MJCF and the studio model
  `robot.json` give the same `torso_link_4` and `head_link_2` poses at the captured joints
  (difference < 1e-4).
- The studio maps `joint_space_states` by index to `astribot_<part>_joint_<i+1>` in
  radians, the same as the sim.
- The head mount of `robot.json`, the MJCF camera and the factory `sensor_calib.json`
  extrinsic are the same.
- `tests/test_camera_calibration.py::test_studio_model_and_sim_model_give_the_same_camera_poses`
  checks the camera poses of the studio model against the sim model for random joints.

The offset (+8.0°) is not two times the measured j1 (+6.2°, which would give +12.4°), and
j2 needs +5.8° at +14.2°. A sign or doubling error does not explain it.

## Studio and server

- Server: depth samples of the real robot get the record's K with `radial`, the
  `depth_scale_m` and `color_from_depth` (`sensor_preview`, `calibrated: true`).
- Studio: the depth shader and `rgbd-math.unproject` apply the radial term. The frustum
  corners use it too.
- Studio: **Controls → Head calibration** (real robot only, on by default). It adds the
  record's joint offsets to the measured joints before the forward kinematics, so the
  robot, the camera frusta and the depth move together. Off shows the measured joints.
  The setting is per viewer, as for "Rear LiDAR alignment". The raw joint states do not
  change.

## Commands

```sh
# Read-only capture (inside the astribot2 container; the robot must be still)
uv run rigs calibrate capture ~/astribot_ws/robot-env-captures/camcal/pose0 --seconds 30 --wait-still 20

# Solve, write evidence, and add a new record version
uv run --extra calibrate rigs calibrate cameras ~/astribot_ws/robot-env-captures/camcal/pose0 \
    --evidence docs/evidence/camera-cal --write

# Check the current record on any capture; exit 1 on drift
uv run --extra calibrate rigs calibrate check ~/astribot_ws/robot-env-captures/camcal/pose0
```

`check` thresholds (`cameras.THRESHOLDS`): overlap median ≤ 4 cm, |floor height| ≤ 3 cm,
floor tilt ≤ 1.5°, depth-to-RGB edges ≤ 5 px (torso 7 px), ≥ 45 % of points within 5 cm.
On pose0 the head passes; with the old record, both cameras fail.

To roll back, check out the earlier record version (`git log -- packages/rigs/src/rigs/calibration/astribot_s1.json`)
or turn off **Head calibration** in the studio.

## Head pose plan (done 2026-11-23; P5–P8 added)

`scripts/head_pose_capture.py` moves only the head with `joint_goal` (velocity scale
≤ 0.25), captures each pose read-only after 5 s of stillness, checks that the arms, the
torso and the chassis did not move, then goes back to P0 and releases control. Without
`--go` it is a dry run. Run it only on the operator's go, with a person at the
emergency stop.

| Pose | Head j1 | Head j2 | Separates |
|---|---:|---:|---|
| P1 | +20° | 0 | j1 offset (constant in joint space) vs a head mount error (constant in the head frame) |
| P2 | −20° | 0 | the same, other side |
| P3 | +15° | +10° | j1 vs j2 (the j1 axis turns relative to the camera) |
| P4 | −15° | −10° | the same |

An applied-angle bug scales with the angle; a zero offset is constant. The offset of the
last joint before a camera (head j2 for the head camera) cannot be separated from that
camera's mount. Torso offsets need torso motion (round 2).

## Evidence

`docs/evidence/camera-cal/`: `report.json` (all values), `pose0_summary.npz` (median depth
images and joints), and for each camera the LiDAR-on-RGB overlays, the depth-over-LiDAR
top and side views, and the depth-edge-on-RGB overlays, before and after. The full
capture (344 MB) is attached to the DreamLake memo.
