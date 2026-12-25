---
name: vuer-lab-docs
description: "Use one Python environment API for simulation and robot integrations. Load a robot, run a policy and replay a demonstration against the simulation that recorded it. Use for the env API (vuer_env.make, reset, step with modes and dt, FixedRate), robot and sim control (executor limits, rejections, control ops), the simulator backends, the registry and the generated Python API reference."
---
# Vuer Lab

Use one Python environment API for simulation and robot integrations. Load a robot, run a policy and replay a demonstration against the simulation that recorded it.

This skill bundles the Vuer Lab documentation. Read the reference
file that matches the question; each is a self-contained markdown page.

## Reference

**Composition**

- `reference/composition.md` — Composition overview: Compose robot environments and scenes for simulation.
- `reference/composition-robots-and-policies.md` — Robots, policies and demonstrations: Assemble a Rizon workcell and replay YAM controls against a pinned simulation.
- `reference/composition-environment-api.md` — Environment Composition API: Build a simulated environment from a composed scene,
- `reference/composition-scene-api.md` — Scene Composition API: Define the scene-composition operations our agents need, together with a data contract that keeps demonstrations attached to the objects and scene versions they describe.
- `reference/composition-weld-a-tool.md` — Weld a tool to a wrist: Place two copies of one tool, mount one to a wrist and verify the joint frames in OpenUSD.
- `reference/composition-modal-build.md` — Inspect a build locally or with Modal: Export a small OpenUSD scene to JSON, then check tool alignment in your browser.
- `reference/composition-mjlab.md` — mjlab training and Rigs composition: Follow a training step in mjlab, assemble a scene in Rigs, and trace the S1 policy into rollout.
- `reference/composition-async-tools.md` — Standalone async tools: Implementation plan for the private agentic-robotics-api repository.
- `reference/composition-coordination-checklist.md` — Ge's coordination checklist: Owner: @geyang
- `reference/composition-matte-handoff.md` — Handoff: Matte robot demo: In order of arrival, from Ge:

**Connect a runtime**

- `reference/simulation.md` — Simulation Backends: Choose a runtime connection, simulator, and scene format.
- `reference/simulation-local.md` — Local Python: Run policy and simulator in one Python process.
- `reference/simulation-remote.md` — Remote WebSocket: Connect a policy to a served environment.
- `reference/simulation-api-based.md` — API-based integration: Integrate environment operations into an application or tool.
- `reference/simulation-mmap-policy.md` — Run a policy with memory maps: Run a one-axis simulation and a Docker policy with shared observation and action buffers.

**Agentic API**

- `reference/agentic-api.md` — Start here: Connect high-level agent decisions to skills running in a simulator or on a robot.
- `reference/agentic-api-design.md` — Tool and event contracts: vuerenv defines the environment interface and spaces for observations and
- `reference/agentic-api-implementation-status.md` — Tool runtime status: Check prototype support for handler dispatch, events, and backend integration.
- `reference/agentic-api-master-plan.md` — Agentic Robotics Master Plan: Astra composes tools and learned skills to solve robotics tasks.

**API reference**

- `reference/api.md` — Python reference: Find the Python reference by topic for vuer_env and rigs.
- `reference/api-interface.md` — Interface: The env interface (Env, AsyncEnv), config types and describe_env, shared by all robots.
- `reference/api-spaces.md` — Spaces: Space base classes for actions and observations.
- `reference/api-registry.md` — Registry: Env ids, make() and the sync/async adapters: one call for every simulator backend and the robot.
- `reference/api-sim.md` — Simulation backends: MuJoCo, MuJoCo Warp, Newton and Isaac Sim envs with the same interface; the sim-s1 server backend.
- `reference/api-compose.md` — Composition: Compose robots and scenes from parts, welds and layers.
- `reference/api-record.md` — Recording: Record, save and play back keyed state.
- `reference/api-controllers.md` — Controllers: Controller envs over an env: ControllerEnv and the S1 servo policy (gaze point and hand poses to joint targets).
- `reference/api-robots.md` — Robots: Robot models, parts, welds and model sources at pinned versions; the robot envs.
- `reference/api-wrappers.md` — Wrappers: Env wrappers, including delta joint and delta pose actions, the perturbation wrappers (noise, mount errors, odometry drift, IMU bias) and the occupancy map wrapper (OccupancyMapWrapper, VecOccupancyMap).
- `reference/api-timing.md` — Rates and timing: FixedRate and AsyncFixedRate: a slower env over the 250 Hz base env; fixed-rate loop timing.
- `reference/api-control-client.md` — Control client: Client-side control session: acquire, keep the lease, step, release.
- `reference/api-sync.md` — Sync API: The blocking API: same names, arguments and return values as the async API.
- `reference/api-aio.md` — Async API: The async API and the remote client: await make(...), step(action, *, modes, dt), describe.
- `reference/api-vector.md` — Vectorized envs: VecEnv, SyncVecEnv, SubprocVecEnv and make_vec; the high-level env JointTargetEnv; OptionEnv for variable-length actions; BatchedPerturb for perturbations on batched high-level data.
- `reference/api-navigation.md` — Navigation: Navigation through the stack's Slam wrapper on the sim and the real robot: the SLAM session (either Slam implementation: rigs.navigation.slam.lidar, rigs.navigation.slam.dummy), the real-robot inputs, the base limits, the thin server route runner and the call op.
- `reference/api-slam.md` — SLAM: The Slam interface and its two implementations, DummySlam (a given pose and a static or scan grid) and LidarSlam (live LiDAR SLAM); the batched DummySlam for GPU training (BatchedDummySlam, VecDummySlam).

**Evidence**

- `reference/evidence.md` — Simulation engines: Rollout videos and usage code for MuJoCo 4, MuJoCo Warp, Newton, Isaac Sim and mjlab.
- `reference/evidence-robots.md` — Robot envs library: The robot envs library: 8 env ids with their source pins and unroll videos.

**Manager API**

- `reference/guide-manager-api.md` — Manager API primer: Configure named action, observation, reward, and reset terms for a managed environment.
- `reference/guide-manager-api-signatures.md` — Classes and signatures: Look up the classes and calls used in the manager primer, environment runtime, scene build, and playback.

**Reference designs**

- `reference/guide-reference-designs.md` — Robot server example: Serve a simulated robot and connect an example dashboard.

**Getting Started**

- `reference/overview.md` — Overview: Run a simulator, wrap an environment, and build a controller stack.
- `reference/guide-install.md` — Install vuer-env: Install from the workspace and run a first MuJoCo step or check the remote client.
- `reference/guide-wrap-an-environment.md` — Wrap an environment: Change the rate or action space and inspect the environment stack.
- `reference/guide-build-hierarchical-control.md` — Build hierarchical control: Connect a task command, a low-level policy, and the base environment.
- `reference/guide-codebase.md` — Codebase structure: Find the environment API, robot implementations, server, reference designs, tests, and docs.
- `reference/guide-environment-architecture.md` — Environment architecture: Follow an environment from scene authoring to rollout, training, and playback.

**Simulator engines**

- `reference/simulation-engines.md` — Compare simulator engines: Wall times include the rendering of four images in each step (three observation cameras and the external view) and the PNG writes.

**USD and scene interoperability**

- `reference/simulation-scene-interop.md` — Scene definitions and USD: Carry scene structure from authoring into a simulator.
- `reference/simulation-composition-design.md` — Cross-engine composition: Compare how OpenUSD scene definitions reach Isaac Sim, Newton, and MuJoCo.
- `reference/simulation-usd-six-examples.md` — Six USD composition examples: Six smallest executable examples for USD-Interop/six-examples.
- `reference/simulation-interop-status.md` — Scene interoperability status: Implemented and tested locally (2026-11-15):
- `reference/simulation-usd-to-mujoco.md` — USD to MuJoCo adapter: Workstream: inspect source scene composition and expose compiled MuJoCo environments directly from composed USD files.

**Case Studies**

- `reference/guide-case-astribot-s1.md` — Astribot S1: Use a mobile manipulator to study control rates, sensors, and Studio.
- `reference/guide-case-rizon-4s.md` — Flexiv Rizon 4s: Use a fixed-base arm to study action spaces, joint control, and tool composition.

**Core API**

- `reference/guide-overview.md` — Env API overview: {/ Generated by docs-site/scripts/syncfrommemo.py from DreamLake memo 6aff96480449308f442caa18. Do not edit: edit the memo, then run the script again. /}
- `reference/guide-create-the-env.md` — 1. Create the env: Two connection modes give the same env object with the same methods.
- `reference/guide-reset.md` — 2. Reset: reset keeps the Gymnasium signature on the two backends.
- `reference/guide-inference-loop.md` — 3. Minimal inference loop: The core loop uses the plain Gymnasium interface.
- `reference/guide-feasibility.md` — 4. Feasibility: The worker has one safety layer (robotenv/safety.py).
- `reference/guide-control-modes.md` — 5. Control modes: The SDK does not expose gains and impedance.

**Visualization**

- `reference/guide-studio-backends.md` — Dashboard backends: One dashboard build and one server (the hub) serve the live sim, the real S1 and a read-only replay. The header selector changes the env, one token opens every env in its scope, and every difference comes from the capabilities that the env advertises.
- `reference/guide-studio-fixed-frame.md` — Fixed frames and the scene: The dashboard draws LiDAR scans and depth points in a fixed frame (odom), as RViz does: each message at the base pose of its own stamp. Environment Off hides the room and keeps the point clouds.
- `reference/guide-camera-rgbd.md` — Camera and RGBD visualization: Live viewer RGB and depth: lossless png16-mm depth, intrinsics, GPU point cloud and voxels.
- `reference/guide-state-replication.md` — State replication in the viewer: The studio shows the simulator's solver state: the world pose of each MuJoCo body, applied by body name. The viewer does not solve kinematics again.
- `reference/guide-minimap-navigation.md` — Minimap navigation: Set goal poses and routes of waypoints on the studio minimap: press for the position, drag for the heading. Sim, and the real S1 behind --enable-navigation.

**Design**

- `reference/guide-type-interface.md` — 6. Type interface: The interface has two layers.
- `reference/guide-registry.md` — 7. Registry: An env id names one registry entry.
- `reference/guide-spaces.md` — 8. Spaces: The library gives the base classes for action spaces and observation spaces.
- `reference/guide-hierarchical-environments.md` — 9. Hierarchical environments: A hierarchical env is an env that contains a different env.
- `reference/guide-perturbations.md` — Perturbation wrappers: Seeded sensor noise, mount errors, latency, odometry drift and IMU bias as env wrappers: the same code for the simulators, the real robot and the remote client.
- `reference/guide-wrappers.md` — 10. Wrappers and delta actions: The code is in robot-env at src/robotenv/wrappers.py, commits d9b8d18 and 9c42fef on branch feat/multi-joint-move.
- `reference/guide-composition.md` — 14. Environment composition: The env API in this memo uses the environment composition design and the agentic API design that follow.

**Implementation**

- `reference/guide-additional-methods.md` — Additional methods and current implementation: One WebSocket server (robotenv, port 8767) serves both backends: --backend sim (planar pose fixture) and --backend ros (the S1).
- `reference/guide-robot-control.md` — Robot control: This document describes the control path of the Astribot S1.
- `reference/guide-convert.md` — Convert scene formats (rigs convert): Convert USD to MJCF, GLB and URDF, and MJCF to USD. A content cache makes the second load fast.
- `reference/guide-rigs-serve.md` — Serve a robot: rigs serve: Run the robot server and the live dashboard on one port, as a systemd service.
- `reference/guide-imus.md` — S1 IMUs: The three IMUs of the S1 chassis on the real robot and in the simulator: the same topics, message layouts, units, frames and rates. The env observation and the studio show them.
- `reference/guide-chassis-state.md` — S1 chassis and body state: Chassis motors and odometry, centre of mass, battery, mode and error codes of the S1: the real topics, their layouts and rates, the simulated values and the studio status.
- `reference/guide-slam.md` — SLAM: DummySlam and LidarSlam: One Slam interface, two implementations: DummySlam (a given pose, a static or scan grid) and LidarSlam (live LiDAR SLAM). The live sim, the real robot, VecEnv and mjlab training.
- `reference/guide-lab-room-lidar.md` — Lab room and simulated LiDAR: fortyfive/s1-lab-mujoco-v0: the S1 lab from the LiDAR map, and the two simulated Livox Mid-360 LiDARs in the MuJoCo envs and the sim-s1 server.
- `reference/guide-camera-calibration.md` — Camera calibration (S1 head and torso RGB-D): rigs calibrate: read-only capture, depth intrinsics and depth-to-colour solve against the front LiDAR, head joint offsets, the calibration record, and the drift check.
- `reference/guide-s1-collision-mjfit.md` — S1 robot collision (mjfit): fortyfive/s1-tabletop-mjfit-mujoco-v0: the Astribot S1 with convex collision prisms from mjfit, how they are made, and how they compare with the default model.
- `reference/guide-backend-contract.md` — Backend contract: sim, robot and replay: One machine-readable contract (packages/rigs/src/rigs/contract/s1.json) says what every S1 backend serves per topic. The replay backend plays a recorded real session through the same server. The conformance suite fails when the sim and the robot are different.
- `reference/guide-cartesian-options.md` — Cartesian options: Base routes, head aim and end-effector waypoints as options of the 50 Hz high-level env: one CartesianController protocol (IK now, a learned policy later), the ee and head observations, composition per body group, the same code on sim and the real S1.

**Training**

- `reference/guide-training.md` — Training: S1 servo training in mjlab: target distributions, evaluation, train commands, and pose versus trajectory controllers.
- `reference/guide-vectorized-training-envs.md` — Vectorized training envs: A vectorized env (VecEnv) runs N copies of one high-level env in lockstep.

**Examples**

- `reference/examples.md` — Examples: Run a simulation, control a joint, and compare policy rates.
- `reference/examples-first-simulation.md` — Run a first simulation: Open the S1 tabletop environment and advance it by one second.
- `reference/examples-joint-control.md` — Control a robot joint: Hold the start pose, move the left arm to a goal, and return along a timed trajectory.
- `reference/examples-fixed-rate-control.md` — Run a controller at a fixed rate: Step a 30 Hz policy over the 250 Hz simulation and check the inner tick count.

**Abstractions**

- `reference/abstractions.md` — Abstractions: An abstraction is a wrapper (section 10) that gives a higher-level action or observation on top of the core env.

**Performance**

- `reference/performance.md` — Zero-copy inference: In each step, the observation goes from the simulator (or the robot) to the policy, and the action goes back.

**Contributing**

- `reference/contributing.md` — Tests and CI: CI runs only the cheap checks; run the full suite, including the sim tests, locally.

**Plans**

- `reference/plans.md` — Plans: Decisions that are deferred, what data decides them, their status and their owner.

## Canonical source

These docs live at https://vuer-lab.dreamlake.ai. Each page is also fetchable as markdown
at `<page-url>.md`, and the full corpus at https://vuer-lab.dreamlake.ai/llms-full.txt.
