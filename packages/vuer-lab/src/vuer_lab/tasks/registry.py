"""Configuration loaders for native simulator rollouts."""

from dataclasses import dataclass, field

from vuer_env import registry


@dataclass
class RolloutSceneCfg:
    num_envs: int = 1


@dataclass
class RolloutEnvCfg:
    task_id: str
    scene: RolloutSceneCfg = field(default_factory=RolloutSceneCfg)
    auto_reset: bool = False


@dataclass
class RolloutRlCfg:
    clip_actions: float | None = None


def load_env_cfg(task_id: str, *, num_envs: int = 1, auto_reset: bool = False):
    registry.get(task_id)
    return RolloutEnvCfg(task_id, RolloutSceneCfg(num_envs), auto_reset)


def load_rl_cfg(task_id: str):
    registry.get(task_id)
    return RolloutRlCfg()


def load_runner_cls(task_id: str):
    registry.get(task_id)
    return None
