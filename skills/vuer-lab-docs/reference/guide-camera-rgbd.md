{/* Source: docs/rgbd-point-cloud.md. */}

# Camera and RGBD visualization

This document describes how the live viewer shows RGBD cameras. It also describes how the server compresses camera images. It is written in AECMA Simplified Technical English.

## Controls

Each RGBD camera has two rows in the **Sensors** list (and the same controls in the **Topics** tree, under **In use** and at their topic paths):

- **RGB row** (for example "Head RGB"). The switch shows the colour image on the camera frustum.
- **Depth row** (for example "Head depth"). A UIKit `ToggleButtons` group sets the depth display:
  - **Off** stops the depth stream.
  - **Image** shows a depth image (turbo colour map) on the frustum.
  - **Points** shows a point cloud. It uses one point per depth pixel.
  - **Voxels** shows the point cloud snapped to 3 cm cells.
- **Point colour row** (below the depth row, while it shows Points or Voxels). **RGB** colours the points from the RGB image of the same camera (only while that RGB stream is on); **Depth** colours them by depth (turbo).

The visible labels are short so that the group fits the panel. The tooltip and the accessible name give the full names: Depth Image, Point Cloud, Voxels.

The RGB image and the depth geometry can show at the same time. For Points and Voxels, the depth row has a colour group: **RGB** or **Depth**.

- **RGB** (the default when the RGB stream of the same camera is on): when the RGB image covers a point, the point takes its colour from the RGB image. Other points get a colour from their depth.
- **Depth**: all points get a colour from their depth (turbo). Use it when the points lie on a scene mesh of the same colour, for example the torso camera on the sim table.
- When the RGB stream of that camera is off, the points always get a colour from their depth, and RGB is not available.

## Wire format

The server sends each camera frame as a preview in the sensor stream. The 768 KiB snapshot budget and the 256 KiB sample budget do not change.

| Stream | Encoding | Size limit | Metadata |
|---|---|---|---|
| RGB | JPEG, longest edge 640 px | 128 KiB | `intrinsics` |
| Depth | `png16-mm`: 16-bit grayscale PNG, one `uint16` millimetre value per pixel, 0 = no return | 192 KiB | `intrinsics`, `depth_scale_m` (0.001), `sample_stride`, `invalid_value` (0), `passthrough`, `color_from_depth` (optional) |

Depth is lossless. The server does not filter depth. To reduce the size, it keeps every n-th pixel (`sample_stride`), with a longest edge of 320 px. An average of a near pixel and a far pixel gives a depth that does not exist, so the server does not average.

`intrinsics` is `{model, fx, fy, cx, cy, width, height, source, calibrated}` for the image that the server sends. The pixel convention is ROS/OpenCV: `(u, v)` is the centre of column `u` and row `v`.

- `x = (u - cx) z / fx`
- `y = (v - cy) z / fy`

The intrinsics are about 150 bytes for each frame. The server sends them with each frame, so a new viewer or a snapshot does not need extra state.

### Sources

| Source | Intrinsics | Depth |
|---|---|---|
| Sim (`--backend sim-s1`) | MuJoCo render camera (sensor model or `fovy`) | MuJoCo z-depth in metres, converted to mm. The far plane becomes 0. |
| ROS, `CameraInfo` available | The sibling `CameraInfo` topic under the same camera namespace | — |
| S1 `depth_compress` (`format=raw`) | Calibration record, else S1 tables in `rigs.camera_intrinsics` | Head 640×576, torso 640×480 little-endian `uint16` mm (device profile; the byte count must agree). The server transcodes it one time to `png16-mm`. |
| ROS `compressedDepth` PNG (16UC1) | — | The server sends the PNG without change when it fits. |

The S1 publishes no `CameraInfo`. For the head camera, the tables contain:

- The factory colour K from `sensor_calib.json` on the robot.
- A **nominal** depth K: Femto Bolt NFOV unbinned typical values, with cx from the field-of-view mask of the unit.
- A **nominal** depth-to-colour transform: 6° tilt and 32 mm baseline.

For the torso camera, the tables contain a **nominal** depth K: the Gemini 335 data-sheet 90° horizontal FOV over 640 px, square pixels, centred principal point. Before this value, the torso depth had no intrinsics, and the studio estimated them for the 640×480 source size on the 320×240 preview. Thus the cloud covered only one quarter of the field of view (see Known limits).

The nominal values have `calibrated: false`. Replace them with the device calibration when the device calibration is available.

## Stream types and camera binding

The studio does not use topic names to find cameras. `studio/src/sensor-types.ts` and `studio/src/camera-binding.ts` do these steps for each topic:

1. **Classify.** The stream type comes from the data:
   - Depth: a preview with `depth: true` (`png16-mm`), a `sensor_msgs/Image` with `16UC1` or `32FC1`, or a `compressedDepth` format.
   - Colour: a JPEG or PNG preview, or an `rgb8`/`bgr8` image. Grey: `mono8`/`mono16`.
   - Also: point cloud (`PointCloud2`), IMU, odometry and joint states.
   - Before the first sample, the kind comes from the topic list: `metadata.stream.kind`.
   - Each depth stream gets the Off / Image / Points / Voxels group. Each image stream gets a frustum.
2. **Bind.** The studio binds the stream to a model camera by its optical frame (`frame_id` of the preview, the message header or `metadata.stream`). The frame names come from the model camera: `<camera>_<stream>_optical_frame`, `<camera>_link` and the camera name. If the frame is unknown, the studio uses the preview `mount` (the nearest model camera to the sent optical frame).
3. **Pair.** RGB and depth of one physical camera have the same bound camera. A depth point takes its colour from the RGB image of that camera.
4. **Label.** The label comes from the bound camera, for example "Torso depth".

The topic name map is only for servers that send no stream metadata. The studio counts each use: the runtime note at the bottom of the page shows the count, and `globalThis.__rigsSensorTypes` lists the streams.

### Server metadata

Every camera sample has a frame. Where a source gives them, it also has intrinsics. This is the same in the sim and on the real robot:

| Field | Sim (`sim-s1`) | Real S1 (ROS backend) |
|---|---|---|
| `metadata.stream` in the topic list | `{kind, frame_id, frame_id_source, rate_hz}` from the camera table | `{kind, frame_id, frame_id_source}` from the S1 driver profile (`camera_intrinsics.s1_stream`) |
| Preview `frame_id` | `<camera>_<color\|depth>_optical_frame` | The message header. The S1 driver sends an empty frame, so the server writes the profile frame and `frame_id_source`. |
| Preview `intrinsics` | MuJoCo render camera | `CameraInfo`, then the calibration record, then the S1 tables (nominal values have `calibrated: false`) |
| Preview `mount` | The MuJoCo render camera in its body | — |
| `color_from_depth` | — (depth and colour use one render camera) | Calibration record, else the nominal table (head only) |

**Calibration record.** The server fills gaps from `packages/rigs/src/rigs/calibration/astribot_s1.json`. An entry `cameras[<optical frame>]` can hold `intrinsics` (for the source resolution), `color_from_depth` (row-major 4×4), `aligned_to_color` and `depth_scale_m`. The server attaches these values to each sample of the stream, so the studio reads them from the sample. The record has no camera entries yet; until it has them, the nominal values apply and they have `calibrated: false`.

### One binding for frustum, image and points

For each enabled camera stream, the binding gives one set of values for the sample on display:

- **Intrinsics.** The intrinsics of the sample, scaled to the decoded size. If the sample has no intrinsics, the frustum uses the manufacturer or model FOV. The label shows this, and `globalThis.__rigsCameraBindings.counters.fovFallback` counts it. Depth points and voxels use only the intrinsics of the depth sample; a frame whose intrinsics do not fit the decoded image is not drawn.
- **Frame.** The optical frame of the stream: the sent `mount`, else the model camera mount. A depth stream that is not registered to colour (`aligned_to_color`, or a colour `frame_id`) uses the colour mount and `color_from_depth`. With no extrinsic, the colour frame is assumed, and `counters.assumedAligned` counts it.
- **Pose.** The fixed-frame pose at the stamp of the sample (see Studio fixed frame), else the pose now.

The frustum, the image panel and connector, and the depth image, points and voxels all use these values. When depth and colour have the same frame (the sim render camera, registered depth), one RGBD frustum shows both. When the depth has its own frame (real head), a second frustum in purple shows the depth frame.

## Sim cameras (`--backend sim-s1`)

The sim publishes all four RGBD cameras of the S1. The topic names, message types and frame ids are the same as the S1 spec (`rigs.astribot_s1.ROS_TOPICS`). The S1 also publishes these four cameras: head and torso at 30 Hz, and the wrists advertise colour and depth (no frames when they are idle, 2026-11-19 graph).

| Camera | RGB topic (JPEG) | Depth topic (`png16-mm`) | RGB size | Depth size | Rate |
|---|---|---|---|---|---:|
| Head | `/astribot_camera/head_rgbd/color_compress/compressed` | `/astribot_camera/head_rgbd/depth_image` | 640×360 | 320×180 | 30 Hz |
| Torso | `/astribot_camera/torso_rgbd/color_compress/compressed` | `/astribot_camera/torso_rgbd/depth_image` | 640×360 | 320×180 | 30 Hz |
| Left wrist | `/astribot_camera/left_wrist_rgbd/color_compress/compressed` | `/astribot_camera/left_wrist_rgbd/depth_image` | 320×180 | 320×180 | 5 Hz |
| Right wrist | `/astribot_camera/right_wrist_rgbd/color_compress/compressed` | `/astribot_camera/right_wrist_rgbd/depth_image` | 320×180 | 320×180 | 5 Hz |

- The frame ids are `<camera>_color_optical_frame` and `<camera>_depth_optical_frame`.
- The sim renders depth from the colour camera, so RGB and depth have the same view. The real S1 depth sensors have a different view.
- The viewer `max_hz` also limits the rate.
- The server renders a camera only when a viewer selects its topic. The render thread has its own `MjData`, so the physics loop does not wait for the renderer.
- The default sim observations (`rigs.sim.tabletop.sim_cameras`, `rigs.robots.s1.S1SimObservations`) enable `torso_rgbd`.

To show the torso camera in the studio, open **Topics** and subscribe the two torso topics. The **Sensors** list (and the **In use** group of the Topics tree) then shows "Torso RGB" and "Torso depth". The depth row has the same Off / Image / Points / Voxels group as the head.

<figure className="doc-figure">
  <img src="/media/sim-torso-rgb-depth.png" alt={"The studio on sim-s1 with the Torso depth row (Off, Image, Points, Voxels) and the Torso RGB image on the torso camera frustum"} />
  <figcaption>Sim torso camera in the studio: the "Torso depth" row with its button group, and the torso RGB image on the frustum.</figcaption>
</figure>

<figure className="doc-figure">
  <img src="/media/sim-torso-depth-points.png" alt={"Torso depth points with the robot transparent and the torso RGB image off"} />
  <figcaption>Torso depth as points (robot transparent, torso RGB off). The points land on the hands, the block and the table edge.</figcaption>
</figure>

### Render cost (2026-11-22, lucid, EGL)

The median time for one frame, from `docs/evidence/sim-camera-render-cost.json`:

| Topic | Render | Encode |
|---|---:|---:|
| Head RGB 640×360 | 0.43 ms | 0.40 ms (JPEG) |
| Head depth 320×180 | 0.23 ms | 0.72 ms (PNG16) |
| Torso RGB 640×360 | 0.46 ms | 0.35 ms |
| Torso depth 320×180 | 0.21 ms | 0.65 ms |
| Wrist RGB 320×180 | 0.46–0.52 ms | 0.13–0.19 ms |
| Wrist depth 320×180 | 0.34–0.39 ms | 0.79–0.99 ms |

At 30 Hz, the torso adds about 1.7 ms per 33 ms in the render thread. The physics loop stays at 247–248 Hz (target 250 Hz) with no cameras, with the head, with the head and the torso, and with all eight camera topics. With all cameras selected, head and torso deliver 27 frames/s each at `max_hz` 30, and each wrist topic delivers 5 frames/s.

## Browser

1. `rgbd-math.ts` decodes the PNG with the native `DecompressionStream` and PNG row unfiltering. The browser `<img>` and canvas paths remove 16-bit values, so do not use them for depth.
2. `RgbdCloud.tsx` uploads the depth as a float texture in metres.
3. A vertex shader unprojects each pixel with the uniforms `fx, fy, cx, cy` of the depth sample, the range (0.15 m to 8 m) and the voxel size. The points stay in the depth optical frame. To get the colour, the shader transforms each point into the RGB optical frame of the same camera and projects it into the RGB image.
4. The layer is attached to the depth optical frame of the camera binding (see Stream types and camera binding). The depth frustum is in the same group, so the cloud starts at the frustum apex.

## Measurements (2026-11-22)

- **Sim accuracy.** The test `tests/test_rgbd_preview.py` compares the unprojected sim depth with MuJoCo ray casts from the same camera, within 2 m. The mean error is 8.4 mm, the median is 8.1 mm and the p95 is 10.8 mm. The error is a constant bias, which probably comes from the render depth buffer.
- **Camera bindings, sim (2026-11-22, `studio/scripts/verify_depth_streams.py`).** Private `sim-s1` tabletop server, head and torso RGB and depth on, each depth mode. All four streams bind by `frame_id`, with sample intrinsics and the sent mount (no fallback). Each drawn depth point is compared with the MuJoCo `mj_ray` hit of the same pixel from the render camera:

  | Camera | Points | Median | p95 | Median within 2 m | Frustum apex to render camera |
  |---|---:|---:|---:|---:|---:|
  | Head (floor, 2.5 to 8 m) | 1680 | 20.6 mm (0.53 % of range) | 72.9 mm | — | < 0.001 mm |
  | Torso (table, floor) | 1350 | 13.1 mm (0.73 % of range) | 82.2 mm | 3.9 mm (672 points) | < 0.001 mm |

  The error grows with the range (render depth-buffer precision), as in the Python check. The frustum edges and the rays of the cloud's corner pixels agree within 2e-6°. Evidence: `studio/evidence/depth-streams/`.
- **Server codec, real head frame (lucid x86).**
  - RGB: 1280×720 JPEG (174 kB) to 640×360 JPEG (45 kB) in 6.8 ms.
  - Depth: 640×576 raw (737 kB) to 320×288 `png16-mm` (47 kB) in 1.7 ms.
  - Full-resolution PNG16 is 151 kB per frame.
- **Browser decode.** The 320×288 decode takes 2.4 ms to 4.4 ms (median).
- **Delivered stream, real head, read-only, requested 30 Hz.**
  - RGB: 19.2 frames/s, 0.90 MB/s.
  - Depth: 19.1 frames/s, 1.04 MB/s.
  - Before this change, depth was rejected, so only RGB was sent.
- **Delivered stream, sim, requested 30 Hz.**
  - RGB: 24.2 frames/s, 0.47 MB/s.
  - Depth: 24.1 frames/s, 0.29 MB/s.

## Mount

The camera mounts are part of the robot model. They are not a separate file and not code.

- **Model.** DreamLake library `fortyfive/astribot-s1` **revision 5** (asset `astribot_s1`) has the CAD lens-plane mounts of `head_rgbd`, `torso_rgbd`, `head_stereo_left` and `head_stereo_right`. The source is `fortyfive/astribot-s1-dual-wuji-gen1-urdf@1`.
  - Revision 5 (2026-11-24) puts the `head_rgbd` colour origin at the centre of the CAD RGB lens ring (image x and y). Revision 4 was 2.1 mm off in image x (0.1 mm in y). The orientation and the axis position do not change: the origin stays 6.1 mm behind the ring centre (the revision 4 value; the Femto Bolt data sheet gives no colour optical-centre depth). `studio/scripts/derive_camera_frames.py` (`HEAD_RGB_SETBACK_M`) makes the frame.
  - The depth origin is `color_from_depth` from the calibration record. Its translation is the factory value of this unit, (−32.79, −0.60, +2.51) mm; it lands 0.8 mm (x) and 1.1 mm (y) from the CAD depth lens centre.
  - In the MJCF, each `<camera>` element is in MuJoCo convention: the optical frame turned 180° about optical X.
  - In every URDF, each camera has a fixed joint and an empty link `<camera>_optical_frame` in the optical convention. The wrist cameras get their frames from the upstream MJCF.
  - `rigs.robots.assets` pins bundle version 6 (version 5 with the same mounts, plus the mjfit collision pieces) and its content hash: `S1_CONTENT = sha256:032f874f2d6851af761cbc861bc47f2408cd27a1f647582a081dfcfe4a97fa78` (`tree_sha256` of the asset). A pull with other content fails.
  - The tool is `scripts/bake_s1_camera_mounts.py`. It also writes the same mounts into `packages/rigs/src/rigs/sim/assets/s1_tabletop/s1_tabletop.xml`, the pose columns of `cameras.parquet` (`--camera-table`) and the studio model `studio/public/robot/robot.json`, where the sensors have `frameConvention: "optical"`. A second bake gives the same files.
- **Sim.** The sim uses the MJCF cameras as they are. The `HEAD_RGBD` override is removed; it was the "S1 sim camera table" mount, 13.9° and 2.3 cm from the CAD frame, which gave about 24 cm of offset at 1 m.
- **Studio.** The studio reads the mounts from its model (`robot.json`). The `camera-frames.json` override is removed.
- **Wire.** The sim also sends each camera's mount with every preview: `"mount": {"body", "position_m", "optical_quaternion_wxyz", "source"}`. The studio uses a sent mount first. For the sim, the sent mount is the same as the model mount.
- **Tests (`tests/test_rgbd_preview.py`).**
  - For each camera, the sim camera world pose is equal to the studio camera frame (robot.json body chain plus sensor pose) within 1e-6. The test covers the tabletop MJCF and the revision 5 library MJCF.
  - `tests/test_head_rgbd_lens_mount.py`: the `head_rgbd` colour origin (studio model, tabletop MJCF, `cameras.parquet`) is within 0.5 mm of the CAD RGB lens centre in image x and y, and the depth origin is within 1.5 mm of the CAD depth lens centre. The CAD lens vertices are a fixture (`tests/fixtures/s1_head_rgbd_lens_cad.json`).
  - The head and torso depth clouds land on the table top (z = 0.76 m) within 1 cm.
- **Real S1 check.** `scripts/rgbd_lidar_mount_check.py` uses a read-only capture of depth, front LiDAR and joint states at one time. The result is in `real-lidar-mount-check.json`:

| Mount | Depth floor tilt | Depth floor height | LiDAR floor height |
|---|---:|---:|---:|
| CAD (model rev4) | 1.0° | +0.18 m | +0.03 m |
| Old sim table mount | 10.7° | −0.04 m | +0.03 m |

  The CAD orientation gives a flat floor. A height offset of 15 cm remains. The possible causes are the nominal depth intrinsics and the depth-to-colour transform; the device calibration will show which.
- **Wuji scene.** `fortyfive/astribot-s1-dual-wuji-gen1` v1 (MuJoCo) has `head_rgbd` at the same position. Its quaternion is 178.7° from the CAD frame in MuJoCo convention, and its torso and stereo cameras have no pose. It is not a usable source of these mounts.

## LiDAR calibration

LiDAR extrinsics are calibration data, not model edits. `packages/rigs/src/rigs/calibration/astribot_s1.json` (schema `rigs-calibration-v1`, version `2026-11-22.1`) holds, with date, method and evidence:

- **Front LiDAR driver extrinsic.** Zero. The front LiDAR defines `livox_frame`.
- **Rear LiDAR driver extrinsic.** roll 0.067°, pitch −0.537°, yaw −178.195°, x 1 mm, y −496 mm, z 84 mm, from `MID360_config.json` on the robot.
- **Rear display residual.** About 1.7°, from 10 training pairs. The validation median goes from 15 mm to 5 mm.

The ROS backend and the sim backend load the record and report it in `describe()["calibration"]`, so the robot and the sim use the same numbers. The studio applies the rear residual from that record. It has no copy of its own; with no record, it applies no correction.

## Known limits

- **Real head alignment.** See Mount: the floor is flat with the CAD mount, but it is 15 cm too high. A whole-frame floor plane check (`real-floor-check.json`) gives about 6° with both mounts, because lens distortion at the image edges is not modelled.
- **Lens distortion.** Lens distortion is not modelled. The Femto Bolt depth lens has strong radial distortion near the edges.
- **Torso and wrist depth (real S1).** These cameras have no verified depth intrinsics. The torso has a nominal K and no depth-to-colour extrinsic: its depth uses the colour frame (counted as assumed). The wrists have no shape profile.
- **Torso depth before 2026-11-22.** Without depth intrinsics, the studio used the model FOV for the 640×480 source size on the 320×240 decimated preview. The unprojection then used only the pixels u < 320, v < 240 of the K grid: the cloud covered the upper-left quarter of the field of view at half the angle.
- **Colour of depth points.** A point takes the colour of the RGB pixel at its position. In the sim, the points of the torso camera lie on the table mesh and have the colour of the table, so they are difficult to see when the environment is shown. Set the colour group of the depth row to **Depth**.
