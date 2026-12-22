"""Run with VUER_YAM_BUNDLE set to a local lift:vuer-env pull for the physics test."""

import io
import json
import os
import tempfile
import unittest
from contextlib import redirect_stderr, redirect_stdout
from importlib.util import find_spec
from pathlib import Path
from shutil import copyfile

import numpy as np

from vuer_lab.cli import main

EXAMPLES = Path(__file__).resolve().parents[1] / "examples"
ASSETS = os.environ.get("VUER_YAM_BUNDLE")


@unittest.skipUnless(
    find_spec("mujoco") and find_spec("yaml"), "install vuer-lab[pick-place]"
)
class ImitationTests(unittest.TestCase):
    def setUp(self):
        directory = tempfile.TemporaryDirectory()
        self.addCleanup(directory.cleanup)
        self.root = Path(directory.name)
        self.cfg = self.root / "yam-pick-place.yaml"
        copyfile(EXAMPLES / self.cfg.name, self.cfg)
        copyfile(EXAMPLES / "host-pick-place.yaml", self.root / "host-pick-place.yaml")

    def cli(self, command, *args):
        output = io.StringIO()
        with redirect_stdout(output):
            main([command, str(self.cfg), *args])
        return json.loads(output.getvalue())

    def test_split_and_replay_guards(self):
        from vuer_lab.imitation import load_config

        root, dataset, train, test = load_config(self.cfg)
        self.assertEqual(root, self.root / "yam")
        self.assertEqual(dataset, self.root / "episodes/yam-pick-place")
        self.assertTrue(set(train).isdisjoint(test))
        err = io.StringIO()
        with redirect_stderr(err), self.assertRaises(SystemExit):
            self.cli("replay", "--episode", "001", "--add", "box")
        self.assertIn("resimulate", err.getvalue())
        self.cfg.write_text(self.cfg.read_text().replace("[8, 9]", "[7, 9]"))
        with self.assertRaisesRegex(ValueError, "disjoint"):
            load_config(self.cfg)

    def test_supervised_model_depends_on_recorded_targets(self):
        from vuer_lab.imitation import fit
        from vuer_lab.yam import HORIZON

        demos = []
        for x, y in [(0.0, 0.0), (1.0, 0.0), (0.0, 1.0)]:
            demos.append(
                {
                    "qpos": np.array([[0.0] * 8 + [x, y]]),
                    "actions": np.full((HORIZON, 7), 3 * x + 4 * y),
                }
            )
        weights = fit(demos)
        np.testing.assert_allclose(np.array([1, 0.5, 0.25]) @ weights, 2.5)
        demos[0]["actions"][:] = 2.0
        self.assertFalse(np.allclose(weights, fit(demos)))

    @unittest.skipUnless(ASSETS, "set VUER_YAM_BUNDLE to the downloaded model")
    def test_pick_and_place(self):
        (self.root / "yam").symlink_to(Path(ASSETS).resolve(), target_is_directory=True)
        result = self.cli("record", "--source", "expert")
        self.assertEqual(len(result["episodes"]), 8)
        dataset = Path(result["dataset"])
        with np.load(dataset / "001.npz") as trace:
            self.assertEqual(trace["time"].size, len(trace["actions"]) + 1)
            np.testing.assert_allclose(np.diff(trace["time"]), 0.02)
            self.assertEqual(trace["actions"].shape[1], 7)

        saved = (dataset / "001.npz").read_bytes()
        for mode in ("playback", "resimulate"):
            replay = self.cli("replay", "--episode", "001", "--mode", mode)
            self.assertTrue(replay["success"])
            self.assertLess(replay["max_cube_deviation_m"], 1e-7)
        changed = self.cli(
            "replay", "--episode", "001", "--mode", "resimulate", "--add", "box"
        )
        self.assertTrue(changed["box_contact"])
        self.assertFalse(changed["success"])
        self.assertGreater(changed["max_cube_deviation_m"], 0.05)
        self.assertEqual((dataset / "001.npz").read_bytes(), saved)

        self.cli("train")
        report = self.cli("evaluate", "--compare", "expert", "--split", "test")
        self.assertEqual({r["seed"] for r in report["trials"]}, {8, 9})
        self.assertEqual(
            report["success_rate"], {"stationary": 0.0, "clone": 1.0, "expert": 1.0}
        )
        self.assertEqual(json.loads((dataset / "evaluation.json").read_text()), report)
        self.assertTrue(self.cli("replay", "--episode", "clone-8")["success"])

        self.cfg.write_text(self.cfg.read_text().replace("[8, 9]", "[8, 10]"))
        err = io.StringIO()
        with redirect_stderr(err), self.assertRaises(SystemExit):
            self.cli("evaluate")
        self.assertIn("mismatched test_seeds", err.getvalue())
