# Environment contract

An `Env` exposes `spec`, `action_space`, `observation_space`, `reset()`, `step()`, and `close()`. `AsyncEnv` provides the same operations with awaitable lifecycle methods. The spaces describe which values the policy can send and which values to expect back.

```python
from vuer_env import make

with make("example/counter-v0") as env:
    obs, info = env.reset(seed=100)
    action = env.action_space.sample()
    obs, reward, terminated, truncated, info = env.step(action)
```

`terminated` indicates a terminal task state. `truncated` indicates an external episode limit, such as a time horizon. Call `reset()` to begin a new episode after either condition.

A local provider owns its environment resources. `close()` releases them. On a remote connection, it also closes the transport.

For multiple robots, see [Coordinate robots in one simulation](robot-clocks.md) to choose when each controller acts and which process advances the world.
