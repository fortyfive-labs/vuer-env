"""A target registered as a native VecEnv trains through one batched step per tick."""

import tempfile
import unittest
from pathlib import Path

from test_targets import Line
from vuer_lab.config import configured
from vuer_lab.training import train

from vuer_env import registry
from vuer_env.vector import SyncVecEnv, register_vec

SINGLE_ID = "vuer-lab-test/line-v0"
VEC_ID = "vuer-lab-test/line-vec-v0"


class CountingVecEnv(SyncVecEnv):
    """A batched env that records how it is built and stepped."""

    built: list = []

    def __init__(self, num_envs, **options):
        type(self).built.append({"num_envs": num_envs, **options})
        self.steps = 0
        self.closed = False
        super().__init__([Line] * num_envs, array_api="numpy")
        type(self).last = self

    def step(self, actions):
        assert actions.shape == (self.num_envs, 1), actions.shape
        self.steps += 1
        return super().step(actions)

    def close(self):
        self.closed = True
        super().close()


def make_counting(*, num_envs, array_api=None, **options):
    return CountingVecEnv(num_envs, array_api=array_api, **options)


register_vec(VEC_ID, make_counting)
registry.register(SINGLE_ID, Line)
registry.register(VEC_ID, Line)  # evaluation opens one environment


class VecTargetTests(unittest.TestCase):
    def setUp(self):
        CountingVecEnv.built.clear()
        self.directory = tempfile.TemporaryDirectory(prefix="vuer-lab-vec-")
        self.addCleanup(self.directory.cleanup)

    def training(self, target, name, **values):
        return configured(
            {
                "target": target,
                "num_envs": 3,
                "rollout_steps": 4,
                "total_steps": 24,
                "hidden_dims": (8,),
                "checkpoint_interval": 0,
                "eval_steps": 5,
                "seed": 3,
                "output": str(Path(self.directory.name) / name),
                **values,
            }
        )

    def test_native_vec_env_is_built_once_and_stepped_in_batches(self):
        checkpoint = train(self.training(VEC_ID, "vec"))
        self.assertTrue(checkpoint.is_file())
        self.assertEqual(len(CountingVecEnv.built), 1)
        self.assertEqual(CountingVecEnv.built[0]["num_envs"], 3)
        self.assertEqual(CountingVecEnv.built[0]["array_api"], "numpy")
        # 24 steps over 3 environments: 8 batched steps.
        self.assertEqual(CountingVecEnv.last.steps, 8)
        self.assertTrue(CountingVecEnv.last.closed)

    def test_native_and_single_targets_train_the_same_policy(self):
        import torch

        native = torch.load(train(self.training(VEC_ID, "vec")), weights_only=True)
        single = torch.load(train(self.training(SINGLE_ID, "single")), weights_only=True)
        for name, value in native["policy"].items():
            torch.testing.assert_close(value, single["policy"][name], rtol=0, atol=0)


if __name__ == "__main__":
    unittest.main()
