"""Select trusted task providers without loading code named in run configuration."""

import re
from collections.abc import Callable, Mapping
from copy import deepcopy
from dataclasses import dataclass, field, replace
from importlib.metadata import entry_points
from pathlib import Path

from ..envs import (
    ManagerBasedRLEnv,
    ManagerBasedRLEnvCfg,
    ManagerTermCfg,
    RewardTermCfg,
    TerminationTermCfg,
)
from ..robots import RobotIO
from .scoring import REWARD, Scoring


@dataclass(frozen=True)
class Task:
    """Task-owned public commands, reset events, rewards and stopping rules."""

    rewards: Mapping[str, RewardTermCfg] = field(default_factory=dict)
    terminations: Mapping[str, TerminationTermCfg] = field(default_factory=dict)
    reset_events: Mapping[str, ManagerTermCfg] = field(default_factory=dict)
    commands: Mapping[str, ManagerTermCfg] = field(default_factory=dict)

    @classmethod
    def instruction(cls, text, *, max_steps=None):
        limits = {}
        if max_steps is not None:
            if type(max_steps) is not int or max_steps < 1:
                raise ValueError("max_steps must be a positive integer")
            limits["task_limit"] = TerminationTermCfg(
                lambda env: env.step_count >= max_steps, time_out=True
            )
        return cls(
            commands={"instruction": ManagerTermCfg(lambda env: text)},
            terminations=limits,
        )


@dataclass(frozen=True)
class TaskProvider:
    requires: frozenset[str]
    factory: Callable[[], Task]
    # The task's folder, when it has one. Its oracles/ are for the oracle agent only.
    folder: Path | None = None

    def __post_init__(self):
        if not isinstance(self.requires, frozenset) or not all(
            isinstance(key, str) and key.strip() for key in self.requires
        ):
            raise ValueError("Declare required entity names as a frozenset")
        if not callable(self.factory):
            raise TypeError("Expected a callable task factory")

    def check(self, scene):
        missing = {key for key in self.requires if scene.entities.get(key) is None}
        if missing:
            raise ValueError(f"Missing scene entities: {sorted(missing)}")


def _name(value):
    if not isinstance(value, str) or not re.fullmatch(r"[a-z][a-z0-9_]*", value):
        raise ValueError("Expected a task ID such as cube_lift")
    return value


def _selection(config):
    if not isinstance(config, Mapping):
        import yaml

        class TaskLoader(yaml.SafeLoader):
            def construct_mapping(self, node, deep=False):
                if len(node.value) != 1 or node.value[0][0].value != "task":
                    raise ValueError("Expected exactly one task key")
                return super().construct_mapping(node, deep=deep)

        try:
            config = yaml.load(Path(config).read_text(), Loader=TaskLoader)
        except yaml.YAMLError as error:
            raise ValueError(f"Invalid task YAML: {error}") from error
    if not isinstance(config, Mapping) or set(config) != {"task"}:
        raise ValueError("Expected exactly one task key")
    return _name(config["task"])


class TaskRegistry:
    """Per-host allowlist. Only trusted Python code registers or loads providers."""

    def __init__(self):
        self._providers = {}

    def register(self, name: str, provider: TaskProvider):
        if _name(name) in self._providers:
            raise ValueError(f"Duplicate task provider: {name}")
        if not isinstance(provider, TaskProvider):
            raise TypeError("Expected a TaskProvider")
        self._providers[name] = provider

    def load_installed(self, name: str):
        """Explicitly trust an installed vuer_lab.tasks entry point by name."""
        if _name(name) in self._providers:
            raise ValueError(f"Duplicate task provider: {name}")
        matches = entry_points(group="vuer_lab.tasks", name=name)
        if len(matches) != 1:
            raise ValueError(f"Expected exactly one installed provider for {name}")
        self.register(name, next(iter(matches)).load())

    def make(self, config, *, scene, robot: RobotIO, verifiers):
        return TaskHost(self, config, scene=scene, robot=robot, verifiers=verifiers)


class TaskHost(ManagerBasedRLEnv):
    """Reuse one scene and robot across episodes. The host owns the scene.

    ``verified`` is the verdict of the current episode. ``last_verified`` is the
    verdict after the latest step. A reset keeps it, so host code can still read
    the result of an episode that a vector environment has already reset.

    A task with a ``score.py`` has a verdict only when the episode is over. Before
    that ``verified`` is false and ``last_verified`` is ``None``, which it also is
    when the start was not a fair one.
    """

    def __init__(self, registry, config, *, scene, robot: RobotIO, verifiers):
        cfg = ManagerBasedRLEnvCfg(
            scene=scene.config,
            action_space=robot.action_space,
            actions=robot.actions,
            observations=robot.observations,
            policy_inputs=robot.policy_inputs,
        )
        super().__init__(cfg, lambda _: scene)
        self._registry = registry
        self.last_verified: bool | None = None
        # A registry and verifier configuration may be shared by a batch of
        # worlds. Their timers and latched verdicts must never be shared.
        self._verifiers = {name: deepcopy(value) for name, value in verifiers.items()}
        self.select_task(config)

    def select_task(self, config):
        if self._closed or not self._needs_reset:
            raise RuntimeError(
                "Select a task between episodes on an open host. "
                "Call end_episode() to stop the current one"
            )
        name = _selection(config)
        provider = self._registry._providers.get(name)
        if provider is None:
            raise ValueError(f"Unknown task: {name}")
        provider.check(self.scene)
        verifier = self._verifiers.get(name)
        if verifier is None or not all(
            callable(getattr(verifier, method, None))
            for method in ("validate", "reset", "check")
        ):
            raise ValueError(f"Missing or invalid host verifier for {name}")
        verifier.validate(self.scene)
        task = provider.factory()
        if not isinstance(task, Task):
            raise TypeError("A task factory must return a Task")
        self.cfg = replace(
            self.cfg,
            rewards=task.rewards,
            terminations=task.terminations,
            commands=task.commands,
            reset_events=task.reset_events,
        )
        self.task_id = name
        self._provider = provider
        self._verifier = verifier
        self.commands.clear()
        self.verified = False

    def end_episode(self):
        """Stop the current episode, so the host can select a task or reset.

        Both verdicts stay readable. Further steps fail until the next reset.
        """
        if self._closed:
            raise RuntimeError("Environment is closed")
        self._needs_reset = True

    @property
    def task_provider(self) -> TaskProvider:
        return self._provider

    @property
    def scoring(self) -> Scoring | None:
        """The ledger and the outcome, for a task with a ``score.py``."""
        return self._verifier if isinstance(self._verifier, Scoring) else None

    def _add_scoring(self, result):
        """Hand the ledger's reward to the learner, and judge once at the end."""
        observation, reward, terminated, truncated, info = result
        self.last_verified = None
        if terminated or truncated:
            verdict, _ = self.scoring.judge()
            self.verified = verdict == "passed"
            if verdict != "not_evaluated":
                self.last_verified = self.verified
        bonus = self.scoring.reward
        info["reward_terms"][REWARD] = info["reward_terms"].get(REWARD, 0.0) + bonus
        return observation, reward + bonus, terminated, truncated, info

    @property
    def failed(self) -> list[str]:
        """The checks not met now, when the verifier defines ``failed(scene)``."""
        failed = getattr(self._verifier, "failed", None)
        return list(failed(self.scene)) if callable(failed) else []

    def reset(self, *, seed=None, options=None):
        self._needs_reset = True
        self.verified = False
        self._provider.check(self.scene)
        self._verifier.validate(self.scene)
        result = super().reset(seed=seed, options=options)
        self._needs_reset = True
        self._verifier.reset(self.scene)
        self._needs_reset = False
        return result

    def step(self, action, *, modes=None, dt=None):
        ready = not self._needs_reset
        try:
            result = super().step(action, modes=modes, dt=dt)
        except Exception:
            # A rejected step leaves the scene and its verdicts as they were.
            if ready and self._needs_reset:
                self.verified, self.last_verified = False, None
            raise
        try:
            self.verified = bool(self._verifier.check(self.scene))
            if self.scoring:
                return self._add_scoring(result)
        except Exception:
            self._needs_reset = True
            self.verified, self.last_verified = False, None
            raise
        self.last_verified = self.verified
        return result
