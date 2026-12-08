import asyncio
import struct
import unittest

import msgpack
import numpy as np
from websockets.asyncio.client import connect
from websockets.asyncio.server import serve

from vuer_env import Env, EnvSpec, aio, make, registry
from vuer_env.interface import describe_env
from vuer_env.protocol import (
    ARRAY_EXT,
    MAX_ARRAY_MESSAGE_BYTES,
    MAX_MESSAGE_BYTES,
    VERSION,
    ProtocolError,
    decode,
    encode,
    plain,
)
from vuer_env.spaces import Box, Dict, Discrete
from vuer_env.transport._ops import arguments, dispatch
from vuer_env.transport.server import serve_simulation

TOKEN = "array-test-token"


def frame(value):
    return {"v": VERSION, "id": 1, "ok": True, "result": value}


def roundtrip(value):
    return decode(encode(frame(plain(value, arrays=True)), arrays=True), arrays=True)["result"]


def camera(height, width, cameras=1):
    """An environment class with RGB cameras, a state vector and a step count."""
    names = [f"camera_{i}" for i in range(cameras)]
    shape = (height, width, 3)

    class Camera(Env):
        spec = EnvSpec(backend="sim")
        action_space = Box(-1, 1, shape=(2,), dtype=np.float32)
        observation_space = Dict(
            {
                **{name: Box(0, 255, shape=shape, dtype=np.uint8) for name in names},
                "state": Box(-np.inf, np.inf, shape=(3,), dtype=np.float32),
                "count": Discrete(1000),
            }
        )

        def reset(self, *, seed=None, options=None):
            self.rng = np.random.default_rng(seed)
            self.count = 0
            self.state = np.zeros(3, dtype=np.float32)
            return self._observation(), {"seed": seed}

        def _observation(self):
            images = {
                name: self.rng.integers(0, 256, size=shape, dtype=np.uint8) for name in names
            }
            return {**images, "state": self.state.copy(), "count": self.count}

        def step(self, action, *, modes=None, dt=None):
            self.count += 1
            self.state[:2] += action
            info = {"contacts": np.arange(3)}  # info keeps plain lists on the wire
            return self._observation(), float(self.state.sum()), False, self.count >= 3, info

        def close(self):
            pass

    return Camera


for _env_id, _factory in (
    ("test/array-camera-v0", camera(480, 640)),
    ("test/array-two-720p-v0", camera(720, 1280, cameras=2)),
    ("test/array-small-v0", camera(4, 5)),
):
    registry.register(_env_id, _factory)


class ProtocolTests(unittest.TestCase):
    def test_arrays_round_trip_with_dtype_and_shape(self):
        cases = [
            np.arange(24, dtype=np.uint8).reshape(2, 3, 4),
            np.linspace(-1, 1, 7, dtype=np.float32),
            np.array([[1.5, -2.0]], dtype=np.float64),
            np.array([True, False]),
            np.arange(6, dtype=np.int64).reshape(3, 2)[:, 1],  # not contiguous
            np.arange(4, dtype=">f4"),  # big-endian input
            np.zeros((0, 3), dtype=np.float16),
            np.arange(5, dtype=np.uint16),
        ]
        for array in cases:
            with self.subTest(dtype=array.dtype.str, shape=array.shape):
                got = roundtrip({"x": array})["x"]
                self.assertIsInstance(got, np.ndarray)
                self.assertEqual(got.shape, array.shape)
                self.assertEqual(got.dtype, array.dtype.newbyteorder("<"))
                np.testing.assert_array_equal(got, array)
                self.assertTrue(got.flags.writeable)

    def test_scalars_and_unsupported_arrays_stay_plain_data(self):
        value = roundtrip({"scalar": np.float32(2.5), "zero_d": np.array(3), "list": [1, 2]})
        self.assertEqual(value, {"scalar": 2.5, "zero_d": 3, "list": [1, 2]})
        with self.assertRaises(ProtocolError):
            roundtrip({"complex": np.array([1 + 2j])})

    def test_non_finite_floats_are_rejected(self):
        for bad in (np.nan, np.inf):
            with self.assertRaises(ProtocolError):
                encode(frame({"x": np.array([0.0, bad], dtype=np.float32)}), arrays=True)

    def test_peers_that_did_not_opt_in_reject_binary_arrays(self):
        data = encode(frame(plain({"x": np.arange(3)}, arrays=True)), arrays=True)
        with self.assertRaises(ProtocolError):
            decode(data)
        with self.assertRaises(ProtocolError):
            encode(frame({"x": np.arange(3)}))  # without plain(), arrays never pass

    def test_malformed_arrays_are_rejected(self):
        def ext(payload, code=ARRAY_EXT):
            return msgpack.packb(
                {"v": VERSION, "x": msgpack.ExtType(code, payload)}, use_bin_type=True
            )

        def array(name, shape, data):
            return (
                bytes([len(name)]) + name + bytes([len(shape)])
                + struct.pack(f"<{len(shape)}Q", *shape) + data
            )

        cases = {
            "unknown extension": ext(array(b"|u1", (2,), b"ab"), code=7),
            "object dtype": ext(array(b"|O", (1,), b"\0" * 8)),
            "complex dtype": ext(array(b"<c8", (1,), b"\0" * 8)),
            "short data": ext(array(b"<f4", (2,), b"\0" * 4)),
            "long data": ext(array(b"|u1", (2,), b"abc")),
            "too many dims": ext(array(b"|u1", (1,) * 33, b"a")),
            "truncated": ext(b"\x03<f"),
            "non-finite": ext(array(b"<f4", (1,), struct.pack("<f", float("nan")))),
        }
        for name, data in cases.items():
            with self.subTest(name), self.assertRaises(ProtocolError):
                decode(data, arrays=True)

    def test_size_limits(self):
        image = np.zeros(2 * MAX_MESSAGE_BYTES, dtype=np.uint8)
        data = encode(frame(plain({"image": image}, arrays=True)), arrays=True)
        self.assertEqual(decode(data, arrays=True)["result"]["image"].size, image.size)
        with self.assertRaises(ProtocolError):
            decode(data)
        with self.assertRaises(ProtocolError):
            encode(
                frame(plain({"x": np.zeros(MAX_ARRAY_MESSAGE_BYTES, np.uint8)}, arrays=True)),
                arrays=True,
            )


class WebSocketArrayTests(unittest.IsolatedAsyncioTestCase):
    async def run_remote(self, env_id, steps):
        async with serve_simulation(env_id, token=TOKEN, port=0) as server:
            url = f"ws://127.0.0.1:{server.sockets[0].getsockname()[1]}"
            sync_rows = await asyncio.to_thread(lambda: steps(make(url, token=TOKEN)))
            async with await aio.make(url, token=TOKEN) as env:
                observation, _ = await env.reset(seed=7)
                async_rows = [observation]
                for _ in range(3):
                    observation, *_ = await env.step(np.array([0.1, -0.2], dtype=np.float32))
                    async_rows.append(observation)
        return sync_rows, async_rows

    def assert_same(self, got_rows, want_rows):
        self.assertEqual(len(got_rows), len(want_rows))
        for got, want in zip(got_rows, want_rows):
            self.assertEqual(got.keys(), want.keys())
            for key, value in want.items():
                if isinstance(value, np.ndarray):
                    self.assertEqual(got[key].dtype, value.dtype)
                    self.assertTrue(got[key].flags.writeable)
                    np.testing.assert_array_equal(got[key], value)
                else:
                    self.assertEqual(got[key], value)

    def collect(self, env):
        with env:
            rows = [env.reset(seed=7)[0]]
            for _ in range(3):
                rows.append(env.step(np.array([0.1, -0.2], dtype=np.float32))[0])
        return rows

    async def test_camera_images_cross_the_network(self):
        for env_id in ("test/array-camera-v0", "test/array-two-720p-v0"):
            with self.subTest(env_id):
                expected = self.collect(make(env_id))
                sync_rows, async_rows = await self.run_remote(env_id, self.collect)
                self.assert_same(sync_rows, expected)
                self.assert_same(async_rows, expected)

    async def test_info_and_reward_stay_plain(self):
        async with serve_simulation("test/array-camera-v0", token=TOKEN, port=0) as server:
            url = f"ws://127.0.0.1:{server.sockets[0].getsockname()[1]}"
            async with await aio.make(url, token=TOKEN) as env:
                _, info = await env.reset(seed=1)
                self.assertEqual(info, {"seed": 1})
                _, reward, _, _, info = await env.step(np.zeros(2, dtype=np.float32))
                self.assertEqual(info, {"contacts": [0, 1, 2]})
                self.assertIsInstance(reward, float)

    async def test_client_that_did_not_opt_in_gets_plain_lists(self):
        """A client from before binary arrays: auth, describe without args, plain frames."""
        for env_id, fits in (("test/array-small-v0", True), ("test/array-camera-v0", False)):
            async with serve_simulation(env_id, token=TOKEN, port=0) as server:
                url = f"ws://127.0.0.1:{server.sockets[0].getsockname()[1]}"
                async with connect(url, max_size=MAX_MESSAGE_BYTES) as connection:
                    replies = []
                    for i, (op, args) in enumerate(
                        (("auth", {"token": TOKEN}), ("describe", {}), ("reset", {"seed": 3}))
                    ):
                        request = {"v": VERSION, "id": i, "op": op, "args": args}
                        await connection.send(encode(request))
                        replies.append(decode(await connection.recv()))
            with self.subTest(env_id):
                self.assertEqual(replies[0]["result"]["arrays"], 1)
                if fits:
                    image = replies[2]["result"]["observation"]["camera_0"]
                    self.assertIsInstance(image, list)
                    self.assertEqual(np.asarray(image).shape, (4, 5, 3))
                else:
                    self.assertFalse(replies[2]["ok"])
                    self.assertIn("wire protocol", replies[2]["error"])

    async def test_new_client_with_a_server_that_offers_no_arrays(self):
        """A server from before binary arrays: it rejects describe arguments."""
        describe_args = []

        async def handler(connection):
            env = make("test/array-small-v0")
            sequence = 0
            frame_in = decode(await connection.recv())
            await connection.send(
                encode({"v": VERSION, "id": 0, "ok": True, "result": {"describe": True}})
            )
            async for payload in connection:
                frame_in = decode(payload)
                sequence = frame_in["id"]
                args = arguments(frame_in, sequence)
                if frame_in["op"] == "describe":
                    describe_args.append(args)
                if frame_in["op"] == "close":
                    await connection.send(
                        encode({"v": VERSION, "id": sequence, "ok": True, "result": {}})
                    )
                    break
                if frame_in["op"] == "describe" and not args:
                    result = describe_env(env)
                else:
                    sync = {"reset": env.reset, "step": env.step}

                    class Wrapped:
                        action_space = env.action_space

                        async def reset(self, **kwargs):
                            return sync["reset"](**kwargs)

                        async def step(self, **kwargs):
                            return sync["step"](**kwargs)

                    result = await dispatch(Wrapped(), frame_in["op"], args)
                await connection.send(
                    encode({"v": VERSION, "id": sequence, "ok": True, "result": plain(result)})
                )
            env.close()

        async with serve(handler, "127.0.0.1", 0, max_size=MAX_MESSAGE_BYTES) as server:
            url = f"ws://127.0.0.1:{server.sockets[0].getsockname()[1]}"
            async with await aio.make(url, token=TOKEN) as env:
                observation, _ = await env.reset(seed=3)
                observation, *_ = await env.step(np.zeros(2, dtype=np.float32))
        self.assertEqual(describe_args, [{}])
        self.assertEqual(observation["camera_0"].dtype, np.uint8)
        self.assertEqual(observation["camera_0"].shape, (4, 5, 3))


if __name__ == "__main__":
    unittest.main()
