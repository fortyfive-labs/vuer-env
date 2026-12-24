"""Parameters and stable locations for training runs and sweeps."""

import json
import re
from hashlib import sha256
from math import isfinite
from pathlib import Path
from urllib.parse import urlsplit
from uuid import uuid4

from params_proto import Sweep, proto

_RUN_ID_TEMPLATES = {"{id}", "{uuid}"}
_RUN_HASH = re.compile(r"[a-fA-F0-9]{7,64}")
DEFAULT_EPISODE_STEPS = 1000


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
    experiment: str = "train"
    output: str = ""
    eval_steps: int = 0
    eval_seed: int | None = None
    eval_episodes: int = 0
    eval_seeds: tuple[int, ...] = ()
    eval_max_episode_steps: int = DEFAULT_EPISODE_STEPS
    checkpoint_interval: int = 50
    dash_prefix: str = ""
    run_suffix: str = "{id}"
    generated_run_id: str = ""
    dash_root: str = ""
    bundle_ref: str = ""
    scene_config: dict | None = None
    resume: str = ""
    parent: dict | None = None


def is_remote(target: str) -> bool:
    return target.startswith(("ws://", "wss://"))


def is_shared_memory(target: str) -> bool:
    """A simulation in another process or container on this machine (``shm:///path``)."""
    return target.startswith("shm://")


def check_seeds(name: str, seeds) -> tuple[int, ...]:
    seeds = tuple(seeds)
    if any(type(seed) is not int or not 0 <= seed < 2**32 for seed in seeds):
        raise ValueError(f"{name} must contain 32-bit unsigned integers")
    if len(set(seeds)) != len(seeds):
        raise ValueError(f"{name} must not repeat a seed")
    return seeds


def first_eval_seed(cfg: Training) -> int:
    if cfg.eval_seed is not None:
        return cfg.eval_seed
    return (cfg.seed + cfg.num_envs) % 2**32


def episode_seeds(cfg: Training) -> tuple[int, ...]:
    """Reset seeds of the per-episode evaluation; empty when it is disabled."""
    if cfg.eval_seeds:
        return tuple(cfg.eval_seeds)
    first = first_eval_seed(cfg)
    return tuple((first + i) % 2**32 for i in range(cfg.eval_episodes))


def experiment_from(source: str | Path) -> str:
    """Mirror an entrypoint under experiments/, or use its filename."""
    path = Path(source)
    for index in range(len(path.parts) - 2, -1, -1):
        if path.parts[index] == "experiments":
            return "/".join((*path.parts[index + 1 : -1], path.stem))
    return path.stem


def _segment(value: str) -> str:
    clean = re.sub(r"[^a-zA-Z0-9._-]+", "-", value).strip(".-") or "run"
    if clean != value or len(clean) > 72:
        return f"{clean[:60]}-{sha256(value.encode()).hexdigest()[:8]}"
    return clean


def _target_segment(target: str) -> str:
    if is_remote(target):
        endpoint = urlsplit(target)
        return _segment(f"{endpoint.hostname or 'remote'}{endpoint.path.rstrip('/')}")
    if is_shared_memory(target):
        return _segment(f"shm-{Path(target[len('shm://'):]).stem}")
    return _segment(target.rsplit("/", 1)[-1])


def _variant_segment(key: str, value) -> str:
    label = (
        str(value)
        if isinstance(value, (str, int, float))
        else json.dumps(value, sort_keys=True)
    )
    return _segment(f"{key.replace('_', '-')}-{label}")


def _run_locations(cfg: Training, variants: dict | None) -> None:
    experiment = [_segment(part) for part in cfg.experiment.split("/")]
    task = _target_segment(cfg.target)
    seed = f"seed-{cfg.seed}"
    settings = [
        _variant_segment(key, value) for key, value in sorted((variants or {}).items())
    ]
    parts = cfg.dash_prefix.split("/") if cfg.dash_prefix else []
    suffix = cfg.run_suffix
    if parts and parts[-1] in _RUN_ID_TEMPLATES:
        suffix = parts.pop()
    elif len(parts) >= 4 and parts[-2] == seed:
        if parts[-1] == "train":
            parts.pop()
        elif _RUN_HASH.fullmatch(parts[-1]):
            suffix = parts.pop()

    if suffix in _RUN_ID_TEMPLATES:
        cfg.generated_run_id = cfg.generated_run_id or uuid4().hex
        suffix = cfg.generated_run_id
    run_path = [*settings, seed]
    if suffix:
        run_path.append(suffix)

    if not cfg.output:
        cfg.output = str(Path("runs", *experiment, task, *run_path))
    elif variants is not None:
        cfg.output = str(Path(cfg.output, *run_path))

    if not parts:
        return
    if len(parts) == 2:
        cfg.dash_prefix = "/".join([*parts, *experiment, task, *run_path])
    elif len(parts) == 3:
        cfg.dash_prefix = "/".join([*parts, task, *run_path])
    else:
        if parts[-1] == seed:
            parts.pop()
        cfg.dash_prefix = "/".join([*parts, *run_path])


def launch_config(values: dict) -> Training:
    """Give a new launch of a generated plan a fresh leaf under the same seed."""
    values = {"run_suffix": "", **values}
    previous = values.get("generated_run_id")
    if previous:
        run_id = uuid4().hex
        values["generated_run_id"] = run_id
        for field in ("dash_prefix", "output"):
            head, sep, leaf = values.get(field, "").rpartition("/")
            if sep and leaf == previous:
                values[field] = f"{head}/{run_id}"
    return configured(values)


def configured(
    values: dict, *, source: str | Path | None = None, variants: dict | None = None
) -> Training:
    unknown = values.keys() - Training.__annotations__.keys()
    if unknown:
        raise ValueError(f"Unknown training parameters: {', '.join(sorted(unknown))}")
    defaults = {"experiment": experiment_from(source)} if source is not None else {}
    cfg = Training(**{**defaults, **values})
    for name in ("target", "experiment", "device"):
        value = getattr(cfg, name)
        if not isinstance(value, str) or not value.strip():
            raise ValueError(f"{name} must be a non-empty string")
    for name in (
        "output",
        "dash_prefix",
        "dash_root",
        "bundle_ref",
        "run_suffix",
        "generated_run_id",
        "resume",
    ):
        if not isinstance(getattr(cfg, name), str):
            raise TypeError(f"{name} must be a string")
    if (
        cfg.run_suffix
        and cfg.run_suffix not in _RUN_ID_TEMPLATES
        and not _RUN_HASH.fullmatch(cfg.run_suffix)
    ):
        raise ValueError(
            "run_suffix must be empty, {id}, {uuid}, or a 7–64 digit hexadecimal hash"
        )
    if cfg.generated_run_id and not _RUN_HASH.fullmatch(cfg.generated_run_id):
        raise ValueError("generated_run_id must be a hexadecimal identifier")
    if cfg.output and not cfg.output.strip():
        raise ValueError("output must name a directory")
    if any(
        not part.strip() or part in {".", ".."} for part in cfg.experiment.split("/")
    ):
        raise ValueError("experiment must be a relative folder path")
    if cfg.dash_prefix:
        parts = cfg.dash_prefix.split("/")
        if (
            len(parts) < 2
            or (len(parts) == 2 and parts[-1] in _RUN_ID_TEMPLATES)
            or any(not part.strip() or part in {".", ".."} for part in parts)
        ):
            raise ValueError(
                "dash_prefix must name namespace/project, an experiment folder, or a nested run"
            )
        if any("{" in part or "}" in part for part in parts[:-1]) or (
            ("{" in parts[-1] or "}" in parts[-1])
            and parts[-1] not in _RUN_ID_TEMPLATES
        ):
            raise ValueError(
                "Only {id} or {uuid} may appear as the final dash_prefix segment"
            )
    elif cfg.dash_root:
        raise ValueError("dash_root requires dash_prefix")
    if cfg.scene_config is not None and not isinstance(cfg.scene_config, dict):
        raise ValueError("scene_config must be a JSON object")
    if cfg.parent is not None and not isinstance(cfg.parent, dict):
        raise ValueError("parent is recorded by training. Set resume to a checkpoint")
    if type(cfg.eval_steps) is not int or cfg.eval_steps < 0:
        raise ValueError("eval_steps must be a non-negative integer")
    if cfg.eval_seed is not None and (
        type(cfg.eval_seed) is not int or not 0 <= cfg.eval_seed < 2**32
    ):
        raise ValueError("eval_seed must be a 32-bit unsigned integer")
    if type(cfg.eval_episodes) is not int or cfg.eval_episodes < 0:
        raise ValueError("eval_episodes must be a non-negative integer")
    if not isinstance(cfg.eval_seeds, (tuple, list)):
        raise TypeError("eval_seeds must be a sequence of seeds")
    check_seeds("eval_seeds", cfg.eval_seeds)
    if cfg.eval_episodes and cfg.eval_seeds:
        raise ValueError("Set either eval_episodes or eval_seeds")
    if type(cfg.eval_max_episode_steps) is not int or cfg.eval_max_episode_steps < 1:
        raise ValueError("eval_max_episode_steps must be a positive integer")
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
    training_seeds = range(cfg.seed, cfg.seed + cfg.num_envs)
    if any(seed in training_seeds for seed in episode_seeds(cfg)):
        raise ValueError("Evaluation episodes must not reuse a training reset seed")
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
    _run_locations(cfg, variants)
    return cfg


def sweep(base: dict, axes: dict, *, source: str | Path | None = None):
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
    outputs, dash_paths = set(), set()
    planned = []
    for overrides in grid:
        values = {**base, **overrides}
        variants = {key: values[key] for key in axes if key != "seed"}
        cfg = configured(values, source=source, variants=variants)
        if cfg.output in outputs or (cfg.dash_prefix and cfg.dash_prefix in dash_paths):
            raise ValueError(f"Duplicate sweep run for seed {cfg.seed} at {cfg.output}")
        outputs.add(cfg.output)
        if cfg.dash_prefix:
            dash_paths.add(cfg.dash_prefix)
        planned.append(cfg)
    yield from planned
