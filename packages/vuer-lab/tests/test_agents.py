"""Run nop and oracle, and check a task with them."""

import contextlib
import io
import json
import tempfile
import unittest
import warnings
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import patch

import numpy as np
from test_open_env import ENV, OpenEnv
from vuer_env.spaces import Box, Dict, Discrete, JointSpace, PoseSpace, TwistSpace
from vuer_env.wrappers import DeltaJointAction, Wrapper

from vuer_lab.agents import policy_for, stay_action
from vuer_lab.bundles import open_env
from vuer_lab.cli import main
from vuer_lab.episodes import check_task, evaluate_episodes
from vuer_lab.policy_process import PolicyProcess

LIFT = "class Policy:\n    def __call__(self, now):\n        return [0.9]\n"
# Lifts only from the higher starts, which are the odd seeds.
SOMETIMES = (
    "class Policy:\n    def __call__(self, now):\n"
    "        return [0.9] if now['qpos'][0] > 0.35 else now['qpos']\n"
)


class Agents(unittest.TestCase):
    def setUp(self):
        catch = warnings.catch_warnings()
        catch.__enter__()
        self.addCleanup(catch.__exit__, None, None, None)
        warnings.simplefilter("ignore")
        # The bundle of the open_env tests, with a start that is not zero.
        self.bundle = OpenEnv("test_one_env_runs_both_tasks")
        self.bundle.setUp()
        self.addCleanup(self.bundle.doCleanups)
        self.root = self.bundle.root
        moved = "options):\n        self.q = np.full(1, 0.3 + 0.1 * (seed % 2))"
        text = ENV.replace("options):\n        self.q = np.zeros(1)", moved)
        self.assertNotEqual(text, ENV)
        (self.root / "envs/bench/env.py").write_text(text)

    def solve(self, name, text):
        folder = self.root / "tasks/cube-lift/solution"
        folder.mkdir(exist_ok=True)
        (folder / f"{name}.py").write_text(text)

    def open(self, task="cube_lift"):
        env = open_env(self.root, task=task)
        self.addCleanup(env.close)
        return env

    def rate(self, env, policy):
        report = evaluate_episodes(env, policy, [0, 1])
        return report["summary"]["success_rate"]


class Nop(Agents):
    def test_the_robot_stays_where_the_reset_put_it(self):
        env = self.open()
        for seed, start in ((0, 0.3), (1, 0.4)):
            observation, _ = env.reset(seed=seed)
            with policy_for(env, "nop") as policy:
                for _ in range(5):
                    observation, *_ = env.step(policy(observation["actor"]))
                    self.assertAlmostEqual(observation["actor"]["qpos"][0], start)
        self.assertEqual(self.rate(env, "nop"), 0.0)

    def test_a_measurement_outside_the_limits(self):
        env = self.open()
        env.reset(seed=0)
        env.scene.q = np.array([1.00001])
        self.assertEqual(stay_action(env), [1.0])

    def test_the_default_for_each_control_mode(self):
        def env(space):
            return SimpleNamespace(action_space=space)

        velocity = JointSpace(["a", "b"], -1, 1, quantity="velocity")
        np.testing.assert_array_equal(stay_action(env(velocity)), [0, 0])
        both = stay_action(env(Dict({"arm": velocity, "base": TwistSpace()})))
        self.assertEqual(
            {key: value.sum() for key, value in both.items()}, {"arm": 0, "base": 0}
        )
        position = JointSpace(["a"], -1, 1)
        self.assertEqual(stay_action(env(Dict({"arm": position}, required=False))), {})
        for space in (
            position,
            JointSpace(["a"], -1, 1, quantity="torque"),
            Box(-1, 1, (2,)),
            Discrete(3),
            PoseSpace(),
            Dict({"base": TwistSpace(), "arm": position}),
        ):
            with (
                self.subTest(space),
                self.assertRaisesRegex(ValueError, "nop does not know"),
            ):
                stay_action(env(space))
        with self.assertRaisesRegex(ValueError, "outside the action space"):
            stay_action(env(JointSpace(["a"], 0.5, 1, quantity="velocity")))

    def test_a_wrapper_can_change_what_an_action_means(self):
        class Same(Wrapper):
            pass

        class Doubled(Wrapper):
            def action(self, action):
                return action * 2

        class Halved(Doubled):
            def stay_action(self):
                return stay_action(self.env) / 2

        env = self.open()
        env.reset(seed=0)
        self.assertAlmostEqual(stay_action(Same(env))[0], 0.3)
        self.assertAlmostEqual(stay_action(Halved(env))[0], 0.15)
        with self.assertRaisesRegex(ValueError, "nop does not know"):
            stay_action(Doubled(env))

        class Arms:
            spec = None
            action_space = Dict({"arm": JointSpace(["a"], -1, 1)})

            def stay_action(self):
                return {"arm": np.array([0.7])}

        self.assertEqual(stay_action(Arms()), {"arm": [0.7]})
        self.assertEqual(stay_action(DeltaJointAction(Arms())), {"arm": [0.0]})


class Oracle(Agents):
    def test_without_a_solution(self):
        env = self.open()
        with self.assertRaisesRegex(ValueError, "This task has no solution"):
            evaluate_episodes(env, "oracle", [0])

    def test_one_and_two_solutions(self):
        self.solve("sometimes", SOMETIMES)
        env = self.open()
        self.assertEqual(self.rate(env, "oracle"), 0.5)  # the only one
        self.solve("fast", LIFT)
        with self.assertRaisesRegex(ValueError, "Choose oracle:fast, oracle:sometimes"):
            evaluate_episodes(env, "oracle", [0])
        (self.root / "tasks/cube-lift/solution/fast.py").unlink()
        self.assertEqual(self.rate(env, "oracle:sometimes"), 0.5)
        self.solve("policy", LIFT)
        self.assertEqual(self.rate(env, "oracle"), 1.0)
        self.assertEqual(
            self.rate(env, PolicyProcess("oracle:policy", answer_s=5)), 1.0
        )
        with self.assertRaisesRegex(
            ValueError, "Choose oracle:policy, oracle:sometimes"
        ):
            evaluate_episodes(env, "oracle:../policy", [0])
        env.end_episode()
        env.select_task({"task": "cube_lower"})
        with self.assertRaisesRegex(ValueError, "This task has no solution"):
            evaluate_episodes(env, "oracle", [0])

    def test_the_verifier_is_not_given_the_solution(self):
        self.solve("policy", LIFT)
        env, read = self.open(), []
        real = Path.open

        def opened(path, *args, **kwargs):
            read.append(str(path))
            return real(path, *args, **kwargs)

        with patch.object(Path, "open", opened):
            env.reset(seed=0)
            env.step([0.9])
        self.assertFalse([path for path in read if "solution" in path])
        self.assertNotIn("solution", str(vars(env._verifier)))

    def test_an_agent_needs_an_environment(self):
        for name in ("nop", "oracle", "oracle:fast"):
            with self.assertRaisesRegex(ValueError, "Use policy_for"):
                PolicyProcess(name).__enter__()


class Check(Agents):
    def test_doing_nothing_must_fail(self):
        report = check_task(self.open("cube_lower"), [0, 1])  # the cube starts low
        self.assertEqual(
            report["problems"],
            ["The verifier accepts doing nothing: nop passed on seeds [0, 1]"],
        )

    def test_a_partial_solution_is_not_a_problem(self):
        self.solve("policy", LIFT)
        self.solve("sometimes", SOMETIMES)
        self.solve(
            "broken", "class Policy:\n    def __call__(self, now):\n        1 / 0\n"
        )
        report = check_task(self.open(), [0, 1])
        self.assertEqual(report["problems"], [])
        rates = {k: v["summary"]["success_rate"] for k, v in report["agents"].items()}
        self.assertEqual(
            rates,
            {"nop": 0, "oracle": 1, "oracle:sometimes": 0.5, "oracle:broken": 0},
        )

    def test_no_verdict_is_a_problem(self):
        report = check_task(self.open(), [0], max_steps=1)
        self.assertIn("no verdict for nop", report["problems"][0])

    def run_cli(self, *args, code=None):
        out = io.StringIO()
        ends = self.assertRaises(SystemExit) if code else contextlib.nullcontext()
        with contextlib.redirect_stdout(out), ends as caught:
            main(["--bundle", str(self.root), "--task", *map(str, args)])
        if code:
            self.assertEqual(caught.exception.code, code)
        return out.getvalue()

    def test_from_the_command_line(self):
        self.solve("policy", LIFT)
        text = self.run_cli("cube-lift", "check", "--episodes", 2)
        self.assertEqual(
            text, "nop: 0 of 2 starts passed\noracle: 2 of 2 starts passed\n"
        )
        text = self.run_cli("cube_lower", "check", "--seeds", "4,5", code=1)
        self.assertIn("nop: 2 of 2 starts passed\noracle: this task has no", text)
        self.assertIn("Problem: The verifier accepts doing nothing", text)
        with tempfile.TemporaryDirectory() as folder:
            file = Path(folder) / "mine.py"
            file.write_text(
                "class Policy:\n    def __init__(self, goal):\n"
                "        self.goal = [float(goal.read_text())]\n"
                "    def __call__(self, now):\n        return self.goal\n"
            )
            goal = Path(folder) / "goal.txt"
            goal.write_text("0.8")
            for policy, passed in (("nop", 0), ("oracle", 1), (file, 1)):
                args = ("--input", f"goal={goal}") if policy == file else ()
                report = json.loads(
                    self.run_cli("cube-lift", "play", policy, "--episodes", 1, *args)
                )
                self.assertEqual(report["summary"]["success_rate"], passed)
        with contextlib.redirect_stderr(io.StringIO()) as error:
            self.run_cli("cube-lower", "play", "oracle", code=2)
        self.assertIn("This task has no solution", error.getvalue())


if __name__ == "__main__":
    unittest.main()
