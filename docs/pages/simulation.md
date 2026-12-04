# Run locally or remotely

## Local provider

Install the provider in the same Python environment as `vuer-env`. Pass its registered ID to `vuer_env.make()` or `vuer_env.aio.make()`. A provider can load simulation assets and configure its physics when the environment is constructed.

```python
from vuer_env import make

env = make("example/counter-v0")
```

See [Register a provider](providers.md) for a complete local example.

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

For a Vuer Lab task bundle, install the task provider and Vuer Lab on the server. Launch the task with its downloaded bundle.

```sh
vuer-lab --bundle ./cartpole serve
```

Both commands listen on `127.0.0.1:8767` by default. To listen on a network interface, pass `--host`, `--cert`, and `--key` and connect with `wss://`. Each authenticated client owns one environment. Set `--max-clients` to control how many simulation instances the host can open concurrently.

Simulator construction gets a separate startup deadline from ordinary `reset` and `step` calls. WebSocket messages are limited to 1 MiB and support finite numeric observations and string-keyed mappings.

The server describes the observation and action spaces to the client. It owns simulation state and handles `reset`, `step`, and `close`. It accepts only registered simulation environments. An alternate engine installed on the server can use the same task ID and endpoint.
