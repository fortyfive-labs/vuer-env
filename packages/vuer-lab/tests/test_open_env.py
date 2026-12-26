"""Open an env entry from a bundle, then select tasks written as text."""

import json
import os
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from vuer_lab.bundles import open_env, register_bundle
from vuer_lab.tasks import load_task

ENV = '''
from types import SimpleNamespace

import numpy as np
from vuer_env.spaces import JointSpace

from vuer_lab.robots import joint_positions
from vuer_lab.scene import SceneCfg


class Scene:
    """One joint. The cube rises with it."""

    config = SceneCfg("scene.xml", physics_dt=0.01, decimation=1, episode_steps=5)
    joint_space = JointSpace(["lift"], [0.0], [1.0])
    closed = False

    def __init__(self):
        self.q = np.zeros(1)
        self.robot = self
        self.entities = {"cube": self}

    joint_positions = property(lambda self: self.q)
    height = property(lambda self: float(self.q[0]))

    def set_joint_positions(self, targets):
        self.q = np.array(targets, dtype=float)

    def reset(self, *, seed, options):
        self.q = np.zeros(1)

    def step(self):
        pass

    def close(self):
        Scene.closed = True


def make_scene():
    scene = Scene()
    return scene, joint_positions(scene.joint_space)
'''

VERIFIER = """
class Verifier:
    requires = {"cube"}

    def validate(self, scene):
        pass

    def reset(self, scene):
        pass

    def check(self, scene):
        return scene.entities["cube"].height %s 0.5

    def failed(self, scene):
        return [] if self.check(scene) else ["the cube is where it belongs"]
"""


class OpenEnv(unittest.TestCase):
    def setUp(self):
        directory = tempfile.TemporaryDirectory()
        self.addCleanup(directory.cleanup)
        self.root = Path(directory.name)
        patcher = patch.dict(os.environ)
        patcher.start()
        self.addCleanup(patcher.stop)
        for name in ("VUER_ENV_BACKEND", "DL_ENV_BACKEND"):
            os.environ.pop(name, None)
        self.entries = {
            "bench": {"kind": "env", "uses": ["envs/bench/"]},
        }
        (self.root / "envs/bench").mkdir(parents=True)
        (self.root / "envs/bench/env.py").write_text(ENV)
        self.task("cube-lift", "Lift the cube.", ">")
        self.task("cube-lower", "Keep the cube low.", "<")
        self.save()

    def task(self, name, text, sign):
        folder = self.root / "tasks" / name
        (folder / "tests").mkdir(parents=True)
        (folder / "instruction.md").write_text(text + "\n")
        (folder / "tests/verifier.py").write_text(VERIFIER % sign)
        self.entries[name] = {"kind": "task", "uses": [f"tasks/{name}/"]}
        return folder

    def save(self):
        (self.root / "bundles.json").write_text(json.dumps({"entries": self.entries}))

    def test_one_env_runs_both_tasks(self):
        with open_env(self.root, task="cube_lift") as env:
            scene = env.scene
            env.reset(seed=0)
            self.assertEqual(env.commands["instruction"], "Lift the cube.")
            env.step([0.2])
            self.assertFalse(env.verified)
            self.assertEqual(env.failed, ["the cube is where it belongs"])
            env.step([0.9])
            self.assertTrue(env.verified)
            self.assertEqual(env.failed, [])
            env.end_episode()
            env.select_task({"task": "cube_lower"})
            env.reset(seed=0)
            self.assertEqual(env.commands["instruction"], "Keep the cube low.")
            env.step([0.2])
            self.assertTrue(env.verified)
            self.assertIs(env.scene, scene)

    def test_an_env_can_name_a_backend(self):
        (self.root / "envs/bench/env.py").rename(self.root / "envs/bench/sim.py")
        with self.assertRaisesRegex(ValueError, "Env 'bench' needs an env.py"):
            open_env(self.root, task="cube_lift")
        self.entries["bench"] |= {
            "backends": {"mujoco": "#mujoco"},
            "defaultBackend": "mujoco",
        }
        self.entries["mujoco"] = {"kind": "backend", "path": "envs/bench/sim.py"}
        self.save()
        with open_env(self.root, task="cube_lift") as env:
            env.reset(seed=0)

    def test_a_task_from_elsewhere_and_a_pinned_verifier(self):
        folder = self.root / "tasks/cube-lift"
        pinned = self.root / "pinned.py"
        pinned.write_text(VERIFIER % "<")
        with open_env(
            self.root,
            task="cube_lift",
            tasks={"cube_lift": load_task(folder, verifier=pinned)},
        ) as env:
            env.reset(seed=0)
            env.step([0.2])
            self.assertTrue(env.verified)

    def test_task_py_adds_a_step_limit(self):
        (self.root / "tasks/cube-lift/task.py").write_text(
            "from vuer_lab.tasks import Task\n\n\n"
            "def build(instruction):\n"
            "    return Task.instruction(instruction, max_steps=1)\n"
        )
        with open_env(self.root, task="cube_lift") as env:
            env.reset(seed=0)
            self.assertTrue(env.step([0.1])[3])

    def test_errors_say_what_to_do(self):
        with self.assertRaisesRegex(ValueError, "Select a task from: cube_lift"):
            open_env(self.root)
        (self.root / "tasks/cube-lower/tests/verifier.py").unlink()
        open_env(self.root).close()  # the other task still opens
        with self.assertRaisesRegex(ValueError, "Write it from .*verifier.md"):
            open_env(self.root, task="cube_lower")
        with self.assertRaisesRegex(ValueError, "Task 'cube-lift' needs a local"):
            register_bundle(self.root, "cube-lift")

    def test_a_missing_entity_closes_the_scene(self):
        path = self.root / "tasks/cube-lift/tests/verifier.py"
        path.write_text(path.read_text().replace('{"cube"}', '{"tray"}'))
        with patch("vuer_lab.bundles._load_env") as load:
            closed = []
            namespace = {}
            exec(ENV, namespace)  # noqa: S102  the test's own text
            scene, robot = namespace["make_scene"]()
            scene.close = lambda: closed.append(True)
            load.return_value = (
                Path("env.py"),
                type(
                    "Module", (), {"make_scene": staticmethod(lambda: (scene, robot))}
                ),
            )
            with self.assertRaisesRegex(ValueError, "Missing scene entities"):
                open_env(self.root, task="cube_lift")
        self.assertEqual(closed, [True])


if __name__ == "__main__":
    unittest.main()
