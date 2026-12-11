"""Isaac Lab stays on the thread that started it; other threads are routed or refused."""

import tempfile
import threading
import unittest
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

import numpy as np
from test_scene import FakeRuntime
from vuer_lab.scene import SceneCfg
from vuer_lab_isaaclab import IsaacLabEnv, IsaacLabScene, isaac_thread, on_isaac_thread
from vuer_lab_isaaclab.runtime import IsaacLabRuntime

from vuer_env import Env, EnvSpec
from vuer_env.spaces import Box


def start_isaac():
    """Stand in for Isaac Lab starting: the calling thread becomes its owner."""
    IsaacLabRuntime._thread = IsaacLabRuntime._thread or threading.current_thread()


class RecordingEnv(Env):
    """Records the thread of every call."""

    def __init__(self):
        start_isaac()
        self.threads = [threading.current_thread()]

    spec = EnvSpec(backend="sim")
    action_space = Box(-1, 1, shape=(1,), dtype=np.float32)
    observation_space = Box(-1, 1, shape=(1,), dtype=np.float32)

    def reset(self, *, seed=None, options=None):
        self.threads.append(threading.current_thread())
        return np.zeros(1, np.float32), {"seed": seed}

    def step(self, action, *, modes=None, dt=None):
        self.threads.append(threading.current_thread())
        if action[0] > 0.5:
            raise ValueError("too far")
        return np.zeros(1, np.float32), 0.0, False, False, {}

    def close(self):
        self.threads.append(threading.current_thread())


def in_worker(fn):
    with ThreadPoolExecutor(1) as pool:
        return pool.submit(fn).result()


class ThreadTests(unittest.TestCase):
    def setUp(self):
        IsaacLabRuntime._thread = None
        self.addCleanup(setattr, IsaacLabRuntime, "_thread", None)

    def test_started_on_main_thread_stays_there(self):
        env = IsaacLabEnv(RecordingEnv)
        env.reset(seed=1)
        self.assertEqual(set(env.env.threads), {threading.main_thread()})
        with self.assertRaisesRegex(RuntimeError, "runs on thread 'MainThread'"):
            in_worker(lambda: env.step(np.zeros(1, np.float32)))

    def test_started_on_worker_uses_the_isaac_thread(self):
        env = in_worker(lambda: IsaacLabEnv(RecordingEnv))
        in_worker(lambda: env.reset(seed=3))
        in_worker(lambda: env.step(np.zeros(1, np.float32)))
        self.assertEqual(env.reset(seed=4)[1], {"seed": 4})
        env.close()
        self.assertEqual(set(env.env.threads), {isaac_thread()})
        self.assertEqual(len(env.env.threads), 5)
        self.assertIs(env.unwrapped, env.env)
        self.assertEqual(env.action_space.shape, (1,))

    def test_errors_reach_the_caller(self):
        env = in_worker(lambda: IsaacLabEnv(RecordingEnv))
        with self.assertRaisesRegex(ValueError, "too far"):
            env.step(np.ones(1, np.float32))

    def scene_cfg(self, folder, **options):
        (Path(folder) / "robot.usd").touch()
        return SceneCfg.from_bundle(
            Path(folder), "robot.usd", physics_dt=0.01, decimation=1, episode_steps=1,
            backend_options=options,
        )

    def test_scene_refuses_another_thread(self):
        with tempfile.TemporaryDirectory() as folder:
            cfg = self.scene_cfg(folder)
            scene = in_worker(
                lambda: on_isaac_thread(lambda: IsaacLabScene(cfg, runtime=FakeRuntime()))
            )
        IsaacLabRuntime._thread = isaac_thread()
        try:
            for call in (scene.step, scene.close, lambda: scene.reset(seed=None, options=None)):
                with self.assertRaisesRegex(RuntimeError, "belongs to thread 'isaaclab'"):
                    call()
            on_isaac_thread(lambda: scene.reset(seed=None, options=None))
            on_isaac_thread(scene.step)
            self.assertEqual(scene.ticks, 1)
        finally:
            on_isaac_thread(scene.close)

    def test_rendering_scene_needs_the_main_thread(self):
        with tempfile.TemporaryDirectory() as folder:
            cfg = self.scene_cfg(folder, render=True)
            with self.assertRaisesRegex(RuntimeError, "must be built on the main thread"):
                in_worker(lambda: IsaacLabScene(cfg, runtime=FakeRuntime()))
            scene = IsaacLabScene(cfg, runtime=FakeRuntime())
            scene.close()


if __name__ == "__main__":
    unittest.main()
