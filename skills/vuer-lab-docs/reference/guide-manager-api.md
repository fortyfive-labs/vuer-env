# Manager API primer

A managed environment calls **terms** at defined moments in a task. A term is a named function and its configuration. A **manager** runs terms of one kind and combines their results. The environment decides when a manager runs, and the simulator advances physics.

This primer illustrates the proposed Vuer manager layer. The example runs with the Python standard library and defines its own small manager. For the public environment contract and scene build path, see [Environment architecture](guide-environment-architecture.md). See [Classes and signatures](guide-manager-api-signatures.md) for a quick reference.

## Follow one step

1. The action hook turns the policy output into a bounded position increment.
2. The toy runtime applies the increment and produces the next state.
3. The reward manager runs each named term against that transition. The task returns the new observation, total reward, and termination flag.
4. A real managed batch can reset slots that end. It captures their terminal observation before replacing it with the initial observation of the next episode.

## Run a reward manager with two terms

Save this as `reach.py` and run `python reach.py`. The toy runtime moves a point along one axis. The manager combines progress toward a goal with a penalty for large actions.

```python
from collections.abc import Callable
from dataclasses import dataclass
from math import isclose


@dataclass(frozen=True)
class Transition:
    position: float
    next_position: float
    action: float
    goal: float


@dataclass(frozen=True)
class RewardTerm:
    measure: Callable[[Transition], float]
    weight: float


class RewardManager:
    def __init__(self, terms: dict[str, RewardTerm]):
        self.terms = terms

    def compute(self, transition: Transition) -> tuple[float, dict[str, float]]:
        contributions = {
            name: term.weight * term.measure(transition)
            for name, term in self.terms.items()
        }
        return sum(contributions.values()), contributions


def progress(t: Transition) -> float:
    return abs(t.goal - t.position) - abs(t.goal - t.next_position)


def action_cost(t: Transition) -> float:
    return t.action**2


rewards = RewardManager({
    "progress": RewardTerm(measure=progress, weight=1.0),
    "action_cost": RewardTerm(measure=action_cost, weight=-0.1),
})


def step(position: float, policy_action: float, goal: float):
    action = max(-0.25, min(0.25, policy_action))
    next_position = position + action
    transition = Transition(position, next_position, action, goal)
    reward, contributions = rewards.compute(transition)
    observation = {"position": next_position, "goal": goal}
    terminated = abs(goal - next_position) < 0.01
    return observation, reward, terminated, False, {"reward_terms": contributions}


obs, reward, terminated, truncated, info = step(0.875, 0.125, 1.0)
assert obs["position"] == 1.0
assert terminated and not truncated
assert isclose(info["reward_terms"]["progress"], 0.125)
assert isclose(reward, 0.1234375)
```

The terms can be exchanged or reweighted without changing the physics or the caller's `step` loop. The per-term values in `info` explain the total. In a simulator, `Transition` would come from the runtime, and terms would declare which state they require.

## See it in a training task

The S1 servo uses mjlab's implemented managers. Its task config names an action term for joint targets, observation terms for joint and end-effector state, target commands, reset events, and rewards. The same distinctions apply even though the training batch uses Torch and runs multiple physics ticks per action. [S1 training task walkthrough](composition-mjlab.md#run-a-training-step-in-mjlab)

The factory is where the caller chooses between a plain environment, a managed task, and an adapted framework environment. The policy still uses the [Vuer environment interface](api-interface.md) or [vector interface](api-vector.md).
