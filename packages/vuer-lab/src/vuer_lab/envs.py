"""A manager-based task environment over a simulator scene factory."""

from collections.abc import Callable, Mapping
from dataclasses import dataclass, field
from math import isclose
from typing import Any, Protocol
from warnings import warn

from vuer_env import Env, EnvSpec
from vuer_env.spaces import Dict, Space

from .scene import SceneCfg


class Scene(Protocol):
    def reset(self, *, seed: int | None, options: dict | None) -> None: ...
    def step(self) -> None: ...
    def close(self) -> None: ...


@dataclass(frozen=True)
class ManagerTermCfg:
    func: Callable
    params: Mapping[str, Any] = field(default_factory=dict, kw_only=True)

    def call(self, env, *args):
        return self.func(env, *args, **self.params)


@dataclass(frozen=True)
class ActionTermCfg(ManagerTermCfg):
    process: Callable | None = None
    # stay(env) returns the action that keeps the robot where it is now.
    stay: Callable | None = field(default=None, kw_only=True)

    def prepare(self, env, action):
        return action if self.process is None else self.process(env, action)


@dataclass(frozen=True)
class ObservationTermCfg(ManagerTermCfg):
    space: Space


@dataclass(frozen=True)
class RewardTermCfg(ManagerTermCfg):
    weight: float = 1.0


@dataclass(frozen=True)
class TerminationTermCfg(ManagerTermCfg):
    time_out: bool = False


@dataclass(frozen=True)
class ManagerBasedRLEnvCfg:
    scene: SceneCfg
    action_space: Space
    actions: ActionTermCfg
    # The "actor" group is all that a policy may see. Every other group, such as
    # "critic", stays with the host.
    observations: Mapping[str, Mapping[str, ObservationTermCfg]]
    rewards: Mapping[str, RewardTermCfg] = field(default_factory=dict)
    terminations: Mapping[str, TerminationTermCfg] = field(default_factory=dict)
    reset_events: Mapping[str, ManagerTermCfg] = field(default_factory=dict)
    commands: Mapping[str, ManagerTermCfg] = field(default_factory=dict)
    # policy_inputs(env) returns what a policy file's Policy is built from.
    policy_inputs: Callable[..., Mapping[str, Any]] | None = None
    # Reported as info["success"]. Without it, evaluation counts success as unknown.
    success: ManagerTermCfg | None = None


class ManagerBasedRLEnv(Env):
    """Advance a fixed number of physics ticks and compute named task terms."""

    def __init__(
        self, cfg: ManagerBasedRLEnvCfg, scene_factory: Callable[[SceneCfg], Scene]
    ):
        self.cfg = cfg
        self._spec = EnvSpec(
            backend="sim", connection="direct", rate_hz=1 / cfg.scene.step_dt
        )
        self._observation_space = Dict(
            {
                group: Dict({name: term.space for name, term in terms.items()})
                for group, terms in cfg.observations.items()
            }
        )
        self.scene = scene_factory(cfg.scene)
        self.step_count = 0
        self.commands: dict[str, Any] = {}
        self._needs_reset = True
        self._closed = False

    @property
    def spec(self):
        return self._spec

    @property
    def action_space(self):
        return self.cfg.action_space

    @property
    def observation_space(self):
        return self._observation_space

    def _observations(self):
        return {
            group: {name: term.call(self) for name, term in terms.items()}
            for group, terms in self.cfg.observations.items()
        }

    def _commands(self):
        for name, term in self.cfg.commands.items():
            self.commands[name] = term.call(self)

    def stay_action(self):
        """The action that keeps the robot where it is, or ``None`` if it does not say."""
        stay = self.cfg.actions.stay
        return None if stay is None else stay(self)

    def reset(self, *, seed=None, options=None):
        if self._closed:
            raise RuntimeError("Environment is closed")
        self._needs_reset = True
        self.scene.reset(seed=seed, options=options)
        self.step_count = 0
        self.commands.clear()
        for event in self.cfg.reset_events.values():
            event.call(self)
        self._commands()
        observation = self._observations()
        self._needs_reset = False
        return observation, {}

    def step(self, action, *, modes=None, dt=None):
        if self._closed or self._needs_reset:
            raise RuntimeError("Reset an open environment before stepping")
        if modes or (dt is not None and not isclose(dt, self.cfg.scene.step_dt)):
            raise ValueError(
                "This task uses its configured action mode and fixed control step"
            )
        if not self.action_space.contains(action):
            raise ValueError("Action does not match the task space")
        # Require a fresh reset after any partially executed step.
        self._needs_reset = True
        processed = self.cfg.actions.prepare(self, action)
        for _ in range(self.cfg.scene.decimation):
            self.cfg.actions.call(self, processed)
            self.scene.step()
        self.step_count += 1
        active = {
            name: bool(term.call(self)) for name, term in self.cfg.terminations.items()
        }
        terminated = any(
            active[name] and not term.time_out
            for name, term in self.cfg.terminations.items()
        )
        truncated = self.step_count >= self.cfg.scene.episode_steps or any(
            active[name] and term.time_out
            for name, term in self.cfg.terminations.items()
        )
        rewards = {
            name: float(term.call(self)) * term.weight * self.cfg.scene.step_dt
            for name, term in self.cfg.rewards.items()
        }
        info = {
            "reward_terms": rewards,
            "termination_terms": active,
            "ticks": 1,
            "physics_ticks": self.cfg.scene.decimation,
        }
        if self.cfg.success is not None:
            info["success"] = bool(self.cfg.success.call(self))
        self._commands()
        observations = self._observations()
        self._needs_reset = terminated or truncated
        return (
            observations,
            sum(rewards.values()),
            terminated,
            truncated,
            info,
        )

    def close(self):
        if not self._closed:
            self._closed = True
            self.scene.close()


class RolloutEnv:
    """Expose one registered simulator through the batched native rollout API.

    Fills the role of mjlab's ``ManagerBasedRlEnv`` in a playback script.
    """

    def __init__(self, cfg, *, device="cpu"):
        import torch

        from .training import open_env

        if cfg.scene.num_envs != 1 or cfg.auto_reset:
            raise ValueError("Native rollout requires num_envs=1 and auto_reset=False")
        self.cfg = cfg
        self.device = torch.device(device)
        self._env = open_env(cfg.task_id)

    @property
    def observation_space(self):
        return self._env.observation_space

    @property
    def action_space(self):
        return self._env.action_space

    def _tensor(self, value):
        import torch

        return torch.as_tensor(value, device=self.device).unsqueeze(0)

    def _obs_batch(self, observation):
        from .policy import observation_groups

        actor, critic = observation_groups(self.observation_space, observation)
        return {"actor": self._tensor(actor), "critic": self._tensor(critic)}

    def reset(self, *, seed=None, options=None):
        observation, info = self._env.reset(seed=seed, options=options)
        return self._obs_batch(observation), info

    def step(self, actions):
        from .policy import action_to_env

        if actions.ndim == 0 or actions.shape[0] != 1:
            raise ValueError("Expected one action with a leading batch dimension")
        action = action_to_env(self.action_space, actions[0].detach().cpu().numpy())
        observation, reward, terminated, truncated, info = self._env.step(action)
        return (
            self._obs_batch(observation),
            self._tensor(float(reward)),
            self._tensor(bool(terminated)),
            self._tensor(bool(truncated)),
            info,
        )

    def close(self):
        self._env.close()


def __getattr__(name):
    if name == "ManagerBasedRlEnv":
        warn(
            "vuer_lab.envs.ManagerBasedRlEnv is now RolloutEnv",
            DeprecationWarning,
            stacklevel=2,
        )
        return RolloutEnv
    raise AttributeError(f"module {__name__!r} has no attribute {name!r}")
