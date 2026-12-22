"""The same connection settings apply to sync and async clients and service CLIs."""

import os
import sys
import unittest
from types import SimpleNamespace
from unittest.mock import patch

from vuer_env import aio, make, registry
from vuer_env.transport import server


class ClientDefaults(unittest.IsolatedAsyncioTestCase):
    def setUp(self):
        clean = patch.dict(os.environ, {}, clear=True)
        clean.start()
        self.addCleanup(clean.stop)

    async def test_explicit_arguments_and_both_prefixes(self):
        uri = "wss://one.example/env"
        os.environ.update(
            VUER_ENV_URI=uri,
            DL_ENV_URI="wss://two.example/env",
            VUER_ENV_TOKEN="first",
            DL_ENV_TOKEN="second",
            VUER_ENV_KEY="test/local-v0",
        )
        with patch("vuer_env.sync._make_remote") as connect:
            make()
            connect.assert_called_once_with(uri, token="first", timeout=2.0)
            make(uri, token="explicit", timeout=3)
            connect.assert_called_with(uri, token="explicit", timeout=3)
            make(uri)
            connect.assert_called_with(uri, token="first", timeout=2.0)

        os.environ.update(VUER_ENV_URI="", VUER_ENV_TOKEN="")
        with patch("vuer_env.client.make") as connect:
            await aio.make()
            connect.assert_awaited_once_with("wss://two.example/env", token="second", timeout=2.0)

    async def test_local_keys_and_explicit_target(self):
        os.environ.update(VUER_ENV_KEY="a", DL_ENV_KEY="b", DL_ENV_TOKEN="unused")
        with patch.object(registry, "make") as local:
            make(seed=1)
            local.assert_called_once_with("a", seed=1)
            os.environ.update(VUER_ENV_URI="wss://one.example/env")
            make("c")
            local.assert_called_with("c")
        os.environ.update(VUER_ENV_URI="", VUER_ENV_KEY="")
        with patch.object(registry, "make_async") as local:
            await aio.make()
            local.assert_awaited_once_with("b")

    async def test_never_forward_token_to_a_different_target(self):
        os.environ.update(DL_ENV_TOKEN="private")
        with patch("vuer_env.sync._make_remote") as connect:
            with self.assertRaisesRegex(TypeError, "needs token"):
                make()
            connect.assert_not_called()
            make(token="explicit")
            connect.assert_called_once_with("ws://127.0.0.1:8767", token="explicit", timeout=2.0)
        os.environ["DL_ENV_URI"] = "wss://one.example/env"
        with patch("vuer_env.client.make") as connect:
            with self.assertRaisesRegex(TypeError, "needs token"):
                await aio.make("wss://two.example/env")
            connect.assert_not_called()
        with patch("vuer_env.transport.shm_client.connect") as connect:
            make("shm:///run/other.sock")
            connect.assert_called_once_with("shm:///run/other.sock", token=None, timeout=2.0)

    def test_misplaced_targets(self):
        os.environ["VUER_ENV_KEY"] = "ws://host"
        with self.assertRaisesRegex(ValueError, "registered local ID"):
            make()
        os.environ["DL_ENV_URI"] = "https://host"
        with self.assertRaisesRegex(ValueError, "must use"):
            make()


class ServiceDefaults(unittest.TestCase):
    def test_websocket_requires_token(self):
        args = SimpleNamespace(cert=None, key=None, host="localhost", port=0, max_clients=1)
        with patch.dict(os.environ, {}, clear=True):
            with self.assertRaisesRegex(ValueError, "DL_ENV_TOKEN"):
                server.run_service("test", args)
            os.environ.update(VUER_ENV_TOKEN="", DL_ENV_TOKEN="second")
            with patch.object(server, "serve_simulation", side_effect=KeyboardInterrupt) as serve:
                server.run_service("test", args)
                self.assertEqual(serve.call_args.kwargs["token"], "second")

    @unittest.skipUnless(sys.platform.startswith("linux"), "shared memory needs Linux")
    def test_shared_memory_optional_token(self):
        from vuer_env.transport import shm_server

        with (
            patch.dict(os.environ, {}, clear=True),
            patch.object(shm_server, "serve_shared_memory", side_effect=KeyboardInterrupt) as serve,
        ):
            shm_server.run_service("test", "/run/sim.sock")
            self.assertIsNone(serve.call_args.kwargs["token"])
            os.environ.update(VUER_ENV_TOKEN="first", DL_ENV_TOKEN="second")
            shm_server.run_service("test", "/run/sim.sock")
            self.assertEqual(serve.call_args.kwargs["token"], "first")
