"""Continue training from a checkpoint in a new child run."""

import json
import tempfile
import unittest
from hashlib import sha256
from pathlib import Path
from typing import ClassVar
from unittest.mock import patch

import numpy as np
import torch
from vuer_lab.algorithms import PPO
from vuer_lab.cli import main
from vuer_lab.config import configured, sweep
from vuer_lab.training import evaluate, train

from vuer_env import Env, EnvSpec, registry
from vuer_env.spaces import Box

ENV_ID = "test/lab-resume-v0"
OTHER_ID = "test/lab-resume-other-v0"


class Steady(Env):
    """Every episode starts at 0.5 and lasts four steps, exactly one rollout."""

    spec = EnvSpec(backend="sim")
    action_space = Box(-1, 1, shape=(1,), dtype=np.float32)
    observation_space = Box(-5, 5, shape=(2,), dtype=np.float32)
    seeds: ClassVar[list] = []
    crash_after = None

    def reset(self, *, seed=None, options=None):
        if seed is not None:
            Steady.seeds.append(seed)
        self.x, self.t = 0.5, 0
        return self._observation(), {}

    def _observation(self):
        return np.array([self.x, self.t / 4], dtype=np.float32)

    def step(self, action, *, modes=None, dt=None):
        if Steady.crash_after is not None:
            if Steady.crash_after == 0:
                raise RuntimeError("simulator crashed")
            Steady.crash_after -= 1
        self.x = float(np.clip(self.x + 0.1 * float(action[0]), -5, 5))
        self.t += 1
        return self._observation(), -abs(self.x), False, self.t >= 4, {}

    def close(self):
        pass


class Wide(Steady):
    observation_space = Box(-6, 6, shape=(2,), dtype=np.float32)


class Stateless:
    def __init__(self, policy, config):
        pass

    def update(self, rollout):
        return {}


class ResumeTests(unittest.TestCase):
    def setUp(self):
        registry.register(ENV_ID, Steady)
        registry.register(OTHER_ID, Wide)
        Steady.seeds, Steady.crash_after = [], None
        directory = tempfile.TemporaryDirectory(prefix="vuer-lab-resume-")
        self.addCleanup(directory.cleanup)
        self.root = Path(directory.name)

    def config(self, name, **values):
        return configured(
            {
                "target": ENV_ID,
                "seed": 3,
                "num_envs": 2,
                "rollout_steps": 4,
                "num_mini_batches": 2,
                "total_steps": 48,
                "hidden_dims": (8,),
                "checkpoint_interval": 1,
                "output": str(self.root / name),
                **values,
            }
        )

    def saved(self, name, step):
        return self.root / name / "checkpoints" / f"step-{step}.train.pt"

    def load(self, path):
        return torch.load(path, weights_only=True)

    def parent(self, **values):
        train(self.config("parent", total_steps=16, **values))
        return str(self.saved("parent", 16))

    def assert_same(self, left, right):
        self.assertIs(type(left), type(right))
        if isinstance(left, torch.Tensor):
            self.assertTrue(torch.equal(left, right))
        elif isinstance(left, dict):
            self.assertEqual(left.keys(), right.keys())
            for key in left:
                self.assert_same(left[key], right[key])
        elif isinstance(left, (list, tuple)):
            self.assertEqual(len(left), len(right))
            for pair in zip(left, right, strict=True):
                self.assert_same(*pair)
        else:
            self.assertEqual(left, right)

    def test_crashed_run_resumes_as_if_uninterrupted(self):
        train(self.config("whole"))
        Steady.crash_after = 2 * 4 * 3 + 3  # Partway through the fourth rollout.
        with self.assertRaisesRegex(RuntimeError, "simulator crashed"):
            train(self.config("parent"))
        Steady.crash_after = None
        self.assertFalse((self.root / "parent" / "policy.pt").exists())
        before = {
            path: path.read_bytes()
            for path in (self.root / "parent").rglob("*")
            if path.is_file()
        }
        checkpoint = self.saved("parent", 24)
        train(self.config("child", resume=str(checkpoint)))

        for step in (32, 40, 48):  # The first update already matches exactly.
            whole, child = (
                self.load(self.saved(name, step)) for name in ("whole", "child")
            )
            for state in (whole, child):
                del state["training"]["config"]
            self.assert_same(whole, child)
        learning_rate = whole["training"]["algorithm_state"]["optimizer"][
            "param_groups"
        ][0]["lr"]
        self.assertNotEqual(learning_rate, self.config("x").learning_rate)
        self.assertEqual(whole["training"]["update"], 6)
        self.assert_same(
            self.load(self.root / "whole" / "policy.pt"),
            self.load(self.root / "child" / "policy.pt"),
        )

        self.assertFalse(self.saved("child", 24).exists())
        self.assertEqual({path: path.read_bytes() for path in before}, before)
        params = json.loads((self.root / "child" / "params.json").read_text())
        self.assertEqual(
            params["parent"],
            {
                "path": str(checkpoint.resolve()),
                "step": 24,
                "sha256": sha256(checkpoint.read_bytes()).hexdigest(),
            },
        )
        # The recorded parameters remain a valid config.
        self.assertEqual(configured(params).resume, str(checkpoint))

    def test_reset_seeds_differ_from_the_parent_and_are_repeatable(self):
        checkpoint = self.parent()
        self.assertEqual(Steady.seeds, [3, 4])
        train(self.config("first", resume=checkpoint))
        train(self.config("second", resume=checkpoint))
        first, second = Steady.seeds[2:4], Steady.seeds[4:6]
        self.assertEqual(first, second)
        self.assertEqual(first[1], first[0] + 1)
        self.assertFalse(set(first) & {3, 4, 5})
        train(
            self.config(
                "grandchild", total_steps=56, resume=str(self.saved("first", 48))
            )
        )
        self.assertFalse(set(first) & set(Steady.seeds[6:]))

    def test_finished_run_can_be_extended_but_not_past_its_budget(self):
        # The last step is resumable even when it is not a periodic one.
        checkpoint = self.parent(checkpoint_interval=50)
        self.assertFalse((self.root / "parent/checkpoints/step-16.pt").exists())
        with self.assertRaisesRegex(ValueError, "already reached step 16"):
            train(self.config("same", total_steps=16, resume=checkpoint))
        self.assertFalse((self.root / "same").exists())
        policy = train(
            self.config("more", total_steps=24, eval_steps=4, resume=checkpoint)
        )
        self.assertEqual(self.load(policy)["global_step"], 24)

    def test_inference_files_stay_small_and_every_file_plays(self):
        checkpoint = self.parent()
        policy = self.root / "parent" / "policy.pt"
        step = self.root / "parent" / "checkpoints" / "step-16.pt"
        for path in (policy, step):
            self.assertNotIn("training", self.load(path))
            with self.assertRaisesRegex(ValueError, "policy weights only"):
                train(self.config("child", resume=str(path)))
        results = [
            evaluate(ENV_ID, path, seed=1, steps=8)
            for path in (policy, step, checkpoint)
        ]
        self.assertEqual(results[0], results[1])
        self.assertEqual(results[0], results[2])

    def test_incomplete_or_corrupt_checkpoint_names_the_problem(self):
        checkpoint = self.parent()
        broken = self.root / "broken.train.pt"

        def rejects(message, edit):
            state = self.load(checkpoint)
            edit(state)
            torch.save(state, broken)
            with self.assertRaisesRegex(ValueError, message):
                train(self.config("child", resume=str(broken)))

        rejects("missing global_step", lambda s: s.pop("global_step"))
        for name in ("algorithm_state", "update", "rng"):
            rejects(f"missing {name}", lambda s, n=name: s["training"].pop(n))
        rejects("missing cpu", lambda s: s["training"]["rng"].pop("cpu"))
        rejects("format", lambda s: s.update(format=1))
        rejects("version 9", lambda s: s["training"].update(version=9))
        self.assertFalse((self.root / "child").exists())

        content = Path(checkpoint).read_bytes()
        broken.write_bytes(content[: len(content) // 2])
        with self.assertRaisesRegex(ValueError, "corrupt or unreadable"):
            train(self.config("child", resume=str(broken)))
        weights = self.load(checkpoint)["policy"]["actor.0.weight"].numpy().tobytes()
        offset = content.index(weights)
        flipped = bytes([content[offset] ^ 1])
        broken.write_bytes(content[:offset] + flipped + content[offset + 1 :])
        with self.assertRaisesRegex(ValueError, "checksum mismatch"):
            train(self.config("child", resume=str(broken)))
        with self.assertRaisesRegex(ValueError, "name one checkpoint file"):
            train(self.config("child", resume=str(self.root / "parent")))
        with self.assertRaises(FileNotFoundError):
            train(self.config("child", resume=str(self.saved("parent", 999))))

    def test_incomplete_optimizer_or_policy_is_rejected(self):
        checkpoint = self.parent()
        broken = self.root / "broken.train.pt"
        edits = {
            "missing PPO optimizer": lambda s: s["training"]["algorithm_state"].clear(),
            "does not cover": lambda s: s["training"]["algorithm_state"]["optimizer"][
                "state"
            ].clear(),
            "actor.0.weight": lambda s: s["policy"].pop("actor.0.weight"),
        }
        for i, (message, edit) in enumerate(edits.items()):
            state = self.load(checkpoint)
            edit(state)
            torch.save(state, broken)
            with self.assertRaisesRegex(ValueError, message):
                train(self.config(f"child-{i}", resume=str(broken)))

    def test_settings_must_match(self):
        checkpoint = self.parent()
        for name, value in {
            "hidden_dims": (4,),
            "learning_rate": 0.01,
            "normalize_observations": False,
            "num_envs": 1,
            "seed": 4,
            "target": OTHER_ID,
        }.items():
            with self.assertRaisesRegex(ValueError, f"different settings: {name}"):
                train(self.config("child", resume=checkpoint, **{name: value}))
        self.assertFalse((self.root / "child").exists())
        # A service address may change, but its spaces must still match.
        state = self.load(checkpoint)
        state["training"]["config"]["target"] = ""
        moved = self.root / "moved.train.pt"
        torch.save(state, moved)
        train(self.config("moved", resume=str(moved)))
        with self.assertRaisesRegex(ValueError, "spaces must match"):
            train(self.config("wide", resume=str(moved), target=OTHER_ID))

    def test_service_address_is_not_saved_in_the_checkpoint(self):
        from vuer_lab.resume import _settings

        cfg = self.config("x", num_envs=1, target="wss://user:secret@host/env")
        self.assertNotIn("secret", json.dumps(_settings(cfg)))

    def test_child_cannot_share_the_parent_locations(self):
        checkpoint = self.parent()
        with self.assertRaisesRegex(FileExistsError, "own output"):
            train(self.config("parent", resume=checkpoint))
        dash = {"dash_prefix": "team/project/bench/seed-3", "run_suffix": ""}
        state = self.load(checkpoint)
        state["training"]["config"].update(dash)
        logged = self.root / "logged.train.pt"
        torch.save(state, logged)
        with self.assertRaisesRegex(ValueError, "own Dash path"):
            train(self.config("child", resume=str(logged), **dash))

    def test_algorithm_without_state_trains_but_does_not_resume(self):
        cfg = self.config("parent", total_steps=16)
        train(cfg, algorithm_factory=Stateless)
        checkpoint = str(self.saved("parent", 16))
        with self.assertRaisesRegex(ValueError, "Stateless does not implement"):
            train(self.config("child", resume=checkpoint), algorithm_factory=Stateless)

    def test_a_different_algorithm_is_rejected(self):
        class Other(PPO):
            pass

        checkpoint = self.parent()
        with self.assertRaisesRegex(ValueError, "Cannot resume algorithm PPO"):
            train(self.config("child", resume=checkpoint), algorithm_factory=Other)

    def test_command_line_resumes_from_a_config_or_the_parent_params(self):
        checkpoint = self.parent()
        config = self.root / "run.json"
        values = vars(self.config("parent"))
        config.write_text(json.dumps(values))
        child = self.root / "child"
        main(["train", str(config), "--resume", checkpoint, "--output", str(child)])
        self.assertEqual(self.load(child / "policy.pt")["global_step"], 48)

        # A parent with a generated ID: its params.json gets a fresh ID.
        run_id = "a" * 32
        values.update(
            generated_run_id=run_id,
            output=f"runs/seed-3/{run_id}",
            dash_prefix=f"team/project/bench/seed-3/{run_id}",
        )
        config.write_text(json.dumps(values))
        with patch("vuer_lab.training.train") as train_mock:
            main(["train", str(config), "--resume", checkpoint])
        cfg = train_mock.call_args.args[0]
        self.assertEqual(cfg.resume, checkpoint)
        self.assertNotEqual(cfg.generated_run_id, run_id)
        for path in (cfg.output, cfg.dash_prefix):
            self.assertTrue(path.endswith(f"seed-3/{cfg.generated_run_id}"))

    def test_sweep_plans_carry_resume_without_changing_paths(self):
        base = {"target": ENV_ID, "run_suffix": "", "resume": "x.train.pt"}
        (cfg,) = sweep(base, {"total_steps": [64]}, source="bench.json")
        self.assertEqual(cfg.resume, "x.train.pt")
        self.assertIsNone(cfg.parent)
        self.assertEqual(cfg.output, "runs/bench/lab-resume-v0/total-steps-64/seed-0")


if __name__ == "__main__":
    unittest.main()
