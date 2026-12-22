# vuer-env

`vuer-env` (import `vuer_env`) provides a common Python environment API for
simulators and real robots. It includes synchronous and asynchronous interfaces,
spaces, wrappers, a registry, vector environments, streaming, and a remote client.

See the [vuer-env documentation](https://vuer-env.dreamlake.ai/) for guides and
the API reference.

Robot and simulator packages register their environments through the entry-point
groups `vuer_env.envs` and `vuer_env.vec_envs`. The
`vuer_env.sensors` module provides typed camera intrinsics, optical poses,
vignettes, and named sensor suites.

Install the integration layer from PyPI.

```sh
python -m pip install vuer-env
```

Use `python -m pip install .` to install from a checkout.

For local simulation, also install the environment provider for your simulator
and model. The provider registers an environment ID, which you pass to
`vuer_env.make(env_id)`. Applications can use the same reset, step, and close
interface when a provider implements the same environment contract.

## Imports by use case

| Use case | Imports |
| --- | --- |
| Define an environment or register a local provider | `from vuer_env.core import Env, EnvSpec, register` |
| Read sensor metadata | `from vuer_env.sensors import SensorSuite` |
| Open a local environment by ID | `from vuer_env import make` |
| Connect to a remote environment | `from vuer_env.transport import make` or `from vuer_env.transport import aio` |
| Run a fixed-rate or vector environment | `from vuer_env.execution import FixedRate, make_vec` |
| Use the batched navigation kernel | `from vuer_env.slam.batched import BatchedDummySlam` |

The sync and async factories resolve a registered provider when given a local
ID. An installed engine can override the simulator factory for the same ID
by declaring a `vuer_env.sim_backends` entry point. Its descriptor maps IDs
to `module:factory` strings and the factory receives the original defaults or
typed config. Applications keep their environment ID and configuration. With
no alternate engine installed, the registered stock provider is used. With a `ws://` or `wss://` URL and a token, they load the remote client
and connect over WebSocket. With a `shm:///path/to/socket` target, they connect
to a simulation in another process or container on the same Linux machine and
read array observations from shared memory. With `shm://`, arrays are read-only
views by default. Use each view before the next `step()`, `reset()` or `close()`.
Pass `copy=True` if you keep observations for recording or training.
The original import paths remain available.

## Serve a simulation

On the simulation host, install the environment provider and set
`VUER_ENV_TOKEN` in the process environment. Serve the registered environment with its ID.

```sh
python -m vuer_env.transport.server example/counter-v0
```

This listens on loopback. To bind to a different interface, provide a TLS
certificate chain and key with `--cert` and `--key`. Each authenticated client
owns one simulation session. Install a compatible engine on the simulation
host to select it without changing the client URL or policy.

To serve a policy container on the same machine, listen on a Unix socket in a
directory that both containers mount, and connect with `shm:///run/vuer/sim.sock`.

```sh
python -m vuer_env.transport.shm_server example/counter-v0 --socket /run/vuer/sim.sock
```
