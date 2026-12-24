"""The single-episode rollout API, run through examples/rollout.py."""

import tempfile
import unittest
import warnings
from pathlib import Path
from runpy import run_path

import numpy as np
import torch
from vuer_lab import envs
from vuer_lab.config import configured
from vuer_lab.envs import RolloutEnv
from vuer_lab.policy import ActorCritic
from vuer_lab.rl import PolicyRunner, VecEnv
from vuer_lab.tasks.registry import load_env_cfg
from vuer_lab.training import save_policy

from vuer_env import Env, EnvSpec, registry
from vuer_env.spaces import Box, Dict

ENV_ID = "test/lab-rollout-v0"
TRUNCATING_ID = "test/lab-rollout-truncating-v0"
EXAMPLE = Path(__file__).parents[1] / "examples" / "rollout.py"


class Countdown(Env):
    """Reward the action; end after ``limit`` steps by termination or truncation."""

    spec = EnvSpec(backend="sim")
    action_space = Box(-1, 1, shape=(2,), dtype=np.float32)
    observation_space = Dict(
        {
            "actor": Box(-10, 10, shape=(2,), dtype=np.float32),
            "critic": Box(-10, 10, shape=(3,), dtype=np.float32),
        }
    )
    limit, truncates = 4, False
    last = None

    def __init__(self):
        Countdown.last = self
        self.actions, self.closed = [], False

    def _observation(self):
        t = float(self.t)
        return {
            "actor": np.array([t, self.seed], dtype=np.float32),
            "critic": np.array([t, self.seed, 1], dtype=np.float32),
        }

    def reset(self, *, seed=None, options=None):
        self.t, self.seed = 0, seed or 0
        return self._observation(), {}

    def step(self, action, *, modes=None, dt=None):
        self.actions.append(action)
        self.t += 1
        done = self.t >= self.limit
        ended = done and not self.truncates, done and self.truncates
        return self._observation(), float(action.sum()), *ended, {"t": self.t}

    def close(self):
        self.closed = True


class Truncating(Countdown):
    truncates = True


class RolloutEnvTests(unittest.TestCase):
    def setUp(self):
        registry.register(ENV_ID, Countdown)
        registry.register(TRUNCATING_ID, Truncating)

    def save_checkpoint(self, folder, bias):
        """Save a policy whose deterministic action is ``bias``."""
        cfg = configured(
            {"target": ENV_ID, "hidden_dims": [4], "normalize_observations": False}
        )
        spaces = Countdown.observation_space, Countdown.action_space
        policy = ActorCritic(*spaces, cfg)
        with torch.no_grad():
            policy.actor[-1].weight.zero_()
            policy.actor[-1].bias.copy_(torch.tensor(bias))
        path = Path(folder) / "policy.pt"
        save_policy(path, policy, cfg, spaces[1], spaces[0], 0)
        return path

    def test_old_name_warns_and_is_the_same_class(self):
        with self.assertWarnsRegex(DeprecationWarning, "RolloutEnv") as caught:
            from vuer_lab.envs import ManagerBasedRlEnv
        self.assertIs(ManagerBasedRlEnv, RolloutEnv)
        self.assertEqual(caught.filename, __file__)
        with warnings.catch_warnings():
            warnings.simplefilter("error")
            self.assertIsNot(envs.ManagerBasedRLEnv, RolloutEnv)
        with self.assertRaises(AttributeError):
            envs.missing  # noqa: B018

    def test_steps_carry_a_batch_dimension(self):
        sim = RolloutEnv(load_env_cfg(ENV_ID))
        obs, _ = sim.reset(seed=3)
        torch.testing.assert_close(obs["actor"], torch.tensor([[0.0, 3.0]]))
        torch.testing.assert_close(obs["critic"], torch.tensor([[0.0, 3.0, 1.0]]))
        obs, reward, terminated, truncated, info = sim.step(torch.tensor([[0.25, 5.0]]))
        np.testing.assert_allclose(Countdown.last.actions, [[0.25, 1.0]])
        torch.testing.assert_close(reward, torch.tensor([1.25]))
        self.assertEqual((terminated.shape, terminated.dtype), ((1,), torch.bool))
        self.assertEqual((truncated.tolist(), info), ([False], {"t": 1}))
        for wrong in (torch.zeros(2), torch.zeros(2, 2), torch.tensor(0.0)):
            with self.assertRaisesRegex(ValueError, "batch dimension"):
                sim.step(wrong)
        sim.close()
        self.assertTrue(Countdown.last.closed)

    def test_rejects_several_simulators_and_auto_reset(self):
        for options in ({"num_envs": 2}, {"auto_reset": True}):
            with self.assertRaisesRegex(ValueError, "num_envs=1"):
                RolloutEnv(load_env_cfg(ENV_ID, **options))

    def test_runner_clips_actions_and_needs_a_checkpoint(self):
        env = VecEnv(RolloutEnv(load_env_cfg(ENV_ID)), clip_actions=0.5)
        env.reset(seed=0)
        env.step(torch.tensor([[0.9, -0.9]]))
        np.testing.assert_allclose(Countdown.last.actions, [[0.5, -0.5]])
        with self.assertRaisesRegex(RuntimeError, "Load a Vuer Lab checkpoint"):
            PolicyRunner(env, {}).get_inference_policy()

    def test_example_reports_why_the_episode_stopped(self):
        rollout = run_path(str(EXAMPLE))["rollout"]
        cases = (
            (ENV_ID, 10, (4, True, False, False)),
            (TRUNCATING_ID, 10, (4, False, True, False)),
            (ENV_ID, 2, (2, False, False, True)),
        )
        with tempfile.TemporaryDirectory() as folder:
            checkpoint = self.save_checkpoint(folder, [0.5, 0.25])
            for env_id, budget, (steps, *reasons) in cases:
                with self.subTest(env_id=env_id, budget=budget):
                    result = rollout(env_id, checkpoint, max_steps=budget, device="cpu")
                    self.assertEqual(result["steps"], steps)
                    self.assertAlmostEqual(result["return"], 0.75 * steps)
                    keys = "terminated", "truncated", "step_budget_exhausted"
                    self.assertEqual([result[key] for key in keys], reasons)
                    self.assertTrue(Countdown.last.closed)


if __name__ == "__main__":
    unittest.main()
