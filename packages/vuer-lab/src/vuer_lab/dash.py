"""Record independent training runs with the native Experiment SDK."""

import json
import os
from contextlib import nullcontext
from urllib.parse import urlsplit, urlunsplit

from .config import is_remote, is_shared_memory

METRICS = {
    "rollout": {
        "episode_return_mean": ("episode_return_mean", "Mean episode return"),
        "episode_length_mean": ("episode_length_mean", "Mean episode length"),
    },
    "train": {
        "policy_loss": ("policy_loss", "Policy loss"),
        "value_loss": ("value_loss", "Value loss"),
        "entropy": ("entropy", "Policy entropy"),
        "kl": ("kl", "KL divergence"),
        "clip_fraction": ("clip_fraction", "Clipped update fraction"),
        "gradient_norm": ("gradient_norm", "Gradient norm"),
        "learning_rate": ("learning_rate", "Learning rate"),
        "action_std_mean": ("action_std_mean", "Mean action standard deviation"),
    },
    "system": {
        "env_steps_per_second": (
            "env_steps_per_second",
            "Environment steps per second",
        ),
        "iteration_seconds": ("iteration_seconds", "Seconds per iteration"),
        "elapsed_seconds": ("elapsed_seconds", "Elapsed seconds"),
    },
    "eval": {"return_sum": ("return_sum", "Evaluation return over fixed steps")},
}


def open_run(config):
    if not config.dash_prefix:
        return nullcontext(None)

    try:
        from dreamlake import Experiment
    except ImportError as error:
        raise RuntimeError(
            "Install vuer-lab[dash] to enable experiment logging"
        ) from error

    options = {"root": config.dash_root}
    if not config.dash_root:
        options = {
            "root": None,
            "url": os.environ.get("DREAMLAKE_REMOTE", "https://api.dreamlake.ai"),
        }
    return Experiment(
        prefix=config.dash_prefix,
        tags=[
            "vuer-lab",
            "ppo",
            "remote-env"
            if is_remote(config.target)
            else "shared-memory-env"
            if is_shared_memory(config.target)
            else "local-env",
        ],
        metadata={"runner": "vuer-lab"},
        **options,
    )


def start_run(run, config, algorithm):
    params = vars(config).copy()
    if is_remote(config.target):
        url = urlsplit(config.target)
        host = url.netloc.rsplit("@", 1)[-1]
        params["target"] = urlunsplit((url.scheme, host, url.path, "", ""))
    params["algorithm"] = algorithm
    run.params.set(**params)
    metrics = list(METRICS.items())
    if not config.eval_steps:
        metrics.pop()
    dashboard = {
        "metrics": {
            "fields": [
                "eval.return_sum"
                if config.eval_steps
                else "rollout.episode_return_mean",
            ]
        },
        "charts": [
            {
                "ctype": "line",
                "section": {"eval": "evaluation", "system": "compute"}.get(
                    group, "training"
                ),
                "title": title,
                "xKey": f"{group}.global_step",
                "yKey": f"{group}.{field}",
                "bins": 200,
            }
            for group, fields in metrics
            for field, title in fields.values()
        ],
    }
    run.files().save_text(json.dumps(dashboard, indent=2) + "\n", to=".dreamrc")
    run.files("config").save_json(params, to="params.json")
    run.logs.info("Vuer Lab training started")
