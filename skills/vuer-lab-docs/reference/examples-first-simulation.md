# Run a first simulation

Open a tabletop environment and advance it by one second. This tutorial uses the Astribot S1 in MuJoCo.

Run `uv sync --locked` at the repository root. Save either script as `first_simulation.py`. Run `uv run python first_simulation.py`.

## Complete script Both scripts passed in MuJoCo on Nov 24, 2026.

**Sync**

```python
import vuer_env
from rigs.sim.tabletop import sim_observations

ENV_ID = "fortyfive/s1-tabletop-mujoco-v0"
OBSERVATIONS = sim_observations(cameras={})

with vuer_env.make(ENV_ID, observations=OBSERVATIONS) as env:
    obs, _ = env.reset(seed=7)
    start_time = obs["time"]
    obs, _, terminated, truncated, info = env.step({}, dt=1.0)
    elapsed = obs["time"] - start_time

    print(f"Physics rate: {env.spec.rate_hz:g} Hz")
    print(f"Elapsed simulation time: {elapsed:.3f} s")
    print(f"Ticks: {info['ticks']}")
    print(f"Left arm position: {obs['joints']['arm_left']['position']}")

    assert info["ticks"] == 250
    assert abs(elapsed - 1.0) < 1e-6
    assert not (terminated or truncated)
```

**Async**

```python
import asyncio
from vuer_env import aio
from rigs.sim.tabletop import sim_observations

ENV_ID = "fortyfive/s1-tabletop-mujoco-v0"
OBSERVATIONS = sim_observations(cameras={})


async def main():
    async with await aio.make(ENV_ID, observations=OBSERVATIONS) as env:
        obs, _ = await env.reset(seed=7)
        start_time = obs["time"]
        obs, _, terminated, truncated, info = await env.step({}, dt=1.0)
        elapsed = obs["time"] - start_time

        print(f"Physics rate: {env.spec.rate_hz:g} Hz")
        print(f"Elapsed simulation time: {elapsed:.3f} s")
        print(f"Ticks: {info['ticks']}")
        print(f"Left arm position: {obs['joints']['arm_left']['position']}")

        assert info["ticks"] == 250
        assert abs(elapsed - 1.0) < 1e-6
        assert not (terminated or truncated)


asyncio.run(main())
```

## Check the result

The script prints 250 ticks and 1.000 s of elapsed simulation time. An empty action holds the current targets. The left arm has seven joint positions in radians.

The seed controls the reset distribution. The context manager closes the environment when the script exits.

[Next: Wrap an environment](guide-wrap-an-environment.md) · [Joint control tutorial](examples-joint-control.md)
