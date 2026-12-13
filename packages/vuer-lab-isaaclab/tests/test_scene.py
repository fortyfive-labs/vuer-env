"""IsaacLabScene against a fake Isaac Lab runtime: no Isaac Sim or GPU needed."""

import subprocess
import sys
import tempfile
import types
import unittest
from pathlib import Path

import numpy as np
from vuer_lab.envs import (
    ActionTermCfg,
    ManagerBasedRLEnv,
    ManagerBasedRLEnvCfg,
    ObservationTermCfg,
    RewardTermCfg,
)
from vuer_lab.scene import SceneCfg
from vuer_lab_isaaclab import IsaacLabOptions, IsaacLabScene

from vuer_env.spaces import Box


class FakeSim:
    def __init__(self, calls):
        self.calls = calls

    def reset(self):
        self.calls.append("sim.reset")

    def step(self, *, render):
        self.calls.append(f"sim.step(render={render})")


class FakeScene:
    def __init__(self, cfg, calls):
        self.cfg = cfg
        self.calls = calls
        self.num_envs = getattr(cfg, "num_envs", 1)
        self.robot = types.SimpleNamespace(joint_pos=np.zeros((self.num_envs, 2)))

    def __getitem__(self, name):
        return {"robot": self.robot}[name]

    def write_data_to_sim(self):
        self.calls.append("scene.write")

    def update(self, *, dt):
        self.robot.joint_pos = self.robot.joint_pos + 1
        self.calls.append(f"scene.update(dt={dt})")


class FakeRuntime:
    def __init__(self):
        self.calls = []

    def require(self):
        pass

    def simulation(self, *, physics_dt, device, physics, launcher, scene_cfg):
        self.calls.append(("simulation", physics_dt, device, physics, launcher))
        return FakeSim(self.calls)

    def usd_scene_cfg(self, model):
        self.calls.append(("usd", model.name))
        return types.SimpleNamespace(num_envs=1)

    def interactive_scene(self, cfg):
        return FakeScene(cfg, self.calls)

    def seed(self, seed):
        self.calls.append(("seed", seed))

    def env_ids(self, ids, device):
        return tuple(ids)

    def reset_scene(self, sim, scene, env_ids=None):
        if env_ids is None:
            scene.robot.joint_pos = np.zeros((scene.num_envs, 2))
            self.calls.append("reset_scene")
        else:
            scene.robot.joint_pos[list(env_ids)] = 0
            self.calls.append(("reset_scene", tuple(env_ids)))

    def close(self, sim):
        self.calls.append("close")


def two_envs(cfg):
    return types.SimpleNamespace(num_envs=2, model=cfg.model)


def one_env(cfg):
    return types.SimpleNamespace(num_envs=1, model=cfg.model)


class IsaacLabSceneTests(unittest.TestCase):
    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.root = Path(folder.name)
        (self.root / "robot.usd").touch()
        (self.root / "robot.urdf").touch()
        self.runtime = FakeRuntime()

    def scene_cfg(self, model="robot.usd", **options):
        return SceneCfg.from_bundle(
            self.root,
            model,
            physics_dt=0.005,
            decimation=4,
            episode_steps=3,
            backend_options=options,
        )

    def open(self, cfg):
        scene = IsaacLabScene(cfg, runtime=self.runtime)
        self.addCleanup(scene.close)
        return scene

    def test_builds_simulation_from_scene_settings(self):
        scene = self.open(
            self.scene_cfg(
                device="cpu", physics="newton_mjwarp", launcher={"enable_cameras": True}
            )
        )
        self.assertEqual(
            self.runtime.calls,
            [
                ("usd", "robot.usd"),
                ("simulation", 0.005, "cpu", "newton_mjwarp", {"enable_cameras": True}),
                "sim.reset",
            ],
        )
        self.assertEqual(scene.device, "cpu")

    def test_step_pushes_data_ticks_physics_and_reads_back(self):
        scene = self.open(self.scene_cfg(render=True))
        self.runtime.calls.clear()
        scene.reset(seed=7, options=None)
        scene.step()
        self.assertEqual(
            self.runtime.calls,
            [
                ("seed", 7),
                "reset_scene",
                "scene.write",
                "sim.step(render=True)",
                "scene.update(dt=0.005)",
            ],
        )
        self.assertEqual(scene.ticks, 1)
        np.testing.assert_array_equal(scene.numpy(scene["robot"].joint_pos), [1, 1])

    def test_reset_without_seed_does_not_reseed(self):
        scene = self.open(self.scene_cfg())
        self.runtime.calls.clear()
        scene.reset(seed=None, options=None)
        self.assertEqual(self.runtime.calls, ["reset_scene"])

    def test_task_env_runs_decimation_ticks_per_step(self):
        space = Box(-1, 1, shape=(2,), dtype=np.float32)
        cfg = ManagerBasedRLEnvCfg(
            scene=self.scene_cfg(),
            action_space=space,
            actions=ActionTermCfg(lambda env, action: None),
            observations={
                "policy": {
                    "joint_pos": ObservationTermCfg(
                        lambda env: env.scene.numpy(env.scene["robot"].joint_pos).astype(
                            np.float32
                        ),
                        Box(-100, 100, shape=(2,), dtype=np.float32),
                    )
                }
            },
            rewards={"alive": RewardTermCfg(lambda env: 1.0)},
        )
        with ManagerBasedRLEnv(cfg, lambda c: IsaacLabScene(c, runtime=self.runtime)) as env:
            self.assertEqual(env.spec.rate_hz, 50.0)
            obs, _ = env.reset(seed=1)
            np.testing.assert_array_equal(obs["policy"]["joint_pos"], [0, 0])
            obs, reward, terminated, truncated, info = env.step(np.zeros(2, np.float32))
            np.testing.assert_array_equal(obs["policy"]["joint_pos"], [4, 4])
            self.assertAlmostEqual(reward, 0.02)
            self.assertFalse(terminated or truncated)
            self.assertEqual(info["physics_ticks"], 4)
            self.assertEqual(self.runtime.calls.count("sim.step(render=False)"), 4)
        self.assertEqual(self.runtime.calls[-1], "close")

    def test_scene_option_builds_non_usd_models(self):
        self.open(self.scene_cfg("robot.urdf", scene=f"{__name__}:one_env"))
        self.assertNotIn(("usd", "robot.urdf"), self.runtime.calls)

    def test_rejects_non_usd_model_without_scene_option(self):
        with self.assertRaisesRegex(ValueError, "USD model"):
            IsaacLabScene(self.scene_cfg("robot.urdf"), runtime=self.runtime)

    def test_rejects_batched_scene_before_starting_simulation(self):
        with self.assertRaisesRegex(ValueError, "num_envs=1"):
            IsaacLabScene(self.scene_cfg(scene=f"{__name__}:two_envs"), runtime=self.runtime)
        # Rejected before the simulation starts, so nothing needs closing.
        self.assertEqual(self.runtime.calls, [])
        self.open(self.scene_cfg())

    def test_one_open_scene_per_process(self):
        scene = self.open(self.scene_cfg())
        with self.assertRaisesRegex(RuntimeError, "one simulation per process"):
            IsaacLabScene(self.scene_cfg(), runtime=self.runtime)
        scene.close()
        scene.close()
        self.assertEqual(self.runtime.calls.count("close"), 1)
        with self.assertRaisesRegex(RuntimeError, "closed"):
            scene.step()
        self.open(self.scene_cfg())

    def test_rejects_unknown_and_mistyped_options(self):
        with self.assertRaisesRegex(ValueError, "Unknown"):
            IsaacLabOptions.from_mapping({"devise": "cpu"})
        with self.assertRaisesRegex(TypeError, "render"):
            IsaacLabOptions.from_mapping({"render": "false"})
        with self.assertRaisesRegex(ValueError, "physics"):
            IsaacLabOptions.from_mapping({"physics": "mujoco"})
        with self.assertRaisesRegex(ValueError, "module:function"):
            IsaacLabOptions.from_mapping({"scene": "my_scene"})

    def test_import_does_not_load_isaac_lab(self):
        code = "import sys, vuer_lab_isaaclab; print(any(m.split('.')[0] in ('isaaclab', 'omni', 'torch') for m in sys.modules))"
        result = subprocess.run(
            [sys.executable, "-c", code], capture_output=True, text=True, check=True
        )
        self.assertEqual(result.stdout.strip(), "False")

    def test_missing_isaac_lab_fails_before_any_scene_work(self):
        from unittest.mock import patch

        from vuer_lab_isaaclab import runtime

        built = []
        sys.modules[__name__].recording_scene = lambda cfg: built.append(cfg)
        cfg = self.scene_cfg(scene=f"{__name__}:recording_scene")
        real_find_spec = runtime.importlib.util.find_spec
        with patch.object(
            runtime.importlib.util,
            "find_spec",
            side_effect=lambda name, *a: None if name == "isaaclab" else real_find_spec(name, *a),
        ):
            with self.assertRaisesRegex(ModuleNotFoundError, "uv sync --extra isaacsim") as caught:
                IsaacLabScene(cfg)
        self.assertEqual(caught.exception.name, "isaaclab")
        self.assertEqual(built, [])  # the task's scene function never ran
        self.assertIsNone(IsaacLabScene._open)


if __name__ == "__main__":
    unittest.main()
