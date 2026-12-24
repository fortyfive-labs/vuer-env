"""IsaacLabVecEnv: many copies of a task in one scene, against the fake Isaac Lab runtime."""

import dataclasses
import tempfile
import types
import unittest
from pathlib import Path
from unittest.mock import patch

import numpy as np
import torch
from test_scene import FakeRuntime
from vuer_lab.envs import (
    ActionTermCfg,
    ManagerBasedRLEnv,
    ManagerBasedRLEnvCfg,
    ManagerTermCfg,
    ObservationTermCfg,
    RewardTermCfg,
    TerminationTermCfg,
)
from vuer_lab.scene import SceneCfg
from vuer_lab_isaaclab import (
    IsaacLabScene,
    IsaacLabVecEnv,
    make_task_vec_env,
    register_task,
)
from vuer_lab_isaaclab.scene import CACHED_ARRAYS

from vuer_env import registry
from vuer_env.spaces import Box
from vuer_env.vector import make_vec


def one_env(cfg):
    return types.SimpleNamespace(num_envs=1, model=cfg.model)


def position(env):
    return env.scene.numpy(env.scene["robot"].joint_pos).astype(np.float32)


def push(env, effort):
    # The fake scene adds 1 to every joint per tick; the action sets joint 1.
    env.scene["robot"].joint_pos[list(env.scene.env_ids), 1] = effort


def start_at_index(env):
    # Copy i starts with joint 0 at i, so copies finish at different steps.
    env.scene["robot"].joint_pos[list(env.scene.env_ids), 0] = env.scene.env_ids[0]


def task(folder):
    (Path(folder) / "robot.usd").touch()
    scene = SceneCfg.from_bundle(
        Path(folder), "robot.usd", physics_dt=0.01, decimation=2, episode_steps=5,
        backend_options={"scene": f"{__name__}:one_env", "device": "cpu"},
    )
    return ManagerBasedRLEnvCfg(
        scene=scene,
        action_space=Box(-1, 1, shape=(1,), dtype=np.float32),
        actions=ActionTermCfg(push, process=lambda env, action: float(action[0]) * 10),
        observations={
            "policy": {"pos": ObservationTermCfg(position, Box(-99, 99, shape=(2,)))}
        },
        rewards={"pos": RewardTermCfg(lambda env: position(env)[0], weight=2.0)},
        terminations={"far": TerminationTermCfg(lambda env: position(env)[0] >= 4)},
        reset_events={"start": ManagerTermCfg(start_at_index)},
    )


class VecEnvTests(unittest.TestCase):
    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.cfg = task(folder.name)

    def open(self, num_envs):
        runtime = FakeRuntime()
        envs = IsaacLabVecEnv(self.cfg, num_envs, runtime=runtime)
        self.addCleanup(envs.close)
        return envs, runtime

    def test_copies_share_one_scene_and_act_independently(self):
        envs, runtime = self.open(3)
        self.assertEqual(envs.scene.num_envs, 3)
        self.assertEqual(sum(1 for call in runtime.calls if call[0] == "simulation"), 1)
        obs, _ = envs.reset(seed=4)
        np.testing.assert_array_equal(obs["policy"]["pos"][:, 0], [0, 1, 2])
        self.assertIn(("seed", 4), runtime.calls)

        actions = np.array([[0.1], [0.2], [0.3]], dtype=np.float32)
        obs, reward, terminated, truncated, info = envs.step(actions)
        # Two ticks: joint 0 rises by 2; joint 1 is the copy's own action plus 1.
        np.testing.assert_allclose(info["final_obs"]["policy"]["pos"][:, 1], [2, 3, 4])
        np.testing.assert_array_equal(terminated, [False, False, True])
        np.testing.assert_array_equal(truncated, [False, False, False])
        np.testing.assert_allclose(reward, np.array([2, 3, 4]) * 2.0 * 0.02, rtol=1e-6)
        self.assertEqual(envs.scene.ticks, 2)
        # Only copy 2 finished: it alone was reset, and restarted at its index.
        self.assertEqual(runtime.calls[-1], ("reset_scene", (2,)))
        np.testing.assert_array_equal(info["_final_obs"], [False, False, True])
        np.testing.assert_allclose(info["final_obs"]["policy"]["pos"][2], [4, 4])
        np.testing.assert_allclose(obs["policy"]["pos"][2], [2, 0])
        np.testing.assert_array_equal(info["episode_steps"], [1, 1, 0])
        self.assertEqual(envs.rows[2].step_count, 0)
        self.assertEqual(info["env_infos"][0]["physics_ticks"], 2)

    def test_one_copy_matches_the_single_environment(self):
        single = ManagerBasedRLEnv(
            self.cfg, lambda cfg: IsaacLabScene(cfg, runtime=FakeRuntime())
        )
        actions = np.random.default_rng(0).uniform(-1, 1, (12, 1)).astype(np.float32)
        expected = []
        obs, _ = single.reset(seed=1)
        for action in actions:
            obs, reward, terminated, truncated, _ = single.step(action)
            expected.append((obs["policy"]["pos"], reward, terminated, truncated))
            if terminated or truncated:
                obs, _ = single.reset()
                expected[-1] += (obs["policy"]["pos"],)
        single.close()

        envs, _ = self.open(1)
        envs.reset(seed=1)
        for action, row in zip(actions, expected, strict=True):
            obs, reward, terminated, truncated, info = envs.step(action[None])
            np.testing.assert_array_equal(info["final_obs"]["policy"]["pos"][0], row[0])
            self.assertAlmostEqual(float(reward[0]), row[1], places=6)
            self.assertEqual((terminated[0], truncated[0]), row[2:4])
            if len(row) == 5:
                np.testing.assert_array_equal(obs["policy"]["pos"][0], row[4])

    def test_errors(self):
        envs, _ = self.open(2)
        with self.assertRaisesRegex(RuntimeError, "Reset"):
            envs.step(np.zeros((2, 1), np.float32))
        with self.assertRaisesRegex(RuntimeError, "all envs before a partial reset"):
            envs.reset(env_ids=[0])
        envs.reset(seed=0)
        with self.assertRaisesRegex(ValueError, "task space"):
            envs.step(np.full((2, 1), 3, np.float32))
        envs.step(np.zeros((2, 1), np.float32))  # a rejected action moved nothing
        obs, _ = envs.reset(seed=0)
        obs, _ = envs.reset(env_ids=[1])
        self.assertEqual(obs["policy"]["pos"].shape, (2, 2))
        envs.close()
        envs.close()
        with self.assertRaisesRegex(RuntimeError, "closed"):
            envs.reset()

    def test_a_failed_step_needs_a_reset(self):
        def fragile(env, effort):
            if effort > 5:
                raise OSError("term failed")
            push(env, effort)

        cfg = dataclasses.replace(self.cfg, actions=ActionTermCfg(fragile, process=self.cfg.actions.process))
        envs = IsaacLabVecEnv(cfg, 2, runtime=FakeRuntime())
        self.addCleanup(envs.close)
        envs.reset(seed=0)
        with self.assertRaisesRegex(OSError, "term failed"):
            envs.step(np.array([[0.0], [0.9]], np.float32))
        with self.assertRaisesRegex(RuntimeError, "Reset"):
            envs.step(np.zeros((2, 1), np.float32))
        envs.reset()
        envs.step(np.zeros((2, 1), np.float32))

    def test_reset_takes_ids_in_any_order_and_repeated(self):
        envs, runtime = self.open(3)
        obs, _ = envs.reset(seed=0, env_ids=[2, 1, 0])
        np.testing.assert_array_equal(obs["policy"]["pos"][:, 0], [0, 1, 2])
        self.assertIn("reset_scene", runtime.calls)  # every copy: a full reset

        before, *_ = envs.step(np.zeros((3, 1), np.float32))
        obs, _ = envs.reset(env_ids=[1, 0, 1])  # three ids, two copies
        self.assertEqual(runtime.calls[-1], ("reset_scene", (0, 1)))
        np.testing.assert_array_equal(obs["policy"]["pos"][:2], [[0, 0], [1, 0]])
        np.testing.assert_array_equal(obs["policy"]["pos"][2], before["policy"]["pos"][2])
        np.testing.assert_array_equal(envs.scene["robot"].joint_pos, obs["policy"]["pos"])

    def test_repeated_ids_are_not_a_full_reset(self):
        envs, _ = self.open(2)
        with self.assertRaisesRegex(RuntimeError, "all envs before a partial reset"):
            envs.reset(env_ids=[0, 0])

    def test_a_failed_partial_reset_needs_a_full_reset(self):
        broken = []

        def fragile(env):
            if broken:
                raise OSError("event failed")

        self.cfg = dataclasses.replace(self.cfg, reset_events={"start": ManagerTermCfg(fragile)})
        envs, _ = self.open(2)
        envs.reset(seed=0)
        broken.append(True)
        with self.assertRaisesRegex(OSError, "event failed"):
            envs.reset(env_ids=[1])
        broken.clear()
        with self.assertRaisesRegex(RuntimeError, "Reset"):
            envs.step(np.zeros((2, 1), np.float32))
        envs.reset()
        envs.step(np.zeros((2, 1), np.float32))

    def test_a_failed_setup_closes_the_scene(self):
        class NoIds(FakeRuntime):
            def env_ids(self, ids, device):
                raise RuntimeError("out of memory")

        runtime = NoIds()
        with self.assertRaisesRegex(RuntimeError, "out of memory"):
            IsaacLabVecEnv(self.cfg, 2, runtime=runtime)
        self.assertEqual(runtime.calls[-1], "close")
        self.open(2)  # a new scene can open

    def test_view_shows_one_copy(self):
        envs, _ = self.open(2)
        envs.reset(seed=0)
        view = envs.view(1)
        np.testing.assert_array_equal(view.observe()["policy"]["pos"], [1, 0])
        with self.assertRaises(RuntimeError):
            view.step(np.zeros(1, np.float32))

    def test_make_vec_options(self):
        for options, message in (
            ({"array_api": "torch"}, "NumPy"),
            ({"device": "cuda:1"}, "backend_options"),
            ({"processes": True}, "one process"),
            ({"reward_fn": len}, "task config"),
        ):
            with self.assertRaisesRegex(ValueError, message):
                make_task_vec_env(self.cfg, 2, **options)

    def test_register_task_registers_both_kinds(self):
        built = []

        def cfg():
            built.append(1)
            return self.cfg

        env_id = "vuer-lab-isaaclab-test/fake-v0"
        self.assertEqual(register_task(env_id, cfg), env_id)
        register_task(env_id, cfg)  # registering again is allowed
        original = IsaacLabScene.__init__

        def with_fake(scene, scene_cfg, *, num_envs=1, runtime=None):
            original(scene, scene_cfg, num_envs=num_envs, runtime=runtime or FakeRuntime())

        IsaacLabScene.__init__ = with_fake
        self.addCleanup(setattr, IsaacLabScene, "__init__", original)
        envs = make_vec(env_id, 3)
        self.assertIsInstance(envs, IsaacLabVecEnv)
        self.assertEqual(envs.num_envs, 3)
        envs.close()
        single = registry.make(env_id, token=None)
        self.assertEqual(single.observation_space, envs.single_observation_space)
        single.close()
        self.assertEqual(len(built), 2)

    def test_registered_task_is_listed(self):
        env_id = "vuer-lab-isaaclab-test/listed-v0"
        register_task(env_id, lambda: self.cfg)
        (entry,) = [entry for entry in registry.list() if entry["id"] == env_id]
        self.assertEqual(entry["entry_point"], "vuer_lab_isaaclab.vec_env:_TaskFactory")

    def test_make_passes_overrides_to_the_task(self):
        def cfg(episode_steps=5):
            scene = dataclasses.replace(self.cfg.scene, episode_steps=episode_steps)
            return dataclasses.replace(self.cfg, scene=scene)

        env_id = "vuer-lab-isaaclab-test/overrides-v0"
        register_task(env_id, cfg)
        with (
            patch("vuer_lab_isaaclab.make_task_env", lambda cfg: cfg),
            patch("vuer_lab_isaaclab.vec_env.make_task_vec_env", lambda cfg, n, **options: cfg),
        ):
            for make in (registry.make, lambda *a, **k: make_vec(*a, 2, **k)):
                self.assertEqual(make(env_id, token=None).scene.episode_steps, 5)
                self.assertEqual(make(env_id, episode_steps=3).scene.episode_steps, 3)
                with self.assertRaisesRegex(TypeError, "episode_step"):
                    make(env_id, episode_step=3)
            with self.assertRaisesRegex(TypeError, "num_envs"):
                registry.make(env_id, num_envs=4)  # one environment; make_vec builds more


class CachedRowsTests(unittest.TestCase):
    def test_cached_reads_copy_each_array_once(self):
        class Tensor:
            copies = 0

            def __init__(self, array):
                self.array = array
                self.shape = array.shape
                self.dtype = array.dtype

            def data_ptr(self):
                return id(self.array)

            def stride(self):
                return self.array.strides

            def detach(self):
                return self

            def cpu(self):
                return self

            def numpy(self):
                Tensor.copies += 1
                return self.array.copy()

        with tempfile.TemporaryDirectory() as folder:
            envs = IsaacLabVecEnv(task(folder), 4, runtime=FakeRuntime())
            try:
                value = Tensor(np.arange(8.0).reshape(4, 2))
                rows = [row.scene for row in envs.rows]
                with envs.scene.cached():
                    got = [row.numpy(value) for row in rows]
                self.assertEqual(Tensor.copies, 1)
                np.testing.assert_array_equal(got[3], [6, 7])
                got[3][0] = -1  # a term's change to its row does not reach other reads
                with envs.scene.cached():
                    self.assertEqual(rows[3].numpy(value)[0], 6)
                rows[0].numpy(value)
                rows[1].numpy(value)
                self.assertEqual(Tensor.copies, 4)  # outside cached(): one copy per read
            finally:
                envs.close()

    def test_cached_reads_of_computed_tensors_stay_apart(self):
        free = []  # freed addresses, which the next tensor takes, as on a GPU
        fresh = iter(range(1, 10_000))

        class Computed:
            """A tensor whose memory returns to the allocator when it is dropped."""

            def __init__(self, array):
                self.array, self.shape, self.dtype = array, array.shape, array.dtype
                self.address = free.pop() if free else next(fresh)

            def __del__(self):
                free.append(self.address)

            def data_ptr(self):
                return self.address

            def stride(self):
                return self.array.strides

            def detach(self):
                return self

            cpu = detach

            def numpy(self):
                return self.array.copy()

        with tempfile.TemporaryDirectory() as folder:
            envs = IsaacLabVecEnv(task(folder), 2, runtime=FakeRuntime())
            try:
                with envs.scene.cached():
                    for value in range(CACHED_ARRAYS + 10):
                        got = envs.rows[1].scene.numpy(Computed(np.full((2, 3), value)))
                        np.testing.assert_array_equal(got, [value] * 3)
                    self.assertLessEqual(len(envs.scene._rows), CACHED_ARRAYS)
            finally:
                envs.close()

    def test_cached_keeps_the_scene_arrays_while_terms_compute(self):
        with tempfile.TemporaryDirectory() as folder:
            envs = IsaacLabVecEnv(task(folder), 1, runtime=FakeRuntime())
            try:
                shared = torch.zeros(1, 3)
                with envs.scene.cached():
                    first = envs.scene.rows(shared)
                    for _ in range(CACHED_ARRAYS * 2):
                        envs.scene.rows(shared + 1)
                        self.assertIs(envs.scene.rows(shared), first)
            finally:
                envs.close()

    @unittest.skipUnless(torch.cuda.is_available(), "needs a CUDA GPU")
    def test_cached_reads_of_computed_cuda_tensors_stay_apart(self):
        with tempfile.TemporaryDirectory() as folder:
            envs = IsaacLabVecEnv(task(folder), 2, runtime=FakeRuntime())
            try:
                state = torch.ones(2, 3, device="cuda")
                with envs.scene.cached():
                    for value in range(10):
                        got = envs.rows[1].scene.numpy(state * value)
                        np.testing.assert_array_equal(got, [value] * 3)
            finally:
                envs.close()


if __name__ == "__main__":
    unittest.main()
