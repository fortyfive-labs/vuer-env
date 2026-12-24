"""Complete episodes on held-out seeds: records, aggregates, targets, CLI and Dash."""

import asyncio
import contextlib
import io
import json
import os
import sys
import tempfile
import unittest
from dataclasses import replace
from pathlib import Path
from unittest.mock import patch

import numpy as np
from vuer_lab.cli import main
from vuer_lab.config import configured, episode_seeds
from vuer_lab.envs import (
    ActionTermCfg,
    ManagerBasedRLEnv,
    ManagerBasedRLEnvCfg,
    ManagerTermCfg,
    ObservationTermCfg,
)
from vuer_lab.episodes import episode_success, evaluate_checkpoint, evaluate_episodes
from vuer_lab.scene import SceneCfg
from vuer_lab.training import evaluate, train

from vuer_env import Env, EnvSpec, registry
from vuer_env.spaces import Box
from vuer_env.transport.server import serve_simulation

if sys.platform.startswith("linux"):
    from vuer_env.transport.shm_server import serve_shared_memory

REACH_ID = "test/lab-reach-v0"
SILENT_ID = "test/lab-reach-silent-v0"


class Reach(Env):
    """Leave [-1, 1] on the right to succeed, on the left to fail; ten steps at most.

    Reward pays for standing still, so return and success can disagree.
    """

    spec = EnvSpec(backend="sim")
    action_space = Box(-1, 1, shape=(1,), dtype=np.float32)
    observation_space = Box(-5, 5, shape=(2,), dtype=np.float32)
    reports = True

    def reset(self, *, seed=None, options=None):
        if seed is not None or not hasattr(self, "rng"):
            self.rng = np.random.default_rng(seed)
        self.x = float(self.rng.uniform(-0.5, 0.5))
        self.t = 0
        return self._observation(), {}

    def _observation(self):
        return np.array([self.x, self.t / 10], dtype=np.float32)

    def step(self, action, *, modes=None, dt=None):
        self.x += 0.5 * float(action[0])
        self.t += 1
        info = {"success": np.bool_(self.x > 1)} if self.reports else {}
        reward = 1 - abs(float(action[0]))
        return self._observation(), reward, abs(self.x) > 1, self.t >= 10, info

    def close(self):
        pass


class Silent(Reach):
    reports = False


def constant(value):
    return lambda observation: np.array([value], dtype=np.float32)


class EpisodeTests(unittest.TestCase):
    def test_success_and_return_rank_policies_differently(self):
        idle = evaluate_episodes(Reach(), constant(0), [1, 2, 3])
        right = evaluate_episodes(Reach(), constant(1), [1, 2, 3])
        self.assertGreater(
            idle["summary"]["return_mean"], right["summary"]["return_mean"]
        )
        self.assertEqual(idle["summary"]["success_rate"], 0.0)
        self.assertEqual(right["summary"]["success_rate"], 1.0)
        self.assertEqual(idle["summary"]["truncated"], 3)
        self.assertEqual(right["summary"]["terminated"], 3)

    def test_termination_is_not_success(self):
        left = evaluate_episodes(Reach(), constant(-1), [1])["results"][0]
        self.assertTrue(left["terminated"])
        self.assertIs(left["success"], False)

    def test_missing_verdicts_are_unknown(self):
        report = evaluate_episodes(Silent(), constant(1), [1, 2])
        self.assertEqual([r["success"] for r in report["results"]], [None, None])
        self.assertEqual(report["summary"]["success_known"], 0)
        self.assertIsNone(report["summary"]["success_rate"])

    def test_manager_task_reports_its_success_term(self):
        class Scene:
            def __init__(self, config):
                self.ticks = 0

            def reset(self, *, seed, options):
                self.ticks, self.goal = 0, seed

            def step(self):
                self.ticks += 1

            def close(self):
                pass

        space = Box(-1, 1, shape=(1,), dtype=np.float32)
        ticks = ObservationTermCfg(
            lambda env: np.array([env.scene.ticks], dtype=np.float32),
            Box(0, 9, shape=(1,), dtype=np.float32),
        )
        cfg = ManagerBasedRLEnvCfg(
            scene=SceneCfg(Path("model.xml"), 0.01, 1, 3),
            action_space=space,
            actions=ActionTermCfg(lambda env, action: None),
            observations={"actor": {"ticks": ticks}},
        )
        goal = ManagerTermCfg(lambda env: env.scene.ticks >= env.scene.goal)
        for success, expected in ((None, [None, None]), (goal, [True, False])):
            with ManagerBasedRLEnv(replace(cfg, success=success), Scene) as env:
                report = evaluate_episodes(env, constant(0), [3, 4])
            self.assertEqual([e["success"] for e in report["results"]], expected)

    def test_rate_covers_known_verdicts_only(self):
        class Partial(Reach):
            def reset(self, *, seed=None, options=None):
                self.reports = seed != 2
                return super().reset(seed=seed)

        summary = evaluate_episodes(Partial(), constant(1), [1, 2, 3])["summary"]
        self.assertEqual((summary["episodes"], summary["success_known"]), (3, 2))
        self.assertEqual(summary["success_rate"], 1.0)

    def test_step_cap_is_neither_success_nor_failure(self):
        report = evaluate_episodes(Reach(), constant(0), [1, 2], max_steps=4)
        for record in report["results"]:
            self.assertEqual(record["length"], 4)
            self.assertTrue(record["step_capped"])
            self.assertFalse(record["terminated"] or record["truncated"])
            self.assertIsNone(record["success"])
        self.assertEqual(report["summary"]["step_capped"], 2)
        self.assertIsNone(report["summary"]["success_rate"])
        # An episode that ends on the last allowed step did not exhaust the cap.
        record = evaluate_episodes(Reach(), constant(0), [1], max_steps=10)["results"][
            0
        ]
        self.assertEqual((record["truncated"], record["step_capped"]), (True, False))

    def test_records_and_aggregates(self):
        env, seeds = Reach(), [7, 3, 11]
        act = constant(0.4)
        report = evaluate_episodes(env, act, seeds)
        self.assertEqual(evaluate_episodes(env, act, seeds), report)
        reverse = evaluate_episodes(env, act, seeds[::-1])["results"]
        self.assertEqual(reverse[::-1], report["results"])
        self.assertEqual([r["seed"] for r in report["results"]], seeds)
        returns = [r["return"] for r in report["results"]]
        summary = report["summary"]
        self.assertGreater(summary["return_std"], 0)
        self.assertEqual(summary["return_std"], np.std(returns))
        self.assertEqual(summary["return_mean"], np.mean(returns))
        self.assertEqual(
            (summary["return_min"], summary["return_max"]),
            (min(returns), max(returns)),
        )
        self.assertEqual(
            summary["length_mean"], np.mean([r["length"] for r in report["results"]])
        )

    def test_invalid_inputs(self):
        self.assertIs(episode_success({"success": np.array(True)}), True)
        self.assertIsNone(episode_success({"success": None}))
        for value in (1, 0.5, "true", [True]):
            with self.assertRaisesRegex(TypeError, "must be a boolean"):
                episode_success({"success": value})
        for seeds in ([], [1, 1], [-1], [2**32], [True]):
            with self.assertRaises(ValueError):
                evaluate_episodes(Reach(), constant(0), seeds)
        with self.assertRaisesRegex(ValueError, "step cap"):
            evaluate_episodes(Reach(), constant(0), [1], max_steps=0)
        with self.assertRaisesRegex(ValueError, "seed 1 .*non-finite"):
            env = Reach()
            env.step = lambda action: (env._observation(), np.nan, True, False, {})
            evaluate_episodes(env, constant(0), [1])

    def test_config_selects_held_out_seeds(self):
        base = {"target": REACH_ID, "seed": 5, "num_envs": 2}
        self.assertEqual(episode_seeds(configured(base)), ())
        self.assertEqual(
            episode_seeds(configured({**base, "eval_episodes": 3})), (7, 8, 9)
        )
        cfg = configured({**base, "eval_seeds": [100, 3]})
        self.assertEqual(episode_seeds(configured(vars(cfg))), (100, 3))
        for values in (
            {"eval_seeds": [6]},
            {"eval_episodes": 2, "eval_seed": 4},
            {"eval_episodes": 2, "eval_seeds": [9]},
            {"eval_seeds": [9, 9]},
            {"eval_episodes": -1},
            {"eval_max_episode_steps": 0},
        ):
            with self.subTest(values), self.assertRaises(ValueError):
                configured({**base, **values})


class FakeRun:
    """Keep what a Dash run would receive."""

    def __init__(self):
        self.logged, self.saved, self.group = {}, {}, None
        self.params = self.logs = self

    def __enter__(self):
        return self

    def __exit__(self, *_):
        return False

    def set(self, **_):
        pass

    def info(self, _):
        pass

    def metrics(self, group):
        self.group = group
        return self

    def log(self, **values):
        self.logged.setdefault(self.group, {}).update(values)

    def files(self, *_):
        return self

    def save_text(self, text, *, to):
        self.saved[to] = json.loads(text)

    def save_json(self, value, *, to):
        self.saved[to] = value

    def upload(self, *_, **__):
        pass


class CheckpointTests(unittest.IsolatedAsyncioTestCase):
    def setUp(self):
        registry.register(REACH_ID, Reach)
        registry.register(SILENT_ID, Silent)
        directory = tempfile.TemporaryDirectory(prefix="vuer-lab-episodes-")
        self.addCleanup(directory.cleanup)
        self.root = Path(directory.name)

    def training(self, **values):
        return configured(
            {
                "target": REACH_ID,
                "rollout_steps": 4,
                "total_steps": 16,
                "hidden_dims": (8,),
                "checkpoint_interval": 0,
                "output": str(self.root / "run"),
                **values,
            }
        )

    def play(self, *args):
        output = io.StringIO()
        with contextlib.redirect_stdout(output):
            main(["play", *map(str, args)])
        return json.loads(output.getvalue())

    @unittest.skipUnless(sys.platform.startswith("linux"), "shared memory needs Linux")
    async def test_three_targets_give_the_same_report(self):
        checkpoint = await asyncio.to_thread(train, self.training())
        seeds = [21, 22, 23, 24]
        expected = evaluate_checkpoint(REACH_ID, checkpoint, seeds)
        self.assertEqual(expected["summary"]["success_known"], 4)
        socket = str(self.root / "reach.sock")
        async with serve_shared_memory(REACH_ID, socket):
            shared = await asyncio.to_thread(
                evaluate_checkpoint, f"shm://{socket}", checkpoint, seeds
            )
        async with serve_simulation(REACH_ID, token="lab-token", port=0) as server:
            url = f"ws://127.0.0.1:{server.sockets[0].getsockname()[1]}"
            with patch.dict(os.environ, {"VUER_ENV_TOKEN": "lab-token"}):
                network = await asyncio.to_thread(
                    evaluate_checkpoint, url, checkpoint, seeds
                )
        self.assertEqual(shared, expected)
        self.assertEqual(network, expected)

    def test_play_reports_episodes_and_keeps_fixed_steps(self):
        checkpoint = train(self.training())
        self.assertFalse((checkpoint.parent / "evaluation.json").exists())
        self.assertEqual(
            self.play(checkpoint, "--steps", 25),
            evaluate(REACH_ID, checkpoint, seed=0, steps=25),
        )
        self.assertEqual(self.play(checkpoint)["steps"], 1000)
        path = self.root / "reports" / "eval.json"
        listed = self.play(checkpoint, "--seeds", "8,9", "--output", path)
        self.assertEqual(json.loads(path.read_text()), listed)
        self.assertEqual(listed, self.play(checkpoint, "--seed", 8, "--episodes", 2))
        self.assertEqual(listed["max_episode_steps"], 1000)
        capped = self.play(checkpoint, "--episodes", 1, "--max-episode-steps", 1)
        self.assertEqual(capped["results"][0]["length"], 1)
        for args in (
            ("--episodes", 0),
            ("--episodes", 2, "--steps", 5),
            ("--episodes", 2, "--seeds", "1"),
            ("--seeds", "1", "--seed", 2),
            ("--seeds", "1,x"),
            ("--max-episode-steps", 5),
        ):
            with (
                self.subTest(args),
                contextlib.redirect_stderr(io.StringIO()),
                self.assertRaises(SystemExit),
            ):
                self.play(checkpoint, *args)

    def test_training_writes_both_evaluations(self):
        checkpoint = train(self.training(eval_steps=25, eval_seeds=[50, 51]))
        report = json.loads((checkpoint.parent / "evaluation.json").read_text())
        fixed = evaluate(REACH_ID, checkpoint, seed=1, steps=25)
        self.assertEqual(
            report,
            {
                **fixed,
                "seed": 1,
                **evaluate_checkpoint(REACH_ID, checkpoint, [50, 51]),
            },
        )

    def test_evaluation_charts_match_logged_metrics(self):
        cases = {
            "none": ({}, set()),
            "fixed": ({"eval_steps": 5}, {"eval.return_sum"}),
            "known": ({"eval_episodes": 2}, {"eval_episodes.success_rate"}),
            "unknown": ({"eval_episodes": 2, "target": SILENT_ID}, set()),
            "both": (
                {"eval_episodes": 2, "eval_steps": 5},
                {"eval.return_sum", "eval_episodes.success_rate"},
            ),
        }
        for name, (values, expected) in cases.items():
            with self.subTest(name):
                run = FakeRun()
                cfg = self.training(
                    **values, dash_prefix="me/lab", output=str(self.root / name)
                )
                with patch("vuer_lab.training.open_run", return_value=run):
                    checkpoint = train(cfg)
                dashboard = run.saved[".dreamrc"]
                logged = {
                    f"{group}.{key}"
                    for group, fields in run.logged.items()
                    for key in fields
                }
                charts = {
                    chart["yKey"]
                    for chart in dashboard["charts"]
                    if chart["yKey"].startswith("eval")
                }
                self.assertLessEqual(charts, logged)
                self.assertLessEqual(expected, charts)
                self.assertEqual(
                    "eval_episodes.success_rate" in charts,
                    "eval_episodes.success_rate" in expected,
                )
                self.assertLessEqual(set(dashboard["metrics"]["fields"]), logged)
                if values:
                    self.assertEqual(
                        run.saved["evaluation.json"],
                        json.loads((checkpoint.parent / "evaluation.json").read_text()),
                    )


if __name__ == "__main__":
    unittest.main()
