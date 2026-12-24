"""Training checkpoints, and child runs that continue from one."""

import io
import json
from hashlib import sha256
from pathlib import Path
from zipfile import ZipFile

import numpy as np
import torch

from .config import Training, is_remote, is_shared_memory
from .policy import space_signature

TRAINING_VERSION = 1

# A child run may change these and the eval_* settings. Every other parameter, including any added later,
# must match the parent.
ADJUSTABLE = {
    "total_steps",
    "checkpoint_interval",
    "device",
    "experiment",
    "output",
    "run_suffix",
    "generated_run_id",
    "dash_prefix",
    "dash_root",
    "resume",
    "parent",
}


def _settings(cfg) -> dict:
    """JSON form of the parameters. A service address can hold credentials and can
    change between runs, so only a registered environment ID is kept."""
    values = json.loads(json.dumps(vars(cfg)))
    if is_remote(cfg.target) or is_shared_memory(cfg.target):
        values["target"] = ""
    return values


def training_state(runner, cfg, update: int) -> dict:
    """Everything beyond the policy that the next update depends on."""
    algorithm = runner.algorithm
    stateful = all(hasattr(algorithm, n) for n in ("state_dict", "load_state_dict"))
    device = torch.device(cfg.device)
    return {
        "version": TRAINING_VERSION,
        "config": _settings(cfg),
        "algorithm": type(algorithm).__name__,
        "algorithm_state": algorithm.state_dict() if stateful else None,
        "update": update,
        "episodes": [[float(total), int(length)] for total, length in runner.episodes],
        "rng": {
            "cpu": torch.get_rng_state(),
            "cuda": torch.cuda.get_rng_state(device) if device.type == "cuda" else None,
        },
    }


def _require(state: dict, names: tuple, path: Path) -> None:
    missing = [name for name in names if name not in state]
    if missing:
        raise ValueError(f"Cannot resume from {path}: missing {', '.join(missing)}")


def load_checkpoint(path: str | Path) -> tuple[dict, dict]:
    """Read one complete training checkpoint and the record that identifies it."""
    path = Path(path)
    if path.is_dir():
        raise ValueError(
            f"Cannot resume from {path}: name one checkpoint file, "
            "such as checkpoints/step-<step>.train.pt"
        )
    data = path.read_bytes()
    try:
        # torch.load does not verify the checksums it writes.
        damaged = ZipFile(io.BytesIO(data)).testzip()
        if damaged:
            raise ValueError(f"checksum mismatch in {damaged}")
        state = torch.load(io.BytesIO(data), map_location="cpu", weights_only=True)
    except Exception as error:
        raise ValueError(
            f"Cannot resume from {path}: the file is corrupt or unreadable ({error})"
        ) from error
    if not isinstance(state, dict) or state.get("format") != 2:
        raise ValueError(
            f"Cannot resume from {path}: unsupported Vuer Lab checkpoint format"
        )
    if "training" not in state:
        raise ValueError(
            f"Cannot resume from {path}: it holds policy weights only, with no "
            "optimizer, counters or RNG state. Use a step-<step>.train.pt checkpoint"
        )
    _require(
        state, ("global_step", "policy", "action_space", "observation_space"), path
    )
    training = state["training"]
    if training.get("version") != TRAINING_VERSION:
        raise ValueError(
            f"Cannot resume from {path}: unsupported training state version "
            f"{training.get('version')!r}"
        )
    _require(
        training,
        ("config", "algorithm", "algorithm_state", "update", "episodes", "rng"),
        path,
    )
    _require(training["rng"], ("cpu", "cuda"), path)
    if training["algorithm_state"] is None:
        raise ValueError(
            f"Cannot resume from {path}: algorithm {training['algorithm']} does not "
            "implement state_dict and load_state_dict, so its state was not saved"
        )
    parent = {
        "path": str(path.resolve()),
        "step": state["global_step"],
        "sha256": sha256(data).hexdigest(),
    }
    return state, parent


def check_settings(state: dict, cfg: Training) -> None:
    """Reject a child run that is not a continuation of its parent."""
    defaults = _settings(Training())
    saved = {**defaults, **state["training"]["config"]}
    current = _settings(cfg)
    if not (saved["target"] and current["target"]):
        # A service may move. The spaces are still compared once it is open.
        saved["target"] = current["target"] = ""
    changed = [
        f"{name} (parent {saved[name]!r}, child {current.get(name)!r})"
        for name in sorted(saved.keys() - ADJUSTABLE)
        if saved[name] != current.get(name) and not name.startswith("eval_")
    ]
    if changed:
        raise ValueError(f"Cannot resume with different settings: {', '.join(changed)}")
    if state["global_step"] >= cfg.total_steps:
        raise ValueError(
            f"The parent already reached step {state['global_step']}. total_steps is "
            f"an absolute budget, so raise it above that (now {cfg.total_steps})"
        )
    if cfg.dash_prefix and all(
        saved[name] == current[name] for name in ("dash_prefix", "dash_root")
    ):
        raise ValueError(
            "A resumed run needs its own Dash path. Change dash_prefix or set "
            'run_suffix to "{id}"'
        )
    if Path(cfg.output).exists():
        raise FileExistsError(
            f"{cfg.output} already exists. A resumed run needs its own output directory"
        )


def reset_seed(cfg: Training, step: int) -> int:
    """First environment seed of a child run, fixed by the run seed and resume step."""
    drawn = np.random.SeedSequence((cfg.seed, step)).generate_state(1)[0]
    return int(drawn) % (2**32 - cfg.num_envs)


def restore(state: dict, runner) -> int:
    """Load a checkpoint into a new runner and return the update count."""
    training = state["training"]
    if (
        space_signature(runner.action_space) != state["action_space"]
        or space_signature(runner.observation_space) != state["observation_space"]
    ):
        raise ValueError("Checkpoint spaces must match the training environment")
    name = type(runner.algorithm).__name__
    if name != training["algorithm"]:
        raise ValueError(f"Cannot resume algorithm {training['algorithm']} with {name}")
    if not hasattr(runner.algorithm, "load_state_dict"):
        raise ValueError(f"Cannot resume: algorithm {name} has no load_state_dict")
    try:
        runner.policy.load_state_dict(state["policy"])
        runner.algorithm.load_state_dict(training["algorithm_state"])
        torch.set_rng_state(training["rng"]["cpu"])
        device = torch.device(runner.cfg.device)
        if device.type == "cuda" and training["rng"]["cuda"] is not None:
            torch.cuda.set_rng_state(training["rng"]["cuda"], device)
    except (RuntimeError, KeyError, TypeError, ValueError) as error:
        raise ValueError(f"Cannot restore the training checkpoint: {error}") from error
    runner.env_steps = state["global_step"]
    runner.episodes.extend(tuple(episode) for episode in training["episodes"])
    return training["update"]
