import asyncio
import unittest
from importlib.metadata import EntryPoint
from time import sleep
from unittest.mock import patch

import numpy as np

from vuer_env import Env, EnvSpec, aio, make, registry
from vuer_env.protocol import RemoteError
from vuer_env.spaces import Box
from vuer_env.transport.server import serve_simulation


class Simulation(Env):
    spec = EnvSpec(backend="sim")
    action_space = observation_space = Box(-1, 1, shape=(1,))
    scale = 1

    def reset(self, *, seed=None, options=None):
        self.position = (seed or 0) / 10
        return self._observation(), {"scale": self.scale}

    def _observation(self):
        return np.array([self.position], dtype=np.float32)

    def step(self, action, *, modes=None, dt=None):
        assert isinstance(action, np.ndarray)
        self.position += self.scale * float(action[0])
        return self._observation(), self.position, False, False, {}

    def close(self):
        self.position = None


class SlowSimulation(Simulation):
    def __init__(self):
        sleep(0.4)


class NonFiniteSimulation(Simulation):
    def reset(self, *, seed=None, options=None):
        obs, info = super().reset(seed=seed, options=options)
        return obs, {**info, "infinite": float("inf")}


class AlternateSimulation(Simulation):
    scale = 2


_FACTORIES = {"test/transport-sim-v0": f"{__name__}:AlternateSimulation"}


class SimulationServiceTests(unittest.IsolatedAsyncioTestCase):
    def setUp(self):
        self.env_id = "test/transport-sim-v0"
        registry.register(self.env_id, Simulation)
        registry._sim_backends.cache_clear()
        self.addCleanup(registry._sim_backends.cache_clear)

    async def _compare_local_and_remote(self, scale):
        token = "local-test-token"
        with make(self.env_id) as local:
            local_observation, local_info = local.reset(seed=3)
            self.assertEqual(local_info, {"scale": scale})
            async with serve_simulation(self.env_id, token=token, port=0) as server:
                port = server.sockets[0].getsockname()[1]
                url = f"ws://127.0.0.1:{port}"
                with self.assertRaises(RemoteError):
                    await aio.make(url, token="invalid-token")
                async with await aio.make(url, token=token) as remote:
                    self.assertEqual(remote.spec.backend, "sim")
                    self.assertEqual(remote.action_space, local.action_space)
                    self.assertEqual(remote.observation_space, local.observation_space)
                    with self.assertRaises(RemoteError):
                        await aio.make(url, token=token)
                    observation, info = await remote.reset(seed=3)
                    np.testing.assert_array_equal(observation, local_observation)
                    self.assertEqual(info, local_info)
                    for action in (np.array([0.1]), np.array([-0.25])):
                        remote_step = await remote.step(action)
                        local_step = local.step(action.astype(local.action_space.dtype))
                        np.testing.assert_array_equal(remote_step[0], local_step[0])
                        self.assertEqual(remote_step[1:], local_step[1:])

                def use_sync_client():
                    with make(url, token=token) as remote:
                        return remote.reset(seed=3)

                observed, info = await asyncio.to_thread(use_sync_client)
                np.testing.assert_array_equal(observed, local_observation)
                self.assertEqual(info, local_info)

    async def test_stock_provider_through_network(self):
        await self._compare_local_and_remote(scale=1)

    async def test_installed_provider_with_same_target(self):
        with make(self.env_id) as env:
            self.assertIs(type(env), Simulation)
        registry._sim_backends.cache_clear()
        original = registry.importlib.metadata.entry_points
        alternate = EntryPoint(
            "alternate", f"{__name__}:_FACTORIES", registry.SIM_BACKEND_GROUP
        )
        with patch.object(
            registry.importlib.metadata,
            "entry_points",
            side_effect=lambda **kwargs: (
                [alternate]
                if kwargs.get("group") == registry.SIM_BACKEND_GROUP
                else original(**kwargs)
            ),
        ):
            await self._compare_local_and_remote(scale=2)

    async def test_cold_start_has_a_separate_timeout(self):
        env_id = "test/slow-simulator-v0"
        token = "local-test-token"
        registry.register(env_id, SlowSimulation)
        async with serve_simulation(env_id, token=token, port=0) as server:
            url = f"ws://127.0.0.1:{server.sockets[0].getsockname()[1]}"
            async with await aio.make(url, token=token, timeout=0.2) as remote:
                observation, _ = await remote.reset(seed=3)
                np.testing.assert_array_equal(
                    observation, np.array([0.3], dtype=np.float32)
                )

    async def test_unencodable_observation_is_reported_as_a_remote_error(self):
        env_id = "test/non-finite-simulator-v0"
        token = "local-test-token"
        registry.register(env_id, NonFiniteSimulation)
        async with serve_simulation(env_id, token=token, port=0) as server:
            url = f"ws://127.0.0.1:{server.sockets[0].getsockname()[1]}"
            async with await aio.make(url, token=token) as remote:
                with self.assertRaisesRegex(RemoteError, "wire protocol"):
                    await remote.reset(seed=3)

    def test_provider_conflict_affects_only_its_environment(self):
        stock_id = "test/other-stock-simulator-v0"
        registry.register(stock_id, Simulation)
        original = registry.importlib.metadata.entry_points
        alternates = [
            EntryPoint(name, f"{__name__}:_FACTORIES", registry.SIM_BACKEND_GROUP)
            for name in ("first", "second")
        ]
        with patch.object(
            registry.importlib.metadata,
            "entry_points",
            side_effect=lambda **kwargs: (
                alternates
                if kwargs.get("group") == registry.SIM_BACKEND_GROUP
                else original(**kwargs)
            ),
        ):
            with make(stock_id) as env:
                self.assertIs(type(env), Simulation)
            with self.assertRaisesRegex(
                ValueError, "multiple installed simulation providers"
            ):
                make(self.env_id)

    def test_non_simulator_and_cleartext_network_are_rejected(self):
        registry.register("test/transport-robot-v0", Simulation, kind="robot")
        with self.assertRaisesRegex(ValueError, "not registered as a simulator"):
            serve_simulation("test/transport-robot-v0", token="test-token")
        with self.assertRaisesRegex(ValueError, "outside loopback"):
            serve_simulation(self.env_id, token="test-token", host="0.0.0.0")
