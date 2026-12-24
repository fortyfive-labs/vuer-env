import asyncio
import time
import unittest
from unittest.mock import AsyncMock

from vuer_env.spaces import Dict, Discrete

from vuer_lab.evaluation import run_episode


class Pair:
    action_space = Dict({"left": Discrete(2), "right": Discrete(2)}, required=False)

    def __init__(self):
        self.actions = []

    def reset(self, *, seed):
        self.seed = seed
        return {"left": 0, "right": 1}, {"goal": 1}

    def step(self, action):
        self.actions.append(action)
        return {"left": 1, "right": 0}, 42, len(self.actions) == 2, False, {"score": 1}


class EvaluationTests(unittest.IsolatedAsyncioTestCase):
    async def test_single_joint_policy(self):
        env = Pair()
        policy = AsyncMock(side_effect=lambda obs: obs)
        result = await run_episode(env, policy=policy, seed=17)
        self.assertEqual(env.seed, 17)
        self.assertEqual(result.steps, 2)
        self.assertTrue(result.terminated)
        self.assertFalse(hasattr(result, "score"))
        self.assertEqual(
            env.actions, [{"left": 0, "right": 1}, {"left": 1, "right": 0}]
        )
        self.assertEqual(policy.await_count, 2)

    async def test_concurrent_views_and_truncation(self):
        env = Pair()
        ready = asyncio.Event()

        async def left(obs):
            self.assertEqual(obs, 0)
            await ready.wait()
            return 1

        async def right(obs):
            self.assertEqual(obs, 1)
            ready.set()
            return 0

        def truncate(action):
            env.actions.append(action)
            return None, 0, False, True, {}

        env.step = truncate
        summary = await run_episode(
            env, policies={"left": left, "right": right}, timeout_s=1
        )
        self.assertEqual(env.actions, [{"left": 1, "right": 0}])
        self.assertTrue(summary.truncated)
        self.assertEqual(summary.steps, 1)

    async def test_channels_and_bounds(self):
        env = Pair()
        policy = AsyncMock(return_value=0)
        for options in (
            {},
            {"policy": policy, "policies": {}},
            {"policies": {"left": policy}},
            {"policies": {"left": policy, "right": policy, "extra": policy}},
            {"policy": policy, "timeout_s": 0},
        ):
            with self.assertRaises(ValueError):
                await run_episode(env, **options)
        policy.assert_not_awaited()
        for value in (
            {"left": 0},
            {"left": 0, "right": 1, "extra": 1},
            {"left": 0, "right": 2},
        ):
            with self.assertRaises(ValueError):
                await run_episode(env, policy=AsyncMock(return_value=value))
        self.assertEqual(env.actions, [])

    async def test_cancel_peers_on_error_invalid_command_or_timeout(self):
        for failure in (RuntimeError, ValueError, TimeoutError):
            with self.subTest(failure=failure):
                await self.check_failure(failure)

    async def check_failure(self, failure):
        env = Pair()
        waiting = asyncio.Event()
        closed = asyncio.Event()

        async def left(obs):
            try:
                waiting.set()
                await asyncio.Event().wait()
            finally:
                closed.set()

        async def right(obs):
            await waiting.wait()
            if failure is RuntimeError:
                raise RuntimeError("policy failed")
            if failure is ValueError:
                return -1
            return 0

        with self.assertRaises(failure):
            await run_episode(
                env, policies={"left": left, "right": right}, timeout_s=0.05
            )
        self.assertTrue(closed.is_set())
        self.assertEqual(env.actions, [])

    async def test_late_result_cannot_advance_the_world(self):
        env = Pair()

        async def late(obs):
            time.sleep(0.01)  # noqa: ASYNC251 - deliberately block the timeout callback
            return obs

        with self.assertRaises(TimeoutError):
            await run_episode(env, policy=late, timeout_s=0.001)
        self.assertEqual(env.actions, [])

    async def test_immediate_policy_yields_to_cancellation_before_step(self):
        env = Pair()

        async def immediate(obs):
            return obs

        task = asyncio.create_task(run_episode(env, policy=immediate))
        asyncio.get_running_loop().call_soon(task.cancel)
        with self.assertRaises(asyncio.CancelledError):
            await task
        self.assertEqual(env.actions, [])
