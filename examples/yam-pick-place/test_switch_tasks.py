"""Check task switching and host verdicts against real contact physics."""

import os
import unittest
from importlib.util import find_spec
from pathlib import Path

ASSETS = os.environ.get("VUER_YAM_BUNDLE")


@unittest.skipUnless(
    ASSETS and find_spec("mujoco") and find_spec("vuer_lab"),
    "set VUER_YAM_BUNDLE and install vuer-lab and requirements.txt",
)
class SwitchTaskTests(unittest.TestCase):
    def setUp(self):
        import switch_tasks

        self.example = switch_tasks

    def host(self, **kwargs):
        host = self.example.make_host(Path(ASSETS), **kwargs)
        self.addCleanup(host.close)
        return host

    def test_switch_between_successful_tasks(self):
        host, run = self.host(), self.example.run_episode
        model = host.scene.world.model
        for seed in (0, 1, 2):
            self.assertTrue(
                run(host, "cube_lift", self.example.lift_commands, seed=seed)
            )
            self.assertTrue(
                run(host, "pick_place", self.example.place_commands, seed=seed)
            )
        self.assertIs(host.scene.world.model, model)

    def test_failures_are_not_verified(self):
        host, run = self.host(), self.example.run_episode

        def low(host):
            return self.example.lift_commands(host, rise_m=0.11)

        def early_release(host):
            # The cube passes 15 cm but falls before 0.25 s.
            commands = self.example.lift_commands(host)
            commands[205:, 6] = 0.034
            return commands

        def stationary(host):
            return host.scene.data.qpos[None, :7].copy()

        for task, plan in (
            ("cube_lift", low),
            ("cube_lift", early_release),
            ("cube_lift", stationary),
            ("pick_place", self.example.lift_commands),
            ("pick_place", stationary),
        ):
            with self.subTest(task=task, plan=plan.__name__):
                self.assertFalse(run(host, task, plan, seed=1))
        blocked = self.host(box=True)
        clear = host.scene.world
        self.assertFalse(
            run(
                blocked,
                "pick_place",
                lambda host: clear.expert(host.scene.data.qpos.copy()),
                seed=1,
            )
        )


if __name__ == "__main__":
    unittest.main()
