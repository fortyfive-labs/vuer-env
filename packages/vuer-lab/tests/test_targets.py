"""One policy, three ways to reach the simulation: in process, shared memory, network."""

import asyncio
import json
import os
import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

import numpy as np
from vuer_env import Env, EnvSpec, registry
from vuer_env.spaces import Box
from vuer_env.transport.server import serve_simulation

from vuer_lab.cli import main
from vuer_lab.config import configured
from vuer_lab.training import evaluate, open_env, train

if sys.platform.startswith("linux"):
    from vuer_env.transport.shm_server import serve_shared_memory

ENV_ID = "test/lab-line-v0"


class Line(Env):
    """Drive a point to the origin; ten steps per episode."""

    spec = EnvSpec(backend="sim")
    action_space = Box(-1, 1, shape=(1,), dtype=np.float32)
    observation_space = Box(-5, 5, shape=(2,), dtype=np.float32)

    def reset(self, *, seed=None, options=None):
        if seed is not None or not hasattr(self, "rng"):
            self.rng = np.random.default_rng(seed)
        self.x = float(self.rng.uniform(-1, 1))
        self.t = 0
        return self._observation(), {}

    def _observation(self):
        return np.array([self.x, self.t / 10], dtype=np.float32)

    def step(self, action, *, modes=None, dt=None):
        self.x = float(np.clip(self.x + 0.1 * float(action[0]), -5, 5))
        self.t += 1
        return self._observation(), -abs(self.x), False, self.t >= 10, {}

    def close(self):
        pass


@unittest.skipUnless(sys.platform.startswith("linux"), "shared memory needs Linux")
class TargetTests(unittest.IsolatedAsyncioTestCase):
    def setUp(self):
        registry.register(ENV_ID, Line)
        self.directory = tempfile.TemporaryDirectory(prefix="vuer-lab-shm-")
        self.addCleanup(self.directory.cleanup)
        self.root = Path(self.directory.name)
        self.socket = str(self.root / "line.sock")

    def training(self, target, **values):
        return configured(
            {
                "target": target,
                "rollout_steps": 4,
                "total_steps": 16,
                "hidden_dims": (8,),
                "checkpoint_interval": 0,
                "output": str(self.root / "run"),
                **values,
            }
        )

    async def test_train_and_evaluate_through_shared_memory(self):
        target = f"shm://{self.socket}"
        async with serve_shared_memory(ENV_ID, self.socket, max_clients=2):
            checkpoint = await asyncio.to_thread(
                train, self.training(target, num_envs=2, eval_steps=25)
            )
            shared = await asyncio.to_thread(
                evaluate, target, checkpoint, seed=5, steps=25
            )
        local = evaluate(ENV_ID, checkpoint, seed=5, steps=25)
        self.assertEqual(shared, local)
        self.assertEqual(local["episodes"], 2)
        report = json.loads((checkpoint.parent / "evaluation.json").read_text())
        self.assertEqual(report["steps"], 25)

    async def test_three_targets_give_the_same_evaluation(self):
        checkpoint = await asyncio.to_thread(train, self.training(ENV_ID))
        expected = evaluate(ENV_ID, checkpoint, seed=9, steps=30)
        async with serve_shared_memory(ENV_ID, self.socket):
            shared = await asyncio.to_thread(
                evaluate, f"shm://{self.socket}", checkpoint, seed=9, steps=30
            )
        async with serve_simulation(ENV_ID, token="lab-token", port=0) as server:
            url = f"ws://127.0.0.1:{server.sockets[0].getsockname()[1]}"
            with patch.dict(
                os.environ,
                {
                    "VUER_ENV_TOKEN": "",
                    "DL_ENV_TOKEN": "lab-token",
                    "VUER_ENV_URI": "",
                    "DL_ENV_URI": url,
                },
            ):
                network = await asyncio.to_thread(
                    evaluate, url, checkpoint, seed=9, steps=30
                )
        self.assertEqual(shared, expected)
        self.assertEqual(network, expected)

    async def test_shared_memory_token_comes_from_the_environment(self):
        target = f"shm://{self.socket}"
        async with serve_shared_memory(ENV_ID, self.socket, token="secret"):
            for primary, fallback, fallback_uri in (
                ("secret", "other", "shm:///other"),
                ("", "secret", ""),
            ):
                values = {
                    "VUER_ENV_TOKEN": primary,
                    "DL_ENV_TOKEN": fallback,
                    "VUER_ENV_URI": target,
                    "DL_ENV_URI": fallback_uri,
                }
                with patch.dict(os.environ, values):
                    env = await asyncio.to_thread(open_env, target)
                    await asyncio.to_thread(env.close)
            with (
                patch.dict(os.environ, {"VUER_ENV_TOKEN": "", "DL_ENV_TOKEN": ""}),
                self.assertRaisesRegex(Exception, "Authentication"),
            ):
                await asyncio.to_thread(open_env, target)

    def test_token_stays_with_its_configured_uri(self):
        for prefix in ("VUER_ENV_", "DL_ENV_"):
            settings = {prefix + "TOKEN": "secret", prefix + "URI": "wss://service/env"}
            with (
                patch.dict(os.environ, settings, clear=True),
                patch("vuer_lab.training.make") as make,
            ):
                for target in ("wss://other/env", "shm:///other"):
                    with self.assertRaisesRegex(
                        ValueError, "different environment URI"
                    ):
                        open_env(target)
                make.assert_not_called()

    def test_token_set_beside_another_uri_is_not_used(self):
        settings = {
            "VUER_ENV_URI": "wss://service/env",
            "DL_ENV_URI": "wss://production/env",
            "DL_ENV_TOKEN": "production",
        }
        with (
            patch.dict(os.environ, settings, clear=True),
            patch("vuer_lab.training.make") as make,
        ):
            with self.assertRaisesRegex(ValueError, "Set VUER_ENV_TOKEN"):
                open_env("wss://service/env")
            make.assert_not_called()

    def test_only_network_targets_are_limited_to_one_environment(self):
        cfg = self.training(f"shm://{self.socket}", num_envs=2, output="")
        self.assertIn("shm-line", cfg.output)
        with self.assertRaisesRegex(ValueError, "num_envs"):
            self.training("ws://127.0.0.1:1", num_envs=2)

    def test_serve_command_chooses_the_transport(self):
        with patch("vuer_env.transport.shm_server.run_service") as shared:
            main(["serve", ENV_ID, "--socket", self.socket, "--max-clients", "3"])
        shared.assert_called_once_with(ENV_ID, self.socket, max_clients=3)
        with patch("vuer_env.transport.server.run_service") as network:
            main(["serve", ENV_ID, "--port", "0"])
        self.assertEqual(network.call_args.args[0], ENV_ID)
        with self.assertRaises(SystemExit):
            main(["serve", ENV_ID, "--socket", self.socket, "--cert", "c.pem"])


if __name__ == "__main__":
    unittest.main()
