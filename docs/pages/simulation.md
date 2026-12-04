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

The Python service that exposes your simulator must implement the Vuer Env WebSocket protocol. Use `wss://` when connecting over a network. Keep the connection token in the process environment or your deployment's secret store.
