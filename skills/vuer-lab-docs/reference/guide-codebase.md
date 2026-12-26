# Codebase structure

`robot-infra` is a private uv workspace. The `vuer-env` distribution defines the
Python environment contract for simulation and real robots. A policy uses the
same `reset`, `step`, action space, and observation space across backends.

See [Environment architecture](guide-environment-architecture.md) for the scene, factory, task, and playback boundaries.

## Architecture tree

```text
robot-infra/
├── packages/
│   ├── vuer-env/          Environment contract, wrappers, discovery, and clients
│   ├── vuer-mujoco/       CPU MuJoCo runtime and one-axis reference environment
│   ├── vuer-mujoco-warp/  GPU MuJoCo Warp integration
│   ├── vuer-newton/       Newton integration
│   ├── vuer-isaacsim/     Isaac Sim integration
│   └── rigs/              Robot definitions, scenes, hardware, and serving
├── examples/              Runnable policy and control examples
├── studio/                Browser client for environments and sensor streams
├── tests/                 Package, API, and simulation tests
└── docs-site/             Dockit pages and API reference generator
```

| Area | Start here |
| --- | --- |
| Environment API | [Core interface](api-interface.md), [spaces](api-spaces.md), [wrappers](api-wrappers.md), [async API](api-aio.md), [playback](api-record.md), [training](guide-training.md), and [vector environments](guide-vectorized-training-envs.md) |
| Real to sim | [Timing](api-timing.md) and [camera calibration](guide-camera-calibration.md) |
| Environments and deployment | [Registration](api-registry.md), [composition](composition.md), [scene API](composition-scene-api.md), and [robot serving](guide-robot-control.md) |
| Simulation Backends | [Runtime access and engines](simulation.md), [scene definitions and USD](simulation-scene-interop.md) |
| Reference designs | [Robot server example](guide-reference-designs.md) |
| Hierarchical control | [Multi-rate controller](guide-build-hierarchical-control.md) and [SLAM](guide-slam.md) |
| Local unroll | [First simulation](examples-first-simulation.md) and `examples/sim_unroll.py` |
| Remote unroll | [Serve and connect over WebSocket](guide-robot-control.md) |
| Containerized unroll | [Zero-copy Docker policy](simulation-mmap-policy.md) |

## Inside vuer_env

```text
packages/vuer-env/
├── pyproject.toml          Core package metadata
└── src/vuer_env/
    ├── interface.py        Env, AsyncEnv, EnvSpec, and configuration
    ├── spaces.py           Action and observation schemas
    ├── registry.py         Registered environment IDs and backend factories
    ├── sync.py, aio.py     Sync and async make entry points
    ├── adapters.py         Bridge between sync and async environments
    ├── client.py          Remote environment client
    ├── protocol.py        MessagePack wire format
    ├── control_client.py  Remote control sessions
    ├── wrappers.py        Action transformations and wrapper traversal
    ├── controller.py      Run a controller as an environment wrapper
    ├── highlevel.py       Policy-facing joint targets
    ├── option.py          Higher-level commands
    ├── executor.py        Execute and track joint commands
    ├── timing.py, rate.py Wall-clock deadlines and fixed-rate wrappers
    ├── sim/
    │   ├── __init__.py     MuJoCo config used by the MuJoCo plugin
    │   ├── clocks.py       Physics ticks and sensor sample timing
    │   └── mujoco.py       Shared CPU MuJoCo step, reset, and rendering
    ├── vector.py          In-process and subprocess vector environments
    ├── perturb.py         Seeded observation and dynamics perturbations
    ├── vector_perturb.py  Batched perturbations
    └── slam/              Localization and navigation building blocks
```

Read `interface.py` and `spaces.py` for the public contract. Use the factory
in `sync.py` or `aio.py` to open an environment. Use a wrapper to change
how the policy interacts with the environment. In a local MuJoCo
environment, the runtime advances physics and returns observations. In a
remote environment, the client sends the same calls over WebSocket.

Use simulation as a reference for the environment contract. Compare action
and observation schemas, coordinate frames, units, reset behavior, and timing.
Verify safety, calibration, and latency on the robot. Find the
[memory-map example](simulation-mmap-policy.md) in `examples/mmap_policy`.

## Simulator plugins

A plugin is a package that adds an integration to `vuer-env`. Install
`vuer-env` for the contract and clients. Add the plugin for your engine.
Each plugin declares its dependencies or uses the runtime on the host.

A factory is a function or class that creates an environment. A
registration gives an environment ID and the import path of its factory.
The registry finds registrations in the `vuer_env.envs` and
`vuer_env.vec_envs` entry-point groups. `vuer_env.make(id)` loads the
factory for that ID.

The `vuer-mujoco` package supplies the reference environment
`vuer/slider-mujoco-v0`. The `rigs` package registers the Astribot S1
environments for MuJoCo Warp, Newton, and Isaac Sim.

See [Simulation Backends](simulation.md) for engines and examples. Use
`vuer-sim` to author simulation packages.

## Follow a policy call

1. Call `vuer_env.make` with an environment ID or a WebSocket URL. An ID
   selects a local factory. A URL opens a server connection.
2. Call `reset` to start the episode.
3. Call `step` with an action. The backend applies the action and returns
   the observation. Each wrapper can change the data or timing.
4. Use `.unwrapped` to inspect the base environment.

## Find the right place to change code

- Change a shared space, wrapper, or controller interface in `vuer_env`.
- Add a robot, scene, or robot-specific registration in `packages/rigs/`. Change an engine adapter in its integration package.
- Change the remote serving path in `packages/rigs/src/rigs/server.py` or the client protocol in `vuer_env`.
- Change browser behavior in `studio`. Change tutorials in `docs-site/pages`.
- After a public Python API change, run `sh docs-site/scripts/gen-api.sh` from the repository root.

[Wrap an environment](guide-wrap-an-environment.md) · [Python API reference](api.md)
