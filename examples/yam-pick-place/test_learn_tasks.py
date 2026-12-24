"""Check the training pipeline briefly. It does not train a capable policy."""

import os
import tempfile
import unittest
from importlib.util import find_spec
from pathlib import Path

ASSETS = os.environ.get("VUER_YAM_BUNDLE")


@unittest.skipUnless(
    ASSETS and find_spec("mujoco") and find_spec("vuer_lab"),
    "set VUER_YAM_BUNDLE and install vuer-lab and requirements.txt",
)
class LearnTaskTests(unittest.TestCase):
    def test_policy_sees_the_selected_task_and_the_cube(self):
        from learn_tasks import TASKS, host_for

        with host_for(Path(ASSETS), TASKS[0]) as host:
            for index, task in enumerate(TASKS):
                host.end_episode()
                host.select_task({"task": task})
                observation, info = host.reset(seed=index)
                actor = observation["actor"]
                self.assertTrue(host.observation_space.contains(observation))
                self.assertEqual(actor["task"].argmax(), index)
                self.assertEqual(
                    actor["cube"].tolist(), host.scene.data.qpos[8:11].tolist()
                )
                self.assertFalse({"verified", "success"} & (actor.keys() | info.keys()))

    def test_train_evaluate_and_switch(self):
        from learn_tasks import TASKS, evaluate, switch, train

        root = Path(ASSETS)
        with tempfile.TemporaryDirectory() as folder:
            checkpoint = Path(folder, "policy.pt")
            report = train(root, checkpoint, rounds=1, episodes=4, steps=20)
            self.assertEqual(
                [item["driver"] for item in report["rounds"]], ["expert", "policy"]
            )
            self.assertEqual(report["rounds"][0]["verified"], 1.0)
            scores = evaluate(root, checkpoint, [0])
            # Every episode has a verdict, although this policy is barely trained.
            self.assertTrue(all(scores[task] in (0.0, 1.0) for task in TASKS))
            results = switch(root, checkpoint, [0])
            self.assertEqual([item["task"] for item in results], list(TASKS))


if __name__ == "__main__":
    unittest.main()
