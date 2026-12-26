# Simulation Backends

A policy uses the `vuer-env` contract to run in a simulator or on a real robot. Select
an engine for the environment, then choose how the policy connects to it.

| Connection | Use it when |
| --- | --- |
| [Local Python](simulation-local.md) | The policy and simulator share a Python process. |
| [Remote WebSocket](simulation-remote.md) | The policy connects to an environment served by another process or host. |
| [API-based integration](simulation-api-based.md) | An application or tool calls an environment through a typed API. |
| [Containerized mmap](simulation-mmap-policy.md) | Separate processes on the same host share observation and action buffers. |

## Simulator engines

| Engine | Integration | Guide and example |
| --- | --- | --- |
| MuJoCo | `vuer-mujoco` runs CPU simulation. | [Run the one-axis reference environment](simulation-local.md). |
| MuJoCo Warp | `vuer-mujoco-warp` connects robot environments to Warp. | Setup guide and batched policy example planned. |
| Newton | `vuer-newton` connects robot environments to Newton. | Setup guide and scene example planned. |
| Isaac Sim | `vuer-isaacsim` connects robot environments to an Isaac Sim host. Use the host's Python environment. | Setup guide and USD scene example planned. |

[Compare the engines](simulation-engines.md) or see the
[simulator API reference](api-sim.md) for Python classes and configuration.

## USD and scene interoperability

Start with [scene definitions](simulation-scene-interop.md), then follow the [six USD examples](simulation-usd-six-examples.md) or the [USD-to-MuJoCo guide](simulation-usd-to-mujoco.md).
