# Run in process, across containers, or across machines

The same `make(target)` call reaches a simulation in three ways. The returned environment has the same spaces, `reset`, `step`, and `close`, and a policy does not need to know which one it uses.

| Target | Where the simulation runs | Transport |
| --- | --- | --- |
| `example/counter-v0` | This Python process | Direct calls |
| `shm:///run/vuer/sim.sock` | Another process or container on this machine | Unix socket and a shared-memory observation buffer |
| `wss://simulation.example.com/env` | Another machine | WebSocket |

## Local provider

Install the provider in the same Python environment as `vuer-env`. Pass its registered ID to `vuer_env.make()` or `vuer_env.aio.make()`. A provider can load simulation assets and configure its physics when the environment is constructed.

```python
from vuer_env import make

env = make("example/counter-v0")
```

See [Register a provider](providers.md) for a complete local example.

## Shared memory

Use a `shm://` target when the simulator and the policy run in separate processes or containers on one Linux machine, for example a simulator image with Isaac Sim or MuJoCo and a policy image with its own CUDA stack. The path after `shm://` is the absolute path of the server's Unix socket.

```python
from vuer_env import make

with make("shm:///run/vuer/sim.sock") as env:
    obs, info = env.reset(seed=100)
    result = env.step(env.action_space.sample())
```

Start the server with the registered ID and the socket path.

```sh
python -m vuer_env.transport.shm_server example/counter-v0 --socket /run/vuer/sim.sock
```

Requests and replies use the same messages as the WebSocket service. Array observations do not pass through the socket. The server writes every `Box` leaf of the observation into a memory file that it shares with the client once, when the client connects. The client maps it read-only. A 480×640 RGB image therefore needs no encoding or copy through the socket.

**Use the current frame or keep a snapshot.** For `shm://`, both `make()` and `await aio.make()` now return read-only views of the shared arrays by default (`copy=False`). This avoids a second image copy for immediate inference. Finish reading each observation before calling `step()`, `reset()` or `close()`. The next frame reuses the same memory.

Pass `copy=True` if you record demonstrations, keep a replay history, change observations in place or send frames to a background worker. Each call then returns writable arrays that remain valid after the environment closes.

```python
with make("shm:///run/vuer/sim.sock", copy=True) as env:
    first, _ = env.reset(seed=100)
    second, *_ = env.step(env.action_space.sample())

frames = [first, second]
```

To keep just one field, copy that array before advancing the simulation, for example `saved_rgb = obs["rgb"].copy()` on a task with an RGB camera. Copying the outer dictionary alone still shares its arrays. Local and WebSocket targets keep their existing behavior.

To connect two containers, mount the same host directory into both and run both as the same user. The server creates the socket with mode `0600`.

```sh
docker run --user 1000:1000 -v /run/vuer:/run/vuer sim-image \
  python -m vuer_env.transport.shm_server example/counter-v0 --socket /run/vuer/sim.sock
docker run --user 1000:1000 -v /run/vuer:/run/vuer policy-image \
  python policy.py shm:///run/vuer/sim.sock
```

The containers do not need `--ipc=host`: the memory file travels over the socket. Set `VUER_ENV_TOKEN` on both sides to require a token as well. Set `--max-clients` to allow several clients, each with its own simulation instance and buffer. A client that disconnects closes its simulation.

The shared-memory transport needs Linux. The server seals the memory file against writes from other processes on Linux 5.1 or later.

## Remote service

Pass the WebSocket endpoint instead of the local environment ID. The simulation host owns the environment and the Python client can send actions without installing the engine.

```python
import os

from vuer_env import make

with make("wss://simulation.example.com/env", token=os.environ["VUER_ENV_TOKEN"]) as env:
    obs, info = env.reset(seed=100)
    result = env.step(env.action_space.sample())
```

## Host a registered simulator

Install the provider on the simulation machine, set `VUER_ENV_TOKEN`, and start the registered service.

```sh
python -m vuer_env.transport.server example/counter-v0
```

For a Vuer Lab task bundle, install the task provider and Vuer Lab on the server. Launch the task with its downloaded bundle. Add `--socket PATH` to serve it over shared memory instead.

```sh
vuer-lab --bundle ./cartpole serve
vuer-lab --bundle ./cartpole serve --socket /run/vuer/cartpole.sock
```

Both WebSocket commands listen on `127.0.0.1:8767` by default. To listen on a network interface, pass `--host`, `--cert`, and `--key` and connect with `wss://`. Each authenticated client owns one environment. Set `--max-clients` to control how many simulation instances the host can open concurrently.

Simulator construction gets a separate startup deadline from ordinary `reset` and `step` calls. Messages support finite numeric values and string-keyed mappings. Client requests are limited to 1 MiB.

Observation arrays, such as camera images, travel as binary: each array is sent as its dtype, shape and raw bytes, and arrives as a NumPy array of the same dtype. Replies that carry them may be up to 64 MiB, which fits several 1280×720 RGB cameras per step. The server offers this when the client authenticates, and the client accepts it when it fetches the description. With an older client or server on the other side, observations are sent as nested lists within the 1 MiB limit, as before. `info`, rewards and actions are always plain data.

The server describes the observation and action spaces to the client. It owns simulation state and handles `reset`, `step`, and `close`. It accepts only registered simulation environments. An alternate engine installed on the server can use the same task ID and endpoint.
