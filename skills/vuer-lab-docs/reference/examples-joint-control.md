# Control a robot joint

Hold the start pose, move the left arm to a goal, and return along a timed trajectory.

## Complete script Both scripts passed in MuJoCo on Nov 24, 2026.

**Sync**

```python
import vuer_env
from rigs.sim.tabletop import sim_observations

ENV_ID = "fortyfive/s1-tabletop-mujoco-v0"
OBSERVATIONS = sim_observations(cameras={})

with vuer_env.make(ENV_ID, observations=OBSERVATIONS) as env:
    part = "arm_left"
    obs, _ = env.reset(seed=7)
    start = list(obs["joints"][part]["position"])
    env.step({part: start}, dt=0.1)

    goal = start.copy()
    goal[0] += 0.10
    *_, info = env.step({part: goal}, modes={part: "joint_goal"})
    assert info["control"][part]["state"] == "done"

    mid = start.copy()
    mid[0] += 0.05
    trajectory = {"t": [0.3, 0.6], "q": [mid, start]}
    *_, info = env.step({part: trajectory}, modes={part: "joint_trajectory"})
    assert info["control"][part]["state"] == "done"

    obs, *_ = env.step({}, dt=0.4)
    measured = obs["joints"][part]["position"]
    error = max(abs(a - b) for a, b in zip(start, measured, strict=True))
    print(f"Maximum return error: {error:.4f} rad")
    assert error < 0.02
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
        part = "arm_left"
        obs, _ = await env.reset(seed=7)
        start = list(obs["joints"][part]["position"])
        await env.step({part: start}, dt=0.1)

        goal = start.copy()
        goal[0] += 0.10
        *_, info = await env.step({part: goal}, modes={part: "joint_goal"})
        assert info["control"][part]["state"] == "done"

        mid = start.copy()
        mid[0] += 0.05
        trajectory = {"t": [0.3, 0.6], "q": [mid, start]}
        *_, info = await env.step({part: trajectory}, modes={part: "joint_trajectory"})
        assert info["control"][part]["state"] == "done"

        obs, *_ = await env.step({}, dt=0.4)
        measured = obs["joints"][part]["position"]
        error = max(abs(a - b) for a, b in zip(start, measured, strict=True))
        print(f"Maximum return error: {error:.4f} rad")
        assert error < 0.02


asyncio.run(main())
```

## Check the result

The executor reports `done` for both commands. After the arm settles, the maximum return error is less than 0.02 rad.

Use `joint_goal` for a destination. Use `joint_trajectory` when each waypoint has a time. Waypoint times start at command acceptance. When a command is rejected, read `info["control"][part]["reason"]`.

[Control modes guide](guide-control-modes.md) · [Next: Run a controller at a fixed rate](examples-fixed-rate-control.md)
