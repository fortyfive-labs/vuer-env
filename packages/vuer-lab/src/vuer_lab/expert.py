"""A scripted expert and a recorded action source for the same CPU environment."""

import json
from pathlib import Path
from random import Random

from vuer_env import Env, EnvSpec
from vuer_env.spaces import Discrete


class LineWalk(Env):
    """Start on either side of the center and reach it within eight moves."""

    spec = EnvSpec(backend="sim", connection="direct", rate_hz=1)
    observation_space = Discrete(9)
    action_space = Discrete(2)  # left, right
    goal = 4
    horizon = 8

    def reset(self, *, seed=None, options=None):
        self.position = Random(seed).choice((0, 1, 7, 8))
        self.remaining = self.horizon
        return self.position, {}

    def step(self, action, *, modes=None, dt=None):
        if not self.action_space.contains(action):
            raise ValueError("action must be 0 (left) or 1 (right)")
        self.position = max(0, min(8, self.position + (1 if action else -1)))
        self.remaining -= 1
        done = self.position == self.goal
        return self.position, float(done), done, not done and self.remaining == 0, {}

    def close(self):
        pass


def scripted_policy(position):
    return int(position < LineWalk.goal)


def _run(seed, policy):
    if type(seed) is not int or seed < 0:
        raise ValueError("seed must be a nonnegative integer")
    with LineWalk() as env:
        state, _ = env.reset(seed=seed)
        steps = []
        episode = {
            "format": "line-walk-v1",
            "seed": seed,
            "initial_state": state,
            "steps": steps,
        }
        while True:
            action = policy(state)
            state, reward, terminated, truncated, _ = env.step(action)
            steps.append(
                {
                    "action": action,
                    "state": state,
                    "reward": reward,
                    "terminated": terminated,
                    "truncated": truncated,
                }
            )
            if terminated or truncated:
                return episode


def script(path, *, seed=7):
    """Run the scripted policy and write a readable demonstration."""
    episode = _run(seed, scripted_policy)
    Path(path).write_text(json.dumps(episode, indent=2) + "\n", encoding="utf-8")
    return episode


def replay(path):
    """Step a fresh environment with recorded actions and verify every transition."""
    data = json.loads(Path(path).read_text(encoding="utf-8"))
    if (
        not isinstance(data, dict)
        or data.get("format") != "line-walk-v1"
        or type(data.get("initial_state")) is not int
    ):
        raise ValueError("expected a line-walk-v1 demonstration with initial_state")
    steps = data.get("steps")
    if not isinstance(steps, list) or not 1 <= len(steps) <= LineWalk.horizon:
        raise ValueError("expected 1 to 8 steps")
    fields = {
        "action": int,
        "state": int,
        "reward": float,
        "terminated": bool,
        "truncated": bool,
    }
    for i, row in enumerate(steps, 1):
        if not isinstance(row, dict) or not row:
            raise ValueError(f"expected an object at step {i}")
        for key, kind in fields.items():
            if type(row.get(key)) is not kind:
                raise ValueError(f"invalid {key} at step {i}")
        if not LineWalk.action_space.contains(row["action"]):
            raise ValueError(f"invalid action at step {i}")

    actions = iter(steps)

    def recorded_policy(state):
        row = next(actions, None)
        if row is None:
            raise ValueError("actions ended before episode completion")
        return row["action"]

    actual = _run(data.get("seed"), recorded_policy)
    if actual["initial_state"] != data["initial_state"]:
        raise ValueError("initial state mismatch")
    if len(actual["steps"]) != len(steps):
        raise ValueError("extra actions after episode completion")
    for i, (observed, expected) in enumerate(zip(actual["steps"], steps), 1):
        for key in fields:
            if observed[key] != expected[key]:
                raise ValueError(f"{key} mismatch at step {i}")
    return actual
