# Fixed frames and the scene

This page describes how the dashboard places LiDAR scans and depth points in the 3-D scene while the robot moves. It also describes the Environment toggle. It is written in AECMA Simplified Technical English.

## Controls

**Controls → Fixed frame** is a UIKit button group:

- **odom** (default): the LiDAR clouds and the depth points and voxels stay fixed in the world while the robot moves.
- **map** (only when the stack declares a Slam wrapper): the data is placed with the odometry pose at its stamp times `obs["nav"].map_to_odom`, so loop closures correct the odometry drift. See [Minimap navigation](guide-minimap-navigation.md#coordinates).
- **base**: the data moves with the robot. This is the old behaviour.

The robot and its data are placed from the declared odometry on every backend. There is no ground-truth pose source: the ground truth (`/sim/bodies`, declared `ground_truth`) is only the environment bodies and the "vs truth" trail on the minimap.

**Controls → Environment**: **On** (default) or **Off**. Off hides the room, the table and the objects in the 3-D view. The robot, the LiDAR clouds, the depth points, the camera frustums and previews, the odometry trails, the goal ghost and the grid stay visible. The minimap continues to show the room, because the minimap is the map. The physics and the sensors of the simulator continue to see the environment.

The dashboard keeps the three choices per viewer (viewer preferences in the browser).

## 3-D view: zoom and focus

| Action | Result |
|---|---|
| Mouse wheel, trackpad pinch (Ctrl+wheel) | Zooms toward the surface under the pointer (`studio/src/view-zoom.ts`). The camera and the orbit target scale about that point: each notch moves the camera by a fixed fraction of its distance to the point (about 18 %), so the steps become fine close up. The view direction does not change. The camera stops 3 cm from the surface. With no mesh under the pointer, the zoom point is the floor (z = 0), else the point at the depth of the orbit target. |
| Double-click | The point under the pointer becomes the orbit target. The camera comes to 0.6 m from it when it is farther. |
| **Focus head** (toolbar) | The camera goes in front of the face (the centre of the head meshes, along the head's forward axis), at a distance from the head size. |
| Left drag, right drag, touch | Rotate about the orbit target, pan, and touch dolly, as before. |
| **Reset camera** | The default view. |

The near clip plane is 1 cm and the far plane is 200 m, so a surface at the closest approach is not cut. OrbitControls used to dolly toward its target (the torso) and stopped 0.5 m from it, so the face, 0.3 m above the torso, stayed out of reach. `studio/src/view-zoom.test.ts` tests the zoom math; `studio/scripts/verify_view_zoom.py` zooms a sim studio onto the head camera in the light and the dark theme (16 notches: 3 cm from the surface).

## 3-D view: floor grid

The floor grid is fixed in the scene frame (the map frame): major lines at whole metres and minor lines every 0.2 m, at those map coordinates (`studio/src/main-grid.ts`, `MainGrid.tsx`). Its centre is the orbit target, snapped to whole metres. Its half extent covers the robot with a 3 m margin and three times the camera distance (6 m to 200 m, in 5 m steps), so the lines do not move with the camera or the robot. The minor lines are drawn within 6 m of the centre. The colours mix the UIKit `--bg` and `--ink` tokens. The minimap hides this grid and draws its own. Before this change, the grid was a fixed 12 m square at the map origin: after a few routes the real S1 was 7.8 m from the origin, off the grid.

The ghosts use the same root: the joint-target ghost takes the drawn robot's root link as it is, and the navigation goal ghost takes it with the goal's x, y and yaw (`goalRoot` in `studio/src/robot-placement.ts`), so both stand at the live robot's height above the floor (`studio/src/ghost-root.test.ts`). Before, the goal ghost was built at z = 0 and sank into the grid by the root link height.

On connect, the default view frames the drawn robot when it is placed in the fixed frame (`DefaultFraming`, on every backend), not the map origin.

`studio/src/main-grid.test.ts` tests the coverage (a robot at (7.3, 2.8) and at (50, −30)) and the line positions. `studio/scripts/verify_main_grid.py` drives a sim base 3 m and moves the camera to (50, −30), in the light and the dark theme.

## Method

The fixed-frame model is the RViz model.

1. The dashboard keeps a pose history of the robot base for about 2 s. Each pose has its source stamp. The default source is the wheel odometry: the one odometry stream that the server declares in `describe()["odometry"]` (on the S1 the chassis `joint_space_states`). The dashboard always subscribes to this topic and to the joint streams, on every backend.
2. When a LiDAR scan or a depth frame comes, the dashboard finds the base pose at the stamp of that message. Between two poses, it interpolates the position linearly and the rotation with slerp.
3. The dashboard adds the sensor mount (model, calibration and joints) relative to the base. Then it places the message in the fixed frame. It does this one time for each message.
4. The message stays at that place until the next message of the same topic replaces it. The render loop does not move it with the current pose.

The formula is `anchor · base(stamp) · inverse(root now) · sensor now`. `root now` and `sensor now` are the scene poses at placement time; their relative transform is the mount. For odometry, the dashboard uses only the planar part (x, y, yaw) of `root now`, so the mount keeps the root height and tilt. The pure function is `fixedFrameMatrix` in `studio/src/fixed-frame.ts`. The minimap LiDAR layer draws the same scene clouds, so it uses the same placement.

The camera images, the frustums and the preview panels stay on the cameras. The depth image mode also stays on the camera. Only the depth points and voxels go into the fixed frame.

### Odometry frame in the scene

### One robot placement on every backend

The simulator and the real robot use the same placement path (`studio/src/robot-placement.ts`), so the simulator exercises the robot path every day:

1. The robot root comes from the declared odometry stream (the chassis joints of `robotPositions`), and the links from forward kinematics of the joint streams. The dashboard always subscribes to the odometry and the joint streams. `/sim/bodies` is never the robot root.
2. The scene frame is the map frame when the stack declares a Slam wrapper: the odometry anchor is the first `obs["nav"].map_to_odom` (the map pose of the odometry frame), so the map anchor is the identity. In the simulator the map frame starts at the true pose, so the scene frame is the world frame of the environment bodies. Without a Slam wrapper, the scene frame is the odometry frame (the anchor is the identity). A new map frame (`frame_id`) and a reset of the odometry history anchor again.
3. The whole drawn robot moves to its pose in the fixed frame: the anchor times the newest odometry pose, with the mount of the kinematic root (`displayCorrection`). The robot model, the camera frustums, the depth clouds and the LiDAR clouds use these link matrices. A message stamped now is placed exactly on its link of the drawn robot.

The test `studio/src/frustum-model-frame.test.ts` checks that the frustum of a current image is the camera link of the drawn robot, on sim-like and real-like inputs, in the `odom` and `map` frames. `studio/src/sim-lidar-placement.test.ts` checks a lab scan against the `mj_ray` ground truth (limit 1 cm) and that a `/sim/bodies` root does not change the placement.

Fix 2026-11-22: before this fix, the anchor sometimes used the joint-stream root on connect or reconnect. Thus, in the lab, odom mode with odometry put every cloud 0.1245 rad off about the odometry origin: 23 to 33 cm on the walls, and 37 to 76 cm on the self returns. The regression test `studio/src/sim-lidar-placement.test.ts` places a lab scan from the sim-s1 code (fixture: `studio/scripts/make_sim_lidar_fixture.py`) and compares each point with the `mj_ray` ground truth (limit 1 cm, every frame, source and alignment setting).

The `map` frame is the third entry of `FIXED_FRAMES`: the map anchor is the odometry anchor times inverse(`map_to_odom`) at the first `obs["nav"].map_to_odom` (the identity when the scene frame is the map frame), and again after `frame_id` changes (`newMapFrame`). `sceneFromMap` puts map-frame objects (the route, the plan, the SLAM map) in the scene; `goalFrame` gives the frame of a goal (`map` or `odom`) and the scene → frame transform.

### Stamps outside the history

- A message newer than the newest pose waits (at most 0.3 s) until a pose covers its stamp. The previous message of the topic stays on the screen. RViz's tf message filter does the same.
- After the wait, or for a stamp before the history start, the dashboard uses the nearest pose. It counts the message in a debug counter. It does not drop the message.
- A message without a usable stamp gets the newest pose and is counted.
- Without a pose history, the dashboard shows the message with the current pose and counts it.

**Info → Fixed frame** shows the source, the history length and the counters. Headless checks read `globalThis.__rigsFixedFrame()`.

## Clocks

| Topic | Simulator stamp | Robot stamp |
|---|---|---|
| `/livox/lidar_front`, `/livox/lidar_back` | sim time of the scan (`simulation-time`) | ROS header (`ros-header-unverified`); the S1 LiDAR clock is about 356 s ahead of the host |
| depth topics | sim time of the render | ROS header |
| the odometry stream (`describe()["odometry"]`) | sim time of the tick | ROS header |
| `/sim/bodies` | sim time of the frame | — |

In the simulator, all these stamps use one clock: the sim time of the same captured state. A headless check measured the same stamp spacing as the wall time (sim time runs at real time).

On the robot, the dashboard finds the clock of each topic from its samples: the minimum of (receive time − stamp). When the offsets of a sensor topic and of the pose topic agree in 0.5 s, the dashboard uses the stamps directly. When they do not agree (the LiDAR clock), it maps the stamp into the pose clock through the two offsets and counts it (`clockMapped`). The correct fix is time synchronization (NTP or PTP) of the LiDAR on the robot.

The ROS backend now marks a zero header stamp as `clock_domain: "ros-header-zero"` (the S1 body and com topics leave the stamp at zero). The dashboard never pairs such a stamp with a pose.

## Results

Headless run on a private sim-s1 server (`fortyfive/s1-lab-mujoco-v0`), front and rear LiDAR at 8,192 points. The base drove a circle (0.4 m/s, 0.4 rad/s) and a straight line (0.4 m/s forward, then back). At each snapshot, the check compared the drawn wall points with the true wall points (the same scan put in the world with the ground-truth base pose at the scan stamp). Wall points: 0.4 to 2.0 m high and more than 1 m from the base. Script: `studio/scripts/verify_fixed_frame.py`. Report: `studio/evidence/fixed-frame/sim-lab-report.json`.

| Motion | Frame | Wall error median | p95 | max |
|---|---|---|---|---|
| Circle | odom | 0.03 cm | 0.54 cm | 0.58 cm |
| Circle | base | 1.35 cm | 16.79 cm | 24.71 cm |
| Straight | odom | 0.00 cm | 0.07 cm | 0.20 cm |
| Straight | base | 1.44 cm | 12.96 cm | 14.24 cm |

In odom mode, 156 of 158 scans got an interpolated pose, 73 of them after a wait for the pose; 2 got the nearest pose (stamp before the history start); 0 were after the history end.

<div className="grid gap-4 sm:grid-cols-2">
<div>
<figure className="doc-figure">
  <img src="/media/studio-fixed-frame-odom-circle.jpg" alt={"Fixed frame odom during a circle: the wall points stay on the walls"} />
  <figcaption>odom, circle: the wall points stay on the walls</figcaption>
</figure>
</div>
<div>
<figure className="doc-figure">
  <img src="/media/studio-fixed-frame-base-circle.jpg" alt={"Fixed frame base during a circle: the points move with the robot and smear"} />
  <figcaption>base, circle: the points move with the robot</figcaption>
</figure>
</div>
</div>

<div className="grid gap-4 sm:grid-cols-2">
<div>
<figure className="doc-figure">
  <video controls playsInline preload="metadata" src="/media/studio-fixed-frame-odom.mp4" title={"Fixed frame odom: circle and straight line"} />
  <figcaption>odom: circle, then straight line</figcaption>
</figure>
</div>
<div>
<figure className="doc-figure">
  <video controls playsInline preload="metadata" src="/media/studio-fixed-frame-base.mp4" title={"Fixed frame base: circle and straight line"} />
  <figcaption>base: circle, then straight line</figcaption>
</figure>
</div>
</div>

<div className="grid gap-4 sm:grid-cols-2">
<div>
<figure className="doc-figure">
  <img src="/media/studio-environment-on.jpg" alt={"Environment On: the lab room in the 3-D view"} />
  <figcaption>Environment On</figcaption>
</figure>
</div>
<div>
<figure className="doc-figure">
  <img src="/media/studio-environment-off.jpg" alt={"Environment Off: only the robot, the LiDAR points and the grid; the minimap keeps the room"} />
  <figcaption>Environment Off: the minimap keeps the room</figcaption>
</figure>
</div>
</div>

## Environment geometry

The environment is every body of the body table (`describe()["state_stream"]`) that has a geom and is not part of the robot. A body is part of the robot when the server tags it in `robot_bodies`, or when it is below `robot_root` in the body tree. The filter uses no body names (`environmentBodies` in `studio/src/body-state.ts`). Off moves these meshes to the minimap layer only.

## Limits (v1)

- TODO: per-point deskew in one LiDAR scan. Each Livox point has its own time in the scan (about 0.1 s). The dashboard uses one pose for the full scan.
- TODO: accumulation of several scans with a decay time. Each topic shows one message.
- The joints of the mount (for example the head camera) are the joints at placement time, not at the stamp.
- The pose rate on the wire limits the interpolation. In the headless run, the acknowledged sensor stream gave about 4 to 5 odometry poses each second to the page. The wait for a covering pose removes the error that this causes.
