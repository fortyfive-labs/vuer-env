"""Evaluate a policy on complete episodes, one per held-out reset seed."""

from collections.abc import Callable, Mapping, Sequence
from math import isfinite
from pathlib import Path

import numpy as np
import torch

from .config import DEFAULT_EPISODE_STEPS, check_seeds
from .policy import action_to_env, observation_groups
from .training import load_policy, open_env

# The Env API has no success field. A task reports its verdict as a boolean under
# this key in the info of the step that ends the episode.
SUCCESS_KEY = "success"


def episode_success(info: Mapping) -> bool | None:
    """Read the task's verdict; ``None`` means the task did not report one."""
    value = info.get(SUCCESS_KEY)
    if value is None:
        return None
    if isinstance(value, np.ndarray) and value.ndim == 0:
        value = value.item()  # transports deliver a zero-dimensional array this way
    if not isinstance(value, (bool, np.bool_)):
        raise TypeError(
            f"info[{SUCCESS_KEY!r}] must be a boolean or None, not {value!r}"
        )
    return bool(value)


def _verdict(env, info) -> bool | None:
    """Prefer the host's private verdict, which a ``TaskHost`` keeps out of ``info``."""
    verified = getattr(getattr(env, "unwrapped", env), "last_verified", None)
    return verified if isinstance(verified, bool) else episode_success(info)


def run_seed(env, act: Callable, seed: int, max_steps: int) -> dict:
    """Run one episode until it terminates, truncates, or uses ``max_steps``."""
    observation, _ = env.reset(seed=seed)
    total, length, terminated, truncated = 0.0, 0, False, False
    while length < max_steps and not (terminated or truncated):
        observation, reward, terminated, truncated, info = env.step(act(observation))
        total += float(reward)
        length += 1
    if not isfinite(total):
        raise ValueError(f"The episode for seed {seed} has a non-finite return")
    ended = bool(terminated or truncated)
    return {
        "seed": seed,
        "return": total,
        "length": length,
        "terminated": bool(terminated),
        "truncated": bool(truncated),
        "step_capped": not ended,
        "success": _verdict(env, info) if ended else None,
    }


def summarize(results: Sequence[dict]) -> dict:
    """Aggregate episode records; the success rate covers known verdicts only."""
    returns = [item["return"] for item in results]
    known = [item["success"] for item in results if item["success"] is not None]
    return {
        "episodes": len(results),
        "return_mean": float(np.mean(returns)),
        "return_std": float(np.std(returns)),
        "return_min": min(returns),
        "return_max": max(returns),
        "length_mean": float(np.mean([item["length"] for item in results])),
        "terminated": sum(item["terminated"] for item in results),
        "truncated": sum(item["truncated"] for item in results),
        "step_capped": sum(item["step_capped"] for item in results),
        "success_known": len(known),
        "success_rate": sum(known) / len(known) if known else None,
    }


def evaluate_episodes(
    env, act: Callable, seeds: Sequence[int], *, max_steps: int = DEFAULT_EPISODE_STEPS
) -> dict:
    """Run ``act(observation)`` for one episode per seed and report every episode."""
    seeds = check_seeds("seeds", seeds)
    if not seeds:
        raise ValueError("Specify at least one evaluation seed")
    if type(max_steps) is not int or max_steps < 1:
        raise ValueError("The episode step cap must be a positive integer")
    results = [run_seed(env, act, seed, max_steps) for seed in seeds]
    return {
        "seeds": list(seeds),
        "max_episode_steps": max_steps,
        "summary": summarize(results),
        "results": results,
    }


def evaluate_checkpoint(
    target: str,
    checkpoint: Path,
    seeds: Sequence[int],
    *,
    max_steps: int = DEFAULT_EPISODE_STEPS,
) -> dict:
    """Evaluate the deterministic actions of a saved policy on ``target``."""
    with open_env(target) as env:
        policy = load_policy(env, checkpoint, target)
        action_space, observation_space = env.action_space, env.observation_space

        @torch.inference_mode()
        def act(observation):
            actor, critic = observation_groups(observation_space, observation)
            actor, _ = policy.observations(
                torch.from_numpy(actor), torch.from_numpy(critic)
            )
            action = policy.distribution(actor).mode.cpu().numpy()
            return action_to_env(action_space, action)

        return evaluate_episodes(env, act, seeds, max_steps=max_steps)
