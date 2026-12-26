# Minimap navigation

This page describes how to send the S1 to a goal pose, or along a route of waypoints, from the studio minimap. It also describes the env API of navigation, the two planning modes and the safety path. It is written in AECMA Simplified Technical English.

In the simulator, navigation is on when control is on. On the real robot, navigation is off by default: the server refuses every goal. The server flag `--enable-navigation` enables it for the viewer that holds control (the human operator). See [Real robot](#real-robot). Agents never command the real robot.

## Controls

The navigation control is above the minimap. It has the planning mode, the state, **Add waypoint** and **Cancel**.

| Action | Result |
|---|---|
| Press on the minimap | Sets the position of the goal at the map point under the pointer. |
| Drag 8 px or more, then release | The direction from the press point to the pointer, in map coordinates, sets the heading (yaw). The release sends the goal with the heading that the arrow shows. A plain press-drag starts a new route of one goal and replaces the current route. |
| Release before 8 px | Sends nothing and clears the pending goal. While the drag is shorter than 8 px, the marker has no arrow and shows "Drag to set heading". |
| **Shift** + press-drag | Adds a waypoint, with the heading of the drag, to the end of the route. When the robot is idle, the route starts with this waypoint. When the robot moves, the active route gets longer. |
| **Add waypoint** | The touch equivalent of Shift: while it is on, each press-drag adds a waypoint. |
| **Backspace** | Removes the last pending waypoint. It does not remove the current target. |
| **Cancel** or **Esc** | Clears the route and stops the base. Esc also clears a drag before the release. |
| **Holonomic** / **Heading-directed** | Sets the planning mode of the next goal or waypoint. Each leg uses the mode of its waypoint. The studio keeps the mode for each viewer (`viewer-preferences.ts`). |
| Right drag or middle drag | Pans the minimap. |
| **+** / **−** and the zoom slider | Zoom from 2 m to 200 m across (`minimap-scale.ts`). |
| Mouse wheel | Zooms around the pointer. The map point under the pointer stays at the same position. |
| Trackpad pinch (Ctrl+wheel; gesture events in Safari) | Zooms around the pointer, as the wheel does. |
| Two-finger pinch (touch) | Zooms around the center of the two fingers, and pans with that center. A second finger cancels a goal that is not sent. |

`HEADING_DRAG_PX = 8` (`minimap-nav.ts`) is a screen distance in CSS pixels. It does not change with the zoom. Touch and pen use the same rules as the mouse.

While you drag, the minimap shows only the goal marker with a heading arrow. The studio does not compute a path preview. The 3D scene shows the same goal pose as a ghost of the robot and a heading arrow on the floor. After the release, the minimap shows the plan of the whole route from the env (`obs["nav"].plan`), with heading ticks, and the driven path (trail).

The state is one of: waiting for localization (`ready` is 0), idle, planning, moving, reached, failed (with the status of the wrapper: blocked, localization lost). For a route of more than one waypoint, the state shows the current target, for example "Waypoint 2 / 4 · moving".

## Routes

A route is a list of waypoints. The server owns the route. The base goes to the waypoints in sequence. Only the last waypoint is a stop: there the base brakes and must arrive within the tolerance, heading included. The base does not stop at the other waypoints. The next leg starts when the base is within 0.25 m of the waypoint (at most half of the leg) or past it along the leg, and the velocity continues. In holonomic mode the yaw turns toward the heading of each waypoint while the base moves. In heading-directed mode the base drives through a corner in an arc (up to 1.5 rad) and turns in place only at a sharper corner. If one leg fails, the base stops and the state shows the leg, for example "Waypoint 2 / 3 failed: ...". The server does not skip a waypoint.

The minimap shows each waypoint with its number and its heading arrow, and dashed segments between the waypoints. The current target has a filled marker. The completed waypoints are muted. The 3D scene shows the same route on the floor, 3 cm above it (no z-fighting): the planned path of the current leg (the path of the minimap; it changes at each replan), each waypoint with its heading arrow, ring and number, and dashed segments between the waypoints. The current target has a wider ring, a filled number and a ghost of the robot. The completed waypoints are muted. The overlay uses the `nav.route` colour of the stream colour registry (UIKit blue), in the light and the dark theme (see [Stream colours](guide-studio-backends.md#stream-colours)). It is in the map frame, not in the robot frame, and it is not part of the scene bodies, thus it stays visible when the environment is hidden. (One ghost robot for each waypoint would add one robot model for each waypoint, thus only the current target has a ghost.)

The server runs the route. The studio sends the route one time (`step`) and then only shows the progress, which the server streams as the state sample `nav` (`obs["nav"]`). The route continues when the page closes, reloads or switches to another backend: there is no heartbeat and no keepalive. A viewer that connects during the route sees the route and its progress at once. Each viewer can cancel each route. After a stop (failure, watchdog) `info["nav"]` keeps the reason. Cancel clears the route.

<div className="grid gap-4 sm:grid-cols-2">
<div>
<figure className="doc-figure">
  <img src="/media/minimap-nav-drag.jpg" alt={"Drag on the minimap: the goal marker, the heading arrow, the holonomic path preview, and the goal ghost in the 3D scene"} />
  <figcaption>Drag: goal marker, heading arrow, path preview and 3D goal ghost</figcaption>
</figure>
</div>
<div>
<figure className="doc-figure">
  <img src="/media/minimap-nav-reached.jpg" alt={"Heading-directed goal reached: the state shows the position and yaw errors"} />
  <figcaption>Reached: the state shows the errors to the goal</figcaption>
</figure>
</div>
</div>

## Planning modes

| Mode | Motion | Path on the minimap |
|---|---|---|
| **Holonomic** | The base translates straight to the goal and turns at the same time (vx, vy and wz together). The yaw blends from the start yaw to the goal yaw. | The heading ticks turn gradually along the path. |
| **Heading-directed** | The base turns in place to face the direction of travel, drives forward (vy = 0) with heading correction, then turns in place to the goal yaw. | The heading ticks follow the path. Fans of ticks show the turns in place at the two ends. |

The robot always ends at the goal yaw.

<div className="grid gap-4 sm:grid-cols-2">
<div>
<figure className="doc-figure">
  <img src="/media/minimap-nav-holonomic-path.jpg" alt={"Holonomic goal in progress: the heading ticks turn along the path"} />
  <figcaption>Holonomic: the yaw blends along the path</figcaption>
</figure>
</div>
<div>
<figure className="doc-figure">
  <img src="/media/minimap-nav-heading-path.jpg" alt={"Heading-directed goal in progress: the robot faces the direction of travel"} />
  <figcaption>Heading-directed: the robot faces the direction of travel</figcaption>
</figure>
</div>
</div>

<div className="grid gap-4 sm:grid-cols-2">
<div>
<figure className="doc-video">
  <video controls playsInline preload="metadata" src="/media/minimap-nav-holonomic.mp4" title={"Holonomic: two goals by press and drag (3x speed)"} />
  <figcaption>Holonomic: two goals by press and drag (3x speed)</figcaption>
</figure>
</div>
<div>
<figure className="doc-video">
  <video controls playsInline preload="metadata" src="/media/minimap-nav-heading.mp4" title={"Heading-directed: the same two goals (3x speed)"} />
  <figcaption>Heading-directed: the same two goals (3x speed)</figcaption>
</figure>
</div>
</div>

## Studio client

The studio is a remote client of the Python env API (contract: DreamLake memo `6b049e93a53c821b9bd4f371`). It uses the generic operations of [Protocol](#protocol) only: `describe`, `observe` and the stream, `step`, `control_*` and `call`. The typed adapters are in `studio/src/env-api.ts`; the unit tests use recorded observations (`studio/src/nav.fixture.ts`). `studio/src/live-env.test.ts` drives a running sim env host through the same code (skipped unless `ROBOT_ENV_LIVE_URL` is set; never point it at the robot).

| Item | Studio |
|---|---|
| Capabilities | `describe()["stack"]` (`parseStack`): a `slam` wrapper shows the navigation control and the SLAM map panel; `ground_truth` shows the ground-truth toggles; `hardware` shows the E-stop banner (the text of `describe()["navigation"].banner` when it has one). `describe()["navigation"].enabled` is the gate: when it is false, the control shows the `reason` and the minimap sends no goal. The panels follow these declarations, never the backend kind. |
| Navigation | A release sends `env.step({"goal": {x, y, yaw, mode}, "frame"})`. Shift adds a waypoint with `env.step({"route": [...], "frame": "map"})` (the remaining waypoints and the new one; only the last one stops). Backspace sends the route without its last waypoint. A goal or a route needs control: the studio acquires control first when this viewer does not hold it, then steps at once (in the lease). Cancel and Esc send `env.step({"cancel": 1})` without control: Cancel is available to every viewer while a route runs. A refused goal (`info["nav"].goal_error`) shows in the control. |
| State | `obs["nav"]` (`parseNavObservation`) and `info["nav"]` (`parseNavInfo`). The studio reads them from the stream samples `nav` (with its `info`) and `occupancy`, from `observe` every 0.5 s while the stream does not carry them, and from each `step` reply. The trail is the poses that the studio saw during the route. |
| SLAM map | `map_status()` every second; `map_tiles(since)`, `trajectory(since_s)` and `loop_events(since)` every 2 s. A paged tile reply continues with `kwargs.after = cursor` and the same `since`; paged samples continue after the last stamp. Save downloads the bytes of `save_map()`; Load (control owner, not while a route runs) uploads a file to `load_map(data)`. |
| Stream rates | Up to `describe()["stack"].max_hz` (60 Hz when it is not declared). |
| Connection | One connection per page (`studio/src/connection-slot.ts`): control, keepalive, `step` (goal, route, cancel), `call` and the stream use it. The page does not open a second connection while one is open or opening, keeps at most one pending reconnect, and closes only the connection of a failed attempt. The Controls panel remounts with each new connection, so it never sends a keepalive on a connection that does not own control. A goal does not acquire again when the page already owns control. `studio/scripts/verify_one_connection.py` checks this in a browser. |

## Coordinates

The minimap and the 3D scene draw in the scene frame, the fixed frame of [Studio fixed frame](guide-studio-fixed-frame.md). There is one frame model (`FixedFrameTracker`): the odometry frame is anchored in the scene with the declared odometry stream, and the map frame with `obs["nav"].map_to_odom`. `obs["nav"]` is in the map frame; the studio puts it in the scene with `sceneFromMap` and draws the plan as it is (`placeNavStatus`). A goal that you draw goes to the env in the fixed frame: `frame: "map"` in the `map` fixed frame, else `frame: "odom"` (`goalFrame`). The Slam wrapper transforms an `odom` goal with its own `map_to_odom`. When `frame_id` changes (a new map frame), the studio anchors the map again and clears the map data, the trail and the placements of the old frame. The minimap looks down the -Z axis. `minimap-nav.ts` has the screen to map transform for the pan (`center`), the zoom (`span`, metres across) and the rotation (`up`, the map yaw that points up on the screen). The studio uses `up = 0`: +X points up and +Y points left. Unit tests: `studio/src/minimap-nav.test.ts`.

## Protocol

Navigation has no special operations. The client uses the generic operations of the env host, and the navigation API is the env API of the stack: the `Slam` wrapper (see [SLAM: DummySlam and LidarSlam](guide-slam.md)). The server passes the actions, the observations and the wrapper methods through (`rigs.navigation.protocol`, `rigs.navigation.routes`).

| Operation | Arguments | Result |
|---|---|---|
| `step` (control owner) | `{"action": {"goal": {x, y, yaw, mode}, "frame": "map" \| "odom"}}` | A route of one stop. |
| `step` (control owner) | `{"action": {"route": [{x, y, yaw, mode, stop}, ...], "frame": "map" \| "odom"}}` | A new route. It replaces the current route. |
| `step` (each viewer) | `{"action": {"cancel": 1}}` | The route ends and the base stops. Each viewer can cancel each route. |
| `observe`, the sensor stream | | The observation has `nav` and `occupancy` (and `ground_truth` in the simulator). The stream sends them as the state samples `nav` and `occupancy`. `info["nav"]` has the route state of the server. |
| `call` | `{"name": method, "args": [...], "kwargs": {...}}` | A method that a stack wrapper declares (see [Live SLAM map](#live-slam-map)). |

Send the navigation parts in their own step: a step with `goal` and an arm part is refused. `frame` is `map` (default) or `odom`. The wrapper moves an `odom` pose to the map frame with `map_to_odom`; the client does no frame math. `mode` is `"holonomic"` or `"heading"` (default `"holonomic"`), for each point. A point with `"stop": true` is a stop (the base brakes there); the other points are pass-through, and the last point is always a stop. A route has at most 50 points.

`obs["nav"]` has `pose`, `goal` (the current route point), `status` (`idle`, `planning`, `moving`, `arrived`, `blocked`, `lost`), `ready`, `frame_id`, `map_to_odom` (map to the one odometry stream), `route` (map frame), `index` (the current route point) and `plan` (`{"poses", "t", "v"}`: the whole route, map frame). On the wire, a value that is not finite is `null` (no goal: `goal` is `[null, null, null]`). `info["nav"]` has the `status`, `reason` and `goal_error` of the wrapper, and `route_state` (`idle`, `running`, `arrived`, `failed`, `cancelled`), `route_id`, `running`, `owned` and `message` of the server.

`describe()["stack"]` lists the stack wrappers: `slam` (`implementation`, `capabilities`, `methods`, `mutating`), `occupancy` (`methods`), `ground_truth`, `hardware` and `max_hz` (the highest stream rate of the server: 60 Hz on every backend). A client reads the capabilities, not the implementation. `describe()["navigation"]` has `enabled`, `reason`, `actions`, `frames`, `modes`, `control_hz` (the rate at which the server steps the stack while a route runs), `max_route_s`, `stall_s`, `base_limits` and, on the real robot, the banner. The auth result has `call: true`.

The Python client: `env.step({"route": [...]})`, `env.step({"cancel": 1})`, `env.observe()`, `env.call("map_tiles", 0)`. The client does not have to poll: the route runs to its end after the client disconnects.

A refused request (bad fields, navigation off, control disabled, not the control owner, an access link without control of this env) gives a recoverable error. The session stays open.

## Planner

The route is in the `Slam` wrapper of the env stack. The stack declares the implementation (`rigs.stacks`; `RIGS_SLAM` overrides it in the simulator): `lidar` (`LidarSlam`, lidar-slam's live SLAM; it needs `lidar_slam`) or `dummy` (`DummySlam`: the sim ground truth and the static grid of the scene). When `lidar_slam` does not import, the simulator uses `dummy`; `describe()["stack"]["slam"]` names it. There is no fallback controller.

One `SlamSession` per server (`rigs.navigation.slam`) holds the stack: the `Slam` wrapper and the occupancy wrapper over an inner env. In the simulator the inner env is `SimNavEnv` (`SimInputs`: both S1 LiDARs ray cast at 10 Hz in `livox_frame`, the one odometry stream). On the real robot it is `SourcesEnv` over `RosNavSources` (`RealInputs`). The steps run in a worker thread, not on the server event loop. While a route runs, the server steps the stack at its control rate (50 Hz). Between routes the session continues to map at the LiDAR rate and sends no velocity.

`LidarSlam` gives the route to lidar-slam through one adapter (`vuer_env.slam.lidar.route_adapter`). A lidar-slam that takes whole routes (lidar-slam#9) gets `WholeRoute`: one path and one speed profile through all points, and `index` and `plan` from the core. An older lidar-slam gets `PerLegRoute`: one goal for each leg, the next goal when the base passes a point or stands at a stop, and a plan that the wrapper estimates. `DummySlam` drives the whole route with one `RouteFollower`.

One controller configuration (`rigs.navigation.slam.live_config`) serves the simulator and the real robot: `face_path=False`, thus a holonomic leg turns to the point heading while it moves, and `turn_in_place_rad` = 1.5 rad, thus a heading-directed leg drives through a corner in an arc. The planner reads the base limits from one accessor (`rigs.navigation.limits.base_limits`: the `base_limits` block of the contract).

## Live SLAM map

The session makes one persistent map: keyframes, loop closures, a pose graph and a log-odds occupancy grid in tiles of 64 x 64 cells. The map grows during routes and also when you drive the base by hand. In the simulator the session maps while a viewer reads or a route runs; 60 s after the last read it stops, and the next read starts a new segment of the same session, which relocalizes around the last SLAM pose moved by the odometry. On the real robot the map stays while the server runs.

The SLAM pose is **SLAM-corrected**: scan matching and a pose graph. It is not a Kalman filter.

Wrapper methods (`call`; `rigs.navigation.calls`). The server calls only a method that a wrapper declares:

| Method | Wrapper | Result |
|---|---|---|
| `map_tiles(since)` | `slam` | The tiles changed after the revision `since` (RLE, 255 = unknown, else occupancy percent), with `resolution_m`, `tile_cells`, `revision` and `frame`. |
| `map_status()` | `slam` | Localization, segment, keyframes, loop closures, `map_to_odom`, `last_correction_m`. |
| `trajectory(since_s)` | `slam` | `{samples, keyframes, graph_revision}`: each sample has the dead-reckoned, live and corrected pose. |
| `loop_events(since)` | `slam` | Loop-closure, relocalization and rejected events. |
| `save_map()`, `load_map(data)` | `slam` | The map as bytes; load it again. `load_map` is for the control owner, and the server refuses it while a route runs. |
| `occupancy_tiles(since)`, `occupancy()` | `occupancy` | The tiles in the `GridGeometry` of the occupancy wrapper; its newest metadata. |

The server sends the return value as it is. Only a reply that does not fit in one message is paged: more than 48 tiles in a reply after `kwargs.after`, or more than 2000 trajectory samples (`more: true`). Bytes over 0.9 MB are refused. The server does not keep named map files: the client keeps the bytes of `save_map`.

**Studio.** The SLAM map panel is above the minimap. It reads the Slam wrapper methods through `call` (see [Studio client](#studio-client)). It has one toggle for each layer: Occupancy (`map_tiles`), SLAM-corrected, Before loop closure (faint and dashed; only when the wrapper declares `loop_closure`) and Dead-reckoned (`trajectory`). The colours come from the stream colour registry (UIKit tone tokens: SLAM-corrected and Before loop closure blue, Dead-reckoned amber, Occupancy in the page ink; red marks the loop closures of `loop_events`). The swatch, the label and the toggle of a layer use the colour of that layer; a toggle that is off is neutral (see [Stream colours](guide-studio-backends.md#stream-colours)). Below the toggles, the panel shows the size of the last loop correction, the loop closures and the keyframes (`map_status`). Save downloads the map file; Load uploads a map file. The layers are objects of the 3-D scene in the map frame, thus the minimap and the 3-D view show the same data with the same frame code.

**Fixed frame `map`.** With a Slam wrapper, the fixed frame has a third value, `map`. The studio fixes the map frame in the scene once, from the first `obs["nav"].map_to_odom`. Each LiDAR and depth message is then placed with the odometry pose at its stamp times the newest `map_to_odom`, so loop closures correct the odometry drift of the placed data. `map_to_odom` refers to the one odometry stream of the robot (see [One odometry stream](#one-odometry-stream)), the same stream that the studio follows.

### Occupancy map

`vuer_env.occupancy.OccupancyMapWrapper` is the occupancy map of every backend. It wraps an env that observes LiDAR clouds (the live sim, the real robot through `SourcesEnv`, a replay). For each new scan it reads a base pose from the observation: the SLAM pose (`pose="slam"`, `obs["nav"]["pose"]`), the odometry (`pose="odometry"`) or a function (for example the sim ground truth in a test). It adds `obs["occupancy"]` with the frame, the pose, the odometry, `odometry_topic` and `map_to_odom`. `map_to_odom` is the SLAM pose times the inverse of the odometry of the same observation. Thus it relates the map frame to the odometry stream that `odometry_topic` names, and not to a different odometry of the same robot.

The grid geometry has one definition, `GridGeometry`. The producer and the studio use it:

- The grid frame is `origin` (x, y, yaw) in the map frame.
- Tile (tx, ty) covers grid-frame x from tx S to (tx + 1) S and y from ty S to (ty + 1) S. S is `tile_cells` times `resolution_m`.
- The cells of a tile are row-major. The column increases with +x and the row increases with +y. Row 0 is at the low-y edge. The centre of cell (row, col) is at ((col + 0.5) r, (row + 0.5) r) from the tile corner.
- A value of 255 is unknown. Other values are the occupancy in percent.

In the live sim the cells come from the lidar-slam grid (`cells=`), because that grid is rebuilt after loop closures. In other envs the wrapper integrates the scans itself (log-odds). `VecOccupancyMap` keeps one grid for each env of a `VecEnv`.

### One odometry stream

The robot has one odometry stream. The contract declares it (`rigs.astribot_s1.ODOMETRY`, `rigs.contract.odometry()`), and every backend reports it in `describe()["odometry"]`. On the S1 it is the chassis `joint_space_states`: `position` is the wheel odometry [x, y, yaw] and `velocity` is its twist in the odometry frame. The two S1 mapping recordings of 2026-11-21 have it at 249 Hz; they do not have `endpoint_current_states` (`docs/evidence/odometry-topic.json`).

These parts read it, and they do not name the topic:

- SLAM: its motion prior (`RosNavSources` on the robot and in replay, `SimNavEnv` in the sim).
- The occupancy map and the `Slam` wrapper: `map_to_odom` (`obs["nav"]`, `obs["occupancy"]`) and `odometry_topic` (`obs["occupancy"]`).
- The studio: the `odom` fixed frame, the map anchor and the odometry trails (from `describe`).
- The sim: it publishes the stream with the meaning of the robot (the wheel odometry with the chassis sim errors). It does not publish the joint qpos.

`tests/test_odometry_topic.py` fails when a module names a chassis odometry topic. `tests/conformance/test_odometry_stream.py` checks that the contract, the replay, the real recording, SLAM's sources and the sim use the same stream.

**Why.** On 2026-11-23 the studio followed `endpoint_current_states`, but SLAM used the chassis joint qpos (world frame) as its prior. The studio's odometry starts at zero at the spawn pose, but the lab spawn has a yaw of 7.1 degrees. Thus the occupancy grid turned about the world origin and was some metres from the room.

**Tests.** `tests/test_occupancy.py` checks the convention, `map_to_odom` and `VecOccupancyMap` (CI). `tests/test_occupancy_sim.py` runs a private lab server with the `odom-drift` preset. It checks that the occupied cells are on the room walls and that `map_to_odom` with the published odometry gives the SLAM pose (local, MuJoCo). `tests/conformance/test_occupancy.py` runs the wrapper on a real S1 recording through `RosNavSources` and checks that the newest scan is on the occupied cells (local).

**Check.** `scripts/slam_map_check.py` starts a private lab server, drives a route with revisits and checks one session, the drift, the tiles, the trajectories and save / load. `--sim-errors odom-drift` adds an odometry drift. `studio/scripts/verify_slam_map.py` takes the studio screenshots.

## Safety

The server sends each base velocity of the `Slam` wrapper through the control worker, as a `step` with `chassis: "velocity"`. This is the same `SafetyCore` path as the base pad of the studio (lease, latched stop, base limits).

- **Speed limit.** The server clamps each command to the base velocity limit of the backend kind, times `--velocity-scale` (sim vx 0.5 m/s, vy 0.3 m/s, wz 0.6 rad/s; real robot vx 0.2 m/s, vy 0.15 m/s, wz 0.3 rad/s).
- **Control lease.** Only the control owner sends a route. The route takes the owner's lease (the server holds it, not a page). While the route runs, the route's steps renew the lease, and a keepalive of that viewer only counts as a sign of life. At the end of the route, the server gives the lease back to that viewer if the viewer is still connected (and renews it for 2 s without motion). If the viewer sends no control request in those 2 s (a hidden or frozen page), the server releases the lease, so it does not expire and latch on that viewer. A viewer owner whose lease expired (or whose worker stopped) does not block the next `control_acquire`; a deliberate stop (`control_stop`) still does. Otherwise the server releases the lease. Navigation never acquires control. The access link of the viewer must permit control of the env (`<env>:control`).
- **Stop.** The base gets a zero velocity, and the route ends in the wrapper, when the route arrives, is blocked, is lost, is cancelled or replaced, and when the watchdog stops it. A page that closes does not stop the route. Each viewer can cancel the route (`step({"cancel": 1})`).
- **Watchdog.** The server stops the route when it runs longer than `max_route_s` (sim 900 s, real 300 s), when a route point makes no progress (0.05 m or 0.05 rad) for `stall_s` (sim 20 s, real 10 s), when the inputs are stale (real robot), and when SLAM starts a new frame.
- **Slow step.** A SLAM step longer than 0.2 s holds the base with a zero velocity, thus the lease does not expire. A step that is still running when the route ends sends no velocity.

## Real robot

Navigation on the real S1 is behind three gates:

1. The server runs with `--backend ros --enable-control --enable-navigation`. Without `--enable-navigation`, the status reason is "Navigation on the real robot is off" and the server refuses every goal.
2. The viewer holds control (it acquired control in the Robot control panel, with a `robot:control` access link). A goal from another viewer is refused. Navigation never acquires control. The route takes the operator's lease and continues when the operator's page closes; then only the watchdog, the safety layer, the E-stop or a cancel from a viewer stops it.
3. `lidar_slam` imports in the server process.

When `describe()` declares `hardware`, the minimap control shows the banner **REAL ROBOT — keep the E-stop in reach**.

| Item | Real robot |
|---|---|
| Speed limit | vx 0.2 m/s, vy 0.15 m/s, wz 0.3 rad/s, times `--velocity-scale` |
| LiDARs | `--nav-lidars front` (default) or `both`. `both` applies the rear residual of the calibration record. |
| Pose | The SLAM estimate. There is no ground truth. |
| Map frame | SLAM starts at the origin when the operator acquires control. The map stays while the server runs: when nobody holds control, only the route stops. A new map frame comes only from a SLAM frame reset (`frame_id`). |
| Stale input | The base stops when a LiDAR scan or the odometry is older than 0.3 s in the robot clock, or when no scan updated the SLAM pose for 0.5 s. A new goal is refused while the input is stale. The S1 LiDAR clock is about 356 s ahead of the host: each topic has its own clock offset estimate (`ClockOffset` in `ros_source.py`), and the age of a sample is its source stamp in the robot clock. |
| SLAM lost | The route fails and the base stops. Send the route again when the status is idle. |
| SLAM stack | The same `Slam` wrapper and occupancy wrapper as the simulator (`RealInputs`), thus `obs["nav"]` and `obs["occupancy"]` are the same. |

The minimap and the 3D scene draw the robot model at the odometry pose of the chassis: the declared odometry stream (`describe()["odometry"]`, `robotPositions(observation, odometryTopic)` in `pose.ts`). The studio reads no root override other than the simulator body state (`/sim/bodies`); the map pose is `obs["nav"]`. The robot and the simulator use the same frame model (see [Coordinates](#coordinates)). Before the frame of a goal is anchored, the studio sends no goal and shows "The odom frame is not anchored yet: wait for the pose".

### Data path

`rigs.navigation.sources` has the interface of the planner inputs (`NavSources`): the LiDAR scans with stamps in `livox_frame`, the base odometry (pose and twist), an optional yaw rate, the LiDAR extrinsics and a velocity send. `SourcesEnv` gives a `NavSources` to the `Slam` wrapper as its inner env (`RealInputs`). The tests run the same session and route runner on fake sources with `DummySlam` (`tests/nav_fakes.py`).

| Implementation | Module | Inputs |
|---|---|---|
| Live sim | `rigs.navigation.slam.SimNavEnv` | MuJoCo ray casts (a `Slam` that takes scans), the sim odometry |
| Real robot | `rigs.navigation.ros_source.RosNavSources` | `/livox/lidar_front`, `/livox/lidar_back`, `/astribot_chassis/joint_space_states`, optional `/livox/imu_front` |
| Recording | `rigs.navigation.replay` + `RosNavSources.feed` | a closed rosbag2 (sqlite3), read-only |

The ROS subscriptions are read-only, on the node of the ROS backend. Navigation publishes nothing: the velocity goes through the control worker and `SafetyCore`, as every base command. The extrinsics come from the calibration record `packages/rigs/src/rigs/calibration/astribot_s1.json`, not from a simulator model.

### Offline replay

`scripts/replay_real_nav.py` replays a recording through `RosNavSources` and live SLAM in dry mode: the velocity commands go to a recorder. Results: `docs/evidence/real-nav/`.

Recording: `space-scan-20261121T010257Z` (S1 full-space scan, 2026-11-21), source window 50–525 s, 30.6 m of travel. The reference is the trajectory of the offline mapping pipeline (`analysis/local-slam/correction-knots.npz`). It is not ground truth: it used both LiDARs without the rear residual, with deskew. The SLAM and the reference start at the same pose.

| LiDARs | Position error median / p95 / max | Yaw error median / p95 / max | SLAM frames | Dry goals in caps and toward the goal |
|---|---|---|---|---|
| `front` | 6.7 / 10.7 / 12.0 cm | 0.48 / 1.27 / 1.88° | 1 | 10/11 |
| `front` + IMU yaw rate | 6.6 / 10.8 / 12.1 cm | 0.49 / 1.06 / 1.74° | 1 | 10/11 |
| `both` (rear residual applied) | 6.5 / 10.5 / 17.9 cm | 0.53 / 1.17 / 1.61° | 3 | 10/11 |
| `both`, no residual (comparison only) | 2.0 / 7.9 / 14.1 cm | 0.22 / 1.25 / 2.13° | 3 | 10/11 |

- **Frames.** At 242–247 s the recording has delivery gaps of 0.4–1.2 s on both LiDAR topics. With both LiDARs, SLAM started two new frames (245.2 s and 246.3 s). With the front LiDAR only, it kept one frame. In one of three `both` replays, the pose after the new frame was 6 m from the reference. On the robot, the 0.3 s staleness gate stops the base at the first gap, and a new frame stops the base and restarts the map.
- **Residual.** The uncorrected `both` run is nearest to the reference because the reference used the same uncorrected rear extrinsic. This replay does not show which rear extrinsic is correct. The sim result (3/7 without the correction, 7/7 with it) is the reason for the default `front`.
- **Dry goals.** Every 44 s, a goal 1 m ahead on the recorded path (in the SLAM frame), alternate holonomic and heading. All commands were in the caps (0.2, 0.15, 0.3). In 10 of 11 goals, all commands pointed to the goal in the base frame of the SLAM pose at that time. The other goal was 7 cm from the robot at the end of the path: the commands were yaw only. At 240 s, the core reported "Pose estimate is stale; base stopped" for 0.36 s (the delivery gap).
- **Wheel odometry.** Dead reckoning with the chassis joint states alone ends 16 m from the reference after 30.6 m. SLAM corrects it; the odometry is only the prior.
- **Cost.** A wrapper step takes 3.8 ms (front) to 6.1 ms (both) on the workstation.
- **lidar_slam in the robot container.** `_core.abi3.so` (built on the host, needs GLIBC 2.35 at most) imports and runs a `Session` under the `astribot2` Python 3.10.12 and glibc 2.35, from a copy in a temporary directory.

## Evidence

The tables below are from the protocol before the env API (`nav_goal`; the planner `fallback` does not exist now). They stay as the record of those runs.

Lab env (`fortyfive/s1-lab-mujoco-v0`), headless Chromium, scripted pointer events (`studio/scripts/verify_minimap_nav.py`). Goal 1: x 2.5 m, y 0.5 m, yaw 90°. Goal 2: x 4.5 m, y -1.0 m, yaw -45°. The errors compare the ground truth (`/sim/bodies`, body `chassis_base`) with the goal that the page sent. The page sent each goal with a transform error of 0.0 mm. Reports: `docs/evidence/minimap-nav/`.

| Planner | Mode | Goal | Position error | Yaw error | Time to goal |
|---|---|---|---|---|---|
| navigation_wrapper | Holonomic | 1 | 2.6 cm | 0.08° | 10.8 s |
| navigation_wrapper | Holonomic | 2 | 2.3 cm | 0.03° | 8.1 s |
| navigation_wrapper | Heading-directed | 1 | 0.5 cm | 2.01° | 27.8 s |
| navigation_wrapper | Heading-directed | 2 | 2.5 cm | 0.11° | 20.3 s |
| fallback | Holonomic | 1 | 3.0 cm | 0.88° | 7.5 s |
| fallback | Holonomic | 2 | 2.9 cm | 1.48° | 8.2 s |
| fallback | Heading-directed | 1 | 0.8 cm | 1.99° | 9.4 s |
| fallback | Heading-directed | 2 | 1.1 cm | 1.93° | 11.9 s |

### Routes and the drag threshold

Same setup, `navigation_wrapper` planner. In each mode: a route of three waypoints, placed with one drag and two Shift+drags of 40 px. Then a fourth waypoint (Shift+drag) and Backspace: the route went from 4 to 3 waypoints. Waypoint 1: x 2.5 m, y 0.5 m, yaw 90°. Waypoint 2: x 4.5 m, y -1.0 m, yaw -45°. Waypoint 3: x 1.2 m, y 0.6 m, yaw 180°. The errors are the ground truth at the arrival tick against the waypoint. A press with a 5 px drag sent nothing in both modes: the marker showed "Drag to set heading" and the release cleared it.

| Mode | Waypoint | Position error | Yaw error | Time from route start |
|---|---|---|---|---|
| Holonomic | 1 | 1.0 cm | 1.89° | 10.0 s |
| Holonomic | 2 | 2.3 cm | 0.91° | 17.9 s |
| Holonomic | 3 | 1.2 cm | 1.06° | 30.5 s |
| Heading-directed | 1 | 0.9 cm | 1.67° | 12.3 s |
| Heading-directed | 2 | 1.4 cm | 1.44° | 22.0 s |
| Heading-directed | 3 | 2.4 cm | 1.56° | 35.2 s |

With the drive mode of lidar-slam #4, one goal (waypoint 1, 40 px drag) took 9.8 s in Holonomic and 11.9 s in Heading-directed. Report: `docs/evidence/minimap-nav/report-route-drag.json`.

<div className="grid gap-4 sm:grid-cols-2">
<div>
<figure className="doc-figure">
  <img src="/media/minimap-nav-route.jpg" alt={"A route of three waypoints: numbered markers with heading arrows, segments, the current target filled; floor arrows and the goal ghost in the 3D scene"} />
  <figcaption>Route: waypoint 2 / 3, moving. Minimap and the 3D floor overlay: planned path, numbers, rings, the current target highlighted, waypoint 1 muted</figcaption>
</figure>
</div>
<div>
<figure className="doc-figure">
  <img src="/media/minimap-nav-short-drag.jpg" alt={"A drag shorter than 8 px: the marker has no arrow and shows Drag to set heading"} />
  <figcaption>A drag below 8 px: no heading, nothing is sent</figcaption>
</figure>
</div>
</div>

<figure className="doc-figure">
  <img src="/media/minimap-nav-route-environment-off.jpg" alt={"The same route with the Environment display off: the floor overlay of the route stays visible"} />
  <figcaption>Environment off: the route overlay stays visible</figcaption>
</figure>

<figure className="doc-video">
  <video controls playsInline preload="metadata" src="/media/minimap-nav-route.mp4" title={"Heading-directed route of three waypoints (3x speed)"} />
  <figcaption>Heading-directed route of three waypoints (3x speed)</figcaption>
</figure>

<figure className="doc-figure">
  <img src="/media/minimap-nav-zoomed-out.jpg" alt={"The minimap zoomed out to 40 m across: the whole lab room"} />
  <figcaption>The minimap zoomed out: the whole lab room (40 m across). The far limit is 200 m.</figcaption>
</figure>

The `navigation_wrapper` arrival tolerance is 3 cm and 0.03 rad on the SLAM estimate. The fallback arrival tolerance is 3 cm and 0.035 rad on the ground truth. The test limit is 5 cm and 3°. In the goal table, Heading-directed takes longer with `navigation_wrapper`: that run was before lidar-slam #4, when the adapter limited vy to 0.02 m/s for that mode. The route table uses the drive mode of lidar-slam #4. In each run, Esc cancelled a third goal and the state went to idle.
