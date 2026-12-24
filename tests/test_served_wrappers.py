"""A service exposes the outermost registered wrapper across both transports."""

import os
import sys
import tempfile
import unittest
from unittest.mock import patch

import numpy as np

from vuer_env import Env, EnvSpec, aio, make, registry
from vuer_env.spaces import Box
from vuer_env.transport.server import serve_simulation
from vuer_env.wrappers import Wrapper

ENV_ID = "test/wrapped-service-v0"


class Simulation(Env):
    spec = EnvSpec(backend="sim")
    action_space = Box(-1, 1, shape=(1,))
    observation_space = Box(-1, 1, shape=(2,))

    def reset(self, *, seed=None, options=None):
        return np.array([0, 1], dtype=np.float32), {"target": 1}

    def step(self, action, *, modes=None, dt=None):
        position = float(action[0])
        return np.array([position, 1], dtype=np.float32), position, True, False, {"target": 1}

    def close(self):
        pass


class DifferenceAction(Wrapper):
    action_space = Box(0, 1, shape=(2,))

    def action(self, action):
        return action[:1] - action[1:]


class PolicyView(Wrapper):
    observation_space = Box(-1, 1, shape=(1,))

    def reset(self, **kwargs):
        observation, _ = self.env.reset(**kwargs)
        return observation[:1], {}

    def step(self, action, **kwargs):
        observation, _, terminated, truncated, _ = self.env.step(action, **kwargs)
        return observation[:1], 0.0, terminated, truncated, {}


def wrapped_env():
    return PolicyView(DifferenceAction(Simulation()))


class ServedWrappers(unittest.IsolatedAsyncioTestCase):
    def setUp(self):
        registry.register(ENV_ID, wrapped_env)

    async def check_trajectory(self):
        with make(ENV_ID) as local:
            async with await aio.make() as remote:
                self.assertEqual(remote.action_space, DifferenceAction.action_space)
                self.assertEqual(remote.observation_space, PolicyView.observation_space)
                observation, info = await remote.reset()
                np.testing.assert_array_equal(observation, local.reset()[0])
                self.assertEqual(info, {})
                action = np.array([0.75, 0.25], dtype=np.float32)
                observed = await remote.step(action)
                np.testing.assert_array_equal(observed[0], local.step(action)[0])
                np.testing.assert_array_equal(observed[0], [0.5])
                self.assertEqual(observed[1:], (0.0, True, False, {}))

    async def test_websocket(self):
        async with serve_simulation(ENV_ID, token="test-token", port=0) as server:
            uri = f"ws://127.0.0.1:{server.sockets[0].getsockname()[1]}"
            settings = {"VUER_ENV_URI": uri, "DL_ENV_TOKEN": "test-token"}
            with patch.dict(os.environ, settings, clear=True):
                await self.check_trajectory()

    @unittest.skipUnless(sys.platform.startswith("linux"), "shared memory needs Linux")
    async def test_shared_memory(self):
        from vuer_env.transport.shm_server import serve_shared_memory

        with tempfile.TemporaryDirectory() as directory:
            path = os.path.join(directory, "sim.sock")
            async with serve_shared_memory(ENV_ID, path, token="test-token"):
                settings = {"DL_ENV_URI": f"shm://{path}", "VUER_ENV_TOKEN": "test-token"}
                with patch.dict(os.environ, settings, clear=True):
                    await self.check_trajectory()
