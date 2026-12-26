# Build hierarchical control

A controller wrapper turns task goals into actions for the base environment. A Taku-style learned policy can run inside the controller. This example uses three rates in simulation.

<figure className="doc-figure control-stack-figure">
  <img src="/hierarchical-control.svg" width="460" height="264" alt="A 10 Hz task policy sends a head-yaw goal to a 50 Hz controller, which sends joint targets to the 250 Hz MuJoCo environment. Measured state feeds back to the controller and task policy." />
</figure>

## Set the interface at each layer

| Layer | Receives | Returns or sends |
| --- | --- | --- |
| Task loop | Observation | One head-yaw goal in radians |
| Controller wrapper | Goal and measured state | Two head joint positions in radians |
| Base environment | Joint positions | Measured state after a simulation tick |

`FixedRate` holds each task goal for 0.1 s. `control` runs on each simulator tick. The wrapper runs policy inference every fifth tick to get a 50 Hz policy rate.

## Run the controller stack

The example runs on a simulated Astribot S1. It uses a deterministic stand-in for the learned policy that returns the requested yaw. Both scripts passed in MuJoCo on Nov 24, 2026.

**Sync**

```python
from rigs.sim.tabletop import sim_observations
from vuer_env import FixedRate, make
from vuer_env.controller import ControllerEnv
from vuer_env.spaces import Dict, TensorSpace

class HeadPolicy:
    """Use a small stand-in for a learned low-level policy."""

    @property
    def action_space(self):
        return Dict({"goal": TensorSpace((1,))})

    def on_reset(self, observation, info):
        self.policy_calls = 0
        self.physics_ticks = 0

    def predict(self, command, observation):
        # A learned policy would use both the goal and the observation.
        return float(command["goal"][0])

    def control(self, command, observation):
        if self.physics_ticks % self.inner_steps == 0:
            self.target = self.predict(command, observation)
            self.policy_calls += 1
        self.physics_ticks += 1
        yaw, pitch = observation["joints"]["head"]["position"]
        delta = max(-0.0002, min(0.0002, self.target - yaw))
        return {"head": [yaw + delta, pitch]}


class PolicyEnv(HeadPolicy, ControllerEnv):
    pass


base = make(
    "fortyfive/s1-tabletop-mujoco-v0",
    observations=sim_observations(cameras={}),
)
controller = PolicyEnv(env=base, rate_hz=50)
with FixedRate(controller, rate_hz=10) as env:
    observation, _ = env.reset(seed=7)
    start = observation["time"]
    target = observation["joints"]["head"]["position"][0] + 0.01
    observation, _, _, _, info = env.step({"goal": [target]})

    assert env.env is controller and env.unwrapped is base.unwrapped
    assert controller.policy_calls == 5
    assert controller.physics_ticks == 25
    assert abs(observation["time"] - start - 0.1) < 1e-6
    print(f"Policy calls: {controller.policy_calls}")
    print(f"Simulated time: {observation['time'] - start:.3f} s")
```

**Async**

```python
import asyncio

from rigs.sim.tabletop import sim_observations
from vuer_env import AsyncFixedRate, aio
from vuer_env.controller import AsyncControllerEnv
from vuer_env.spaces import Dict, TensorSpace

class HeadPolicy:
    """Use a small stand-in for a learned low-level policy."""

    @property
    def action_space(self):
        return Dict({"goal": TensorSpace((1,))})

    def on_reset(self, observation, info):
        self.policy_calls = 0
        self.physics_ticks = 0

    def predict(self, command, observation):
        # A learned policy would use both the goal and the observation.
        return float(command["goal"][0])

    def control(self, command, observation):
        if self.physics_ticks % self.inner_steps == 0:
            self.target = self.predict(command, observation)
            self.policy_calls += 1
        self.physics_ticks += 1
        yaw, pitch = observation["joints"]["head"]["position"]
        delta = max(-0.0002, min(0.0002, self.target - yaw))
        return {"head": [yaw + delta, pitch]}


class PolicyEnv(HeadPolicy, AsyncControllerEnv):
    pass


async def main():
    base = await aio.make(
        "fortyfive/s1-tabletop-mujoco-v0",
        observations=sim_observations(cameras={}),
    )
    controller = PolicyEnv(env=base, rate_hz=50)
    async with AsyncFixedRate(controller, rate_hz=10) as env:
        observation, _ = await env.reset(seed=7)
        start = observation["time"]
        target = observation["joints"]["head"]["position"][0] + 0.01
        observation, _, _, _, info = await env.step({"goal": [target]})

        assert env.env is controller and env.unwrapped is base.unwrapped
        assert controller.policy_calls == 5
        assert controller.physics_ticks == 25
        assert abs(observation["time"] - start - 0.1) < 1e-6
        print(f"Policy calls: {controller.policy_calls}")
        print(f"Simulated time: {observation['time'] - start:.3f} s")


asyncio.run(main())
```

## Check the result

One task step runs the policy five times and advances 0.100 s of simulation time. The policy can inspect the goal and measured state in `predict`. To use a learned policy, call inference there and pass its output to `control` in the units expected by the base environment.

Use `.env` to inspect the next layer or `.unwrapped` to inspect the base environment.

[Controller reference](api-controllers.md) · [Hierarchy and timing design](guide-hierarchical-environments.md)
