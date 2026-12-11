import sys
from dataclasses import asdict

import torch
from tensordict import TensorDict
from vuer_lab.envs import ManagerBasedRlEnv
from vuer_lab.rl import PolicyRunner, VecEnv
from vuer_lab.tasks.registry import load_env_cfg, load_rl_cfg, load_runner_cls


def rollout(task_id, checkpoint, seed=0, max_steps=1_000, device=None):
    device = device or ("cuda:0" if torch.cuda.is_available() else "cpu")
    env_cfg = load_env_cfg(task_id, num_envs=1, auto_reset=False)
    rl_cfg = load_rl_cfg(task_id)
    sim = ManagerBasedRlEnv(cfg=env_cfg, device=device)
    try:
        env = VecEnv(sim, clip_actions=rl_cfg.clip_actions)
        runner_cls = load_runner_cls(task_id) or PolicyRunner
        runner = runner_cls(env, asdict(rl_cfg), device=device)
        runner.load(
            str(checkpoint), load_cfg={"actor": True},
            strict=True, map_location=device,
        )
        policy = runner.get_inference_policy(device=device)
        obs, _ = sim.reset(seed=seed)
        episode_return = 0.0
        with torch.inference_mode():
            for step in range(1, max_steps + 1):
                action = policy(TensorDict(obs, batch_size=[1]))
                if rl_cfg.clip_actions is not None:
                    action = action.clamp(-rl_cfg.clip_actions, rl_cfg.clip_actions)
                obs, reward, terminated, truncated, info = sim.step(action)
                episode_return += reward.item()
                if terminated.item() or truncated.item():
                    return {
                        "steps": step,
                        "return": episode_return,
                        "terminated": terminated.item(),
                        "truncated": truncated.item(),
                        "step_budget_exhausted": False,
                    }
        return {
            "steps": max_steps,
            "return": episode_return,
            "terminated": False,
            "truncated": False,
            "step_budget_exhausted": True,
        }
    finally:
        sim.close()


if __name__ == "__main__":
    print(rollout(sys.argv[1], sys.argv[2]))
