# Lab room and simulated LiDAR

The simulated S1 has its two Livox LiDARs (front and rear), like the robot.
The env `fortyfive/s1-lab-mujoco-v0` puts the S1 in a model of the lab. This
model is made from the LiDAR map of the real lab.

## Use

```python
from vuer_env import registry

env = registry.make("fortyfive/s1-lab-mujoco-v0")  # 250 Hz, the same API as the tabletop
obs, info = env.reset(seed=0)
obs, reward, terminated, truncated, info = env.step({"chassis": [0.3, 0.0, 0.0]}, dt=0.1)
cloud = obs["lidars"]["lidar_front"]  # {"points": (20000, 3) float32, "valid": (20000,) bool}
points = cloud["points"][cloud["valid"]]  # metres, in observations.frame (default base_link)
obs["stamps"]["lidar_front"]           # sim time of the newest LiDAR frame (10 Hz)
```

Live viewer with the lab room (simulation only):

```sh
uv run robot-viewer --backend sim-s1 --sim-env fortyfive/s1-lab-mujoco-v0 \
    --enable-control --port 18867 --allowed-origin http://127.0.0.1:3207
```

The tabletop sim server (`--backend sim-s1` without `--sim-env`) also sends the
LiDAR topics.

| Item | Value |
|---|---|
| Env id | `fortyfive/s1-lab-mujoco-v0` (MuJoCo only; config `rigs.sim.lab.S1LabMujoco`) |
| Robot collision | A cylinder on the chassis. `fortyfive/s1-lab-mjfit-mujoco-v0` uses the [mjfit pieces](guide-s1-collision-mjfit.md) on all links |
| Rates | base tick 250 Hz, physics 250 Hz, LiDARs 10 Hz each, cameras as in the tabletop |
| Observation | `lidars/lidar_front`, `lidars/lidar_rear` (`PointCloudSpace`, 20,000 rows, `valid` mask); `stamps/<lidar>` |
| Frames | `observations.frame`: `base_link` (the `chassis_base` body), `world` (the map frame) or `sensor` |
| Server topics | `/livox/lidar_front`, `/livox/lidar_back`: `sensor_msgs/msg/PointCloud2`, XYZ float32, 20,000 points, frame `livox_frame`, 10 Hz |
| Config | `lidar_noise_m` (0.02), `lidar_include_self` (True), `room` (box file), `objects` (none) |
| Load | 0.2 s for `make`; 162 geoms (111 room boxes) |

Note the names: the spec name of the rear LiDAR is `lidar_rear`. Its ROS topic
is `/livox/lidar_back`, and its MJCF body is `lidar_back`.

## The room

**Source.** The local map (frame 0) of the S1 full-space scan of 2026-11-21
(`space-scan-20261121T010257Z/analysis/map-frame-0.ply`, made with
`research-lidar-slam` / `fortyfive-ai/astribot-offline-mapping`). The map has
192,135 points: 9,497 front and rear Livox scans, deskew, local LiDAR matching,
a 0.1 m voxel grid, and heights from 0.25 m to 2.25 m. The calibration is
provisional, and the map has no global loop closure. We did not use the DreamLake
reconstructions of 695 Minna (desk, kitchen, living room), because they are of
other rooms. No photo or measured drawing of the lab was available.

**Build.** `scripts/build_s1_lab_room.py` makes `packages/rigs/src/rigs/sim/assets/s1_lab/room.json`
(8 kB):

1. It finds the wall direction (-2.15 degrees in the map frame).
2. It makes a 0.1 m grid of the two lab rooms, and removes isolated cells.
3. A cell with points from below 0.5 m to above 1.9 m is a wall, from the floor
   to the ceiling (2.85 m, from 18 real front scans).
4. The script simplifies the grid. Wall rows and columns become straight
   walls, 0.2 m thick; gaps up to 0.5 m close (doors are wider). Wall blobs that
   are not straight stay only when they are larger than 0.4 m².
5. The other cells are furniture. Cells within 0.3 m of a wall are removed
   (shelves, frames, noise). Furniture blobs smaller than 0.4 m² are removed
   (people, chairs, noise). A blob up to 1.5 m² that fills 80 % of its bounding
   box becomes that box; other blobs become 0.3 m cells, so groups of tables
   keep their aisles. Each blob has one height span: the top is the median of
   its highest points (objects on a table do not raise it), rounded up to 0.25 m.
6. Cells within 0.5 m of the real robot path are free (the robot drove there;
   points there are people).
7. The script merges the cells into rectangles: 111 static boxes (27 walls).

The ceiling is in geom group 4, so the cameras do not show it but the rays hit
it. The world frame is the map frame. The robot starts at the first pose of the
real run (map origin, yaw 7.1 degrees), and the chassis joints count from there.
A collision cylinder (radius 0.32 m) on the chassis stops the base at walls and
furniture. There are no visual meshes of the lab, so the boxes are also the visual.

<img src="/media/s1-lab-room-plan.png" alt="Plan view: map points, wall boxes, furniture boxes and the start pose" />

## LiDAR model

`rigs.sim.lidar` casts the rays with `mujoco.mj_multiRay`. It divides each frame
into 8 parts and casts them in 8 threads (MuJoCo releases the GIL).

**Pattern.** This pattern is like the Mid-360. We measured it on 18 real S1
front frames; it is not the Livox firmware pattern.

- 20,000 points per frame, 10 frames per second.
- The azimuth increases by 0.3262 degrees per point (about 18 turns per frame).
- The elevation goes from 52 degrees down to -7 degrees and back once per frame
  (period 1.0317 frames). The 4 lasers make a band of about 10 degrees.
- The phase moves in each frame, so the pattern does not repeat.

**Mounts.** The front sensor is at the MJCF site `lidar_site` (yaw -45 degrees).
This agrees with the robot calibration file within 0.8 degrees of yaw and 2 cm of
height. The rear sensor is at the front site, moved by the extrinsics of the S1
driver (`MID360_config.json`): roll 0.067, pitch -0.537, yaw -178.195 degrees,
translation (0.001, -0.496, 0.084) m. Thus the rear cloud in `livox_frame`
agrees with the front cloud, as on the robot.

**Returns.**
- The range is 0.1 m to 40 m.
- The range noise is Gaussian, 2 cm (1 sigma; from the data sheet). `reset(seed=)`
  makes it repeatable.
- A ray with no return gives the driver no-return point: (0, 0, 0) for the front
  and (0.001, -0.496, 0.084) for the rear in `livox_frame`. In the env it gives
  `valid=False`.

**Self returns** are on by default (`include_self=True`). The rays hit the visual
meshes of the robot: wheels, torso, arms, grippers and head. The rays do not hit
the chassis shell that holds both sensors, and they do not hit the collision
proxies (group 3). `RayLidar(..., include_self=False)` or
`lidar_include_self=False` gives clean scans of the scene only. A test moves
the left arm into the front field of view and checks that points occur on it.

**Performance** (RTX PRO 6000 workstation, CPU ray casting, 907 geoms):

- 11.6 ms per front frame and 13.0 ms per rear frame (mean). The p95 values are
  12.6 ms and 13.2 ms.
- A 24 s loop with both LiDARs and 250 Hz physics took 7.9 s of wall time.
- In the sim-s1 server, the LiDARs are cast in the render thread, so the physics
  is not delayed.

## Validation

`examples/lab_lidar_validation.py` and `examples/lidar_self_returns.py` make the
results. The evidence is in `docs/evidence/lab-room/` (`validation.json`,
`self-returns.json`, `loop-pose.parquet`, `loop-clouds.parquet`).

- **Loop.** The base drove 4 m along the room, turned 180 degrees, came back
  and turned to the start heading. The path was 7.95 m. The end pose was within
  0.1 mm of the start pose.
- **Sim and map.** We compared 4,000 simulated points (0.25 m to 2.25 m, self
  returns removed) with the map points. The median distance was 9.6 cm. 55% of
  the points were within 10 cm and 89% were within 20 cm. These values agree with
  the 0.1 m and 0.2 m cells of the room.
- **One real scan.** We used front frame 0 of the read-only capture of
  2026-11-20 (`lidar-residual-audit/clouds.npz`). A 2-D search (1 degree, 5 cm)
  put this frame in the upper lab room, at (9.08, 6.68) and yaw -88 degrees. At
  that pose, we cast the real ray directions in the sim:
  - 99.5% of the rays had a return.
  - The median range difference was 0.11 m.
  - 49% of the rays were within 0.10 m, and 68% were within 0.30 m.

  The real scan has objects (people, chairs, items) that the map of the next
  day does not have.
- **Real and sim, other differences.** 67% of the real points were valid, but
  99.5% of the sim points were valid. The real sensor gives no return for glass,
  black surfaces and very near surfaces. The real elevation percentiles (1, 50,
  99) were -4.5, 25.4 and 51.9 degrees. The sim values were -3.9, 21.9 and 48.9
  degrees.
- **Self returns.** The self returns are in the same azimuth sectors as on the
  real S1. On the front sensor, most are in -120 to -60 degrees. On the rear
  sensor, they are in -120 to -60 degrees, at 0.16 m to 0.37 m. The sim has more
  of them than the real sensor: 14.5% against 8.5% (front), and 10.8% against
  3.9% (rear). The real sensor does not return from some near robot surfaces.

<img src="/media/s1-lab-lidar-validation.png" alt="Left: simulated clouds along the loop. Right: a real front scan registered in the room, with the sim scan at the same pose" />

## Studio

The studio draws the simulated clouds like the robot clouds, in the 3-D view
and in the minimap. The sim-s1 observation sets `simulation: false`. Thus, the
studio applies the rear "residual alignment" (a display correction of about 1.5
degrees for the real driver) to the simulated rear cloud too. Turn it off in
**Controls** to see the exact sim geometry.

<img src="/media/s1-tabletop-studio-lidar.jpg" alt="Studio: both simulated LiDARs on the tabletop" />

<video controls playsInline preload="metadata" poster="/media/s1-lab-studio-drive.jpg" src="/media/s1-lab-studio-drive.mp4" title={"S1 lab room: the base drives, both LiDARs in the studio"} />

## Limits

- The room is 2.5-D boxes from a map with provisional calibration. The map has
  no global loop closure and no points below 0.25 m. Thin legs and the
  undersides of tables are approximate. Glass shows as a solid wall when the map
  saw it.
- There are no lab meshes or textures. The camera images show boxes.
- The pattern is a measured emulation. Intensity, tag and line fields, per-point
  time and motion distortion are not simulated.
- The robot visual meshes are decimated. Self returns are in the correct
  sectors, but there are too many of them.
