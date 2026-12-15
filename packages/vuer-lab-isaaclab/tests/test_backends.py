"""TaskBackend replaces the engine of an existing task id through Vuer Env's entry points."""

import dataclasses
import importlib.util
import tempfile
import unittest
from importlib.metadata import EntryPoint
from pathlib import Path
from unittest.mock import patch

import numpy as np
from test_scene import FakeRuntime
from test_vec_env import task
from vuer_lab_isaaclab import (
    IsaacLabEnv,
    IsaacLabScene,
    IsaacLabVecEnv,
    TaskBackend,
    vec_registrar,
)

from vuer_env import Env, EnvSpec, registry
from params_proto import proto
from vuer_env.interface import EnvConfig
from vuer_env import vector as vector_module
from vuer_env.spaces import Box, Dict
from vuer_env.vector import SyncVecEnv, make_vec

STOCK_ID = "vuer-lab-isaaclab-test/stock-v0"
FOLDER = tempfile.TemporaryDirectory()
SEEN = []


class StockEnv(Env):
    """The stock engine of the task id: same spaces, its own simple physics."""

    spec = EnvSpec(backend="sim")
    action_space = Box(-1, 1, shape=(1,), dtype=np.float32)
    observation_space = Dict({"policy": Dict({"pos": Box(-99, 99, shape=(2,))})})

    def __init__(self, episode_steps=5):
        self.episode_steps = episode_steps

    def reset(self, *, seed=None, options=None):
        return {"policy": {"pos": np.zeros(2, np.float32)}}, {}

    def step(self, action, *, modes=None, dt=None):
        return {"policy": {"pos": np.zeros(2, np.float32)}}, 0.0, False, False, {}

    def close(self):
        pass


def isaaclab_task_cfg(episode_steps=5):
    """The task written for Isaac Lab; it takes the stock registration's settings."""
    SEEN.append(episode_steps)
    cfg = task(FOLDER.name)
    return dataclasses.replace(
        cfg, scene=dataclasses.replace(cfg.scene, episode_steps=episode_steps)
    )


stock_backend = TaskBackend(STOCK_ID, isaaclab_task_cfg)
SIMULATION_FACTORIES = {STOCK_ID: f"{__name__}:stock_backend"}
register_vec_envs = vec_registrar(stock_backend)


def entry_points_with(installed):
    original = registry.importlib.metadata.entry_points
    points = {
        registry.SIM_BACKEND_GROUP: [
            EntryPoint("isaaclab", f"{__name__}:SIMULATION_FACTORIES", registry.SIM_BACKEND_GROUP)
        ],
        vector_module.VEC_ENTRY_POINT_GROUP: [
            EntryPoint(
                "isaaclab", f"{__name__}:register_all_vec_envs", vector_module.VEC_ENTRY_POINT_GROUP
            )
        ],
    }

    def entry_points(**kwargs):
        group = kwargs.get("group")
        if installed and group in points:
            return points[group]
        return original(**kwargs)

    return entry_points


TYPED_ID = "vuer-lab-isaaclab-test/typed-v0"


@proto
class StockConfig(EnvConfig):
    """A typed config of the stock registration."""

    backend: str | None = "sim"
    episode_steps: int = 6


def make_stock_from_config(config, *, entry=None):
    return StockEnv(config.episode_steps)


def isaaclab_task_from_config(config):
    """The Isaac Lab task reads the same typed config as the stock engine."""
    assert isinstance(config, StockConfig), config
    return isaaclab_task_cfg(config.episode_steps)


typed_backend = TaskBackend(TYPED_ID, isaaclab_task_from_config)
SIMULATION_FACTORIES[TYPED_ID] = f"{__name__}:typed_backend"


def register_all_vec_envs():
    register_vec_envs()
    typed_backend.register_vec()


class BackendTests(unittest.TestCase):
    def setUp(self):
        SEEN.clear()
        registry.register(STOCK_ID, StockEnv, episode_steps=7)
        registry._sim_backends.cache_clear()
        self.addCleanup(registry._sim_backends.cache_clear)
        if TYPED_ID not in registry._REGISTRY:
            registry.register(TYPED_ID, make_stock_from_config)(StockConfig)
        for env_id in (STOCK_ID, TYPED_ID):
            vector_module._VEC_REGISTRY.pop(env_id, None)
            self.addCleanup(vector_module._VEC_REGISTRY.pop, env_id, None)
        self.addCleanup(setattr, vector_module, "_VEC_PLUGINS_LOADED", vector_module._VEC_PLUGINS_LOADED)
        vector_module._VEC_PLUGINS_LOADED = False
        original = IsaacLabScene.__init__

        def with_fake(scene, cfg, *, num_envs=1, runtime=None):
            original(scene, cfg, num_envs=num_envs, runtime=runtime or FakeRuntime())

        patcher = patch.object(IsaacLabScene, "__init__", with_fake)
        patcher.start()
        self.addCleanup(patcher.stop)

    def installed(self, yes=True):
        patcher = patch.object(
            registry.importlib.metadata, "entry_points", side_effect=entry_points_with(yes)
        )
        patcher.start()
        self.addCleanup(patcher.stop)

    def test_without_the_backend_the_stock_engine_runs(self):
        self.installed(False)
        with registry.make(STOCK_ID) as env:
            self.assertIs(type(env), StockEnv)
        envs = make_vec(STOCK_ID, 2)
        self.assertIsInstance(envs, SyncVecEnv)
        envs.close()

    def test_installed_backend_replaces_the_engine_for_the_same_id(self):
        self.installed()
        env = registry.make(STOCK_ID, token=None)
        try:
            self.assertIsInstance(env, IsaacLabEnv)
            self.assertIsInstance(env.scene, IsaacLabScene)
            # The stock registration's settings reach the Isaac Lab task.
            self.assertEqual(SEEN, [7])
            self.assertEqual(env.cfg.scene.episode_steps, 7)
            obs, _ = env.reset(seed=0)
            self.assertEqual(obs["policy"]["pos"].shape, (2,))
        finally:
            env.close()
        self.assertEqual(registry.make(STOCK_ID, episode_steps=9).cfg.scene.episode_steps, 9)
        IsaacLabScene._open.close()

    def test_installed_backend_builds_copies_for_make_vec(self):
        self.installed()
        self.assertIn(STOCK_ID, vector_module.list_vec())
        envs = make_vec(STOCK_ID, 3, array_api="numpy")
        try:
            self.assertIsInstance(envs, IsaacLabVecEnv)
            self.assertEqual(envs.scene.num_envs, 3)
            self.assertEqual(SEEN, [7])
            self.assertEqual(envs.cfg.scene.episode_steps, 7)
        finally:
            envs.close()
        envs = make_vec(STOCK_ID, 2, episode_steps=4)
        self.assertEqual(envs.cfg.scene.episode_steps, 4)
        envs.close()

    def test_typed_config_reaches_the_isaac_lab_task(self):
        self.installed(False)
        with registry.make(TYPED_ID) as env:
            self.assertIs(type(env), StockEnv)
            self.assertEqual(env.episode_steps, 6)
        registry._sim_backends.cache_clear()
        self.installed()
        env = registry.make(TYPED_ID, episode_steps=8)
        try:
            self.assertIsInstance(env, IsaacLabEnv)
            self.assertEqual(env.cfg.scene.episode_steps, 8)
        finally:
            env.close()
        envs = make_vec(TYPED_ID, 2)
        try:
            self.assertIsInstance(envs, IsaacLabVecEnv)
            self.assertEqual(envs.cfg.scene.episode_steps, 6)
        finally:
            envs.close()
        self.assertEqual(SEEN, [8, 6])

    @unittest.skipUnless(importlib.util.find_spec("torch"), "training needs torch")
    def test_vuer_lab_trains_the_copies(self):
        from vuer_lab.config import configured
        from vuer_lab.training import train

        self.installed()
        built = []
        original = IsaacLabVecEnv.__init__

        def record(vec, cfg, num_envs, *, runtime=None):
            built.append(num_envs)
            original(vec, cfg, num_envs, runtime=runtime)

        with patch.object(IsaacLabVecEnv, "__init__", record), tempfile.TemporaryDirectory() as root:
            checkpoint = train(
                configured(
                    {
                        "target": STOCK_ID,
                        "num_envs": 4,
                        "rollout_steps": 4,
                        "total_steps": 32,
                        "hidden_dims": (8,),
                        "checkpoint_interval": 0,
                        "output": str(Path(root) / "run"),
                    }
                )
            )
            self.assertTrue(checkpoint.is_file())
        self.assertEqual(built, [4])


if __name__ == "__main__":
    unittest.main()
