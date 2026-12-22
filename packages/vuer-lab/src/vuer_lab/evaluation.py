"""Evaluate trusted async policies against one synchronous environment."""

import asyncio
import math
from collections.abc import Mapping
from dataclasses import dataclass


@dataclass(frozen=True)
class EpisodeSummary:
    steps: int
    terminated: bool
    truncated: bool


async def _call(policy, observation, space):
    action = await policy(observation)
    if not space.contains(action):
        raise ValueError("Action outside the channel action space")
    return action


async def _joint_action(policies, observation, channels):
    if (
        not isinstance(observation, Mapping)
        or not policies.keys() <= observation.keys()
    ):
        raise ValueError("Expected an observation for each policy channel")
    tasks = {
        key: asyncio.create_task(_call(policy, observation[key], channels[key]))
        for key, policy in policies.items()
    }
    try:
        results = await asyncio.gather(*tasks.values())
        return dict(zip(tasks, results, strict=True))
    finally:
        # gather propagates a failing policy before its peers have finished.
        for task in tasks.values():
            if not task.done():
                task.cancel()
        await asyncio.gather(*tasks.values(), return_exceptions=True)


async def run_episode(
    env, *, policy=None, policies=None, seed=None, timeout_s=None
) -> EpisodeSummary:
    """Run until termination or truncation, stepping once per complete action.

    Supply one async policy for the whole observation or one per action channel.
    The timeout covers each joint decision. Reset and step are synchronous.
    Policies share this process and must cooperate with cancellation. The caller
    owns the environment and chooses which observations to expose.
    """
    if (policy is None) == (policies is None):
        raise ValueError("Supply exactly one of policy or policies")
    if timeout_s is not None and (not math.isfinite(timeout_s) or timeout_s <= 0):
        raise ValueError("timeout_s must be positive and finite")
    space = env.action_space
    channels = getattr(space, "spaces", None)
    keyed = isinstance(channels, Mapping)
    if policies is not None:
        if not isinstance(policies, Mapping) or not policies:
            raise ValueError("Expected a nonempty mapping of policies")
        policies = dict(policies)
        if not keyed or policies.keys() != channels.keys():
            raise ValueError("Policy channels must match the Dict action space")

    loop = asyncio.get_running_loop()
    obs, _ = env.reset(seed=seed)
    steps = 0
    while True:
        deadline = None if timeout_s is None else loop.time() + timeout_s
        async with asyncio.timeout_at(deadline):
            if policies is None:
                action = await policy(obs)
                # An async policy can return without yielding. Let pending
                # cancellation reach the runner before stepping the simulator.
                await asyncio.sleep(0)
            else:
                action = await _joint_action(policies, obs, channels)

        if keyed and (
            not isinstance(action, Mapping) or action.keys() != channels.keys()
        ):
            raise ValueError("Action channels must match the Dict action space")
        if not space.contains(action):
            raise ValueError("Action outside the environment action space")
        # A policy can block the loop long enough to delay the timeout callback.
        if deadline is not None and loop.time() >= deadline:
            raise TimeoutError("Policy missed the decision deadline")
        obs, _, terminated, truncated, _ = env.step(action)
        steps += 1
        if terminated or truncated:
            return EpisodeSummary(steps, bool(terminated), bool(truncated))
