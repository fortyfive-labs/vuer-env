"""Tasks with a score.py and a verifier.py: the ledger, the runs and the handout."""

import contextlib
import io
import json
import os
import signal
import stat
import subprocess
import sys
import time
import unittest
import warnings
from importlib.util import find_spec
from unittest.mock import patch

import numpy as np
from test_open_env import ENV, OpenEnv
from vuer_env.vector import SyncVecEnv

from vuer_lab.bundles import open_env, open_task, task_env
from vuer_lab.cli import main
from vuer_lab.dash import origin
from vuer_lab.episodes import check_task, evaluate_episodes
from vuer_lab.runs import run_evaluation, verify_run
from vuer_lab.tasks import Ledger
from vuer_lab.tasks.folders import load_scoring

ROOT = sys.platform == "linux" and os.geteuid() == 0
STORED = unittest.skipUnless(find_spec("dreamlake_eval"), "install vuer-lab[eval]")

SCORE = """
class Score:
    needs = {"cube"}

    def __init__(self, scene):
        self.start = scene.entities["cube"].height

    def step(self, scene, ledger):
        height = scene.entities["cube"].height
        ledger.metric("height_m", height)
        ledger.metric("rise_m", height - self.start)
        ledger.metric("reward", height * 2)
"""
VERIFIER = """
LIMIT_M = 0.5


def verify(ledger):
    if ledger["height_m"][0] > 0.35:
        return "not_evaluated", "starts_high"
    held_s = ledger.longest_s(ledger["height_m"] > LIMIT_M)
    ledger.result("held_s", held_s)
    return ("passed", None) if held_s >= 0.03 else ("failed", "not_held")
"""
LIFT = "class Policy:\n    def __call__(self, now):\n        return [0.9]\n"


class Tasks(unittest.TestCase):
    def setUp(self):
        # The tests may themselves run in a GitHub job or on a DreamLake machine.
        ours = ("GITHUB_", "DREAMLAKE_")
        kept = {k: v for k, v in os.environ.items() if not k.startswith(ours)}
        clean = patch.dict(os.environ, kept, clear=True)
        clean.start()
        self.addCleanup(clean.stop)
        catch = warnings.catch_warnings()
        catch.__enter__()
        self.addCleanup(catch.__exit__, None, None, None)
        warnings.simplefilter("ignore")
        bundle = OpenEnv("test_one_env_runs_both_tasks")
        bundle.setUp()
        self.addCleanup(bundle.doCleanups)
        self.bundle, self.root = bundle, bundle.root
        # Starts at 0.3, and with every third seed at 0.4, which is not a fair start.
        start = "options):\n        self.q = np.full(1, 0.4 if (seed or 0) % 3 == 2 else 0.3)"
        text = ENV.replace("options):\n        self.q = np.zeros(1)", start)
        (self.root / "envs/bench/env.py").write_text(text)
        self.folder = self.root / "tasks/cube-raise"
        (self.folder / "oracles").mkdir(parents=True)
        (self.folder / "figures").mkdir()
        for name in ("start", "fail"):
            (self.folder / f"figures/{name}.png").write_bytes(b"png")
        for name, text in {
            "instruction.md": "Raise the cube.\n\n![Start](figures/start.png)\n",
            "verifier.md": "It is held high.\n",
            "score.py": SCORE,
            "verifier.py": VERIFIER,
            "oracles/lift.py": LIFT,
        }.items():
            (self.folder / name).write_text(text)
        entry = {"kind": "task", "uses": ["tasks/cube-raise/"], "deps": {"#bench": {}}}
        bundle.entries["cube-raise"] = entry
        bundle.save()

    def open(self, **options):
        env = open_task(self.root, "cube-raise", **options)
        self.addCleanup(env.close)
        return env

    def cli(self, *args, code=None):
        out = io.StringIO()
        ends = self.assertRaises(SystemExit) if code else contextlib.nullcontext()
        both = contextlib.redirect_stdout(out), contextlib.redirect_stderr(out)
        with both[0], both[1], ends as caught:
            main(["--bundle", str(self.root), "--task", "cube-raise", *map(str, args)])
        if code:
            self.assertEqual(caught.exception.code, code)
        return out.getvalue()


class Scoring(Tasks):
    def test_the_ledger_starts_before_the_policy_and_the_rule_runs_once_at_the_end(
        self,
    ):
        env = self.open()
        rule, calls = env.scoring.verify, []
        env.scoring.verify = lambda ledger: calls.append(ledger.steps) or rule(ledger)
        observation, _ = env.reset(seed=0)
        self.assertEqual(env.scoring.ledger["height_m"].tolist(), [0.3])
        for step in range(5):
            self.assertEqual((env.verified, calls), (False, []))
            observation, reward, _, over, info = env.step([0.9])
            self.assertAlmostEqual(reward, 1.8)
            self.assertAlmostEqual(info["reward_terms"]["reward"], 1.8)
            self.assertEqual(set(observation["actor"]), {"qpos"})
        self.assertTrue(over and env.verified and env.last_verified)
        self.assertEqual((calls, env.failed), ([6], []))
        self.assertEqual(env.scoring.ledger.results, {"held_s": 0.05})

    def test_a_start_that_is_not_fair_has_no_verdict(self):
        report = evaluate_episodes(self.open(), "oracle", [0, 1, 2])
        self.assertEqual([r["success"] for r in report["results"]], [True, True, None])
        self.assertEqual(report["results"][2]["reason"], "starts_high")
        self.assertEqual(report["summary"]["success_rate"], 1.0)

    def test_check(self):
        report = check_task(self.open(), [0, 1, 2])
        self.assertEqual(report["problems"], [])
        rates = [a["summary"]["success_rate"] for a in report["agents"].values()]
        self.assertEqual(
            (list(report["agents"]), rates), (["nop", "oracle:lift"], [0, 1])
        )
        self.assertIn(
            "No start is a fair one", check_task(self.open(), [2])["problems"][0]
        )

    def test_one_world_per_ledger(self):
        def host():
            return open_env(self.root, task="cube_raise")

        batch = SyncVecEnv([host, host])
        hosts = batch.envs
        batch.reset(seed=0)
        for _ in range(5):
            batch.step(np.array([[0.9], [0.1]]))
        self.assertEqual([h.last_verified for h in hosts], [True, False])
        self.assertIsNot(hosts[0].scoring.ledger, hosts[1].scoring.ledger)
        with self.assertRaisesRegex(TypeError, "one environment for each world"):
            Ledger(0.1).metric("height_m", np.zeros(4))

    def test_mistakes_of_the_author(self):
        ledger = Ledger(0.1)
        with self.assertRaisesRegex(ValueError, "not a finite"):
            ledger.metric("a", float("nan"))
        ledger.metric("a", 1)
        ledger.next_step()
        with self.assertRaisesRegex(ValueError, "same metrics"):
            ledger.next_step()
        with self.assertRaisesRegex(KeyError, "score.py wrote no 'b'"):
            ledger["b"]
        (self.folder / "verifier.py").write_text(
            "def verify(ledger):\n    return True\n"
        )
        with self.assertRaisesRegex(ValueError, "must return a verdict"):
            evaluate_episodes(self.open(), "nop", [0])
        (self.folder / "verifier.py").unlink()
        with self.assertRaisesRegex(ValueError, "has no verifier.py"):
            self.open()

    def test_the_rule_can_read_a_file_beside_it(self):
        (self.folder / "answers.json").write_text('{"limit_m": 0.95}')
        rule = self.folder / "verifier.py"
        read = "json.loads((Path(__file__).parent / 'answers.json').read_text())"
        rule.write_text(
            "import json\nfrom pathlib import Path\n"
            + rule.read_text().replace("LIMIT_M = 0.5", f"LIMIT_M = {read}['limit_m']")
        )
        report = evaluate_episodes(self.open(), "oracle", [0])  # it lifts to 0.9
        self.assertEqual(report["results"][0]["reason"], "not_held")

    def test_the_task_names_its_env(self):
        self.bundle.entries["other"] = {"kind": "env", "uses": ["envs/other/"]}
        self.bundle.save()
        self.assertEqual(task_env(self.root, "cube_raise"), "bench")
        self.open()
        with self.assertRaisesRegex(ValueError, "Select a env"):
            open_env(self.root, task="cube_lift")

    def test_the_env_gives_what_a_policy_is_built_from(self):
        path = self.root / "envs/bench/env.py"
        old = "return scene, joint_positions(scene.joint_space)"
        new = (
            "from dataclasses import replace\n    robot = joint_positions(scene.joint_space)\n"
            "    return scene, replace(robot, policy_inputs=lambda env: {'goal': 0.9})"
        )
        path.write_text(path.read_text().replace(old, new))
        policy = self.root / "mine.py"
        policy.write_text(
            "class Policy:\n    def __init__(self, goal):\n        self.goal = [goal]\n"
            "    def __call__(self, now):\n        return self.goal\n"
        )
        for agent, rate in ((policy, 1.0), ("nop", 0.0)):
            report = evaluate_episodes(self.open(), agent, [0])
            self.assertEqual(report["summary"]["success_rate"], rate)


@STORED
class Runs(Tasks):
    def test_from_the_command_line(self):
        out = self.root / "runs/1"
        text = self.cli("evaluate", "oracle", "--episodes", 3, "--out", out)
        self.assertIn("seed 0: passed  held_s=0.05\n", text)
        self.assertIn("seed 2: not_evaluated  starts_high\n2 of 2 fair", text)
        self.assertEqual((out / "reward.txt").read_text(), "1.0\n")
        trials = json.loads((out / "ledger/eval.json").read_text())["trials"]
        self.assertEqual(
            [(trial["nodeId"], trial["caseId"]) for trial in trials],
            [(f"cube-raise[seed-{seed}]", "cube-raise") for seed in range(3)],
        )
        for path, mode in (("ledger", 0o755), ("ledger/events.jsonl", 0o644)):
            self.assertEqual(stat.S_IMODE((out / path).stat().st_mode), mode)
        self.assertIn(
            "already holds a run", self.cli("evaluate", "nop", "--out", out, code=2)
        )
        # Judging again needs neither the simulation nor the env.
        (self.root / "envs/bench/env.py").write_text("raise RuntimeError")
        before = (out / "ledger/events.jsonl").read_bytes()
        text = self.cli("verify", out)
        self.assertIn("seed 0: passed  held_s=0.05\n", text)
        self.assertIn("0 verdicts differ from the run", text)
        rule = self.folder / "verifier.py"
        rule.write_text(rule.read_text().replace("LIMIT_M = 0.5", "LIMIT_M = 0.95"))
        text = self.cli("verify", out)
        self.assertIn("seed 0: failed  (was passed)  not_held", text)
        self.assertIn("2 verdicts differ from the run", text)
        self.assertEqual((out / "ledger/events.jsonl").read_bytes(), before)

    def test_the_folder_is_ready_for_dreamlake_and_one_command_uploads_it(self):
        out = self.root / "run"
        self.cli("evaluate", "oracle", "--episodes", 3, "--out", out)
        report = json.loads((out / "aggregate.json").read_text())
        self.assertTrue(report["complete"])
        self.assertEqual(len(report["rows"]), 3)
        self.assertEqual([view["metric"] for view in report["views"]], ["held_s"])
        for file in [out / ".dreamrc", *out.glob("metric-*/*")]:
            self.assertEqual(stat.S_IMODE(file.stat().st_mode), 0o644)

        tools, said = self.root / "bin", self.root / "said"
        tools.mkdir()
        (tools / "dl").write_text(
            f'#!/bin/sh\necho "$@" >> {said}\n'
            '[ "$2" = create ] && echo "(409) already exists" >&2 && exit 1\n'
            "echo Source: here\n"
        )
        (tools / "dl").chmod(0o755)
        with patch.dict(os.environ, {"PATH": f"{tools}:{os.environ['PATH']}"}):
            self.assertEqual(self.cli("upload", out, "team/runs"), "Source: here\n")
        create, upload = said.read_text().splitlines()
        self.assertIn("create runs --visibility private --namespace team", create)
        self.assertIn(f"--to cube-raise/{report['evaluationId'][:8]} -r", upload)
        self.assertIn("NAMESPACE/SOURCE", self.cli("upload", out, "runs", code=2))

    def test_every_episode_is_one_dash_run_and_a_failure_there_keeps_the_score(self):
        saved, broken = [], []

        def dash(project, task):
            def save(evaluation, result, ledger):
                if broken:
                    raise ConnectionError("no network")
                saved.append((project, task, result["seed"], len(ledger["height_m"])))
                return f"https://dreamlake.ai/{project.replace('/', '/dash/')}/{result['seed']}"

            return save

        with patch("vuer_lab.runs.dash_episodes", dash):
            words = ("evaluate", "oracle", "--episodes", 2, "--dash", "team/arm")
            self.assertIn("--dash needs --out", self.cli(*words, code=2))
            self.cli(*words, "--out", self.root / "a")
            broken.append(True)
            text = self.cli(*words, "--out", self.root / "b")
        self.assertEqual(
            [row[:3] for row in saved], [("team/arm", "cube-raise", i) for i in (0, 1)]
        )
        rows = json.loads((self.root / "a/aggregate.json").read_text())["rows"]
        self.assertEqual(
            [[a["uri"] for a in row["attempt"]["artifacts"]] for row in rows],
            [[f"https://dreamlake.ai/team/dash/arm/{i}"] for i in (0, 1)],
        )
        self.assertIn("2 of 2 fair starts passed\n2 episodes are not in Dash", text)
        self.assertEqual((self.root / "b/reward.txt").read_text(), "1.0\n")

    def test_on_a_dreamlake_machine_nothing_has_to_be_named(self):
        self.addCleanup(os.chdir, os.getcwd())
        os.chdir(self.root)
        asked = []

        def dash(project, task):
            if project.count("/") != 1:
                raise ValueError("not a project")
            asked.append(project)

            def save(evaluation, result, ledger):
                raise ConnectionError("no network")

            return save

        words = ("evaluate", "oracle", "--episodes", 1)
        os.environ["DREAMLAKE_DASH"] = "team/arm"
        with patch("vuer_lab.dash.dash_episodes", dash), patch(
            "vuer_lab.runs.dash_episodes", dash
        ):
            text = self.cli(*words)  # not on a machine: nothing is stored
            self.assertIn("DREAMLAKE_DASH is not used: add --out", text)
            self.assertIn("1 of 1 fair starts passed", text)
            self.assertEqual((asked, (self.root / "outputs").exists()), ([], False))

            os.environ["DREAMLAKE_RUN_DIR"] = str(self.root / "machine")
            text = self.cli(*words)
            self.assertIn("1 episodes are not in Dash, the first: Connection", text)
            self.assertIn("Results: outputs/cube-raise\n", text)
            self.assertEqual(set(asked), {"team/arm"})
            self.assertIn("Results: outputs/cube-raise-2\n", self.cli(*words))
            for folder in ("cube-raise", "cube-raise-2"):
                self.assertTrue((self.root / "outputs" / folder / "cicd.json").exists())

            asked.clear()
            text = self.cli(*words, "--out", "mine", "--dash", "team/other")
            self.assertEqual((set(asked), "Results:" in text), ({"team/other"}, False))
            os.environ["DREAMLAKE_DASH"] = "wrong"
            text = self.cli(*words)
            self.assertIn("DREAMLAKE_DASH is not used: not a project", text)
            self.assertIn("1 of 1 fair starts passed", text)
        with patch("vuer_lab.cli.find_spec", return_value=None):
            self.assertIn("install vuer-lab[eval]", self.cli(*words))

    def test_a_dash_run_knows_its_origin_and_nothing_else(self):
        self.assertEqual(origin(), {})
        os.environ.update(
            DREAMLAKE_RUN_URL="https://dreamlake.ai/run",
            GITHUB_REPOSITORY="team/tasks",
            GITHUB_SHA="abc",
            GITHUB_RUN_ID="7",
            GITHUB_TOKEN="secret",
            DREAMLAKE_API_KEY="secret",
        )
        known = {
            "origin.dreamlake_run": "https://dreamlake.ai/run",
            "origin.repository": "team/tasks",
            "origin.commit": "abc",
            "origin.github_run": "https://github.com/team/tasks/actions/runs/7",
        }
        self.assertEqual(origin(), known)

    def test_a_run_that_is_stopped_can_still_be_shown(self):
        path = self.root / "envs/bench/env.py"
        path.write_text(path.read_text().replace("episode_steps=5", "episode_steps=9"))
        policy, waits = self.root / "slow.py", self.root / "waits"
        policy.write_text(
            "import time\nfrom pathlib import Path\n\n\nclass Policy:\n"
            "    def __call__(self, now):\n"
            f"        if Path({str(waits)!r}).exists():\n            time.sleep(15)\n"
            "        return [0.9]\n"
        )
        start = "from vuer_lab.cli import main; main()"
        self.root.chmod(0o755)  # as root, the policy runs as another user
        for sent, code in ((signal.SIGTERM, 143), (signal.SIGKILL, -9)):
            with self.subTest(sent=sent.name):
                waits.unlink(missing_ok=True)
                out = self.root / sent.name
                words = ["--bundle", self.root, "--task", "cube-raise", "evaluate"]
                words += [policy, "--episodes", 3, "--out", out]
                run = subprocess.Popen(
                    [sys.executable, "-c", start, *map(str, words)],
                    stdout=subprocess.PIPE, stderr=subprocess.DEVNULL, text=True,
                )  # fmt: skip
                self.addCleanup(run.stdout.close)
                self.assertIn("seed 0: passed", run.stdout.readline())
                waits.touch()  # the second or third episode now hangs
                time.sleep(1)
                run.send_signal(sent)
                self.assertEqual(run.wait(10), code)

                shown = json.loads((out / "cicd.json").read_text())
                self.assertEqual(shown["schemaVersion"], "dreamlake.cicd/v1")
                self.assertEqual(len(shown["records"]), 3)
                self.assertEqual(shown["records"][0]["status"], "passed")
                for name in (".dreamrc", "aggregate.json", "ledger/eval.json"):
                    self.assertTrue((out / name).is_file(), name)
                judged = verify_run(out, load_scoring(self.folder).verify)
                self.assertEqual(judged[0]["verdict"], "passed")
                ended = json.loads((out / "ledger/eval.json").read_text())["execution"]
                if sent == signal.SIGTERM:
                    self.assertEqual(ended, "interrupted")
                    self.assertFalse((out / "reward.txt").exists())
                else:
                    self.assertEqual(ended, "running")
                    self.assertEqual((out / "reward.txt").read_text(), "0\n")

                # The policy ended too, so it does not stand in the way of the next one.
                waits.unlink()
                words[-1] = self.root / f"after-{sent.name}"
                after = subprocess.run(
                    [sys.executable, "-c", start, *map(str, words)],
                    capture_output=True, text=True, timeout=60,
                )  # fmt: skip
                self.assertIn("2 of 2 fair starts passed", after.stdout, after.stderr)

    def test_a_run_stored_before_the_file_was_renamed(self):
        out = self.root / "run"
        self.cli("evaluate", "oracle", "--episodes", 1, "--out", out)
        for file in list(out.rglob("cicd.json")):
            old = file.read_text().replace("dreamlake.cicd/v1", "dreamlake.cict/v1")
            file.with_name("cict.json").write_text(old)
            file.unlink()
        self.assertIn("0 verdicts differ from the run", self.cli("verify", out))

    def test_many_steps_are_stored_in_groups_and_read_back_exactly(self):
        path = self.root / "envs/bench/env.py"
        path.write_text(
            path.read_text().replace("episode_steps=5", "episode_steps=250")
        )
        env, out = self.open(), self.root / "run"
        run_evaluation(env, "oracle", [0], out=out)
        events = [json.loads(x) for x in (out / "ledger/events.jsonl").open()]
        groups = [e for e in events if e["type"] == "metric.samples"]
        self.assertEqual([e["step"] for e in groups], [0, 100, 200])
        self.assertEqual(len(groups[2]["samples"]["height_m"]), 51)
        seen = []
        verify_run(out, lambda ledger: seen.append(ledger) or ("passed", None))
        for name, values in env.scoring.ledger.columns.items():
            self.assertEqual(seen[0].columns[name], values)

    def test_a_policy_that_breaks(self):
        policy = self.root / "broken.py"
        policy.write_text(
            "class Policy:\n    def __call__(self, now):\n"
            "        raise ValueError('a\\x00b\\x1b[2J\\nsecond line')\n"
        )
        out = self.root / "run"
        results = run_evaluation(self.open(), policy, [0, 2], out=out)
        # A start that is not fair does not count, whatever the policy does.
        self.assertEqual([r["verdict"] for r in results], ["failed", "not_evaluated"])
        self.assertRegex(results[0]["reason"], "^policy_error: .*second line$")
        again = verify_run(out, load_scoring(self.folder).verify)
        self.assertEqual([r["reason"] for r in again], [r["reason"] for r in results])
        self.assertEqual((out / "reward.txt").read_text(), "0.0\n")

    def test_a_simulation_that_breaks_is_not_a_score(self):
        env, out = self.open(), self.root / "run"
        env.scene.step = None
        with self.assertRaises(TypeError):
            run_evaluation(env, "oracle", [0], out=out)
        self.assertFalse((out / "reward.txt").exists())
        self.assertEqual(verify_run(out, None), [])
        with (out / "ledger/events.jsonl").open("a") as file:
            file.write('{"cut off')
        self.assertEqual(verify_run(out, None), [])
        with self.assertRaisesRegex(FileNotFoundError, "Expected a policy file"):
            run_evaluation(self.open(), "missing.py", [0], out=self.root / "none")
        self.assertFalse((self.root / "none").exists())

    def test_a_task_that_judges_during_the_simulation(self):
        out, file = self.root / "run", self.root / "lift.py"
        file.write_text(LIFT)
        with open_env(self.root, task="cube_lift") as env:
            results = run_evaluation(env, file, [0], out=out)
        self.assertEqual(results[0]["verdict"], "passed")
        with self.assertRaisesRegex(ValueError, "had no score.py"):
            verify_run(out, None)

    def test_a_policy_cannot_read_the_ledger_while_it_runs(self):
        out = self.root / "run"
        spy = self.root / "spy.py"
        spy.write_text(
            "import os, stat\n\n\nclass Policy:\n    def __call__(self, now):\n"
            f"        mode = stat.S_IMODE(os.stat({str(out / 'ledger')!r}).st_mode)\n"
            "        assert mode == 0o700, oct(mode)\n"
            f"        mode = stat.S_IMODE(os.stat({str(out / 'cicd.json')!r}).st_mode)\n"
            "        assert mode == 0o600, oct(mode)\n"
            f"        if os.getuid() == 10001:\n            try:\n"
            f"                open({str(out / 'ledger/events.jsonl')!r})\n"
            "            except PermissionError:\n                return [0.9]\n"
            "            raise AssertionError('read the ledger')\n        return [0.9]\n"
        )
        self.root.chmod(0o755)
        results = run_evaluation(self.open(), spy, [0, 1], out=out)
        self.assertEqual([r["reason"] for r in results], [None, None])


class Handout(Tasks):
    def test_it_holds_the_task_and_not_the_rule(self):
        self.bundle.entries["bench"] |= {
            "uses": ["envs/bench/", "tasks/cube-raise/figures/", "shared.py*"],
            "deps": {"lab/room@1#room": {}},
        }
        self.bundle.entries["cube-raise"]["deps"]["lab/answers@1#a"] = {}
        self.bundle.save()
        (self.root / "shared.py").write_text("")
        for name, deps in (
            ("room@1", {"lab/arm@2": {}}),
            ("arm@2", {}),
            ("answers@1", {}),
        ):
            ref = self.root / ".dreamlake/refs/lab" / name
            ref.mkdir(parents=True)
            entries = {"entries": {"x": {"kind": "scene", "deps": deps}}}
            (ref / "bundle.json").write_text(json.dumps(entries))
        out = self.root / "handout"
        self.assertIn("has 8 files", self.cli("handout", out))
        files = {str(p.relative_to(out)) for p in out.rglob("*") if p.is_file()}
        self.assertEqual(
            files,
            {
                "README.md",
                "bundles.json",
                "shared.py",
                "envs/bench/env.py",
                "tasks/cube-raise/instruction.md",
                "tasks/cube-raise/figures/start.png",
                ".dreamlake/refs/lab/room@1/bundle.json",
                ".dreamlake/refs/lab/arm@2/bundle.json",
            },
        )
        text = "".join((out / f).read_text() for f in files if not f.endswith("png"))
        self.assertNotIn("LIMIT_M", text)
        self.assertNotIn("oracles", text)

    def test_the_agent_can_practise_with_its_own_scoring(self):
        out, own = self.root / "handout", self.root / "own"
        self.cli("handout", out)
        own.mkdir()
        (own / "score.py").write_text(SCORE)
        (own / "verifier.py").write_text(VERIFIER.replace("0.35", "9"))
        policy = own / "policy.py"
        policy.write_text(LIFT)
        with patch.object(self, "root", out):
            self.assertIn("as scoring", self.cli("evaluate", policy, code=2))
            text = self.cli("evaluate", policy, "--scoring", own, "--episodes", 3)
            self.assertIn("3 of 3 fair starts passed", text)
            text = self.cli("evaluate", "oracle", "--scoring", own, code=2)
            self.assertIn("This task has no solution", text)

    def test_it_gives_every_file_that_the_instruction_links(self):
        for name in (
            "notes/part one.md",
            "data.csv",
            "page.html",
            "score.csv",
            "left.txt",
        ):
            (self.folder / name).parent.mkdir(exist_ok=True)
            (self.folder / name).write_text("x")
        (self.folder / "instruction.md").write_text(
            "[a](<notes/part one.md>) [b](notes/part%20one.md#top) [c][d] [e](#here)\n"
            '[f](score.csv "title") <img alt="" src="figures/start.png"> `x[0](y)`\n'
            "```\nz[1](w)\n```\n[d]: data.csv\n[g](https://example.com/verifier.md)\n"
        )
        out = self.root / "handout"
        self.cli("handout", out)
        told = out / "tasks/cube-raise"
        files = {str(p.relative_to(told)) for p in told.rglob("*") if p.is_file()}
        linked = {"notes/part one.md", "data.csv", "score.csv", "figures/start.png"}
        self.assertEqual(files, linked | {"instruction.md"})
        (self.folder / "instruction.md").write_text("[a](missing.txt)")
        text = self.cli("handout", self.root / "other", code=2)
        self.assertIn("links missing.txt, which is not a file", text)

    def test_names_that_are_never_for_the_agent(self):
        names = (
            "verifier.py",
            "verifiers.py",
            "Verifier_limits.yaml",
            "ANSWERS.yaml",
            "answers/1.txt",
            "answer.txt",
            "score.py",
            "Oracles/lift.py",
        )
        out, instruction = self.root / "handout", self.folder / "instruction.md"
        text = instruction.read_text()
        for name in names:
            with self.subTest(name):
                file = self.folder / "deep" / name
                file.parent.mkdir(parents=True, exist_ok=True)
                file.write_text("x")
                instruction.write_text(f"{text}[more](deep/{name})\n")
                message = self.cli("handout", out, code=2)
                self.assertIn(f"links deep/{name}, which the agent must not", message)
                instruction.write_text(text)
                file = self.root / "envs/bench" / name
                file.parent.mkdir(exist_ok=True)
                file.write_text("x")
                message = self.cli("handout", out, code=2)
                self.assertIn(f"must not see: ['envs/bench/{name}']", message)
                file.unlink()
                self.assertFalse(out.exists())
        # A file under another name is still the same file.
        (self.folder / "hint.md").symlink_to(self.folder / "verifier.md")
        instruction.write_text(f"{text}[more](hint.md)\n")
        self.assertIn("must not see", self.cli("handout", out, code=2))

    def test_a_task_may_be_called_answer(self):
        self.folder.rename(self.root / "tasks/answer-phone")
        self.bundle.entries["cube-raise"]["uses"] = ["tasks/answer-phone/"]
        self.bundle.save()
        self.cli("handout", self.root / "handout")
        self.assertTrue(
            (self.root / "handout/tasks/answer-phone/instruction.md").is_file()
        )

    def test_it_refuses_what_would_give_the_rule_away(self):
        out = self.root / "handout"
        instruction = self.folder / "instruction.md"
        text = instruction.read_text()
        for link in ("verifier.md", "../cube-lift/instruction.md"):
            instruction.write_text(f"{text}[more]({link})\n")
            self.assertRegex(self.cli("handout", out, code=2), "must not see|outside")
            self.assertFalse(out.exists())
        instruction.write_text(f"{text}[web](https://example.com/a)\n")
        (self.root / "envs/bench/verifier.py").write_text("")
        self.assertIn("must not see", self.cli("handout", out, code=2))
        self.assertFalse(out.exists())


if __name__ == "__main__":
    unittest.main()
