"""A Vuer Lab cart-pole task on Isaac Lab physics, and a smoke test for the adapter.

The task follows Isaac Lab's Isaac-Cartpole-v0: push the cart to keep the pole
upright. Vuer Lab defines the terms and trains the policy; Isaac Lab only
simulates.

    python examples/cartpole.py check              # reset/step checks
    python examples/cartpole.py train --steps 4096 # short PPO run, then evaluate
"""

import argparse
import json
import math
import sys
import tempfile
import time
from pathlib import Path

import numpy as np
import torch
from vuer_lab.envs import (
    ActionTermCfg,
    ManagerBasedRLEnv,
    ManagerBasedRLEnvCfg,
    ManagerTermCfg,
    ObservationTermCfg,
    RewardTermCfg,
    TerminationTermCfg,
)
from vuer_lab.scene import SceneCfg
from vuer_lab_isaaclab import IsaacLabScene, register_task

from vuer_env import registry
from vuer_env.spaces import Box

ENV_ID = "vuer-lab-isaaclab/cartpole-v0"
CART, POLE = 0, 1


def cartpole_scene(cfg: SceneCfg):
    """Ground, light and Isaac Lab's cart-pole robot, in one environment."""
    import isaaclab.sim as sim_utils
    from isaaclab.assets import ArticulationCfg, AssetBaseCfg
    from isaaclab.scene import InteractiveSceneCfg
    from isaaclab.utils import configclass, replace
    from isaaclab_assets import CARTPOLE_CFG

    @configclass
    class CartpoleSceneCfg(InteractiveSceneCfg):
        ground = AssetBaseCfg(
            prim_path="/World/ground", spawn=sim_utils.GroundPlaneCfg()
        )
        light = AssetBaseCfg(
            prim_path="/World/light", spawn=sim_utils.DomeLightCfg(intensity=3000.0)
        )
        robot: ArticulationCfg = replace(CARTPOLE_CFG, prim_path="{ENV_REGEX_NS}/Robot")

    return CartpoleSceneCfg(num_envs=1, env_spacing=4.0)


def _joints(env):
    """Joint positions and velocities in the order (cart, pole)."""
    robot = env.scene["robot"]
    if not hasattr(env, "_joint_ids"):
        env._joint_ids, _ = robot.find_joints(
            ["slider_to_cart", "cart_to_pole"], preserve_order=True
        )
    ids = env._joint_ids
    pos = env.scene.numpy(robot.data.joint_pos)[ids]
    vel = env.scene.numpy(robot.data.joint_vel)[ids]
    default = env.scene.numpy(robot.data.default_joint_pos)[ids]
    return pos - default, vel


def joint_pos(env):
    return _joints(env)[0].astype(np.float32)


def joint_vel(env):
    return _joints(env)[1].astype(np.float32)


def push_cart(env, effort):
    env.scene["robot"].actuators.target_command.set_effort_index(
        value=env.scene.tensor([effort], dtype=torch.float32),
        joint_ids=[env._joint_ids[CART]],
        env_ids=env.scene.env_ids,
    )


def randomize_joints(env, cart=(-1.0, 1.0), pole=(-0.25 * math.pi, 0.25 * math.pi)):
    robot = env.scene["robot"]
    _joints(env)
    # The global NumPy generator, which reset(seed=...) seeds through Isaac Lab.
    pos = env.scene.numpy(robot.data.default_joint_pos).copy()
    pos[env._joint_ids[CART]] += np.random.uniform(*cart)
    pos[env._joint_ids[POLE]] += np.random.uniform(*pole)
    zeros = np.zeros_like(pos)
    robot.write_joint_position_to_sim_index(position=env.scene.tensor(pos), env_ids=env.scene.env_ids)
    robot.write_joint_velocity_to_sim_index(velocity=env.scene.tensor(zeros), env_ids=env.scene.env_ids)


def task_cfg(device="cuda:0", physics=None) -> ManagerBasedRLEnvCfg:
    options = {"scene": f"{__name__}:cartpole_scene", "device": device}
    if physics:
        options["physics"] = physics
    # Isaac-Cartpole-v0: 120 Hz physics, decimation 2, 5 s episodes.
    scene = SceneCfg(Path("cartpole.usd"), 1 / 120, 2, 300, options)
    limits = Box(-np.inf, np.inf, shape=(2,), dtype=np.float32)
    return ManagerBasedRLEnvCfg(
        scene=scene,
        action_space=Box(-1, 1, shape=(1,), dtype=np.float32),
        actions=ActionTermCfg(
            lambda env, effort: push_cart(env, effort),
            process=lambda env, action: float(action[0]) * 100.0,
        ),
        observations={
            "policy": {
                "joint_pos": ObservationTermCfg(joint_pos, limits),
                "joint_vel": ObservationTermCfg(joint_vel, limits),
            }
        },
        rewards={
            "alive": RewardTermCfg(lambda env: 1.0, weight=1.0),
            "pole_pos": RewardTermCfg(lambda env: joint_pos(env)[POLE] ** 2, weight=-1.0),
            "cart_vel": RewardTermCfg(lambda env: abs(joint_vel(env)[CART]), weight=-0.01),
            "pole_vel": RewardTermCfg(lambda env: abs(joint_vel(env)[POLE]), weight=-0.005),
            "terminating": RewardTermCfg(
                lambda env: float(abs(joint_pos(env)[CART]) > 3.0), weight=-2.0
            ),
        },
        terminations={
            "cart_out_of_bounds": TerminationTermCfg(
                lambda env: abs(joint_pos(env)[CART]) > 3.0
            )
        },
        reset_events={"randomize_joints": ManagerTermCfg(randomize_joints)},
    )


def register(device="cuda:0", physics=None) -> str:
    # One environment for vuer_env.make, and N copies in one scene for make_vec,
    # which vuer-lab trains with. Every Isaac Lab call stays on one thread.
    return register_task(ENV_ID, lambda: task_cfg(device, physics))


def check(device, physics, steps):
    """Reset and step the task; fail on any result a working adapter cannot give."""
    report = {}
    with registry.make(register(device, physics)) as env:
        assert isinstance(env.scene, IsaacLabScene), type(env.scene)
        obs, _ = env.reset(seed=0)
        assert env.observation_space.contains(obs), obs
        first = obs["policy"]["joint_pos"].copy()
        report["reset_joint_pos"] = first.tolist()
        assert np.any(first != 0), "reset_events did not move the joints"

        # Zero effort: the pole must fall under gravity.
        start = time.perf_counter()
        angles, rewards, done_at = [], [], None
        for step in range(steps):
            obs, reward, terminated, truncated, info = env.step(np.zeros(1, np.float32))
            assert env.observation_space.contains(obs), obs
            assert np.isfinite(reward), reward
            assert info["physics_ticks"] == 2
            angles.append(float(obs["policy"]["joint_pos"][POLE]))
            rewards.append(reward)
            if terminated or truncated:
                done_at = (step + 1, terminated, truncated)
                break
        report["steps_per_s"] = len(angles) / (time.perf_counter() - start)
        report["physics_ticks"] = env.scene.ticks
        assert env.scene.ticks == 2 * len(angles), env.scene.ticks
        report["pole_angle"] = [angles[0], angles[-1]]
        assert abs(angles[-1]) > abs(first[POLE]) + 0.1, "the pole did not fall"
        report["mean_reward"] = float(np.mean(rewards))
        report["done_at"] = done_at

        # A full push moves the cart right; the opposite push moves it left.
        moves = []
        for sign in (1.0, -1.0):
            env.reset(seed=1)
            start_cart = env.step(np.zeros(1, np.float32))[0]["policy"]["joint_pos"][CART]
            for _ in range(10):
                obs, *_ = env.step(np.array([sign], np.float32))
            moves.append(float(obs["policy"]["joint_pos"][CART] - start_cart))
        report["cart_move_push_right_left"] = moves
        assert moves[0] > 0.01 and moves[1] < -0.01, moves

        # The same seed gives the same start.
        a = env.reset(seed=3)[0]["policy"]["joint_pos"]
        b = env.reset(seed=3)[0]["policy"]["joint_pos"]
        report["same_seed_same_reset"] = bool(np.allclose(a, b))
        assert report["same_seed_same_reset"], (a, b)

    # Isaac Lab keeps its runtime alive, so a second scene must open after the first closes.
    with registry.make(ENV_ID) as env:
        env.reset(seed=0)
        env.step(np.zeros(1, np.float32))
    report["reopened"] = True
    return report


def train_and_evaluate(device, physics, steps, seed=7, num_envs=1):
    from vuer_lab.config import configured
    from vuer_lab.training import evaluate, train

    register(device, physics)
    output = Path(tempfile.mkdtemp(prefix="vuer-lab-isaaclab-")) / "run"
    cfg = configured(
        {
            "target": ENV_ID,
            "seed": seed,
            "num_envs": num_envs,
            "total_steps": steps,
            # Isaac Lab's RSL-RL settings for Isaac-Cartpole; the PPO settings
            # it does not list here are already Vuer Lab's defaults.
            "rollout_steps": 16,
            "hidden_dims": (32, 32),
            "normalize_observations": False,
            "learning_rate": 0.001,
            "output": str(output),
        }
    )
    start = time.perf_counter()
    checkpoint = train(cfg)
    elapsed = time.perf_counter() - start
    result = evaluate(ENV_ID, checkpoint, seed=11, steps=600)
    return {
        "train_seconds": elapsed,
        "checkpoint": str(checkpoint),
        "eval": result,
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("mode", choices=("check", "train"))
    parser.add_argument("--device", default="cuda:0")
    parser.add_argument("--physics", default=None)
    parser.add_argument("--steps", type=int, default=None)
    parser.add_argument("--seed", type=int, default=7)
    parser.add_argument("--num-envs", type=int, default=1, help="copies trained in one scene")
    args = parser.parse_args()
    if args.mode == "check":
        report = check(args.device, args.physics, args.steps or 300)
    else:
        report = train_and_evaluate(
            args.device, args.physics, args.steps or 4096, seed=args.seed,
            num_envs=args.num_envs,
        )
    print("RESULT " + json.dumps(report), flush=True)


if __name__ == "__main__":
    sys.exit(main())
