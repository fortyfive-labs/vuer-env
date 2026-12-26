# Wrap an environment

A wrapper takes an environment as `env` and exposes the same `reset`, `step`, and `close` methods. The outermost wrapper defines the action and observation spaces that the policy sees.

| Wrapper | Use it to |
| --- | --- |
| `FixedRate` | Run a policy at a lower rate than the simulator or robot. |
| `DeltaJointAction` | Send joint changes in radians as actions. |
| `ControllerEnv` | Turn a high-level command into actions for the environment below. |

## Combine rate and action wrappers

This example adds 0.001 rad to the simulated head target. The policy steps at 50 Hz of simulation time. The rate wrapper gives each action five simulation ticks. Both scripts passed in MuJoCo on Nov 24, 2026.

**Sync**

```python
from rigs.sim.tabletop import sim_observations
from vuer_env import FixedRate, make
from vuer_env.wrappers import DeltaJointAction

base = make(
    "fortyfive/s1-tabletop-mujoco-v0",
    observations=sim_observations(cameras={}),
)
with DeltaJointAction(FixedRate(base, 50), parts=["head"]) as env:
    env.reset(seed=7)
    observation, _, _, _, info = env.step({"head": [0.001, 0.0]})
    assert info["ticks"] == 5
    assert env.env.env is base
    assert env.unwrapped is base.unwrapped
    print(observation["joints"]["head"]["position"])
```

**Async**

```python
import asyncio

from rigs.sim.tabletop import sim_observations
from vuer_env import AsyncFixedRate, aio
from vuer_env.wrappers import AsyncDeltaJointAction


async def main():
    base = await aio.make(
        "fortyfive/s1-tabletop-mujoco-v0",
        observations=sim_observations(cameras={}),
    )
    async with AsyncDeltaJointAction(AsyncFixedRate(base, 50), parts=["head"]) as env:
        await env.reset(seed=7)
        observation, _, _, _, info = await env.step({"head": [0.001, 0.0]})
        assert info["ticks"] == 5
        assert env.env.env is base
        assert env.unwrapped is base.unwrapped
        print(observation["joints"]["head"]["position"])


asyncio.run(main())
```

## Inspect the stack

- `env.env` gives the environment immediately below the current wrapper.
- `env.unwrapped` gives the base environment through all wrappers.
- Closing the outer wrapper closes the stack.

An async adapter can expose a sync base through `.unwrapped`. Run the policy with the outer async environment.

[Next: Build hierarchical control](guide-build-hierarchical-control.md) · [Wrapper reference](api-wrappers.md)
