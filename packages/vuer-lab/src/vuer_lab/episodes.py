"""Evaluate a policy on complete episodes, one per held-out reset seed."""

from collections.abc import Callable, Mapping, Sequence
from contextlib import nullcontext
from math import isfinite
from pathlib import Path

import numpy as np
import torch
from vuer_env.spaces import from_wire

from .agents import policy_for, solutions
from .config import DEFAULT_EPISODE_STEPS, check_seeds
from .policy import action_to_env, observation_groups, policy_observation
from .policy_process import PolicyError, PolicyProcess
from .training import load_policy, open_env

# The Env API has no success field. A task reports its verdict as a boolean under
# this key in the info of the step that ends the episode.
SUCCESS_KEY = "success"
SUCCESS = {"passed": True, "failed": False}  # any other verdict counts as unknown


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


def _decide_apart(env, policy: PolicyProcess, observation):
    """Show the policy only what it may see, and check what it answers."""
    space = env.action_space
    action = policy(policy_observation(env.observation_space, observation))
    action = from_wire(action, space)
    if not space.contains(action):
        raise PolicyError("The policy's action is outside the action space")
    return action


def run_seed(env, act: Callable, seed: int, max_steps: int) -> dict:
    """Run one episode until it terminates, truncates, or uses ``max_steps``.

    A policy file, an agent or a ``PolicyProcess`` starts anew after the reset. If it
    fails, the episode counts as failed and has an ``error``.
    """
    apart = isinstance(act, (str, Path, PolicyProcess))
    observation, _ = env.reset(seed=seed)
    if apart:
        act = policy_for(env, act)
    total, length, terminated, truncated, error = 0.0, 0, False, False, None
    try:
        with act if apart else nullcontext():
            while length < max_steps and not (terminated or truncated):
                action = (
                    _decide_apart(env, act, observation) if apart else act(observation)
                )
                observation, reward, terminated, truncated, info = env.step(action)
                total += float(reward)
                length += 1
    except PolicyError as failure:
        error = str(failure)
    if not isfinite(total):
        raise ValueError(f"The episode for seed {seed} has a non-finite return")
    ended = bool(terminated or truncated)
    result = {
        "seed": seed,
        "return": total,
        "length": length,
        "terminated": bool(terminated),
        "truncated": bool(truncated),
        "step_capped": not ended and error is None,
        "success": _verdict(env, info) if ended else None,
    }
    if error is not None:
        result |= {"success": False, "error": error}
    if scoring := getattr(getattr(env, "unwrapped", env), "scoring", None):
        # Whatever ended the episode, it is over now, and the ledger tells the rest.
        verdict, reason = scoring.judge(error)
        result["success"] = SUCCESS.get(verdict)
        result |= {
            "verdict": verdict,
            "reason": reason,
            "results": scoring.ledger.results,
        }
    return result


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
    env,
    act: Callable | str | Path,
    seeds: Sequence[int],
    *,
    max_steps: int = DEFAULT_EPISODE_STEPS,
) -> dict:
    """Run ``act(observation)`` for one episode per seed and report every episode.

    Pass a policy file, ``"nop"``, ``"oracle"`` or a ``PolicyProcess`` as ``act`` to
    keep the policy apart from the environment. It then sees only the ``actor`` (or
    ``policy``) group of the observation.
    """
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


def check_task(
    env,
    seeds: Sequence[int],
    *,
    inputs: Mapping | None = None,
    max_steps: int = DEFAULT_EPISODE_STEPS,
) -> dict:
    """Check that doing nothing fails the task, and count the starts each solution passes.

    ``problems`` lists what the author must fix. A solution that fails some starts, or
    all of them, is not a problem. ``inputs`` are what the solutions are built from.
    """
    nop = evaluate_episodes(env, "nop", seeds, max_steps=max_steps)
    passed = [item["seed"] for item in nop["results"] if item["success"]]
    unfair = [i for i in nop["results"] if i.get("verdict") == "not_evaluated"]
    unknown = [
        item["seed"]
        for item in nop["results"]
        if item["step_capped"] or (item["success"] is None and item not in unfair)
    ]
    broken = [item for item in nop["results"] if "error" in item]
    problems = []
    if passed:
        problems.append(
            f"The verifier accepts doing nothing: nop passed on seeds {passed}"
        )
    if unknown:
        problems.append(f"The task gave no verdict for nop on seeds {unknown}")
    if len(unfair) == len(nop["results"]):
        problems.append(f"No start is a fair one: {unfair[0]['reason']}")
    if broken:
        problems.append(f"nop could not run: {broken[0]['error']}")
    agents = {"nop": nop}
    for name in solutions(env):
        agent = "oracle" if name == "policy" else f"oracle:{name}"
        policy = PolicyProcess(agent, inputs=inputs)
        agents[agent] = evaluate_episodes(env, policy, seeds, max_steps=max_steps)
    return {"problems": problems, "agents": agents}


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
