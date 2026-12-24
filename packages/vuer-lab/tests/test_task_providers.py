"""Exercise host contracts using controlled scene measurements, without a simulator."""

import sys
import tempfile
import unittest
from importlib.util import find_spec
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import Mock, patch

import numpy as np
from vuer_env.spaces import JointSpace
from vuer_env.vector import SyncVecEnv

from vuer_lab.episodes import evaluate_episodes
from vuer_lab.robots import joint_positions
from vuer_lab.scene import SceneCfg
from vuer_lab.tasks import TaskProvider, TaskRegistry

EXAMPLES = Path(__file__).resolve().parents[1] / "examples/tasks"
sys.path.insert(0, str(EXAMPLES))

from cube_lift import cube_lift  # noqa: E402
from pick_place import pick_place  # noqa: E402
from verifiers import CubeLiftVerifier, PickPlaceVerifier  # noqa: E402


class Scene:
    config = SceneCfg(
        Path("scene.xml"), physics_dt=0.01, decimation=5, episode_steps=12
    )

    def __init__(self):
        self.robot = Mock(joint_positions=[0.2])
        self.entities = {
            "cube": SimpleNamespace(position_m=[0.0, 0.0, 0.2], grasped=False),
            "tray": Mock(),
        }
        self.resets = 0

    def reset(self, *, seed, options):
        self.resets += 1
        self.entities["cube"].position_m = [0.0, 0.0, 0.20]
        self.entities["cube"].grasped = False

    def step(self):
        pass

    def close(self):
        pass


class ProviderTests(unittest.TestCase):
    def setUp(self):
        self.scene = Scene()
        self.robot = joint_positions(JointSpace(["shoulder"], -1, 1))
        self.tasks = TaskRegistry()
        self.tasks.register("cube_lift", cube_lift())
        self.tasks.register("pick_place", pick_place())
        self.verifiers = {
            "cube_lift": CubeLiftVerifier(),
            "pick_place": PickPlaceVerifier(),
        }

    def make(self, config):
        return self.tasks.make(
            config, scene=self.scene, robot=self.robot, verifiers=self.verifiers
        )

    @unittest.skipUnless(find_spec("yaml"), "install vuer-lab[tasks]")
    def test_switch_yaml_while_retaining_robot_and_scene(self):
        with self.make(EXAMPLES / "cube_lift.yaml") as host:
            views = host.observation_space
            actions = host.action_space
            obs, info = host.reset(seed=1)
            self.assertEqual(set(obs), {"actor"})
            self.assertEqual(set(obs["actor"]), {"qpos"})
            self.assertEqual(info, {})
            with self.assertRaisesRegex(RuntimeError, "between episodes"):
                host.select_task(EXAMPLES / "pick_place.yaml")
            for _ in range(12):
                _, reward, _, truncated, info = host.step([0.3])
            self.assertTrue(truncated)
            self.assertFalse(host.verified)
            self.assertEqual(reward, 0.0)
            self.assertNotIn("verified", info)
            self.assertEqual(self.scene.robot.set_joint_positions.call_count, 60)

            host.select_task(EXAMPLES / "pick_place.yaml")
            self.assertEqual(host.task_id, "pick_place")
            self.assertIs(host.observation_space, views)
            self.assertIs(host.action_space, actions)
            self.assertIs(host.scene, self.scene)
            host.reset(seed=2)
            self.scene.entities["tray"].supports.return_value = True
            cube = self.scene.entities["cube"]
            host.step([0.0])
            self.assertFalse(host.verified)
            cube.grasped = True
            host.step([0.0])
            self.assertFalse(host.verified)
            cube.grasped = False
            for _ in range(5):
                host.step([0.0])
                self.assertFalse(host.verified)
            obs, reward, _, _, info = host.step([0.0])
            self.assertTrue(host.verified)
            self.assertEqual(reward, 0.0)
            self.assertNotIn("verified", info)
            self.assertEqual(set(obs["actor"]), {"qpos"})

    def test_validate_before_factory_and_before_reset(self):
        factory = Mock(return_value=pick_place().factory())
        self.tasks.register("other", TaskProvider(frozenset({"tray"}), factory))
        tray = self.scene.entities.pop("tray")
        with self.assertRaisesRegex(ValueError, "tray"):
            self.make({"task": "other"})
        factory.assert_not_called()
        self.scene.entities["tray"] = tray
        host = self.make({"task": "pick_place"})
        self.scene.entities["tray"] = SimpleNamespace()
        with self.assertRaisesRegex(TypeError, "supports"):
            host.reset()
        self.scene.entities.pop("tray")
        with self.assertRaisesRegex(ValueError, "tray"):
            host.reset()
        self.assertEqual(self.scene.resets, 0)
        host.select_task({"task": "cube_lift"})
        host.reset()
        self.assertEqual(self.scene.resets, 1)

    def test_lift_uses_reset_height_and_uninterrupted_simulated_time(self):
        host = self.make({"task": "cube_lift"})
        host.reset()
        cube = self.scene.entities["cube"]
        # Five qualifying samples span 0.20 s at 20 Hz. A drop clears that interval.
        for height in [0.35] * 5 + [0.34] + [0.35] * 5:
            cube.position_m[2] = height
            host.step([0.0])
            self.assertFalse(host.verified)
        _, reward, _, _, info = host.step([0.0])
        self.assertTrue(host.verified)
        self.assertEqual(reward, 0.0)
        self.assertNotIn("verified", info)
        host.reset()
        self.assertFalse(host.verified)

    def test_placement_requires_an_uninterrupted_release(self):
        host = self.make({"task": "pick_place"})
        host.reset()
        cube, tray = self.scene.entities["cube"], self.scene.entities["tray"]
        tray.supports.return_value = True
        # The grasp signal drops for one sample while the gripper holds the cube.
        for grasped in [True, False, True] + [False] * 5:
            cube.grasped = grasped
            host.step([0.0])
            self.assertFalse(host.verified)
        host.step([0.0])
        self.assertTrue(host.verified)
        tray.supports.return_value = False
        host.step([0.0])
        self.assertFalse(host.verified)
        for value in (float("inf"), 0.0):
            with self.assertRaises(ValueError):
                PickPlaceVerifier(hold_s=value)

    def test_host_scores_episodes_without_showing_the_policy(self):
        class Lifted(Scene):
            def step(self):
                self.entities["cube"].position_m[2] = 0.4

        def lifted():
            return self.tasks.make(
                {"task": "cube_lift"},
                scene=Lifted(),
                robot=self.robot,
                verifiers=self.verifiers,
            )

        for host, expected in ((lifted(), 1.0), (self.make({"task": "cube_lift"}), 0.0)):
            report = evaluate_episodes(host, lambda _: [0.0], [1, 2])
            self.assertEqual(report["summary"]["success_known"], 2)
            self.assertEqual(report["summary"]["success_rate"], expected)
        hosts = [lifted(), lifted()]
        batch = SyncVecEnv([lambda host=host: host for host in hosts])
        batch.reset(seed=0)
        for _ in range(12):
            _, _, _, truncated, info = batch.step(np.zeros((2, 1)))
        self.assertTrue(truncated.all())  # Both hosts have started a new episode.
        self.assertEqual([host.verified for host in hosts], [False, False])
        self.assertEqual([host.last_verified for host in hosts], [True, True])
        for item in info["env_infos"]:
            self.assertFalse({"success", "verified", "last_verified"} & item.keys())

    def test_host_can_end_an_episode_early(self):
        host = self.make({"task": "cube_lift"})
        host.reset()
        self.scene.entities["cube"].position_m[2] = 0.36
        while not host.verified:
            host.step([0.0])
        self.assertLess(host.step_count, self.scene.config.episode_steps)
        with self.assertRaisesRegex(RuntimeError, "end_episode"):
            host.select_task({"task": "pick_place"})
        host.end_episode()
        host.end_episode()
        self.assertTrue(host.verified)
        with self.assertRaisesRegex(RuntimeError, "Reset"):
            host.step([0.0])
        host.select_task({"task": "pick_place"})
        self.assertEqual((host.verified, host.last_verified), (False, True))
        with self.assertRaisesRegex(RuntimeError, "Reset"):
            host.step([0.0])
        host.reset()
        host.step([0.0])
        self.assertIs(host.last_verified, False)
        with self.assertRaisesRegex(ValueError, "Action"):
            host.step([5.0])
        self.assertIs(host.last_verified, False)
        with patch.object(self.scene, "step", side_effect=OSError("simulator")):
            with self.assertRaises(OSError):
                host.step([0.0])
        self.assertIsNone(host.last_verified)
        host.close()
        with self.assertRaisesRegex(RuntimeError, "closed"):
            host.end_episode()

    def test_host_supplies_thresholds(self):
        self.tasks.register("short_lift", cube_lift())
        with self.assertRaisesRegex(ValueError, "host verifier"):
            self.make({"task": "short_lift"})
        self.verifiers["short_lift"] = CubeLiftVerifier(rise_m=0.05, hold_s=0.05)
        host = self.make({"task": "short_lift"})
        host.reset()
        self.scene.entities["cube"].position_m[2] = 0.26
        host.step([0.0])
        self.assertFalse(host.verified)
        host.step([0.0])
        self.assertTrue(host.verified)
        self.scene.entities.pop("cube")
        with self.assertRaisesRegex(ValueError, "cube"):
            host.reset()
        self.assertFalse(host.verified)
        with self.assertRaisesRegex(RuntimeError, "Reset"):
            host.step([0.0])
        for value in (float("inf"), -1.0, 0.0):
            with self.assertRaises(ValueError):
                CubeLiftVerifier(rise_m=value)

    def test_task_horizon_and_independent_verdict(self):
        self.tasks.register("short", cube_lift(max_steps=1))
        verifier = Mock()
        scenes = []

        def check(scene):
            scenes.append(scene)
            return False

        verifier.check.side_effect = check
        self.verifiers["short"] = verifier
        host = self.make({"task": "short"})
        host.reset()
        self.assertEqual(host.commands["instruction"], "Lift the cube.")
        _, _, _, truncated, info = host.step([0.0])
        self.assertTrue(truncated)
        self.assertFalse(host.verified)
        self.assertNotIn("verified", info)
        self.assertEqual(scenes, [self.scene])

    def test_separate_worlds_do_not_share_verdicts(self):
        first = self.make({"task": "cube_lift"})
        second = self.tasks.make(
            {"task": "cube_lift"},
            scene=Scene(),
            robot=self.robot,
            verifiers=self.verifiers,
        )
        first.reset()
        second.reset()
        self.scene.entities["cube"].position_m[2] = 0.36
        for _ in range(6):
            first.step([0.0])
        self.assertTrue(first.verified)
        second.step([0.0])
        self.assertFalse(second.verified)
        second.scene.entities["cube"].position_m[2] = float("inf")
        with self.assertRaisesRegex(ValueError, "finite"):
            second.step([0.0])
        with self.assertRaisesRegex(RuntimeError, "Reset"):
            second.step([0.0])

    def test_invalid_or_duplicate_registration(self):
        with self.assertRaisesRegex(ValueError, "Duplicate"):
            self.tasks.register("cube_lift", pick_place())
        with self.assertRaises(TypeError):
            self.tasks.register("new_task", object())
        with self.assertRaises(TypeError):
            TaskProvider(frozenset(), None)
        self.tasks.register("broken", TaskProvider(frozenset(), lambda: None))
        self.verifiers["broken"] = CubeLiftVerifier()
        with self.assertRaisesRegex(TypeError, "return a Task"):
            self.make({"task": "broken"})
        self.assertEqual(self.scene.resets, 0)

    @patch("vuer_lab.tasks.providers.entry_points")
    def test_only_explicitly_trusted_entry_points_load(self, discover):
        for config in (
            {},
            {"task": "unknown"},
            {"task": "pkg:run"},
            {"task": "cube_lift", "requires": []},
            {"task": False},
        ):
            with self.assertRaises(ValueError):
                self.make(config)
        discover.assert_not_called()
        point = Mock()
        point.load.return_value = cube_lift()
        discover.return_value = [point, point]
        with self.assertRaisesRegex(ValueError, "exactly one"):
            self.tasks.load_installed("custom")
        point.load.assert_not_called()
        discover.return_value = [point]
        self.tasks.load_installed("custom")
        self.verifiers["custom"] = CubeLiftVerifier()
        discover.assert_called_with(group="vuer_lab.tasks", name="custom")
        self.assertEqual(self.make({"task": "custom"}).task_id, "custom")
        with self.assertRaisesRegex(ValueError, "Duplicate"):
            self.tasks.load_installed("custom")
        point.load.assert_called_once()

    @unittest.skipUnless(find_spec("yaml"), "install vuer-lab[tasks]")
    def test_yaml_cannot_override_requirements_or_import_code(self):
        with (
            tempfile.TemporaryDirectory() as folder,
            patch("vuer_lab.tasks.providers.entry_points") as discover,
        ):
            path = Path(folder, "task.yaml")
            for text in (
                "task: cube_lift\ntask: pick_place",
                "task: pick_place\nrequires: []",
                "task: package.module:build",
                "task: !!python/name:builtins.print",
                "task: [cube_lift]",
                "task: {task: cube_lift}",
                "task: unknown",
            ):
                path.write_text(text)
                with self.assertRaises(ValueError):
                    self.make(path)
            discover.assert_not_called()
            self.assertEqual(self.scene.resets, 0)
