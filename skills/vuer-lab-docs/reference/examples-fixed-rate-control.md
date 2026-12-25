# Run a controller at a fixed rate

Step a 30 Hz policy over the 250 Hz simulation and check the inner tick count.

## Complete script Both scripts passed in MuJoCo on Nov 24, 2026.

**Sync**

```python
import vuer_env
from rigs.sim.tabletop import sim_observations

ENV_ID = "fortyfive/s1-tabletop-mujoco-v0"
OBSERVATIONS = sim_observations(cameras={})

with vuer_env.make(ENV_ID, observations=OBSERVATIONS) as env:
    policy = vuer_env.FixedRate(env, rate_hz=30)
    obs, _ = policy.reset(seed=7)
    start_time = obs["time"]
    target = list(obs["joints"]["head"]["position"])
    ticks = []

    for _ in range(30):
        obs, _, terminated, truncated, info = policy.step({"head": target})
        assert not (terminated or truncated)
        ticks.append(info["ticks"])

    elapsed = obs["time"] - start_time
    print(f"First six tick counts: {ticks[:6]}")
    print(f"Total ticks: {sum(ticks)}, simulation time: {elapsed:.3f} s")
    assert ticks[:6] == [8, 8, 9, 8, 8, 9]
    assert sum(ticks) == 250
    assert abs(elapsed - 1.0) < 1e-6
```

**Async**

```python
import asyncio
from vuer_env import aio
from vuer_env import AsyncFixedRate
from rigs.sim.tabletop import sim_observations

ENV_ID = "fortyfive/s1-tabletop-mujoco-v0"
OBSERVATIONS = sim_observations(cameras={})


async def main():
    async with await aio.make(ENV_ID, observations=OBSERVATIONS) as env:
        policy = AsyncFixedRate(env, rate_hz=30)
        obs, _ = await policy.reset(seed=7)
        start_time = obs["time"]
        target = list(obs["joints"]["head"]["position"])
        ticks = []

        for _ in range(30):
            obs, _, terminated, truncated, info = await policy.step({"head": target})
            assert not (terminated or truncated)
            ticks.append(info["ticks"])

        elapsed = obs["time"] - start_time
        print(f"First six tick counts: {ticks[:6]}")
        print(f"Total ticks: {sum(ticks)}, simulation time: {elapsed:.3f} s")
        assert ticks[:6] == [8, 8, 9, 8, 8, 9]
        assert sum(ticks) == 250
        assert abs(elapsed - 1.0) < 1e-6


asyncio.run(main())
```

## Check the result

The first six calls produce 8, 8, 9, 8, 8, and 9 inner ticks. The wrapper carries the fraction of a tick to the next call. After 30 calls, it has advanced the simulation by one second.

The wrapper controls simulation time. Use a host timer only when a loop must match wall time.

[Rates and timing reference](api-timing.md)
