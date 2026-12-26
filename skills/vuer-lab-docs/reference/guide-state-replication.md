# State replication in the viewer

**Change 2026-11-23:** the robot is not placed from `/sim/bodies` any more. The
simulator and the real robot use one robot placement: the declared odometry
(root), forward kinematics of the joint streams, and `obs["nav"].map_to_odom`
(see [Studio fixed frame](guide-studio-fixed-frame.md)). `/sim/bodies` places
the environment bodies (room, table, free objects) only, and is the ground
truth of the minimap "vs truth" trail. The sections below describe the body
stream; where they say that the robot links follow it, that is the old
behaviour.

The studio (the live viewer) shows the **solver state** of the simulator. The
sim server sends the world pose of each MuJoCo body. The studio applies each
pose to the scene node that has the same body name. The studio does not solve
kinematics again for these bodies. Thus the robot root (the moving chassis),
each link, the end effectors and the free objects agree with the simulation.

Before this change, the studio used only the joint streams and kept the robot
root at the origin. When the sim base moved, the studio showed the robot at
the wrong place (up to 1 m off in the test below).

## Data flow

```
MuJoCo (sim-s1 server, 250 Hz physics)
  mj_kinematics -> xpos, xquat (float32)     rigs.sim.body_state
        |
        |  describe()["state_stream"]   body table, once
        |  /sim/bodies                  frame, up to 60 Hz (opt-in)
        v
studio  body name -> world matrix           studio/src/body-state.ts
        streamed body:   world pose as is
        other body:      parent world pose x local FK (display-only links)
        scene body:      table geoms (box, cylinder, mesh ...) at the body pose
```

## The body table

The table comes once, in the `state_stream` entry of `describe`. The frames
then carry only poses.

| Key | Content |
|---|---|
| `table` | Short id (12 hex digits) of the names and parents. Each frame names its table. |
| `bodies` | All MuJoCo body names in model order, `world` first. |
| `parents` | The parent body name of each body (`""` for `world`). |
| `robot_root`, `robot_bodies` | `chassis_base` and its subtree: the bodies that the studio robot model draws. |
| `geoms`, `meshes` | Visual geoms of the other bodies (table, objects, room): type, MuJoCo size, pose in the body, color. Mesh vertices and faces are packed bytes. Planes are not sent. |
| `rate_hz` | Frame rate of the server (60). |

## The frame: `/sim/bodies`

Type `rigs_msgs/msg/BodyStates`. The topic is opt-in, as the other topics are.
The studio always puts it on the wire when the server has it, because the
scene needs it.

| Key | Content |
|---|---|
| `header.stamp` | Sim time, `clock_domain: "simulation-time"`; `frame_id: "world"`. |
| `time` | Sim time in seconds. |
| `table` | The table id. The studio ignores a frame of another table. |
| `count` | Number of bodies, N. |
| `pos` | N x 3 float32, little-endian, metres, world frame. |
| `quat` | N x 4 float32, little-endian, (w, x, y, z), world frame. |

For 53 bodies, a frame is about 1.5 kB. The frame rate is the stream rate
that the viewer selects (up to 60 Hz).

**No one-step lag.** After `mj_step`, MuJoCo holds `xpos` of the previous
step, because it computes the kinematics before it integrates. The server
calls `mj_kinematics` before it reads `xpos` and `xquat`, so each pose agrees
with `qpos` and `time`. The next `mj_step` computes these arrays again, so the
physics does not change.

**Frame drops.** The stream has no queue. A slow viewer gets the newest frame.
The studio shows the newest frame and does not extrapolate.

## Local users: `obs["bodies"]`

The MuJoCo env gives the same data in its observation:

```python
import vuer_env

env = vuer_env.make("fortyfive/s1-tabletop-mujoco-v0")
obs, info = env.reset(seed=0)
obs, *_ = env.step({"chassis": [0.3, 0.0, 0.6]}, dt=1.0)
names = env.body_names                         # ("world", "chassis_base", ...)
pos, quat = obs["bodies"]["pos"], obs["bodies"]["quat"]   # (N, 3), (N, 4) float32
root = pos[names.index("chassis_base")]
```

`env.observation_space["bodies"]` describes the arrays. The MuJoCo Warp,
Newton and Isaac Sim envs do not give `bodies` yet.

## Body names: MuJoCo and the studio model

The studio robot model uses the MJCF body names of the S1 (`chassis_base`,
`astribot_torso_link_1`, ..., `astribot_arm_left_tool_link`). Each sim robot
body has a studio body with the same name, the same parent and the same body
frame. The studio adds display-only bodies (wheel rollers, the Wuji hands).
They have no MuJoCo body; they ride their nearest streamed ancestor with the
local FK of the display model.

The mapping test `studio/src/body-state.test.ts` checks this against
`studio/fixtures/sim-bodies.json` (written by
`studio/scripts/export_sim_bodies.py`; `tests/test_body_state.py` checks that
the fixture is current). Relative to the root, the studio FK agrees with the
MuJoCo poses to less than 0.01 mm and 0.001°.

## The real robot

The real robot has no solver state. The studio keeps the joint-stream path:
forward kinematics from `/astribot_*/joint_space_states`. The root is at the
pose of the declared odometry stream (`describe()["odometry"]`). Without
odometry, the root stays at the origin. The map pose of the robot is
`obs["nav"].pose` of the Slam wrapper, placed with `map_to_odom` (see
[Minimap navigation](guide-minimap-navigation.md#coordinates)); the studio reads
no root pose topic for it.

Priority in the studio, on every backend: the declared odometry (root) and FK of
the joint streams, moved to the fixed frame; the sim body state places the
environment bodies only.

## Reuse of DreamLake viz components

`@dreamlake/viz` 0.32 has no live MuJoCo state player. Its
`episode-recon-3d` joins recorded transform tracks to glTF nodes by name
(`bindScene`), and the DreamLake app plays MuJoCo episodes by writing `qpos`
into a WASM model and calling `mj_forward` (that solves kinematics again).
Both are for recorded episodes. The studio implementation is small and uses
the same rule as `bindScene`: a recorded pose first, then FK, then a weld to
the nearest posed ancestor.

## Test

`studio/scripts/verify_state_sync.py` drives the sim base in a circle
(0.3 m/s, 0.6 rad/s, 1 m diameter) and moves the left arm with joint goals.
A headless browser runs the studio at 60 Hz. The script reads the three.js
world matrices of `chassis_base`, `astribot_arm_left_tool_link` and the mug,
and compares them with the server frame of the same sim time.

| Body | Max position error | Max rotation error |
|---|---|---|
| `chassis_base` (root) | 0.000 mm | &lt; 1e-12° |
| `astribot_arm_left_tool_link` | 0.000 mm | &lt; 1e-12° |
| `mug` | 0.000 mm | &lt; 1e-12° |

About 265 samples per run, light and dark themes. The float32 frame differs
from the float64 `xpos` by less than 1e-5 m (`tests/test_body_state.py`).

<figure className="doc-figure">
  <img className="only-light" src="/media/state-replication-circle.png" alt={"The studio during the base circle: the robot root follows the sim base; table, mug and block come from the sim scene"} />
  <img className="only-dark" src="/media/state-replication-circle-dark.png" alt={"The studio during the base circle: the robot root follows the sim base; table, mug and block come from the sim scene"} />
  <figcaption>The studio during the base circle. The root follows the sim base; the table, the mug and the block come from the sim scene.</figcaption>
</figure>

<figure className="doc-video">
  <video controls playsInline preload="metadata" poster="/media/state-replication-circle.png" src="/media/state-replication-sim.mp4" title={"Base circle and left-arm goals, replicated in the studio"} />
  <figcaption>Base circle and left-arm goals, replicated in the studio (headless run, 14 s)</figcaption>
</figure>

To run it (sim only):

```bash
robot-viewer --port 18871 --backend sim-s1 --enable-control True \
  --admin-token-file /path/to/auth/admin-token --allowed-origin http://127.0.0.1:3241
cd studio && ROBOT_ENV_PORT=3241 ROBOT_ENV_WS_TARGET=ws://127.0.0.1:18871 pnpm dev
uv run --with playwright python studio/scripts/verify_state_sync.py \
  http://127.0.0.1:3241/ ws://127.0.0.1:18871 /path/to/auth/admin-token \
  studio/evidence/state-sync light video
```
