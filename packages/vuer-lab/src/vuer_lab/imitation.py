"""A local state-based behavior cloning baseline for the YAM example."""

import json
from pathlib import Path

import mujoco
import numpy as np
import yaml

from .yam import HORIZON, Workcell, score


def _settings(path: Path, keys):
    try:
        settings = yaml.safe_load(path.read_text())
    except yaml.YAMLError as error:
        raise ValueError(f"Invalid YAML in {path}: {error}") from error
    if not isinstance(settings, dict) or set(settings) != set(keys):
        raise ValueError(f"{path} must contain {', '.join(keys)}")
    return settings


def load_config(path: Path):
    cfg = _settings(
        path,
        ("task", "expert", "learner", "host", "dataset", "train_seeds", "test_seeds"),
    )
    if (cfg["task"], cfg["expert"], cfg["learner"]) != (
        "yam-pick-place",
        "scripted-pick-place",
        "behavior-cloning",
    ):
        raise ValueError(
            "Expected the YAM pick-place expert and behavior-cloning learner"
        )
    train, test = cfg["train_seeds"], cfg["test_seeds"]
    for group in (train, test):
        if (
            not isinstance(group, list)
            or not group
            or any(type(s) is not int or not 0 <= s < 2**63 for s in group)
        ):
            raise ValueError("Supply lists of nonnegative integer seeds")
    if len(set(train + test)) != len(train) + len(test):
        raise ValueError("Training and test seeds must be unique and disjoint")
    if len(train) < 3:
        raise ValueError("Use at least three training starts to fit an affine model")
    host_path = path.parent / cfg["host"]
    host = _settings(host_path, ("runtime", "bundle"))
    if host["runtime"] != "mujoco":
        raise ValueError("This example requires a local MuJoCo host")
    return host_path.parent / host["bundle"], path.parent / cfg["dataset"], train, test


def _read(path, metadata):
    with np.load(path, allow_pickle=False) as archive:
        for key, expected in metadata.items():
            if key not in archive or not np.array_equal(archive[key], expected):
                raise ValueError(f"{path} has mismatched {key}")
        return {k: archive[k] for k in archive.files if k not in metadata}


def _features(qpos):
    """Only the initial cube center in the table plane is visible to the policy."""
    return np.r_[1.0, qpos[8:10]]


def fit(episodes):
    """Fit a separate affine joint-target predictor for every command time."""
    x = np.stack([_features(t["qpos"][0]) for t in episodes])
    y = np.stack([t["actions"] for t in episodes])
    if y.shape[1:] != (HORIZON, 7) or not np.isfinite(y).all():
        raise ValueError("Invalid expert command array")
    weights, _, rank, _ = np.linalg.lstsq(x, y.reshape(len(x), -1), rcond=None)
    if rank < x.shape[1]:
        raise ValueError("Choose training starts with non-collinear cube positions")
    return weights


def _evaluate(world, dataset, seeds, weights, metadata):
    reports = []
    for seed in seeds:
        start = world.reset(seed).qpos.copy()
        actions = {
            "stationary": np.tile(start[:7], (HORIZON, 1)),
            "clone": (_features(start) @ weights).reshape(HORIZON, 7),
            "expert": world.expert(start),
        }
        for policy, commands in actions.items():
            trace = world.run(world.reset(seed), commands)
            episode = f"{policy}-{seed}"
            np.savez_compressed(
                dataset / f"{episode}.npz", **metadata, seed=seed, **trace
            )
            reports.append(
                dict(policy=policy, seed=seed, episode=episode, **score(trace))
            )
    rates = {
        policy: sum(r["success"] for r in reports if r["policy"] == policy) / len(seeds)
        for policy in ("stationary", "clone", "expert")
    }
    report = dict(**metadata, success_rate=rates, trials=reports)
    (dataset / "evaluation.json").write_text(json.dumps(report, indent=2) + "\n")
    return report


def run(args):
    root, dataset, train, test = load_config(args.config)
    box = getattr(args, "add", None) == "box"
    if box and args.mode != "resimulate":
        raise ValueError("Use --mode resimulate to add a box")
    world = Workcell(root, box=box)
    metadata = {
        "snapshot": world.snapshot,
        "inputs_sha256": world.inputs,
        "mujoco": mujoco.__version__,
        "train_seeds": train,
        "test_seeds": test,
    }
    demos = {f"{i:03d}": seed for i, seed in enumerate(train, 1)}
    checkpoint = dataset / "clone.npz"

    def load_episode(episode, seed):
        trace = _read(dataset / f"{episode}.npz", dict(**metadata, seed=seed))
        if not np.array_equal(trace["qpos"][0], world.reset(seed).qpos):
            raise ValueError(f"Unexpected start for episode {episode}")
        return trace

    if args.command == "record":
        dataset.mkdir(parents=True, exist_ok=True)
        for episode, seed in demos.items():
            path = dataset / f"{episode}.npz"
            if path.exists():
                raise ValueError(
                    f"{path} already exists. Choose a new dataset directory"
                )
            data = world.reset(seed)
            trace = world.run(data, world.expert(data.qpos))
            if not score(trace)["success"]:
                raise ValueError(f"Expert failed on training seed {seed}")
            with path.open("xb") as file:
                np.savez_compressed(file, **metadata, seed=seed, **trace)
        return dict(dataset=str(dataset), episodes=demos, **metadata)

    if args.command == "replay":
        episodes = demos | {
            f"{p}-{s}": s for p in ("expert", "clone", "stationary") for s in test
        }
        episode = args.episode.zfill(3)
        if episode not in episodes:
            raise ValueError(
                "Use a recorded ID such as 001 or a trial ID from evaluation.json"
            )
        seed = episodes[episode]
        saved = load_episode(episode, seed)
        playback = saved if args.mode == "playback" else None
        trace = world.run(world.reset(seed), saved["actions"], playback=playback)
        delta = np.linalg.norm(trace["qpos"][:, 8:11] - saved["qpos"][:, 8:11], axis=1)
        return dict(
            mode=args.mode,
            episode=episode,
            seed=seed,
            max_cube_deviation_m=float(delta.max()),
            **score(trace),
        )

    if args.command == "train":
        weights = fit([load_episode(episode, seed) for episode, seed in demos.items()])
        np.savez_compressed(checkpoint, **metadata, weights=weights)
        return {"checkpoint": str(checkpoint), "train_seeds": train}

    weights = _read(checkpoint, metadata)["weights"]
    return _evaluate(world, dataset, test, weights, metadata)
