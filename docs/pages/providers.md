# Register a provider

A provider publishes a factory under a stable environment ID. An explicit registration is enough for a standalone simulation or a test:

```python
from vuer_env import Env, EnvSpec, make, register
from vuer_env.spaces import Discrete


class Counter(Env):
    spec = EnvSpec(backend="sim")
    action_space = Discrete(2)
    observation_space = Discrete(4)

    def reset(self, *, seed=None, options=None):
        self.count = 0
        return self.count, {}

    def step(self, action, *, modes=None, dt=None):
        self.count += action
        done = self.count == 3
        return self.count, float(done), done, False, {}

    def close(self):
        pass


register("example/counter-v0", Counter)
with make("example/counter-v0") as env:
    assert env.reset(seed=100) == (0, {})
    assert env.step(1) == (1, 0.0, False, False, {})
```

An installed package can register automatically by declaring a Python entry point. Make `register_envs()` register IDs without importing large engine modules, by using a `module:factory` string for each factory.

```toml
[project.entry-points."vuer_env.envs"]
example = "example_sim.registration:register_envs"
```

Two providers for the same environment contract should expose compatible action and observation spaces, fixed-step behavior, and reset and termination semantics. Third-party packages can distribute their engines separately from the Vuer Env client.
