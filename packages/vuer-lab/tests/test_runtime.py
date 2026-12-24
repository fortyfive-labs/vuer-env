import json
import tempfile
import unittest
from collections import Counter
from pathlib import Path
from unittest.mock import patch

import numpy as np
import torch
from vuer_lab.algorithms.ppo import generalized_advantage
from vuer_lab.cli import main
from vuer_lab.config import configured, sweep
from vuer_lab.envs import (
    ActionTermCfg,
    ManagerBasedRLEnv,
    ManagerBasedRLEnvCfg,
    ObservationTermCfg,
    RewardTermCfg,
)
from vuer_lab.policy import (
    ActorCritic,
    RunningMoments,
    flatten,
    observation_spaces,
    space_signature,
)
from vuer_lab.rollout import Rollout
from vuer_lab.scene import SceneCfg
from vuer_lab.training import OnPolicyRunner

from vuer_env.spaces import Box, Dict, Discrete


class TestScene:
    def __init__(self, config):
        self.config = config
        self.closed = False

    def reset(self, *, seed, options):
        self.ticks = 0

    def step(self):
        self.ticks += 1

    def close(self):
        self.closed = True


class RuntimeTests(unittest.TestCase):
    def test_run_locations_use_experiment_task_and_seed(self):
        values = {
            "target": "fortyfive/cartpole-balance-v0",
            "seed": 100,
            "experiment": "baseline",
            "dash_prefix": "fortyfive/training",
            "run_suffix": "",
        }
        cfg = configured(values)
        self.assertEqual(cfg.output, "runs/baseline/cartpole-balance-v0/seed-100")
        self.assertEqual(
            cfg.dash_prefix,
            "fortyfive/training/baseline/cartpole-balance-v0/seed-100",
        )
        explicit = configured(
            {
                **values,
                "output": "existing/path",
                "dash_prefix": "fortyfive/training/bench/native/seed-100",
            }
        )
        self.assertEqual(explicit.output, "existing/path")
        self.assertEqual(
            explicit.dash_prefix, "fortyfive/training/bench/native/seed-100"
        )
        for suffix in ("", "/seed-100/train"):
            original = configured(
                {**values, "dash_prefix": f"fortyfive/training/bench/native{suffix}"}
            )
            self.assertEqual(original.dash_prefix, explicit.dash_prefix)
        hashed = configured(
            {**values, "dash_prefix": f"{explicit.dash_prefix}/a1b2c3d"}
        )
        self.assertEqual(hashed.dash_prefix, f"{explicit.dash_prefix}/a1b2c3d")
        self.assertTrue(hashed.output.endswith("/seed-100/a1b2c3d"))

    def test_sweep_uses_settings_above_seed_regardless_of_grid_order(self):
        base = {
            "target": "cartpole-balance-v0",
            "dash_prefix": "fortyfive/training/baseline",
            "run_suffix": "",
        }
        axes = {"seed": [100, 200], "learning_rate": [0.0003, 0.001]}
        paths = {cfg.dash_prefix for cfg in sweep(base, axes)}
        self.assertEqual(
            paths,
            {cfg.dash_prefix for cfg in sweep(base, dict(reversed(axes.items())))},
        )
        self.assertIn(
            "fortyfive/training/baseline/cartpole-balance-v0/learning-rate-0.0003/seed-100",
            paths,
        )
        self.assertEqual(len(paths), 4)

    def test_single_launcher_reuses_the_locations_resolved_in_the_plan(self):
        config = {
            "target": "cartpole-balance-v0",
            "dash_prefix": "fortyfive/training",
            "run_suffix": "",
        }
        source = "experiments/parity/cartpole.json"
        runs = list(sweep(config, {"seed": [100, 200]}, source=source))
        self.assertEqual(
            runs[0].dash_prefix,
            "fortyfive/training/parity/cartpole/cartpole-balance-v0/seed-100",
        )
        with (
            tempfile.TemporaryDirectory() as folder,
            patch(
                "vuer_lab.launcher._run", return_value=(Counter(succeeded=2), 0)
            ) as run,
        ):
            plan = Path(folder) / "renamed-plan.jsonl"
            plan.write_text("".join(json.dumps(vars(cfg)) + "\n" for cfg in runs))
            main(["launch", str(plan)])
        self.assertEqual(
            [
                (trial.config.output, trial.config.dash_prefix)
                for trial in run.call_args.args[0]
            ],
            [(cfg.output, cfg.dash_prefix) for cfg in runs],
        )

    def test_new_launches_get_unique_ids_at_the_seed_leaf(self):
        from vuer_lab.config import launch_config

        cfg = configured(
            {
                "target": "cartpole-balance-v0",
                "seed": 100,
                "dash_prefix": "fortyfive/training/bench/native/{uuid}",
            }
        )
        self.assertEqual(
            cfg.dash_prefix,
            f"fortyfive/training/bench/native/seed-100/{cfg.generated_run_id}",
        )
        self.assertEqual(configured(vars(cfg)).dash_prefix, cfg.dash_prefix)
        launched = launch_config(vars(cfg))
        self.assertNotEqual(launched.generated_run_id, cfg.generated_run_id)
        self.assertTrue(
            launched.output.endswith(f"/seed-100/{launched.generated_run_id}")
        )
        self.assertEqual(
            launched.dash_prefix,
            f"fortyfive/training/bench/native/seed-100/{launched.generated_run_id}",
        )

    def test_timeout_bootstraps_and_stops_trace(self):
        value = torch.tensor([[1.0], [1.0], [1.0]])
        zeros = torch.zeros_like(value)
        rollout = Rollout(
            zeros,
            zeros,
            zeros,
            zeros,
            zeros,
            value,
            torch.tensor([[1.0], [2.0], [3.0]]),
            torch.tensor([[4.0], [5.0], [6.0]]),
            torch.tensor([[False], [False], [True]]),
            torch.tensor([[False], [True], [False]]),
        )
        advantage, returns = generalized_advantage(rollout, gamma=0.5, gae_lambda=1.0)
        # Final row terminates. Timeout row bootstraps without tracing into it.
        torch.testing.assert_close(advantage, torch.tensor([[3.75], [3.5], [2.0]]))
        torch.testing.assert_close(returns, advantage + value)

    def test_bundle_settings_drive_scene_and_episode(self):
        with tempfile.TemporaryDirectory() as folder:
            root = Path(folder)
            (root / "model.xml").touch()
            scene = SceneCfg.from_bundle(
                root, "model.xml", physics_dt=0.01, decimation=4, episode_steps=2
            )
            space = Box(-1, 1, shape=(1,), dtype=np.float32)
            calls = []
            cfg = ManagerBasedRLEnvCfg(
                scene=scene,
                action_space=space,
                actions=ActionTermCfg(
                    lambda env, action: calls.append("apply"),
                    process=lambda env, action: calls.append("process"),
                ),
                observations={
                    "actor": {
                        "ticks": ObservationTermCfg(
                            lambda env: np.array([env.scene.ticks], dtype=np.float32),
                            Box(0, 8, shape=(1,), dtype=np.float32),
                        )
                    }
                },
                rewards={"constant": RewardTermCfg(lambda env: 2.0)},
            )
            with ManagerBasedRLEnv(cfg, TestScene) as env:
                self.assertEqual(env.spec.rate_hz, 25.0)
                env.reset(seed=7)
                action = np.zeros(1, dtype=np.float32)
                obs, reward, terminated, truncated, info = env.step(action)
                self.assertEqual(obs["actor"]["ticks"][0], 4)
                self.assertEqual(reward, 0.08)
                self.assertFalse(terminated or truncated)
                self.assertEqual((info["ticks"], info["physics_ticks"]), (1, 4))
                self.assertEqual(calls, ["process", "apply", "apply", "apply", "apply"])
                _, _, terminated, truncated, _ = env.step(action)
                self.assertTrue(truncated and not terminated)
                with self.assertRaises(RuntimeError):
                    env.step(action)
            self.assertTrue(env.scene.closed)

    def test_runner_accepts_another_optimizer_and_privileged_observations(self):
        actor_space = Box(0, 5, shape=(1,), dtype=np.float32)
        critic_space = Box(0, 5, shape=(2,), dtype=np.float32)
        action_space = Box(-1, 1, shape=(1,), dtype=np.float32)
        config = configured(
            {
                "target": "test/manager",
                "rollout_steps": 2,
                "batch_size": 2,
                "total_steps": 2,
                "hidden_dims": (4,),
            }
        )
        env_config = ManagerBasedRLEnvCfg(
            scene=SceneCfg(Path("model.xml"), 0.005, 1, 2),
            action_space=action_space,
            actions=ActionTermCfg(lambda env, action: None),
            observations={
                "actor": {
                    "ticks": ObservationTermCfg(
                        lambda env: np.array([env.scene.ticks], dtype=np.float32),
                        actor_space,
                    )
                },
                "critic": {
                    "state": ObservationTermCfg(
                        lambda env: np.array([env.scene.ticks, 1], dtype=np.float32),
                        critic_space,
                    )
                },
            },
        )

        class CaptureAlgorithm:
            def update(self, rollout):
                self.rollout = rollout
                return {}

        with ManagerBasedRLEnv(env_config, TestScene) as env:
            algorithm = CaptureAlgorithm()
            policy = ActorCritic(env.observation_space, action_space, config)
            runner = OnPolicyRunner(config, [env], policy, algorithm)
            self.assertEqual(runner.learn(), 2)
            self.assertIsInstance(env.observation_space, Dict)
            self.assertEqual(algorithm.rollout.actor_obs.shape, (2, 1, 1))
            self.assertEqual(algorithm.rollout.critic_obs.shape, (2, 1, 2))
            self.assertTrue(algorithm.rollout.truncated[-1, 0])
            self.assertFalse(algorithm.rollout.actor_obs.requires_grad)
            observation = algorithm.rollout.actor_obs.flatten(0, 1)
            actions = algorithm.rollout.actions.flatten(0, 1)
            with torch.no_grad():
                distribution = policy.distribution(observation)
                log_prob = distribution.log_prob(actions)
            self.assertEqual(log_prob.shape, (2,))
            torch.testing.assert_close(log_prob, algorithm.rollout.log_prob.flatten())

    def test_channel_can_change_after_a_constant_window(self):
        moments = RunningMoments(1)
        moments.update(torch.zeros(24, 1))
        output = moments(torch.ones(1, 1))
        self.assertTrue(torch.isfinite(output).all())
        self.assertLessEqual(float(output.abs().max()), 10.0)

    def test_observation_shape_and_discrete_indices(self):
        with self.assertRaisesRegex(ValueError, "does not match"):
            flatten(Box(-1, 1, shape=(2,)), np.zeros((1, 2)))
        with self.assertRaisesRegex(ValueError, "outside its space"):
            flatten(Discrete(3, start=5), 4)
        optional = Dict(
            {"position": Box(-1, 1, shape=(1,)), "joint": Discrete(3)}, required=False
        )
        np.testing.assert_array_equal(
            flatten(optional, {"position": [0.5]}),
            np.array([0.5, 0, 0, 0], dtype=np.float32),
        )

    def test_group_alias_and_ordered_checkpoint_signature(self):
        vector = Box(-1, 1, shape=(1,))
        with self.assertRaisesRegex(ValueError, "requires a separate"):
            observation_spaces(Dict({"critic": vector}))
        actor, critic = observation_spaces(Dict({"policy": vector, "critic": vector}))
        self.assertIs(actor, vector)
        self.assertIs(critic, vector)
        self.assertNotEqual(
            space_signature(Dict({"first": vector, "second": vector})),
            space_signature(Dict({"second": vector, "first": vector})),
        )


if __name__ == "__main__":
    unittest.main()
