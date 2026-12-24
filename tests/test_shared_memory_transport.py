import asyncio
import mmap
import os
import socket
import sys
import tempfile
import unittest

import numpy as np

from vuer_env import Env, EnvSpec, aio, make, registry
from vuer_env.controller import AsyncControllerEnv
from vuer_env.occupancy import OccupancyMapWrapper
from vuer_env.protocol import RemoteError
from vuer_env.spaces import Box, Dict, Discrete
from vuer_env.transport.server import serve_simulation
from vuer_env.transport.shared_memory import Layout, SealedBuffer, map_read_only

if sys.platform.startswith("linux"):
    from vuer_env.transport.shm_server import serve_shared_memory


class Simulation(Env):
    spec = EnvSpec(backend="sim")
    action_space = observation_space = Box(-1, 1, shape=(1,))

    def reset(self, *, seed=None, options=None):
        self.position = (seed or 0) / 10 + (options or {}).get("offset", 0.0)
        return self._observation(), {"seed": seed}

    def _observation(self):
        return np.array([self.position], dtype=np.float32)

    def step(self, action, *, modes=None, dt=None):
        assert isinstance(action, np.ndarray)
        self.position += float(action[0])
        return self._observation(), self.position, self.position > 1, False, {"dt": dt}

    def close(self):
        Simulation.closed += 1

    closed = 0


class CameraSimulation(Env):
    """A Dict observation with a 480x640 RGB image, a state vector and a discrete count."""

    spec = EnvSpec(backend="sim")
    action_space = Box(-1, 1, shape=(2,), dtype=np.float32)
    observation_space = Dict(
        {
            "image": Box(0, 255, shape=(480, 640, 3), dtype=np.uint8),
            "state": Box(-np.inf, np.inf, shape=(3,), dtype=np.float32),
            "count": Discrete(1000),
        }
    )

    def reset(self, *, seed=None, options=None):
        self.rng = np.random.default_rng(seed)
        self.count = 0
        self.state = np.zeros(3, dtype=np.float32)
        return self._observation(), {}

    def _observation(self):
        image = self.rng.integers(0, 256, size=(480, 640, 3), dtype=np.uint8)
        return {"image": image, "state": self.state.copy(), "count": self.count}

    def step(self, action, *, modes=None, dt=None):
        self.count += 1
        self.state[:2] += action
        return self._observation(), float(self.state.sum()), False, self.count >= 3, {}

    def close(self):
        pass


class WrongShapeSimulation(Simulation):
    def reset(self, *, seed=None, options=None):
        return np.zeros(2, dtype=np.float32), {}


@unittest.skipUnless(sys.platform.startswith("linux"), "the shared-memory transport needs Linux")
class SharedMemoryTransportTests(unittest.IsolatedAsyncioTestCase):
    def setUp(self):
        self.directory = tempfile.TemporaryDirectory(prefix="vuer-shm-")
        self.addCleanup(self.directory.cleanup)
        self.path = os.path.join(self.directory.name, "sim.sock")
        self.target = f"shm://{self.path}"
        for env_id, factory in (
            ("test/shm-sim-v0", Simulation),
            ("test/shm-camera-v0", CameraSimulation),
            ("test/shm-wrong-shape-v0", WrongShapeSimulation),
        ):
            registry.register(env_id, factory)

    async def test_in_process_network_and_shared_memory_agree(self):
        env_id, token = "test/shm-sim-v0", "local-test-token"
        actions = [np.array([0.25]), np.array([-0.5]), np.array([0.75])]

        def trajectory(env, steps):
            with env:
                observation, info = env.reset(seed=3, options={"offset": 0.05})
                rows = [(observation.tolist(), info)]
                for action in actions:
                    observation, *rest = steps(env, action)
                    rows.append((observation.tolist(), *rest))
            return rows

        with make(env_id) as local:
            expected = trajectory(local, lambda env, a: env.step(a.astype(np.float64)))
            spaces = (local.action_space, local.observation_space)

        async with serve_simulation(env_id, token=token, port=0) as server:
            url = f"ws://127.0.0.1:{server.sockets[0].getsockname()[1]}"
            network = await asyncio.to_thread(
                lambda: trajectory(make(url, token=token), lambda env, a: env.step(a))
            )
        async with serve_shared_memory(env_id, self.path):
            shared = await asyncio.to_thread(
                lambda: trajectory(make(self.target), lambda env, a: env.step(a))
            )
            async with await aio.make(self.target) as env:
                self.assertEqual(env.spec.backend, "sim")
                self.assertEqual((env.action_space, env.observation_space), spaces)
                observation, info = await env.reset(seed=3, options={"offset": 0.05})
                rows = [(observation.tolist(), info)]
                for action in actions:
                    observation, *rest = await env.step(action)
                    rows.append((observation.tolist(), *rest))
        self.assertEqual(network, expected)
        self.assertEqual(shared, expected)
        self.assertEqual(rows, expected)

    async def test_default_images_match_in_process_run_after_close(self):
        env_id = "test/shm-camera-v0"
        with make(env_id) as local:
            expected = [local.reset(seed=7)[0]]
            expected += [local.step(np.array([0.1, -0.2], dtype=np.float32))[0] for _ in range(3)]
        async with serve_shared_memory(env_id, self.path):
            async with await aio.make(self.target) as env:
                received = [(await env.reset(seed=7))[0]]
                for _ in range(3):
                    received.append((await env.step(np.array([0.1, -0.2], dtype=np.float32)))[0])
        for got, want in zip(received, expected):
            self.assertEqual(got.keys(), want.keys())
            np.testing.assert_array_equal(got["image"], want["image"])
            np.testing.assert_array_equal(got["state"], want["state"])
            self.assertEqual(got["image"].dtype, np.uint8)
            self.assertTrue(got["image"].flags.writeable)
            self.assertEqual(got["count"], want["count"])

    async def test_borrowed_views_are_read_only_and_reused(self):
        async with serve_shared_memory("test/shm-camera-v0", self.path):
            async with await aio.make(self.target, copy=False) as env:
                first, _ = await env.reset(seed=1)
                self.assertFalse(first["image"].flags.writeable)
                with self.assertRaises(ValueError):
                    first["image"][0, 0, 0] = 1
                before = first["image"].copy()
                second, *_ = await env.step(np.zeros(2, dtype=np.float32))
                self.assertFalse(np.array_equal(first["image"], before))
                np.testing.assert_array_equal(first["image"], second["image"])
                self.assertTrue(np.shares_memory(first["state"], second["state"]))
                self.assertFalse(first["state"].flags.writeable)
                self.assertEqual((first["count"], second["count"]), (0, 1))
                await env.reset(seed=1)
                np.testing.assert_array_equal(first["image"], before)

    async def test_sync_borrowed_and_default_arrays(self):
        def check_sync():
            with make(self.target, copy=False) as env:
                first, _ = env.reset(seed=2)
                saved = first.copy()
                second, *_ = env.step(np.array([0.5]))
                self.assertFalse(first.flags.writeable)
                self.assertTrue(np.shares_memory(first, second))
                self.assertFalse(np.array_equal(first, saved))
            with make(self.target) as env:
                first, _ = env.reset(seed=2)
                second, *_ = env.step(np.array([0.5]))
                env.reset(seed=7)
            self.assertTrue(first.flags.owndata)
            self.assertTrue(first.flags.writeable)
            self.assertFalse(np.shares_memory(first, second))
            np.testing.assert_array_equal(first, saved)

        async with serve_shared_memory("test/shm-sim-v0", self.path):
            await asyncio.to_thread(check_sync)

    async def test_close_releases_client_but_preserves_live_buffer_exports(self):
        async with serve_shared_memory("test/shm-sim-v0", self.path):
            env = await aio.make(self.target, copy=False)
            observation, _ = await env.reset(seed=2)
            mapping = env._buffer
            await env.close()
            self.assertIsNone(env._buffer)
            # Closing a borrowed array's backing mmap would leave an unsafe pointer.
            self.assertFalse(mapping.closed)
            del observation
            mapping.close()
            self.assertTrue(mapping.closed)

    async def test_controller_keeps_distinct_inner_frames(self):
        class Controller(AsyncControllerEnv):
            action_space = Simulation.action_space

            def control(self, command, inner_obs):
                return np.array([0.25], dtype=np.float32)

            def observe(self, inner_obs, window):
                self.window = window
                return inner_obs

        async with serve_shared_memory("test/shm-sim-v0", self.path):
            async with await aio.make(self.target, copy=False) as inner:
                env = Controller(inner, rate_hz=10, inner_rate_hz=20)
                await env.reset(seed=0)
                await env.step({})
                frames = env.window.observations
                await env.step({})
                np.testing.assert_array_equal(frames, [[0.25], [0.5]])

    async def test_controller_holds_the_command_it_was_given(self):
        class Hold(AsyncControllerEnv):
            action_space = Dict({"arm": Box(-1, 1, shape=(1,))}, required=False)
            safe = False

            def initial_command(self, inner_obs):
                return {"arm": inner_obs}

            def safe_command(self, inner_obs):
                return {"arm": inner_obs} if self.safe else None

            def control(self, command, inner_obs):
                self.held.append(float(command["arm"][0]))
                return np.array([0.25], dtype=np.float32)

        async with serve_shared_memory("test/shm-sim-v0", self.path):
            async with await aio.make(self.target, copy=False) as inner:
                env = Hold(inner, rate_hz=10, inner_rate_hz=20, command_timeout_s=None)
                env.held = []
                obs, _ = await env.reset(seed=0)
                await env.step({})
                self.assertEqual(env.held, [0.0, 0.0])
                env.held.clear()
                await env.step({"arm": obs})  # A policy may return part of its observation.
                self.assertEqual(env.held, [0.5, 0.5])
                env.held.clear()
                env.safe, env.command_timeout_ticks = True, 2
                await env.step({})
                env.command_timeout_ticks = None
                await env.step({})
                self.assertEqual(len(set(env.held[1:])), 1)

    async def test_occupancy_map_integrates_every_borrowed_scan(self):
        class Lidar(Simulation):
            observation_space = Dict(
                {
                    "lidars": Dict({"front": Box(-9, 9, (8, 3), np.float64)}),
                    "stamps": Dict({"front": Box(0, 9, (), np.float64)}),
                    "odometry": Dict({"pose": Box(-9, 9, (3,), np.float64)}),
                }
            )

            def _frame(self):
                angles = np.linspace(0, 6, 8)
                scan = np.c_[3 * np.cos(angles), 3 * np.sin(angles), np.ones(8)]
                pose = np.array([self.ticks * 0.1, 0.0, 0.0])
                return {
                    "lidars": {"front": scan},
                    "stamps": {"front": np.float64(self.ticks * 0.1)},
                    "odometry": {"pose": pose},
                }

            def reset(self, *, seed=None, options=None):
                self.ticks = 0
                return self._frame(), {}

            def step(self, action, *, modes=None, dt=None):
                self.ticks += 1
                return self._frame(), 0.0, False, False, {}

        def scans():
            env = make(self.target, copy=False)
            with OccupancyMapWrapper(env, {"front": np.eye(4)}, pose="odometry") as mapped:
                mapped.reset()
                for _ in range(5):
                    mapped.step(np.array([0.0], dtype=np.float32))
                return mapped.mapper.scans

        registry.register("test/shm-lidar-v0", Lidar)
        async with serve_shared_memory("test/shm-lidar-v0", self.path):
            self.assertEqual(await asyncio.to_thread(scans), 6)

    async def test_token_and_client_limit(self):
        async with serve_shared_memory("test/shm-sim-v0", self.path, token="secret"):
            with self.assertRaisesRegex(RemoteError, "Authentication"):
                await aio.make(self.target, token="wrong")
            async with await aio.make(self.target, token="secret") as env:
                await env.reset(seed=1)
                with self.assertRaisesRegex(RemoteError, "capacity"):
                    await aio.make(self.target, token="secret")
            async with await aio.make(self.target, token="secret") as env:
                await env.reset(seed=2)

    async def test_observation_that_does_not_fit_its_space_is_a_remote_error(self):
        async with serve_shared_memory("test/shm-wrong-shape-v0", self.path):
            env = await aio.make(self.target)
            with self.assertRaisesRegex(RemoteError, "wire protocol"):
                await env.reset(seed=3)
            with self.assertRaises(RuntimeError):
                await env.reset(seed=3)

    async def test_disconnect_closes_the_environment_and_server_exit_fails_the_client(self):
        closed = Simulation.closed
        async with serve_shared_memory("test/shm-sim-v0", self.path):
            env = await aio.make(self.target)
            await env.reset(seed=1)
            env._sock.close()  # the policy process dies
            for _ in range(100):
                if Simulation.closed > closed:
                    break
                await asyncio.sleep(0.01)
            self.assertEqual(Simulation.closed, closed + 1)
            env = await aio.make(self.target)
            await env.reset(seed=1)
        self.assertFalse(os.path.exists(self.path))
        with self.assertRaises((ConnectionError, OSError)):
            await env.step(np.array([0.1]))

    async def test_socket_paths(self):
        with self.assertRaisesRegex(ValueError, "absolute"):
            await aio.make("shm://relative/sim.sock")
        with self.assertRaisesRegex(TypeError, "copy"):
            make(self.target, scale=2)
        with open(self.path, "w"):
            pass
        with self.assertRaisesRegex(ValueError, "not a socket"):
            async with serve_shared_memory("test/shm-sim-v0", self.path):
                pass
        os.unlink(self.path)
        stale = socket.socket(socket.AF_UNIX, socket.SOCK_STREAM)
        stale.bind(self.path)
        stale.close()  # a socket file left behind by a server that exited
        async with serve_shared_memory("test/shm-sim-v0", self.path):
            self.assertEqual(os.stat(self.path).st_mode & 0o777, 0o600)
            with self.assertRaisesRegex(ValueError, "Another server"):
                async with serve_shared_memory("test/shm-sim-v0", self.path):
                    pass


@unittest.skipUnless(sys.platform.startswith("linux"), "memfd needs Linux")
class SealedBufferTests(unittest.TestCase):
    def test_client_mapping_is_read_only(self):
        buffer = SealedBuffer(4096)
        self.addCleanup(buffer.close)
        buffer.map[:4] = b"abcd"
        view, _ = map_read_only(os.dup(buffer.fd), 4096)
        self.addCleanup(view.close)
        self.assertEqual(view[:4], b"abcd")
        with self.assertRaises(TypeError):
            view[0] = 0
        if buffer.write_sealed:
            other = os.dup(buffer.fd)
            self.addCleanup(os.close, other)
            with self.assertRaises(PermissionError):
                mmap.mmap(other, 4096, mmap.MAP_SHARED, mmap.PROT_READ | mmap.PROT_WRITE)
            with self.assertRaises(PermissionError):
                os.ftruncate(other, 0)

    def test_layout_places_each_array_once(self):
        layout = Layout(CameraSimulation.observation_space)
        self.assertEqual(set(layout.fields), {("image",), ("state",)})
        offsets = sorted(offset for offset, _, _ in layout.fields.values())
        self.assertTrue(all(offset % 64 == 0 for offset in offsets))
        self.assertGreaterEqual(layout.size, 480 * 640 * 3 + 3 * 4)


if __name__ == "__main__":
    unittest.main()
