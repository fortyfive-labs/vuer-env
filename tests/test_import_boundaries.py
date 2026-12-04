"""Verify import isolation in fresh interpreters."""

import subprocess
import sys
import textwrap
import unittest


class ImportBoundaries(unittest.TestCase):
    def check_imports(self, code, *unloaded):
        subprocess.run(
            [
                sys.executable,
                "-c",
                textwrap.dedent(code)
                + f"\nimport sys\nassert not set({unloaded!r}) & sys.modules.keys()\n",
            ],
            check=True,
        )

    def test_metadata_and_factories(self):
        scenarios = (
            "import vuer_env",
            "from vuer_env.sensors import SensorSuite",
            "from vuer_env import make",
            "from vuer_env.aio import make",
        )
        for statement in scenarios:
            with self.subTest(statement=statement):
                self.check_imports(statement, "numpy", "msgpack", "websockets", "params_proto")

    def test_local_factory(self):
        self.check_imports(
            """
            from vuer_env import make, register

            register("test/local-v0", lambda value: value, value=3)
            assert make("test/local-v0", value=4) == 4
            """,
            "numpy",
            "msgpack",
            "websockets",
            "vuer_env.adapters",
        )

    def test_client_and_execution_are_independent(self):
        self.check_imports(
            "from vuer_env.transport import RobotEnv",
            "vuer_env.registry",
            "vuer_env.vector",
        )
        self.check_imports(
            "from vuer_env.execution import make_vec",
            "msgpack",
            "websockets",
            "vuer_env.client",
        )

    def test_batched_navigation_stays_independent(self):
        self.check_imports(
            "from vuer_env.slam.batched import BatchedDummySlam",
            "msgpack",
            "websockets",
            "vuer_env.slam.dummy",
            "vuer_env.slam.base",
        )

    def test_original_paths_share_exported_objects(self):
        self.check_imports(
            """
            from vuer_env import Env, RobotEnv, make, make_vec, spaces
            from vuer_env.core import Env as CoreEnv
            from vuer_env.execution import make_vec as execution_factory
            from vuer_env.interface import Env as InterfaceEnv
            from vuer_env.spaces import Box
            from vuer_env.sync import make as sync_factory
            from vuer_env.transport import RobotEnv as RemoteEnv

            assert Env is CoreEnv is InterfaceEnv
            assert RobotEnv is RemoteEnv
            assert make is sync_factory
            assert make_vec is execution_factory
            assert spaces.Box is Box
            """,
        )
