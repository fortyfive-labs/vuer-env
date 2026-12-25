# Dashboard backends

This page describes the backend selector of the studio. One dashboard build connects to the live simulator, to the real S1 robot, or to a replay of recorded real data. The three use the same dashboard code. Only the flags that their env stack declares and the capabilities that the server advertises make them different. It is written in AECMA Simplified Technical English.

## Selector

The header has a UIKit button group (square): **Sim · lab | S1 robot**. Click a button to change the backend.

When you change the backend, the dashboard does these steps in this sequence:

1. If a minimap route is active, it cancels the route (`step({"cancel": 1})`).
2. If this viewer holds control, it releases control (`control_release`).
3. It closes the WebSocket. This stops the sensor streams. It does not send `close`, because `close` revokes the session. Thus a later change back resumes the session.
4. It clears the pose histories (fixed frame and metric chart), the minimap centre and span, the navigation state, the ghost, the depth modes and the selected sensor.
5. It connects to the new env with the same hub session. You do not need a new link.

The dashboard keeps the last backend per viewer (browser storage, `robot-env-backend`). The viewer preferences (labels, LiDARs, fixed frame, pose source, environment, navigation mode) are per env, because the dashboard keys them by the env URL.

## One server: the hub

One server process, the hub (`robot-viewer --hub ENVS.json`, unit `robot-hub`), serves every env. The envs are different only in the env stack that each env host serves. The server program, the protocol, the authentication, the token, the topics and the dashboard are the same for all envs.

- **Env hosts.** Each env is an env host: the same `robot-viewer` program with `--env-host --env-id <id>`. The hub starts the local env hosts (the sim, the replay) as child processes. If an env host stops, the hub starts it again. The robot env host runs in the robot container. It keeps ROS, the control worker and `SafetyCore` on the robot.
- **Routing.** The browser connects to `/robot-env/<env id>`. The hub opens the env host of that id and sends the frames between the two connections without a change.
- **Isolation.** A crash of one env host stops only the sessions of that env. The sessions of the other envs continue (test: `tests/conformance/test_hub_processes.py`).
- **Safety.** If the hub stops or loses the connection, the env host releases control. The control lease (0.5 s) of the worker then stops the robot.
- **Mutual authentication.** The hub signs a ticket for each env-host connection with the dashboard key. The ticket names the env id, is valid for 30 s and is single use. An env host refuses a ticket for another env. The env host proves to the hub that it has the key (`host_ack`). An env host never accepts a link or a session.

## Tokens

There is one dashboard key (`~/.local/share/robot-studio/signing-key`, mode 0600). The hub makes it when it starts for the first time. One link opens every env in its scope:

```sh
robot-env token --dashboard-url https://<studio>                         # view all, control the sim
robot-env token --dashboard-url https://<studio> --scope robot:control   # operator: also the robot
robot-env token --dashboard-url https://<studio> --view-only             # no control
```

- `robot-env token` signs the link locally with the dashboard key. It needs no server URL and no admin file.
- **Scope.** The default scope views every env and controls only the sim. Control of the robot needs `--scope robot:control`. A wildcard never gives control. A sim-control link can never control the robot: the robot env host refuses `control_acquire`, and thus also navigation, `step` and `reset` (`tests/test_hub.py`).
- An operator link does not start control. You must still click **Acquire control**.
- **Uses.** `--uses N` counts browser sessions. The hub counts a link once, when it makes the session. The session then opens every env in the scope without a second use.
- `backend=<id>` in the link (`--backend`) selects only the first env that the dashboard opens.
- The dashboard keeps one hub session (`robot-env-hub-session`, one entry per hub). A sign-out on one env ends the session for all envs.

If the selected env has no session, the Connect panel shows **Open a link for** followed by the env label.

## Real robot

When the env stack declares `hardware` (stack `s1-robot`):

- The header shows a persistent **REAL ROBOT** marker next to the selector.
- The dashboard hides **Sim errors** and does not poll `sim_errors`. **Controls → Environment** shows only when the server sends a body table; the real robot does not. The runtime note shows "Real robot (ROS)".
- Minimap navigation stays disabled. The dashboard enables it only when `describe().navigation.enabled` is `true`.
- You must acquire control explicitly (**Controls → Robot control → Acquire control**), as before.

<div className="grid gap-4 sm:grid-cols-2">
<div>
<figure className="doc-figure">
  <img src="/media/studio-backend-sim.jpg" alt={"Dashboard connected to the sim backend"} />
  <figcaption>Sim · lab: Sim errors and the minimap navigation show</figcaption>
</figure>
</div>
<div>
<figure className="doc-figure">
  <img src="/media/studio-backend-robot.jpg" alt={"Dashboard connected to a robot backend with the REAL ROBOT marker"} />
  <figcaption>S1 robot: REAL ROBOT marker, no Sim errors</figcaption>
</figure>
</div>
</div>

<figure className="doc-figure">
  <img src="/media/studio-backend-robot-no-token.jpg" alt={"Robot backend without a token: Open a link for S1 robot"} />
  <figcaption>S1 robot without a token: the dashboard asks for a link of that backend</figcaption>
</figure>

The two figures with a robot backend come from a test setup: a second private sim server that declared `hardware`. The dashboard did not connect to the real robot.

## Replay

When the env stack declares `recorded` (stack `s1-replay`, recorded real data):

- The header shows a **REPLAY · READ-ONLY** marker next to the selector.
- The dashboard shows no robot control panel and sends no control operation (`control_*`, `step`, `reset`).
- Minimap navigation and the sim panels are not available.
- A server that sets `read_only: true` in the `auth` reply gets the same limits. (`describe().read_only` only tells that this viewer does not own control now.)

<figure className="doc-figure">
  <img src="/media/studio-backend-replay.jpg" alt={"Replay backend: REPLAY READ-ONLY marker and no robot control panel"} />
  <figcaption>Replay: REPLAY · READ-ONLY marker, no robot control, no navigation, no Sim errors (test setup: a private sim server that declared `recorded`)</figcaption>
</figure>

## Server capabilities

The robot can run older server code. An older server closes the session when it gets an unknown operation. A backend without a feature refuses its operation. Thus the dashboard sends only the operations that the server advertises.

The dashboard makes one capabilities object (`serverCapabilities` in `backends.ts`) from the `auth` reply and from `describe`. Every backend-specific panel and every poll uses this object. The transport (`RobotClient.supports`) refuses each operation that the server did not advertise, before it sends the operation. If a flag is not there, the feature is not available.

| Operations | Advertised by | If absent |
| --- | --- | --- |
| `auth`, `ping`, `topics`, `configure`, `observe`, `reset`, `step`, `stop`, `close`, `renew_session`, `issue_access_token`, `control_*` | Base protocol (every server) | Not applicable. |
| `describe` | `auth.describe` | No body table, no calibration, no navigation. The robot control panel uses its default model. |
| `stream`, `stream_ack` | `auth.sensor_stream`, `auth.sensor_stream_ack` (`auth.sensor_stream_ack_batch`: `stream_ack` is a notification with no reply; `{"frames": n}` acks n frames) | The dashboard polls `observe`. |
| `save_screenshot`, `latest_screenshot` | `auth.screenshots` | The screenshot button is disabled. |
| `register_view`, `capture_result` | `auth.capture_view` | No view capture. |
| `sim_errors` | `auth.sim_errors` | The Sim errors panel is hidden and the dashboard does not poll it. |
| `sim_status` | `auth.sim_status` | Not available. |
| `call`; navigation steps (`goal`, `route`, `cancel`) | `auth.call`, `describe().stack.slam`; `describe().navigation.enabled` | No SLAM map panel; no minimap navigation. The dashboard polls `observe` when the stream has no `nav` sample. |

The declared flags of the env stack (see [Env stacks](#env-stacks)) can only remove a feature. The dashboard reads them from the `auth` reply. For an older server, it reads them from the entry of the env list:

| Declared flag | Removed |
| --- | --- |
| none | Nothing. |
| `hardware` | `sim_errors`, `sim_status`. Navigation steps unless `describe().navigation.enabled` is `true`. |
| `recorded`, or `auth.read_only: true` | `control_*`, `step`, `reset`, `call`, `sim_errors`, `sim_status`. |

The transport applies the same rule (`advertisedOps` with the declared flags) to each request. The Environment toggle shows only when `describe()` has a body table (`state_stream`).

The dashboard never compares a backend kind. A unit test (`studio/src/no-backend-kind.test.ts`) fails if studio code compares a kind with `sim`, `robot` or `replay`, or reads `backend_kind`.

## Env stacks

A backend is an env stack: one inner env and wrappers (`rigs.stacks`, API page "Env stacks"). The stack is the only part that is different between the sim, the replay and the robot. The server, the hub, the protocol, the token and the dashboard are the same.

| Stack id | Inner env | Topic runtime | Clock | Control path | SLAM | Declared flags |
| --- | --- | --- | --- | --- | --- | --- |
| `s1-robot` | `ros-graph` | live ROS | wall | SDK worker | `lidar` | `hardware` |
| `s1-replay` | `ros-graph` | rosbag2 player | recording | none | none | `recorded` |
| `s1-sim-lab`, `s1-sim-tabletop` | `mujoco-s1` | (none) | sim time | in-process sim worker | `lidar` | `simulated` |
| training envs (`rigs.sim.vec`) | MuJoCo Warp | (none) | sim time | (policy) | `dummy` | |

The SLAM wrapper is a declared part of the stack (`describe().capabilities.slam`). `RIGS_SLAM` overrides it on a sim server only.

- The robot and the replay share the inner env (`RosBackend`). They are different only in the topic runtime and the clock.
- Each wrapper interface has one conformance suite. The suite runs every implementation with the same assertions (`tests/conformance/test_stack_interfaces.py`): topic runtime, clock, control path (also the lease stop of each worker), and occupancy cell source (the wrapper grid, `DummySlam` and `LidarSlam`). The suite fails if an implementation is not in it.
- `simulated`: the stack makes its sensor data from the driver extrinsics. Thus the dashboard does not apply the LiDAR driver residual. A replay of real data is not simulated, and keeps the residual.
- `robot-viewer --stack <id>` serves one stack. The `--backend` names (`ros`, `sim-s1`, `replay`) stay as aliases of stack ids.

To add a backend-specific operation, add a server flag (`auth`) or a `describe` section, and add the operation to `AUTH_OPS` or to the `describe` rule in `backends.ts`. Do not add it to `BASE_OPS`. A unit test calls every `RobotClient` method against a server without flags, and fails if the dashboard sends an operation that the server did not advertise.

## Configuration

With a hub, set one variable: `ROBOT_ENV_HUB_TARGET=ws://127.0.0.1:18760`. The dashboard server then adds one WebSocket proxy (`/robot-env/<env id>` to the hub) and gets the env list for `/backends.json` from the hub (`/robot-env/envs.json`).

The hub reads its envs from a JSON file (`scripts/install_studio_units.sh` writes `~/.config/robot-studio/envs.json`):

```json
{"default": "sim", "envs": [
  {"id": "sim", "stack": "s1-sim-lab", "port": 18767, "args": ["--enable-control", "True"]},
  {"id": "robot", "stack": "s1-robot", "url": "ws://127.0.0.1:8767"},
  {"id": "replay", "stack": "s1-replay", "port": 18768, "args": ["--recording", "/path/to/bag"]}]}
```

The config names only stack ids. An entry with `port` is a child env host of the hub (`robot-viewer --stack <stack> <args>`). An entry with `url` is an env host that the hub only connects to. The label and the declared flags come from the stack registry.

Deploy: `scripts/install_studio_units.sh PUBLIC_HOST [--recording BAG]`, then `scripts/deploy_studio.sh`. The robot env host: `scripts/deploy_robot_runtime.sh`. It copies the dashboard key into the container and installs `scripts/robot/run-ros.sh`. It replaces every path of the deployed commit and of the new commit, so renamed and deleted files do not stay in the runtime tree. Before that, it gives files that the container wrote as root back to the host user. When the container has no `uv`, it copies the host's `uv` into the container.

Without `ROBOT_ENV_HUB_TARGET` (the older layout, one server for each backend), the dashboard server uses these variables:

| Variable | Default | Effect |
| --- | --- | --- |
| `ROBOT_ENV_WS_TARGET` | `ws://127.0.0.1:8767` | Sim server. Proxy path `/robot-env`. |
| `ROBOT_ENV_ROBOT_WS_TARGET` | not set | Robot server. Proxy path `/robot-real`. If it is not set, the **S1 robot** button is disabled and there is no proxy. |
| `ROBOT_ENV_REPLAY_WS_TARGET` | not set | Replay server. Proxy path `/robot-replay`. If it is not set, there is no **Replay** button. |
| `ROBOT_ENV_SIM_LABEL` | `Sim · lab` | Label of the sim button. |
| `ROBOT_ENV_ROBOT_LABEL` | `S1 robot` | Label of the robot button. |
| `ROBOT_ENV_REPLAY_LABEL` | `Replay` | Label of the replay button. |

Example: the live sim on port 18767 and the robot server on the host network at port 8767:

```sh
cd studio
ROBOT_ENV_PORT=3101 \
ROBOT_ENV_WS_TARGET=ws://127.0.0.1:18767 \
ROBOT_ENV_ROBOT_WS_TARGET=ws://127.0.0.1:8767 \
pnpm dev
```

The proxy sends the browser `Origin` to the server. Thus the robot server must allow the origin of the shared studio. Start `robot-viewer` with `--allowed-origin <studio origin>` (for example the trycloudflare URL of the studio).

If `/backends.json` is not available (for example the build that `rigs serve` sends), the dashboard uses one backend: `sim` at `/robot-env`.

## Left rail and Topics panel

You switch streams on and off in two places: the **Sensors** list of the left rail and the **Topics** tree. Both change the same subscription list and use the same row controls (`studio/src/stream-controls.tsx`) and colours, thus they always agree.

| Left rail (top to bottom) | Shows |
|---|---|
| Connect form | Only while disconnected |
| Sensors | The recent streams: per stream a switch (a depth stream: the Off / Image / Points / Voxels group, and the RGB / Depth point colour while it shows Points or Voxels), × to remove it from the list, the label to show its details; **LiDAR density** in the header |
| IMUs | Only while an IMU is on: the Accel / Gyro group and the chart; no switches |
| SLAM map | Layer toggles, map status, Save / Load |
| Navigation | Planning mode, Add waypoint, Cancel; the E-stop banner on real hardware |
| Minimap | Front / Rear LiDAR on map and Odometry on map (they hide a map layer; they do not change the subscriptions), battery, zoom |

**Info / logs** in the bottom strip opens the Info panel (state summary and control event log) above the strip. **Sim errors** is a row of the Controls panel (only when the server offers `sim_errors`).

The **In use** group is at the top of the tree and open by default: the streams that you switched on and the four most recent streams that you switched off (not the status and pose topics that the dashboard subscribes by itself), by their friendly names ("Head RGB", "Front LiDAR"), with the same options as their rows in the tree. A depth stream has the Off / Image / Points / Voxels group instead of a switch, and while it shows Points or Voxels, a **Point colour** row (RGB / Depth) below it. The tree shows the ROS topics as a file tree: the dashboard splits each topic name on `/` (`/astribot_camera/head_rgbd/color_compress/compressed` gives astribot_camera › head_rgbd › color_compress › compressed). A folder row shows the number of its topics, and "on / n" when some of them are subscribed; click it to open or close it. Click a topic row to select the topic. The switch on the right of a topic row subscribes the topic. The search finds topics by name or message type (all words must match) and opens every folder on the path of a match. The tree is the UIKit `VirtualTreeView`: only the visible rows render. The floating panels use the UIKit panel background at 94% (`--panel-surface`), thus the text stays legible over the 3-D scene in the light and the dark theme.

## Stream colours

Each stream or layer that the 3-D view or the minimap draws in one colour has one entry in the stream colour registry (`studio/src/stream-colors.ts`). The renderers and the controls read the same entry. Thus a toggle, its row label and its legend swatch have the colour of the data that they show. A toggle that is off is neutral; the colour shows only when the toggle is on. The colours are UIKit tone tokens; labels use the `-text` variants, which are legible in the light and the dark theme.

| Registry id | Colour | Data in the views | Controls |
|---|---|---|---|
| `lidar.front` | blue | Front LiDAR points (3-D view and minimap) | Sensors list and Topics tree switches, minimap Front LiDAR on map, 3-D sensor label |
| `lidar.rear` | amber | Rear LiDAR points (3-D view and minimap) | Sensors list and Topics tree switches, minimap Rear LiDAR on map, 3-D sensor label |
| `camera.rgb` | blue | RGB camera frustum and preview connectors | Sensors list and Topics tree switches of bound RGB, grey and image streams |
| `camera.depth` | purple | Depth camera frustum (a depth frame of its own) | Depth row label (Sensors list) and the shown depth mode |
| `camera.ghost` | amber | Camera frustums of the ghost robot | — |
| `wrench.left`, `wrench.right` | blue, amber | Wrist force/torque readouts | Sensors list and Topics tree switches of the wrist F/T topics |
| `odometry` | blue | Odometry trail (minimap, dashed) | Minimap Odometry on map toggle and label |
| `ground_truth` | green | Simulator ground-truth trail (minimap) | "vs truth" label |
| `slam.map` | page ink | SLAM occupancy map | Occupancy toggle and swatch |
| `slam.corrected`, `slam.live` | blue | SLAM-corrected trajectory; before loop closure (faint, dashed) | Layer toggles and swatches |
| `slam.dead_reckoned` | amber | Dead-reckoned trajectory | Layer toggle and swatch |
| `slam.loop` | red | Loop-closure marks | — (shown with SLAM-corrected) |
| `nav.route` | blue | Goals, waypoints and the planned route (minimap and 3-D view) | — |
| `neutral` | warm gray | Streams that the views do not draw in one colour (joints, IMUs) | Sensors list and Topics tree switches |

Depth points and voxels have no single colour: they are coloured by depth (turbo) or by the RGB image of the same camera. The depth controls use the identity colour of the camera (`camera.depth`, the colour of the depth frustum). The **RGB** / **Depth** selector beside them names the colour mode of the points. When the depth and the RGB stream have one frame, one RGBD frustum in the `camera.rgb` colour shows both.

The palette has six tones, thus some streams share a colour (for example blue: front LiDAR, RGB frustums, odometry, SLAM-corrected and the route). Each of these shows in a different form (points, frustum, dashed trail, line, waypoint markers). To add a coloured stream, add an entry to the registry and read it in the renderer and in the control; the unit test `studio/src/stream-colors.test.tsx` makes sure that no other studio file sets a stream colour.

## Code

- `packages/rigs/src/rigs/hub.py`: the hub (links, sessions, routing, child env hosts).
- `packages/rigs/src/rigs/auth.py`: studio key, scoped links, env-host tickets.
- `packages/rigs/src/rigs/viewers.py`: env-host mode (`--env-host`), the scope gate of `control_acquire`.
- `studio/src/backends.ts`: list parser, env config, capability gate, switch teardown, `hubBackends`.
- `studio/src/BackendSwitcher.tsx`: selector and REAL ROBOT marker.
- `studio/src/access-link.ts`: link capture with `backend=`.
- `studio/src/session.ts`: one hub session for all envs; per-env topics and rates.
