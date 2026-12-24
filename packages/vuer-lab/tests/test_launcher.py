"""Trials run in their own processes, and every outcome is recorded."""

import json
import os
import signal
import subprocess
import sys
import tempfile
import time
import unittest
from pathlib import Path

from vuer_lab import launcher
from vuer_lab.cli import main
from vuer_lab.config import configured, sweep

TARGET = "test/launcher-v0"
TOKEN = "launcher-secret-token"
CLI = "from vuer_lab.cli import main; main()"

# Registering this bundle replaces training with a scripted trial, chosen by seed in
# modes.json. Only trials that register the bundle themselves can therefore succeed.
SCRIPTED = """
import json, os, signal, subprocess, sys, time, types
from pathlib import Path

HERE = Path(__file__).parent

def train(cfg):
    run = Path(cfg.output)
    run.mkdir(parents=True, exist_ok=False)
    (run / "params.json").write_text(json.dumps(vars(cfg)))
    (HERE / f"pid-{cfg.seed}").write_text(str(os.getpid()))
    print("training seed", cfg.seed)
    mode = json.loads((HERE / "modes.json").read_text()).get(str(cfg.seed), "ok")
    if mode == "raise":
        print("token", os.environ["VUER_ENV_TOKEN"])
        raise RuntimeError("boom " + os.environ["VUER_ENV_TOKEN"])
    if mode == "segfault":
        os.kill(os.getpid(), signal.SIGSEGV)
    if mode == "exit":
        os._exit(0)
    if mode == "meet":
        (HERE / f"here-{cfg.seed}").touch()
        deadline = time.monotonic() + 10
        while len(list(HERE.glob("here-*"))) < 2:
            assert time.monotonic() < deadline, "trials did not overlap"
            time.sleep(0.01)
    if mode in ("hang", "stubborn"):
        if mode == "stubborn":
            signal.signal(signal.SIGINT, signal.SIG_IGN)
        helper = subprocess.Popen([sys.executable, "-c", "import time; time.sleep(60)"])
        (HERE / f"helper-{cfg.seed}").write_text(str(helper.pid))
        time.sleep(60)
    (run / "policy.pt").touch()
    if mode == "crash_after":
        import atexit
        atexit.register(os.kill, os.getpid(), signal.SIGSEGV)
    return run / "policy.pt"

def register():
    sys.modules["vuer_lab.training"] = types.SimpleNamespace(train=train)
    return "test/launcher-v0"
"""

REAL = """
import numpy as np
from vuer_env import Env, EnvSpec, registry
from vuer_env.spaces import Box

class Still(Env):
    spec = EnvSpec(backend="sim")
    action_space = Box(-1, 1, shape=(1,), dtype=np.float32)
    observation_space = Box(-1, 1, shape=(1,), dtype=np.float32)
    def reset(self, *, seed=None, options=None):
        return np.zeros(1, np.float32), {}
    def step(self, action, *, modes=None, dt=None):
        return np.zeros(1, np.float32), 0.0, False, False, {}
    def close(self):
        pass

def register():
    registry.register("test/launcher-v0", Still)
    return "test/launcher-v0"
"""


def alive(pid):
    try:
        state = Path(f"/proc/{pid}/stat").read_text().rpartition(")")[2].split()[0]
    except FileNotFoundError:
        return False
    return state != "Z"


@unittest.skipUnless(sys.platform.startswith("linux"), "process checks need /proc")
class LauncherTests(unittest.TestCase):
    def setUp(self):
        directory = tempfile.TemporaryDirectory(prefix="vuer-lab-launch-")
        self.addCleanup(directory.cleanup)
        self.root = Path(directory.name).resolve()
        self.bundle = self.root / "bundle"
        self.bundle.mkdir()
        entries = {
            "sim": {"kind": "backend", "path": "backend.py"},
            "still": {
                "kind": "task",
                "backends": {"local": "#sim"},
                "defaultBackend": "local",
            },
        }
        (self.bundle / "bundle.json").write_text(json.dumps({"entries": entries}))
        (self.bundle / "backend.py").write_text(SCRIPTED)
        self.modes({})
        self.plan = self.root / "plan.jsonl"
        self.results = self.root / "plan.results.jsonl"

    def modes(self, modes):
        (self.bundle / "modes.json").write_text(json.dumps(modes))

    def write_plan(self, seeds, **values):
        base = {
            "target": TARGET,
            "experiment": "demo",
            "output": str(self.root / "runs"),
            **values,
        }
        runs = list(sweep(base, {"seed": list(seeds)}))
        self.plan.write_text("".join(json.dumps(vars(cfg)) + "\n" for cfg in runs))
        return runs

    def start(self, *args):
        process = subprocess.Popen(
            [sys.executable, "-c", CLI, "--bundle", "bundle", *args],
            cwd=self.root,
            env={**os.environ, "VUER_ENV_TOKEN": TOKEN},
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            text=True,
            start_new_session=True,
        )
        self.addCleanup(process.communicate)
        self.addCleanup(process.kill)
        return process

    def cli(self, *args):
        process = self.start(*args)
        out, err = process.communicate(timeout=25)
        return process.returncode, out, err

    def launch(self, *args):
        return self.cli("launch", "plan.jsonl", *args)

    def rows(self, path=None):
        """The latest record of each trial, in plan order."""
        rows = {}
        for line in (path or self.results).read_text().splitlines():
            row = json.loads(line)
            rows[row["trial"]] = row
        return list(rows.values())

    def wait_for(self, *names):
        deadline = time.monotonic() + 15
        while not all((self.bundle / n).is_file() for n in names) or not all(
            (self.bundle / n).read_text() for n in names
        ):
            self.assertLess(time.monotonic(), deadline, names)
            time.sleep(0.02)
        return [int((self.bundle / name).read_text()) for name in names]

    def assert_gone(self, pids, timeout=5):
        deadline = time.monotonic() + timeout
        while any(alive(pid) for pid in pids):
            self.assertLess(time.monotonic(), deadline, "a trial process is orphaned")
            time.sleep(0.02)

    def test_failures_stay_in_their_own_trial(self):
        self.write_plan(range(5))
        self.modes({1: "raise", 2: "segfault", 3: "exit"})
        code, out, err = self.launch()
        self.assertEqual(code, 1, err)
        rows = self.rows()
        self.assertEqual(
            [row["status"] for row in rows],
            ["succeeded", "failed", "failed", "failed", "succeeded"],
        )
        self.assertEqual(
            out.splitlines(), [rows[0]["checkpoint"], rows[4]["checkpoint"]]
        )
        self.assertEqual([row["exit_code"] for row in rows], [0, 1, None, 0, 0])
        self.assertEqual(rows[1]["error"], "RuntimeError: boom [redacted]")
        self.assertEqual(rows[2]["signal"], "SIGSEGV")
        self.assertIn("before training finished", rows[3]["error"])
        self.assertIn("2 succeeded, 3 failed", err)
        for seed, row in enumerate(rows):
            self.assertEqual(row["log"], row["output"] + ".log")
            self.assertIn(f"training seed {seed}", Path(row["log"]).read_text())
            self.assertGreater(row["duration_seconds"], 0)
        self.assertIn("Traceback", Path(rows[1]["log"]).read_text())
        for path in self.root.rglob("*"):
            if path.is_file():
                self.assertNotIn(TOKEN.encode(), path.read_bytes(), path)
        self.assertNotIn(TOKEN, out + err)

    def test_success_survives_a_crash_during_shutdown(self):
        self.write_plan([0])
        self.modes({0: "crash_after"})
        code, _, err = self.launch()
        self.assertEqual(code, 0, err)
        row = self.rows()[0]
        self.assertEqual((row["status"], row["signal"]), ("succeeded", "SIGSEGV"))

    def test_jobs_overlap(self):
        self.write_plan([0, 1])
        self.modes({0: "meet", 1: "meet"})
        code, out, err = self.launch("--jobs", "2")
        self.assertEqual(code, 0, err)
        self.assertEqual(len(out.splitlines()), 2)

    def test_rerun_failed_uses_new_directories(self):
        for suffix in ("{id}", ""):
            with self.subTest(run_suffix=suffix):
                self.results.unlink(missing_ok=True)
                self.write_plan(
                    range(3),
                    run_suffix=suffix,
                    output=str(self.root / f"runs-{suffix or 'fixed'}"),
                    dash_prefix="team/project",
                )
                self.assertEqual(self.launch("--rerun-failed")[0], 2)
                self.modes({1: "raise", 2: "raise"})
                self.assertEqual(self.launch()[0], 1)
                first = self.rows()
                before = Path(first[1]["log"]).read_text()

                self.modes({2: "raise"})
                code, out, err = self.launch("--rerun-failed")
                self.assertEqual(code, 1, err)
                second = self.rows()
                self.assertEqual(
                    [row["status"] for row in second],
                    ["succeeded", "succeeded", "failed"],
                )
                self.assertEqual(out.splitlines(), [second[1]["checkpoint"]])
                self.assertEqual(first[0], second[0])
                self.assertEqual(Path(first[1]["log"]).read_text(), before)
                self.assertNotEqual(first[1]["output"], second[1]["output"])
                params = [
                    json.loads((Path(rows[1]["output"]) / "params.json").read_text())
                    for rows in (first, second)
                ]
                self.assertNotEqual(params[0]["dash_prefix"], params[1]["dash_prefix"])
                self.assertIn("/seed-1/", params[1]["dash_prefix"])
                # train() resolves the locations once more, which must not move them.
                self.assertEqual(
                    configured(params[1]).dash_prefix, params[1]["dash_prefix"]
                )

                self.modes({})
                self.assertEqual(self.launch("--rerun-failed")[0], 0)
                code, out, err = self.launch("--rerun-failed")
                self.assertEqual((code, out), (0, ""))
                self.assertIn("Every trial", err)

    def test_used_fixed_paths_are_rejected_before_anything_runs(self):
        runs = self.write_plan([0, 1], run_suffix="")
        Path(runs[1].output).mkdir(parents=True)
        code, _, err = self.launch()
        self.assertEqual(code, 2)
        self.assertIn("already has a run", err)
        self.assertFalse(self.results.exists())

    def test_bundle_is_registered_in_the_child(self):
        (self.bundle / "backend.py").write_text(REAL)
        (self.root / "run.json").write_text(
            json.dumps(
                {
                    "rollout_steps": 4,
                    "total_steps": 4,
                    "hidden_dims": [8],
                    "output": "o",
                }
            )
        )
        (self.root / "axes.json").write_text('{"seed": [3]}')
        code, out, err = self.cli("sweep", "run.json", "axes.json", "--run")
        self.assertEqual(code, 0, err)
        self.assertTrue((self.root / out.strip()).is_file())
        saved = next(self.root.glob("o/**/sweep-*.results.jsonl"))
        self.assertEqual(self.rows(saved)[0]["status"], "succeeded")

    def test_interrupt_stops_trials_and_their_helpers(self):
        self.write_plan(range(3))
        self.modes({0: "hang", 1: "hang"})
        process = self.start("launch", "plan.jsonl", "--jobs", "2")
        pids = self.wait_for("pid-0", "pid-1", "helper-0", "helper-1")
        for pid in pids[:2]:
            self.assertNotIn(TOKEN, Path(f"/proc/{pid}/cmdline").read_text())
        second = self.launch("--rerun-failed")
        self.assertEqual(second[0], 2)
        self.assertIn("Another launch", second[2])
        process.send_signal(signal.SIGINT)
        out, err = process.communicate(timeout=8)
        self.assertEqual((process.returncode, out), (130, ""), err)
        self.assert_gone(pids)
        self.assertEqual(
            [row["status"] for row in self.rows()],
            ["interrupted", "interrupted", "not_started"],
        )
        self.assertIn("2 interrupted, 1 not started", err)
        self.modes({})
        code, out, err = self.launch("--rerun-failed", "--jobs", "3")
        self.assertEqual((code, len(out.splitlines())), (0, 3), err)

    def test_second_signal_kills_a_trial_that_ignores_the_first(self):
        self.write_plan([0])
        self.modes({0: "stubborn"})
        process = self.start("launch", "plan.jsonl")
        pids = self.wait_for("pid-0", "helper-0")
        process.send_signal(signal.SIGTERM)
        time.sleep(0.3)
        self.assertTrue(alive(pids[0]))
        process.send_signal(signal.SIGINT)
        process.communicate(timeout=5)
        self.assertEqual(process.returncode, 143)
        self.assert_gone(pids)
        self.assertEqual(self.rows()[0]["status"], "interrupted")

    def test_trials_stop_when_the_launcher_is_killed(self):
        self.write_plan([0])
        self.modes({0: "hang"})
        process = self.start("launch", "plan.jsonl")
        pids = self.wait_for("pid-0", "helper-0")
        process.kill()
        process.wait()
        self.assert_gone(pids)
        self.assertEqual(self.rows()[0]["status"], "running")
        with self.results.open("a") as ledger:
            ledger.write('{"trial": "cut o')
        self.modes({})
        self.assertEqual(self.launch("--rerun-failed")[0], 0)
        self.assertEqual(
            json.loads(self.results.read_text().splitlines()[-1])["status"], "succeeded"
        )

    def test_invalid_plans_launch_nothing(self):
        self.write_plan([0])
        row = json.loads(self.plan.read_text())
        self.plan.write_text(json.dumps(row) + "\n" + json.dumps({**row, "epochs": 0}))
        with self.assertRaises(SystemExit) as exit_:
            main(["launch", str(self.plan)])
        self.assertEqual(exit_.exception.code, 2)
        self.assertFalse(self.results.exists())
        self.assertFalse((self.root / "runs").exists())

    def test_secrets_split_across_reads_are_redacted(self):
        read, write = os.pipe()
        log = self.root / "log"
        with log.open("wb") as target:
            copier = launcher.threading.Thread(
                target=launcher._copy_log,
                args=(os.fdopen(read, "rb"), target, [TOKEN.encode()]),
            )
            copier.start()
            for part in (b"a laun", b"cher-secret", b"-token b laun"):
                os.write(write, part)
                time.sleep(0.05)
            os.close(write)
            copier.join()
        self.assertEqual(log.read_text(), "a [redacted] b laun")


if __name__ == "__main__":
    unittest.main()
