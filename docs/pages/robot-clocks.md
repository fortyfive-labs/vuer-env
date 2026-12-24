# Coordinate robots in one simulation

Two robots need a shared timeline when either can change what the other sees. Two YAM arms handing off a cube share its position and contacts. One host advances their world. The arms can still take turns or choose targets at different rates.

| What are you running? | Who calls `env.step()`? |
| --- | --- |
| Two independent lift trials | Each worker steps its own environment as soon as its policy is ready. |
| One policy for both arms | One host submits the pair of commands in a single step. |
| Two policies in one world | One host combines the targets and steps once per world cycle. |

## One policy for both arms

For a task with `left` and `right` action channels, a bimanual policy sees both arms before either moves. It returns one action that matches the task's [action space](environment.md).

```python
obs, _ = env.reset(seed=42)
targets = bimanual(obs)
obs, reward, terminated, truncated, info = env.step(targets)
```

A step advances one control interval. If your simulator runs at 100 Hz, that interval is 10 ms of simulated time. A 1 kHz physics solver can take ten substeps during the interval. How long a policy takes to reply is a separate measurement in wall time.

## Two policies at different rates

Count world cycles from zero after reset. A policy's **period** tells you how many cycles pass between decisions. Its **phase** sets the first cycle. Both are integers. The phase must be at least zero and smaller than the period.

| Policy at 100 Hz world rate | Period | Phase | Decision cycles |
| --- | --- | --- | --- |
| Left at 50 Hz | 2 | 0 | 0, 2, 4, 6, 8 |
| Right at 25 Hz | 4 | 1 | 1, 5, 9 |

To give the arms equal rates and stagger their decisions by 10 ms, set the right period to 2 and keep its phase at 1. To request both commands together every fourth cycle, use period 4 and phase 0 on the right.

The following example uses a blocking simulation and two async policies. Supply absolute position targets for the known reset pose in `initial`. The host holds each target until the next decision. A relative command could move an arm again each time you repeat it.

```python
import asyncio
from copy import deepcopy

async def run_six_cycles(env, policies, initial, timeout_s):
    schedule = {"left": (2, 0), "right": (4, 1)}
    obs, _ = env.reset(seed=42)
    targets = deepcopy(initial)
    for cycle in range(6):
        due = [arm for arm, (period, phase) in schedule.items()
               if cycle % period == phase]
        if due:
            calls = [asyncio.ensure_future(policies[arm](deepcopy(obs[arm]))) for arm in due]
            try:
                replies = await asyncio.wait_for(asyncio.gather(*calls), timeout_s)
            finally:
                for call in calls:
                    call.cancel()  # If one policy fails, stop the other.
                await asyncio.gather(*calls, return_exceptions=True)
            targets.update(zip(due, deepcopy(replies)))
        if not env.action_space.contains(targets):
            raise ValueError("Invalid joint action")
        obs, _, ended, truncated, _ = env.step(deepcopy(targets))
        if ended or truncated:
            break
```

Each column below represents one call to `step`. At cycle 1, the right arm sees the result of cycle 0. At cycle 3, neither policy runs. Physics still advances.

| World cycle | 0 | 1 | 2 | 3 | 4 | 5 |
| --- | --- | --- | --- | --- | --- | --- |
| Left target | L0 | L0 | L2 | L2 | L4 | L4 |
| Right target | Initial | R1 | R1 | R1 | R1 | R5 |

When both policies are due, give them observations from the same pre-step state. If a required reply times out, the example raises before stepping. End the trial and discard late replies. Set the deadline for your own workload. This loop assumes a simulator that can pause and policies that yield to the event loop.

## Independent controllers in a shared world

A mobile base and an arm can publish targets on their own clocks. A host can sample the newest eligible target for each channel at a fixed world boundary without waiting for both publishers.

To use this pattern, define the initial target, the first cycle a command can apply, and how old its source observation can be. Reject out-of-order commands and replies from a previous episode. If a target expires, use a configured fallback or stop before the next step. A handoff that needs a simultaneous release and grasp should require both fresh commands at the same boundary.

Vuer Lab's [`ScheduledWorld`](https://github.com/fortyfive-labs/vuer-env/tree/main/packages/vuer-lab#schedule-independent-robots-in-one-simulation) implements this pattern for absolute position targets. It accepts each reply only in the cycle that requested it and supports fallbacks and synchronized commands.

These are simulation loop patterns. The host is responsible for scheduling, expiry and logging. A [remote connection](simulation.md) carries the joint action in the same way as a local call.
