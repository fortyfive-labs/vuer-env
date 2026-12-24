"""Simulation-cycle tests. No wall-clock sleeps or worker timing assumptions."""

import unittest

import numpy as np
from vuer_env import EnvSpec
from vuer_env.spaces import Box, Dict, JointSpace

from vuer_lab.scheduling import MissedDeadline, Schedule, ScheduledWorld


class Arms:
    def __init__(self, limit=20, quantity="position"):
        self.limit = limit
        self.action_space = Dict(
            {
                key: JointSpace(["q"], -10, 10, quantity=quantity)
                for key in ("left", "right")
            }
        )

    def reset(self, *, seed):
        self.seed = seed
        self.log = []
        self.obs = {"left": np.array([0.0]), "right": np.array([1.0])}
        return self.obs, {"score": 12}

    def step(self, action):
        self.log.append((action["left"][0], action["right"][0]))
        # Reuse both observation buffers and the supplied command arrays.
        for key in self.obs:
            self.obs[key][0] += 1
            action[key][0] = 9.0
        return self.obs, 0, False, len(self.log) == self.limit, {}


def make(env, *, right=None, **kwargs):
    return ScheduledWorld(
        env,
        schedules={"left": Schedule(2), "right": right or Schedule(4, 1)},
        initial_actions={"left": [-1.0], "right": [-2.0]},
        **kwargs,
    )


class SchedulingTests(unittest.TestCase):
    def test_offsets_and_repeated_targets(self):
        env = Arms(limit=6)
        world = make(env)
        world.reset(seed=42)
        self.assertEqual(env.seed, 42)
        releases = []
        for cycle in range(6):
            for key, request in world.due.items():
                self.assertIs(request, world.due[key])
                self.assertEqual(request.cycle, cycle)
                self.assertEqual(request.robot, key)
                releases.append((cycle, key))
                self.assertTrue(world.submit(request, request.observation))
                request.observation[0] = 7
            tick = world.step()
            self.assertEqual(tick.cycle, cycle)
            self.assertEqual(tick.truncated, cycle == 5)
            self.assertEqual(
                tick.status["right"], "applied" if cycle in (1, 5) else "scheduled_hold"
            )
        self.assertEqual(
            releases,
            [(0, "left"), (1, "right"), (2, "left"), (4, "left"), (5, "right")],
        )
        self.assertEqual(env.log, [(0, -2), (0, 2), (2, 2), (2, 2), (4, 2), (4, 6)])
        self.assertEqual(world.due, {})
        with self.assertRaises(RuntimeError):
            world.step()

    def test_tick_reports_the_reward_and_info_of_its_step(self):
        class Scored(Arms):
            info = {}

            def step(self, action):
                obs, _, terminated, truncated, _ = super().step(action)
                self.info["success"] = truncated  # The simulator reuses its dict.
                return obs, len(self.log) / 2, terminated, truncated, self.info

        world = make(Scored(limit=2), right=Schedule(2))
        world.reset()
        for request in world.due.values():
            world.submit(request, [1.0])
        first, second = world.step(), world.step()
        self.assertEqual((first.reward, second.reward), (0.5, 1.0))
        self.assertEqual((first.info, second.info), ({"success": False}, {"success": True}))

    def test_listed_targets_reach_the_simulator_as_arrays(self):
        class Doubling(Arms):
            def step(self, action):
                return super().step({key: value * 2 for key, value in action.items()})

        env = Doubling()
        world = make(env)
        world.reset()
        world.submit(world.due["left"], [3])
        world.step()
        self.assertEqual(env.log, [(6.0, -4.0)])

    def test_independent_channels_in_one_world(self):
        env = Arms()
        world = make(env, right=Schedule(2), fallback_actions={"right": [-3.0]})
        world.reset()
        late = world.due["right"]
        world.submit(world.due["left"], [2.0])
        self.assertEqual(
            world.step().status, {"left": "applied", "right": "missed_deadline"}
        )
        self.assertFalse(world.submit(late, [8.0]))
        self.assertEqual(world.step().status["right"], "scheduled_hold")
        self.assertFalse(world.submit(late, [8.0]))
        self.assertEqual(env.log, [(2, -3), (2, -3)])

    def test_separate_worlds_share_neither_clock_nor_requests(self):
        first, second = make(Arms()), make(Arms())
        first.reset()
        second.reset()
        request = first.due["left"]
        self.assertFalse(second.submit(request, [2.0]))
        first.reset()
        self.assertFalse(first.submit(request, [2.0]))
        new = first.due["left"]
        with self.assertRaises(ValueError):
            first.submit(new, [100.0])
        self.assertTrue(first.submit(new, [2.0]))
        self.assertFalse(first.submit(new, [3.0]))
        first.step()
        self.assertEqual((first.cycle, second.cycle), (1, 0))

    def test_default_abort_even_after_prior_success(self):
        env = Arms()
        world = make(env)
        world.reset()
        world.submit(world.due["left"], [3.0])
        world.step()
        with self.assertRaises(MissedDeadline) as exc:
            world.step()
        self.assertEqual(exc.exception.robots, {"right"})
        self.assertEqual(exc.exception.cycle, 1)
        self.assertEqual(env.log, [(3, -2)])
        with self.assertRaises(RuntimeError):
            world.step()

    def test_sync_commit_has_one_step_and_separate_arm_views(self):
        env = Arms()
        world = make(env, right=Schedule(4), sync_groups=({"left", "right"},))
        world.reset()
        for key in ("right", "left"):
            request = world.due[key]
            self.assertEqual(request.cycle, 0)
            self.assertTrue(world.submit(request, request.observation))
        self.assertEqual(env.log, [])
        self.assertEqual(world.step().status, {"left": "applied", "right": "applied"})
        self.assertEqual(env.log, [(0, 1)])

    def test_group_at_common_release_with_distinct_offsets(self):
        env = Arms()
        world = make(
            env,
            right=Schedule(3, 1),
            fallback_actions={"right": [-3.0]},
            sync_groups=({"left", "right"},),
        )
        world.reset()
        for i in range(4):
            if "left" in world.due:
                world.submit(world.due["left"], [float(i)])
            world.step()
        self.assertEqual(env.log, [(0, -2), (0, -3), (2, -3), (2, -3)])
        self.assertEqual(world.due.keys(), {"left", "right"})
        world.submit(world.due["left"], [4.0])
        with self.assertRaises(MissedDeadline):
            world.step()
        self.assertEqual(len(env.log), 4)

    def test_reject_untyped_boxes_and_incompatible_declared_modes(self):
        env = Arms()
        env.action_space = Dict(
            {key: Box(-10, 10, shape=(1,)) for key in ("left", "right")}
        )
        with self.assertRaisesRegex(ValueError, "absolute"):
            make(env)
        for mode in ("delta", "joint_goal", "joint_trajectory"):
            env.spec = EnvSpec.from_dict(
                {"backend": "sim", "actions": {"left": mode, "right": "joint_position"}}
            )
            with self.assertRaisesRegex(ValueError, "joint_position"):
                make(env)
            typed = Arms()
            typed.spec = env.spec
            with self.assertRaisesRegex(ValueError, "joint_position"):
                make(typed)
        env.spec = EnvSpec.from_dict(
            {
                "backend": "sim",
                "actions": {"left": "joint_position", "right": "joint_position"},
            }
        )
        make(env)

    def test_reject_nonfinite_commands_even_with_unbounded_spaces(self):
        env = Arms()
        env.action_space = Dict(
            {key: JointSpace(["q"], -np.inf, np.inf) for key in ("left", "right")}
        )
        with self.assertRaisesRegex(ValueError, "initial"):
            ScheduledWorld(
                env,
                schedules={"left": Schedule(1), "right": Schedule(1)},
                initial_actions={"left": [np.inf], "right": [0.0]},
            )
        with self.assertRaisesRegex(ValueError, "fallback"):
            make(env, fallback_actions={"left": [-np.inf]})
        world = make(env)
        world.reset()
        for invalid in (np.inf, -np.inf, np.nan):
            with self.assertRaisesRegex(ValueError, "Invalid target"):
                world.submit(world.due["left"], [invalid])
        self.assertEqual(env.log, [])

    def test_configuration_guards(self):
        for args in ((0,), (2, 2), (2, -1), (1.5,), (True,)):
            with self.assertRaises(ValueError):
                Schedule(*args)
        with self.assertRaisesRegex(ValueError, "no common"):
            make(Arms(), sync_groups=({"left", "right"},))
        with self.assertRaisesRegex(ValueError, "absolute"):
            make(Arms(quantity="velocity"))
        with self.assertRaisesRegex(ValueError, "fallback"):
            make(Arms(), fallback_actions={"right": [11.0]})
        with self.assertRaisesRegex(ValueError, "initial"):
            ScheduledWorld(
                Arms(),
                schedules={"left": Schedule(1), "right": Schedule(1)},
                initial_actions={"left": [2.0]},
            )
