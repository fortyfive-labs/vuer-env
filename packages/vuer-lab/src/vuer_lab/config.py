"""Parameters shared by one training run and a parameter sweep."""

from math import isfinite
from pathlib import Path

from params_proto import Sweep, proto


@proto
class Training:
    target: str = ""
    seed: int = 0
    num_envs: int = 1
    learning_rate: float = 0.001
    total_steps: int = 2048
    rollout_steps: int = 24
    batch_size: int = 0
    num_mini_batches: int = 4
    epochs: int = 5
    hidden_dims: tuple[int, ...] = (512, 256, 128)
    normalize_observations: bool = True
    init_noise_std: float = 1.0
    gamma: float = 0.99
    gae_lambda: float = 0.95
    clip_ratio: float = 0.2
    clip_value_loss: bool = True
    value_loss_coef: float = 1.0
    entropy_coef: float = 0.005
    max_grad_norm: float = 1.0
    schedule: str = "adaptive"
    desired_kl: float = 0.01
    device: str = "cpu"
    output: str = "runs/vuer-lab"
    eval_steps: int = 0
    eval_seed: int | None = None
    checkpoint_interval: int = 50
    dash_prefix: str = ""
    dash_root: str = ""
    bundle_ref: str = ""
    scene_config: dict | None = None


def is_remote(target: str) -> bool:
    return target.startswith(("ws://", "wss://"))


def configured(values: dict) -> Training:
    unknown = values.keys() - Training.__annotations__.keys()
    if unknown:
        raise ValueError(f"Unknown training parameters: {', '.join(sorted(unknown))}")
    cfg = Training(**values)
    for name in ("target", "output", "device"):
        value = getattr(cfg, name)
        if not isinstance(value, str) or not value.strip():
            raise ValueError(f"{name} must be a non-empty string")
    for name in ("dash_prefix", "dash_root", "bundle_ref"):
        if not isinstance(getattr(cfg, name), str):
            raise TypeError(f"{name} must be a string")
    if cfg.dash_prefix:
        parts = cfg.dash_prefix.split("/")
        if len(parts) < 3 or any(
            not part.strip() or part in {".", ".."} for part in parts
        ):
            raise ValueError(
                "dash_prefix must be namespace/project/run or a nested run path"
            )
    elif cfg.dash_root:
        raise ValueError("dash_root requires dash_prefix")
    if cfg.scene_config is not None and not isinstance(cfg.scene_config, dict):
        raise ValueError("scene_config must be a JSON object")
    if type(cfg.eval_steps) is not int or cfg.eval_steps < 0:
        raise ValueError("eval_steps must be a non-negative integer")
    if cfg.eval_seed is not None and (
        type(cfg.eval_seed) is not int or not 0 <= cfg.eval_seed < 2**32
    ):
        raise ValueError("eval_seed must be a 32-bit unsigned integer")
    if type(cfg.checkpoint_interval) is not int or cfg.checkpoint_interval < 0:
        raise ValueError("checkpoint_interval must be a non-negative integer")
    for name in (
        "seed",
        "num_envs",
        "total_steps",
        "rollout_steps",
        "num_mini_batches",
        "epochs",
    ):
        value = getattr(cfg, name)
        minimum = 0 if name == "seed" else 1
        if type(value) is not int or value < minimum:
            raise ValueError(f"{name} must be an integer at least {minimum}")
    if cfg.seed + cfg.num_envs > 2**32:
        raise ValueError("The environment seeds must fit in 32 bits")
    for name in ("learning_rate", "init_noise_std", "max_grad_norm", "desired_kl"):
        value = getattr(cfg, name)
        if type(value) not in (int, float) or not isfinite(value) or value <= 0:
            raise ValueError(f"{name} must be positive and finite")
    for name in ("gamma", "gae_lambda", "clip_ratio"):
        value = getattr(cfg, name)
        if type(value) not in (int, float) or not 0 <= value <= 1:
            raise ValueError(f"{name} must be in [0, 1]")
    for name in ("entropy_coef", "value_loss_coef"):
        value = getattr(cfg, name)
        if type(value) not in (int, float) or not isfinite(value) or value < 0:
            raise ValueError(f"{name} must be non-negative and finite")
    if not isinstance(cfg.hidden_dims, (tuple, list)) or not all(
        type(size) is int and size > 0 for size in cfg.hidden_dims
    ):
        raise ValueError("hidden_dims must be a sequence of positive integers")
    if cfg.schedule not in {"adaptive", "fixed"}:
        raise ValueError("schedule must be adaptive or fixed")
    rollout_size = cfg.rollout_steps * cfg.num_envs
    if type(cfg.batch_size) is not int or cfg.batch_size < 0:
        raise ValueError("batch_size must be a non-negative integer")
    divisor = cfg.batch_size or cfg.num_mini_batches
    if rollout_size < 2 or rollout_size % divisor:
        raise ValueError(
            "The rollout needs at least two samples and evenly sized minibatches"
        )
    if is_remote(cfg.target) and cfg.num_envs != 1:
        raise ValueError(
            "A remote target represents one environment. Set num_envs to 1."
        )
    return cfg


def sweep(base: dict, axes: dict):
    """Expand named training parameters and give each run a separate output directory."""
    if not axes:
        raise ValueError("The sweep must specify at least one axis")

    @proto
    class Grid(Training):
        pass

    grid = Sweep(Grid)
    with grid.product:
        for name, values in axes.items():
            if (
                name not in Training.__annotations__
                or not isinstance(values, list)
                or not values
            ):
                raise ValueError(
                    f"Sweep axis {name!r} must name a training parameter with a non-empty list"
                )
            setattr(Grid, name, values)
    for index, overrides in enumerate(grid):
        values = {**base, **overrides}
        cfg = configured(values)
        name = f"run-{index:04d}"
        values["output"] = str(Path(cfg.output) / name)
        if cfg.dash_prefix:
            values["dash_prefix"] = f"{cfg.dash_prefix}/{name}"
        yield configured(values)
