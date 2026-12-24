"""Teach one network both YAM tasks from expert demonstrations, then switch between them."""

import argparse
import json
from concurrent.futures import ProcessPoolExecutor
from dataclasses import replace
from functools import partial
from multiprocessing import get_context
from pathlib import Path

import numpy as np
import torch
from switch_tasks import lift_commands, make_host, place_commands
from vuer_env import registry
from vuer_env.spaces import Box
from yam import HORIZON

from vuer_lab.config import configured
from vuer_lab.envs import ObservationTermCfg
from vuer_lab.episodes import evaluate_checkpoint
from vuer_lab.policy import ActorCritic, action_to_env, observation_groups
from vuer_lab.training import load_policy, save_policy

TASKS = ("cube_lift", "pick_place")
FIRST_TRAINING_SEED = 1000


def see_task(robot):
    """Add what the policy needs beyond joint positions. All of it is simulator state."""
    actor = {
        **robot.observations["actor"],
        "cube": ObservationTermCfg(
            lambda env: env.scene.entities["cube"].position_m.copy(),
            Box(-np.inf, np.inf, (3,)),
        ),
        "task": ObservationTermCfg(
            lambda env: np.array([env.task_id == task for task in TASKS], float),
            Box(0, 1, (len(TASKS),)),
        ),
        "progress": ObservationTermCfg(
            lambda env: np.array([env.step_count / HORIZON]), Box(0, 1, (1,))
        ),
    }
    return replace(robot, observations={"actor": actor})


def host_for(root, task):
    host = make_host(root, adapt=see_task)
    host.select_task({"task": task})
    return host


def expert(host):
    if host.task_id == "pick_place":
        return place_commands(host)
    return lift_commands(host, hold_ticks=HORIZON - 225)[:HORIZON]


def decide(host, policy, observation):
    state = torch.from_numpy(
        observation_groups(host.observation_space, observation)[0]
    )
    inputs, _ = policy.observations(state, state)
    return action_to_env(host.action_space, policy.actor(inputs).numpy())


@torch.inference_mode()
def collect(root, checkpoint, seed):
    """Label every visited state with the expert's target for that moment.

    The expert drives the arm if there is no checkpoint. Otherwise the policy does.
    """
    torch.set_num_threads(1)
    with host_for(root, TASKS[seed % len(TASKS)]) as host:
        policy = load_policy(host, checkpoint, "yam") if checkpoint else None
        observation, _ = host.reset(seed=seed)
        states, targets = [], expert(host).astype(np.float32)
        for target in targets:
            states.append(observation_groups(host.observation_space, observation)[0])
            action = target if policy is None else decide(host, policy, observation)
            observation, *_ = host.step(action_to_env(host.action_space, action))
        return np.stack(states), targets, host.last_verified


def fit(policy, states, targets, steps):
    inputs, _ = policy.observations(states, states)
    # Balance the joints, because the finger moves only centimetres. The lower
    # bound keeps a joint that the expert hardly moves from dominating.
    spread = targets.std(dim=0).clamp_min(0.01)
    optimizer = torch.optim.Adam(policy.actor.parameters(), lr=1e-3)
    schedule = torch.optim.lr_scheduler.CosineAnnealingLR(optimizer, steps)
    for _ in range(steps):
        batch = torch.randint(len(inputs), (2048,))
        error = (policy.actor(inputs[batch]) - targets[batch]) / spread
        loss = error.square().mean()
        optimizer.zero_grad()
        loss.backward()
        optimizer.step()
        schedule.step()
    return loss.item()


def train(root, output, *, rounds, episodes, steps, seed=0):
    """Clone the expert, then correct the policy where its own actions lead (DAgger)."""
    torch.manual_seed(seed)
    cfg = configured({"target": "yam", "hidden_dims": [256, 256, 256]})
    with host_for(root, TASKS[0]) as host:
        observation_space, action_space = host.observation_space, host.action_space
    policy = ActorCritic(observation_space, action_space, cfg)
    states, targets, history = [], [], []
    with ProcessPoolExecutor(8, mp_context=get_context("spawn")) as pool:
        for index in range(rounds + 1):
            first = FIRST_TRAINING_SEED + index * episodes
            job = partial(collect, root, output if index else None)
            results = list(pool.map(job, range(first, first + episodes), chunksize=4))
            states += [result[0] for result in results]
            targets += [result[1] for result in results]
            x = torch.from_numpy(np.concatenate(states))
            y = torch.from_numpy(np.concatenate(targets))
            if index == 0:
                policy.observations(x, x, update=True)
            loss = fit(policy, x, y, steps)
            save_policy(
                output, policy, cfg, action_space, observation_space, (index + 1) * steps
            )
            history.append(
                {
                    "driver": "policy" if index else "expert",
                    "verified": sum(result[2] for result in results) / episodes,
                    "loss": round(loss, 6),
                }
            )
    return {"checkpoint": str(output), "rounds": history}


def evaluate(root, checkpoint, seeds):
    """Score each task with Vuer Lab's own episode evaluation."""
    report = {}
    for task in TASKS:
        target = f"yam/{task}"
        registry.register(target, partial(host_for, root, task))
        result = evaluate_checkpoint(target, checkpoint, seeds)
        report[task] = result["summary"]["success_rate"]
        report[f"{task}_failed"] = [
            item["seed"] for item in result["results"] if not item["success"]
        ]
    return report


@torch.inference_mode()
def switch(root, checkpoint, seeds):
    """Alternate tasks on one host with one network, without waiting for the step limit."""
    results = []
    with host_for(root, TASKS[0]) as host:
        policy = load_policy(host, checkpoint, "yam")
        for seed in seeds:
            for task in TASKS:
                host.end_episode()
                host.select_task({"task": task})
                observation, _ = host.reset(seed=seed)
                ended = False
                while not (ended or host.verified):
                    action = decide(host, policy, observation)
                    observation, _, terminated, truncated, _ = host.step(action)
                    ended = terminated or truncated
                results.append(
                    dict(
                        task=task,
                        seed=seed,
                        verified=host.last_verified,
                        steps=host.step_count,
                    )
                )
    return results


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("command", choices=("train", "evaluate", "switch"))
    parser.add_argument("bundle", type=Path, help="directory of the pulled YAM bundle")
    parser.add_argument("checkpoint", type=Path)
    parser.add_argument("--rounds", type=int, default=5, help="correction rounds")
    parser.add_argument("--episodes", type=int, default=100, help="per round")
    parser.add_argument("--steps", type=int, default=1500, help="gradient steps per round")
    parser.add_argument("--seed", type=int, default=0, help="network seed")
    parser.add_argument("--test-seeds", type=int, default=20, help="use seeds 0 to N-1")
    args = parser.parse_args()
    if not 0 < args.test_seeds <= FIRST_TRAINING_SEED:
        parser.error("Test seeds must not overlap the training seeds")
    if args.command == "train":
        report = train(
            args.bundle,
            args.checkpoint,
            rounds=args.rounds,
            episodes=args.episodes,
            steps=args.steps,
            seed=args.seed,
        )
    else:
        run = evaluate if args.command == "evaluate" else switch
        report = run(args.bundle, args.checkpoint, range(args.test_seeds))
    print(json.dumps(report, indent=2))


if __name__ == "__main__":
    main()
