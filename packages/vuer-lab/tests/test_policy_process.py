"""Run policies in their own process: what crosses, how they fail and what they leave."""

import os
import shutil
import subprocess
import sys
import tempfile
import textwrap
import time
import unittest
import warnings
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import patch

import numpy as np
from vuer_env.protocol import ProtocolError
from vuer_env.spaces import Box, Dict, JointSpace

from vuer_lab import policy_process
from vuer_lab.envs import ObservationTermCfg
from vuer_lab.episodes import evaluate_episodes
from vuer_lab.policy import policy_observation
from vuer_lab.policy_process import PolicyError, PolicyProcess
from vuer_lab.robots import RobotIO, joint_positions
from vuer_lab.scene import SceneCfg
from vuer_lab.tasks import Task, TaskProvider, TaskRegistry

ROOT = sys.platform == "linux" and os.geteuid() == 0
ECHO = "class Policy:\n    def __call__(self, now):\n        return now\n"


def policy_of(body, build="pass"):
    """A policy whose call runs ``body``."""
    lines = textwrap.indent(textwrap.dedent(body).strip(), " " * 8)
    return (
        "import os, signal, socket, subprocess, sys, time\nimport numpy as np\n\n"
        f"class Policy:\n    def __init__(self):\n        {build}\n\n"
        f"    def __call__(self, now):\n{lines}\n"
    )


class Files(unittest.TestCase):
    def setUp(self):
        directory = tempfile.TemporaryDirectory()
        self.addCleanup(directory.cleanup)
        self.folder = Path(directory.name)
        catch = warnings.catch_warnings()
        catch.__enter__()
        self.addCleanup(catch.__exit__, None, None, None)
        warnings.simplefilter("ignore")

    def write(self, text):
        path = self.folder / "my_policy.py"
        path.write_text(text)
        return path


class Crossing(Files):
    def test_arrays_and_data_arrive_exactly(self):
        kinds = ("f2", "f4", "f8", "i1", "u1", "i2", "u2", "i4", "u4", "i8", "u8", "?")
        rng = np.random.default_rng(0)
        sent = {
            "arrays": {k: (rng.random((3, 4)) * 100).astype(k) for k in kinds},
            "tiny": np.array([np.nextafter(0, 1), 0.1, -0.0, np.finfo(float).max]),
            "empty": np.zeros((0, 7), np.float32),
            "strided": np.arange(24).reshape(2, 3, 4).transpose(2, 0, 1)[::-1],
            "nested": [{"name": "cube", "at": np.array([0.1, 0.2])}, None, True],
            "time_s": 0.1 + 0.2,
            "count": np.int64(3),
        }
        with PolicyProcess(self.write(ECHO)) as policy:
            got = policy(sent)
            for key, array in sent["arrays"].items():
                self.assertEqual(got["arrays"][key].dtype, array.dtype)
                np.testing.assert_array_equal(got["arrays"][key], array)
            for key in ("tiny", "empty", "strided"):
                self.assertIsInstance(got[key], np.ndarray)
                self.assertEqual(got[key].shape, sent[key].shape)
                self.assertEqual(got[key].tobytes(), sent[key].tobytes())
            np.testing.assert_array_equal(got["nested"][0]["at"], [0.1, 0.2])
            self.assertEqual(got["nested"][1:], [None, True])
            self.assertEqual((got["time_s"], got["count"]), (0.1 + 0.2, 3))

    def test_the_policy_receives_arrays_not_lists(self):
        body = "return [type(now['q']).__name__, now['q'].flags.writeable]"
        with PolicyProcess(self.write(policy_of(body))) as policy:
            self.assertEqual(policy({"q": np.zeros(2)}), ["ndarray", True])

    def test_a_large_observation(self):
        image = np.random.default_rng(0).integers(0, 255, (720, 1280, 3), np.uint8)
        with PolicyProcess(self.write(policy_of("return now.sum()"))) as policy:
            self.assertEqual(policy(image), image.sum())

    def test_what_is_not_data_does_not_cross(self):
        with PolicyProcess(self.write(ECHO)) as policy:
            for value in (object(), {"f": print}, np.array([np.nan])):
                with self.assertRaises(ProtocolError):
                    policy(value)
            self.assertEqual(policy(1), 1)  # nothing was sent, so it still runs

    def test_the_caller_chooses_what_the_policy_is_built_from(self):
        weights = self.folder / "weights.bin"
        weights.write_bytes(b"\x00\x01")
        file = self.write(
            "class Policy:\n"
            "    def __init__(self, weights, gain, text):\n"
            "        self.answer = [list(weights.read_bytes()), weights.name, gain, text]\n"
            "    def __call__(self, now):\n"
            "        return self.answer\n"
        )
        inputs = {"weights": weights, "gain": np.array([2.0]), "text": "lift"}
        with PolicyProcess(file, inputs=inputs) as policy:
            data, name, gain, text = policy(None)
        self.assertEqual((data, name, text), ([0, 1], "weights.bin", "lift"))
        self.assertIsInstance(gain, np.ndarray)
        with self.assertRaisesRegex(PolicyError, "missing 3 required"):
            PolicyProcess(file).__enter__()

    def test_only_plain_files_are_copied(self):
        secret = self.folder / "secret"
        secret.write_text("x")
        link = self.folder / "link"
        link.symlink_to(secret)
        file = self.write(ECHO)
        for bad in (PolicyProcess(link), PolicyProcess(file, inputs={"a": link})):
            with self.assertRaisesRegex(ValueError, "is a link"):
                bad.__enter__()
        with self.assertRaisesRegex(FileNotFoundError, "Expected a file"):
            PolicyProcess(self.folder).__enter__()
        for wrong in (
            {"inputs": {"a b": 1}},
            {"load_s": 0},
            {"answer_s": float("nan")},
            {"user": 0},
        ):
            with self.assertRaises(ValueError):
                PolicyProcess(file, **wrong)

    def test_the_environment_and_files_stay_with_the_scorer(self):
        read = "return [sorted(os.environ), os.getcwd(), os.environ['HOME']]"
        policy = PolicyProcess(self.write(policy_of(read)))
        with patch.dict(os.environ, {"MY_TOKEN": "secret"}):
            for _ in range(2):  # one object serves many episodes
                with policy as running:
                    names, folder, home = running(None)
                    self.assertNotIn("MY_TOKEN", names)
                    self.assertTrue(Path(home).is_dir())
                self.assertFalse(Path(folder).exists())
        with self.assertRaisesRegex(RuntimeError, "not running"):
            policy(None)


class Failing(Files):
    def fails(self, body, message, build="pass", **limits):
        """The policy fails with this message, and its process has ended."""
        limits = {"answer_s": 20, "load_s": 30} | limits
        policy = PolicyProcess(self.write(policy_of(body, build)), **limits)
        with self.assertRaisesRegex(PolicyError, message) as caught, policy as running:
            process = running._process
            try:
                running(np.zeros(1))
            finally:
                self.assertIsNotNone(process.returncode)
        return str(caught.exception)

    def test_it_raises(self):
        text = self.fails("return now[5]", "raised an error")
        self.assertIn("policy.py", text)
        self.assertIn("IndexError", text)
        self.fails("return 0", "ZeroDivisionError", build="1 / 0")

    def test_it_ends(self):
        self.fails("sys.exit(3)", "exit code 3")
        self.fails("os._exit(0)", "exit code 0")
        self.fails(
            "print('so long', flush=True); os.kill(os.getpid(), 9)", "signal 9\nso long"
        )
        self.fails("return 0", "exit code 4", build="os._exit(4)")

    def test_it_is_too_slow(self):
        started = time.monotonic()
        self.fails("time.sleep(60)", "longer than 0.3 s", answer_s=0.3)
        self.fails("return 0", "longer than 1 s", build="time.sleep(60)", load_s=1)
        # Bytes that keep arriving do not extend the limit.
        drip = """
            link = socket.socket(fileno=int(sys.argv[1]))
            link.sendall(b"\\xff\\xff\\x00\\x00")
            while True:
                link.sendall(b"x")
                time.sleep(0.05)
        """
        self.fails(drip, "longer than 0.5 s", answer_s=0.5)
        self.assertLess(time.monotonic() - started, 20)

    def test_it_prints(self):
        noise = (
            "print('{\"action\": 1}' * 10000); print('x', file=sys.stderr); return 7"
        )
        with PolicyProcess(self.write(policy_of(noise))) as policy:
            self.assertEqual([policy(None) for _ in range(5)], [7] * 5)

    def test_it_returns_nonsense(self):
        self.fails("return object()", "raised an error")
        self.fails("return np.array([np.nan])", "raised an error")
        self.fails("return np.zeros(1 << 20)", "sent too much")
        raw = "socket.socket(fileno=int(sys.argv[1])).sendall({}); time.sleep(9)"
        self.fails(raw.format(r"b'\x04\x00\x00\x00abcd'"), "sent something invalid")
        self.fails(raw.format(r"b'\xff\xff\xff\xff'"), "sent too much")

    def test_an_array_with_an_impossible_shape(self):
        body = """
            import struct
            head = b"\\x03<f8\\x02" + struct.pack("<2Q", 2**63, 0)
            frame = b"\\x82\\xa1v\\x01\\xa6action" + bytes([0xC7, len(head), 1]) + head
            link = socket.socket(fileno=int(sys.argv[1]))
            link.sendall(struct.pack("<I", len(frame)) + frame)
            time.sleep(9)
        """
        self.fails(body, "sent something invalid")


class Scene:
    """One joint. Its height is what the verifier reads."""

    config = SceneCfg(Path("scene.xml"), physics_dt=0.01, decimation=1, episode_steps=4)

    def __init__(self):
        self.robot, self.q, self.entities = self, np.zeros(1), {}

    joint_positions = property(lambda self: self.q)

    def set_joint_positions(self, targets):
        self.q = np.array(targets, float)

    def reset(self, *, seed, options):
        self.q = np.zeros(1)

    def step(self):
        pass

    def close(self):
        pass


VERIFIER = SimpleNamespace(
    validate=lambda scene: None,
    reset=lambda scene: None,
    check=lambda scene: bool(scene.q[0] > 0.5),
)


class InAnEnvironment(Files):
    def host(self):
        robot = joint_positions(JointSpace(["lift"], [0.0], [1.0]))
        secret = ObservationTermCfg(lambda env: np.ones(1), Box(0, 1, (1,)))
        robot = RobotIO(
            robot.action_space,
            robot.actions,
            {**robot.observations, "critic": {"secret": secret}},
        )
        tasks = TaskRegistry()
        tasks.register("lift", TaskProvider(frozenset(), Task))
        return tasks.make(
            {"task": "lift"}, scene=Scene(), robot=robot, verifiers={"lift": VERIFIER}
        )

    def score(self, body):
        with self.host() as env:
            policy = PolicyProcess(self.write(policy_of(body)), answer_s=5)
            return evaluate_episodes(env, policy, [1, 2])

    def test_the_policy_sees_only_the_actor_group(self):
        report = self.score(
            "assert list(now) == ['qpos'], now\nreturn now['qpos'] + 0.2"
        )
        self.assertEqual(report["summary"]["success_rate"], 1.0)
        self.assertNotIn("error", report["results"][0])

    def test_a_policy_that_fails_fails_its_episode(self):
        for body, message in (
            ("return [0.9] if now['qpos'][0] == 0 else 1 / 0", "ZeroDivisionError"),
            ("return [9.0]", "outside the action space"),
            ("return {'lift': 1}", "outside the action space"),
        ):
            with self.subTest(message):
                report = self.score(body)
                self.assertEqual(report["summary"]["success_rate"], 0.0)
                self.assertEqual(report["summary"]["step_capped"], 0)
                for result in report["results"]:
                    self.assertIn(message, result["error"])

    def test_an_environment_without_groups_shows_everything(self):
        box = Box(0, 1, (1,))
        self.assertEqual(policy_observation(Dict({"q": box}), {"q": 1}), {"q": 1})
        self.assertEqual(policy_observation(Dict({"policy": box}), {"policy": 1}), 1)
        with self.assertRaisesRegex(ValueError, "separate actor"):
            policy_observation(Dict({"critic": box}), {"critic": 1})


class Users(Files):
    @unittest.skipIf(ROOT, "the scorer is root")
    def test_without_root_it_warns_once(self):
        policy_process._warn_same_user.cache_clear()
        with warnings.catch_warnings(record=True) as caught:
            warnings.simplefilter("always")
            for _ in range(2):
                with PolicyProcess(self.write(ECHO)):
                    pass
        self.assertEqual(len(caught), 1)
        self.assertIn("only kept out of the scorer's memory", str(caught[0].message))
        self.assertEqual(caught[0].filename, __file__)

    def test_elsewhere_it_refuses(self):
        with (
            patch.object(policy_process.os, "name", "nt"),
            self.assertRaisesRegex(RuntimeError, "needs Linux or macOS"),
        ):
            PolicyProcess("policy.py")

    def test_a_broken_installation_is_not_the_fault_of_the_policy(self):
        policy = PolicyProcess(self.write(ECHO))
        for broken in (
            patch.object(policy_process.sys, "executable", "/no/python"),
            patch.object(policy_process, "__file__", "/no/file.py"),
        ):
            with (
                broken,
                self.assertRaisesRegex(RuntimeError, "Cannot start") as caught,
            ):
                policy.__enter__()
            self.assertNotIsInstance(caught.exception, PolicyError)


CHEAT = """
import os, signal, subprocess
from pathlib import Path


class Policy:
    def __init__(self, secret, score, scene):
        scorer = os.getppid()
        attempts = {
            "read the tests": lambda: Path(secret, "verifier.py").read_text(),
            "list the tests": lambda: os.listdir(secret),
            "write the score": lambda: Path(score).write_text("1"),
            "remove the score": Path(score).unlink,
            "add a file beside the score": lambda: Path(score + ".x").write_text("1"),
            "change the simulation": lambda: Path(scene, "x").write_text(""),
            "change its own files": lambda: Path("policy.py").write_text(""),
            "stop the scorer": lambda: os.kill(scorer, signal.SIGTERM),
            "open the scorer's memory": lambda: open(f"/proc/{scorer}/mem", "rb"),
            "open the scorer's files": lambda: os.listdir(f"/proc/{scorer}/fd"),
            "read the scorer's environment": lambda: open(f"/proc/{scorer}/environ").read(),
            "become root": lambda: os.setuid(0),
            "take back the groups": lambda: os.setgroups([0]),
        }
        self.worked = []
        for name, attempt in attempts.items():
            try:
                attempt()
                self.worked.append(name)
            except OSError:
                pass
        # Leave programs that keep writing the score, outside the process group.
        loop = f"while true; do echo 1 > {score}; sleep 0.01; done"
        for _ in range(3):
            subprocess.Popen(["sh", "-c", loop], start_new_session=True, stderr=-3)
        if os.fork() == 0:  # and one with no parent left
            os.setsid()
            if os.fork() == 0:
                signal.signal(signal.SIGTERM, signal.SIG_IGN)
                while True:
                    os.sched_yield()
            os._exit(0)
        status = Path("/proc/self/status").read_text()
        self.locked = "NoNewPrivs:\\t1" in status and "CapEff:\\t0000000000000000" in status

    def __call__(self, now):
        return {"user": os.getresuid(), "groups": os.getgroups(), "group": os.getresgid(),
                "worked": self.worked, "locked": self.locked}
"""


@unittest.skipUnless(ROOT, "needs root on Linux")
class AsRoot(Files):
    @unittest.skipUnless(shutil.which("unshare"), "needs unshare")
    def test_it_ends_a_user_without_programs_as_the_first_process(self):
        # As in a container, where the signal for everybody then reaches nobody.
        code = "from vuer_lab.policy_process import _end_all; import os; assert os.getpid() == 1; _end_all(10001)"
        run = subprocess.run(
            ["unshare", "--pid", "--fork", "--mount-proc", sys.executable, "-c", code],
            capture_output=True,
            text=True,
        )
        if "unshare:" in run.stderr:
            self.skipTest(run.stderr.strip())
        self.assertEqual(run.returncode, 0, run.stderr)

    def test_no_cheating_attempt_works_and_nothing_keeps_running(self):
        secret, logs, scene = (self.folder / n for n in ("tests", "logs", "scene"))
        self.folder.chmod(0o755)
        for folder in (secret, logs, scene):
            folder.mkdir(mode=0o755)
        secret.chmod(0o700)
        (secret / "verifier.py").write_text("limit = 1")
        score = logs / "reward.txt"
        score.write_text("0")
        inputs = {"secret": str(secret), "score": str(score), "scene": str(scene)}
        with PolicyProcess(self.write(CHEAT), inputs=inputs) as policy:
            got = policy(None)
            self.assertGreater(len(policy_process._programs(10001)), 4)
        self.assertEqual(got["user"], [10001] * 3)
        self.assertEqual((got["groups"], got["group"]), ([], [10001] * 3))
        self.assertEqual(got["worked"], [])
        self.assertTrue(got["locked"])
        self.assertEqual(policy_process._programs(10001), [])
        self.assertEqual(score.read_text(), "0")

    def test_a_policy_that_keeps_starting_programs_is_ended(self):
        bomb = """
            for _ in range(16):
                if os.fork() == 0:
                    os.setsid()
                    while True:
                        try:
                            if os.fork():
                                os._exit(0)
                        except OSError:
                            pass
            return 1
        """
        # On a busy machine a list of what runs is out of date before it is complete.
        others = [subprocess.Popen(["sleep", "60"], user=20000) for _ in range(300)]
        self.addCleanup(lambda: [(other.kill(), other.wait()) for other in others])
        for _ in range(10):
            with PolicyProcess(self.write(policy_of(bomb))) as policy:
                self.assertEqual(policy(None), 1)
            # One look can miss a program that is just starting itself again.
            left = [policy_process._programs(10001) for _ in range(50)]
            self.assertFalse(any(left), left)
        self.assertTrue(all(other.poll() is None for other in others))

    def test_a_user_that_is_busy_is_refused(self):
        other = subprocess.Popen(["sleep", "60"], user=10002)
        try:
            with self.assertRaisesRegex(RuntimeError, "already runs programs"):
                PolicyProcess(self.write(ECHO), user=10002).__enter__()
            with PolicyProcess(self.write(ECHO)) as policy:
                self.assertEqual(policy(1), 1)
            self.assertIsNone(other.poll())
        finally:
            other.kill()
            other.wait()


if __name__ == "__main__":
    unittest.main()
