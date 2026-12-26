# SLAM: DummySlam and LidarSlam

This page describes the `Slam` interface of `vuer_env.slam` and its two implementations. It is written in AECMA Simplified Technical English.

A `Slam` is a wrapper. It gives goal-pose navigation with a pose and a map. The two implementations are peers: they have the same interface, the same constructor shape, the same registry keys and the same conformance tests. They are different only in two parts:

| | `DummySlam` (`slam="dummy"`) | `LidarSlam` (`slam="lidar"`) |
|---|---|---|
| Pose | A source: the sim ground truth, or the odometry (replay, other backends). Optional drift (`OdometryDrift`). | Estimated from the LiDAR scans and a motion prior (lidar-slam). |
| Map | A static grid of the scene geometry (`StaticGrid`), or a grid of the scans at the dummy pose. | lidar-slam's live grid, rebuilt after loop closures. |
| Inputs | No LiDAR. | Both LiDARs (`lidars`, `stamps`). |

Everything else is shared: the goal, route and cancel actions, the frames, `obs["nav"]`, `info["nav"]`, the map tiles in the one grid convention (`vuer_env.occupancy.GridGeometry`), the history (`trajectory`, `loop_events`, `map_status`), `save_map` and `load_map`. When the behaviour is different by design (for example loop closures), the implementation declares it in `capabilities` (`SlamCapabilities`). Callers read the capability. They do not examine the class.

## The interface

```python
from vuer_env.slam import make_slam, slam_config

slam = make_slam("dummy", env, slam_config("dummy", grid=grid))   # or "lidar"
obs, info = slam.reset(options={"initial_pose": (x, y, yaw)})
obs, *_ = slam.step({"goal": {"x": 3.0, "y": 2.2, "yaw": 1.2, "mode": "holonomic"}})
obs, *_ = slam.step({"route": [{"x": 2.8, "y": 1.5, "yaw": 0.0},
                               {"x": 3.6, "y": 2.4, "yaw": 0.5, "stop": True}], "frame": "map"})
obs, *_ = slam.step({"goal": {"x": 0.5, "y": 0.0, "yaw": 0.0}, "frame": "odom"})
obs, *_ = slam.step({"cancel": 1})
obs, info = slam.navigate({"x": 3.0, "y": 2.2, "yaw": 1.2})      # until arrived, blocked or lost
```

* Action: the inner action without `chassis` (the wrapper owns the base velocity), plus `goal` (a route of one stop), `route` (a list of up to 50 points `{x, y, yaw, mode, stop}`; it replaces the current route), `frame` (`map`, the default, or `odom`) and `cancel`. `mode` is `holonomic` or `heading`. The base passes each point and brakes only at a `stop` point and at the end. The wrapper moves an `odom` pose to the map frame with `map_to_odom` (`vuer_env.slam.route`).
* `obs["nav"]`: `pose`, `goal` (the current route point; NaN without a route and after arrival), `status` (`idle`, `planning`, `moving`, `arrived`, `blocked`, `lost`, of the whole route), `ready`, `frame_id`, `map_to_odom` (map to the one odometry stream: `obs["odometry"]["pose"]`, else `obs["chassis"]["pose"]`), `route` (map frame), `index` (the current point) and `plan` (`{"poses" (N, 3), "t" (N,), "v" (N, 3)}`: the whole route, map frame). `plan` replaces `path`. The plan passes exactly through each stop point and the last point. It can round a pass-through point (one path through the corner, for example `LidarSlam` with whole routes); then it passes within 0.1 m of the point (`PASS_THROUGH_TOLERANCE_M`). `DummySlam` passes exactly through every point.
* `info["nav"]`: `status`, `command`, `goal_error` (a refused goal or route), `reason`, `scans_processed`.
* Methods: `methods` (and `describe_wrapper()`) declares what a remote client can call: `map_tiles`, `map_status`, `trajectory`, `loop_events`, `save_map`, `load_map` (`mutating`: `load_map`).
* Cancel: the status is `idle` at once, and the base brakes at the acceleration limit.
* A goal in an occupied cell does not move the base: the status is `planning` (a planner that replans) or `blocked` (a planner that gives up), with a reason.
* The arrival tolerance is 0.03 m and 0.03 rad for both implementations (`POSITION_TOLERANCE_M`, `YAW_TOLERANCE_RAD`).

## DummySlam

`DummySlam` does no estimation. Use it when the pose is known (the simulator) or when the test is about navigation and not about SLAM.

* Pose (`pose=`): `auto` (the default) uses the ground truth when the observation has it, else the odometry. `ground_truth`, `odometry`, `chassis` or a callable select one source. `drift=OdometryDrift(...)` adds drift with the model of the odometry perturbation.
* Map (`grid=`): a `StaticGrid` (from shapes, or `rigs.navigation.slam.dummy.scene_grid(model)` for a MuJoCo scene), `"scans"` (the LiDAR clouds at the dummy pose), or `None`.
* Planning: A* on the map (`plan_on_grid`). The occupied cells are inflated by `robot_radius_m` (0.3 m), unknown cells are free, and line of sight shortens the path.
* Tracking: the shared go-to-pose controller (`vuer_env.base_route.RouteFollower`, also used by the base options) over the whole route: the corners of each leg and the pass-through points are pass-through waypoints; the stop points and the end are stops. `plan` has the poses of all legs with one speed profile (`vuer_env.slam.route.time_profile`).

`scene_grid` rasterises the collidable static geoms of the model that are in the height band of the robot: from 0.1 m above the floor to the top of the robot (`robot_height`). The robot goes under a higher geom, for example a shelf at 2.0 m.

## LidarSlam

`LidarSlam` is the adapter of lidar-slam's `NavigationWrapper`. lidar-slam estimates the pose from the scans, keeps the keyframe map and the pose graph, closes loops, and plans and tracks in its core. The S1 configuration (`rigs.navigation.slam.lidar.live_config`) sets the arrival tolerance, `face_path=False` (the holonomic mode turns to the goal yaw while it translates) and `turn_in_place_rad` (the heading mode arcs through a pass-through waypoint). The real robot uses the same configuration (`rigs.navigation.real`). Routes go to lidar-slam through one adapter (`route_adapter`): `WholeRoute` when the core takes a `route` action (lidar-slam#9: `index` and `plan` from the core), else `PerLegRoute` (one goal for each leg).

## The server: sim and real robot

The server has one SLAM session (`rigs.navigation.slam.SlamSession`) for all viewers, on the simulator (`SimInputs`) and on the real robot (`rigs.navigation.real.RealInputs`, behind `--enable-navigation`). The env stack of the server declares the implementation (`rigs.stacks`, the `slam` wrapper): `lidar` for the sim stacks and the robot, `dummy` for the training envs (`rigs.sim.vec`), none for a replay. The environment variable `RIGS_SLAM` (`lidar` or `dummy`) overrides the declaration of a sim server, for tests and experiments; it never changes the real robot. The session, the route runner, `call` and the studio are the same for both implementations:

* `SimNavEnv` gives the session the live sim. It casts the LiDARs only when the `Slam` takes scans (`capabilities.scans`), and it adds the ground truth only when the `Slam` may use it (`capabilities.ground_truth_pose`).
* `occupancy_wrapper` delegates the cells to the `Slam` map and computes `map_to_odom` against the one odometry stream (`rigs.contract.odometry`).
* `RealInputs` gives the session `SourcesEnv` over `RosNavSources`. The real map stays while the server runs.
* `describe()["stack"]` names the implementation and its capabilities; `call` runs a declared method; `observe` and the stream carry `obs["nav"]` and `obs["occupancy"]` (see [Minimap navigation](guide-minimap-navigation.md)).

## Training: VecEnv and mjlab

Training does not run SLAM. It uses the batched `DummySlam`.

* `vuer_env.slam.batched.BatchedDummySlam`: N envs on one device, torch only. The pose is the sim ground truth, the map is one static grid for all envs, and the controller is the go-to-pose rule of `GoToPose` with tensors (a test compares the two step by step). On CUDA each step is three fused calls (`torch.compile`) and no device-to-host sync. The batched form has no path planner: a goal whose straight path is occupied is `blocked`.
* `vuer_env.slam.vec.VecDummySlam`: a `VecEnv` wrapper. The S1 VecEnv ids (`s1-lab-warp`, `s1-tabletop-warp`, `s1-lab-mujoco`, `s1-tabletop-mujoco`) use it by default (`slam="dummy"`; `slam=None` removes it). Envs with a goal are driven by the wrapper; in the other envs `chassis` passes through, so a policy can drive the base and read `obs["nav"]` only.
* mjlab: `train/mjlab_slam/dummy_slam.py` gives `DummySlamTerm`, the observation term `nav_observation` (N, 12) and `nav_command`. It loads the batched core by path, because the mjlab venv does not have the vuer_env runtime. Export the scene grid once with `scripts/export_scene_grid.py`.

Throughput of `s1-lab-warp` with 4096 envs on one RTX PRO 6000 (`scripts/bench_dummy_slam.py`, all envs drive to a goal): 1,022,702 env steps/s without `DummySlam`, 934,826 env steps/s with it (9.4 % overhead, 0.37 ms per step).

## Conformance

`tests/test_slam_conformance.py` runs one set of assertions on both implementations in one scene (`tests/slam_fixtures.py`: a planar base in a box room, with simulated LiDAR clouds). It checks the spaces, arrival in both modes, cancel and braking, a new goal, a refused goal, an occupied goal, planning around an obstacle, routes (pass-through, stop points, the plan, replace and cancel), an `odom` goal, the declared methods, the map tiles on the walls, the history and `save_map`/`load_map`. CI runs the `dummy` cases. The `lidar` cases need lidar-slam and run in the local suite. `tests/test_occupancy_sim.py` runs both implementations on a live sim server (local suite). `tests/test_navigation.py` and `tests/test_real_navigation.py` run the server route runner on the sim inputs and on the real-robot inputs (fake sources).
