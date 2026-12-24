"""Record independent training runs with the native Experiment SDK."""

import json
import os
from contextlib import nullcontext
from urllib.parse import urlsplit, urlunsplit

from .config import episode_seeds, is_remote, is_shared_memory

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
    "eval_episodes": {
        "return_mean": ("return_mean", "Mean evaluation episode return"),
        "length_mean": ("length_mean", "Mean evaluation episode length"),
        "step_capped": ("step_capped", "Evaluation episodes stopped by the step cap"),
        "success_known": ("success_known", "Evaluation episodes with a known verdict"),
        "success_rate": ("success_rate", "Success rate over known verdicts"),
    },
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


def save_dashboard(run, config, *, success=False):
    """Chart the metrics this run logs. Success joins once a verdict is known."""
    groups = {name: dict(fields) for name, fields in METRICS.items()}
    if not config.eval_steps:
        del groups["eval"]
    if not episode_seeds(config):
        del groups["eval_episodes"]
    elif not success:
        del groups["eval_episodes"]["success_rate"]
    if "eval_episodes" in groups:
        headline = ["eval_episodes.return_mean"]
        if success:
            headline.insert(0, "eval_episodes.success_rate")
    elif config.eval_steps:
        headline = ["eval.return_sum"]
    else:
        headline = ["rollout.episode_return_mean"]
    sections = {
        "eval": "evaluation",
        "eval_episodes": "evaluation",
        "system": "compute",
    }
    dashboard = {
        "metrics": {"fields": headline},
        "charts": [
            {
                "ctype": "line",
                "section": sections.get(group, "training"),
                "title": title,
                "xKey": f"{group}.global_step",
                "yKey": f"{group}.{field}",
                "bins": 200,
            }
            for group, fields in groups.items()
            for field, title in fields.values()
        ],
    }
    run.files().save_text(json.dumps(dashboard, indent=2) + "\n", to=".dreamrc")


def log_episodes(run, config, summary, global_step):
    values = {key: value for key, value in summary.items() if value is not None}
    run.metrics("eval_episodes").log(global_step=global_step, **values)
    if "success_rate" in values:
        save_dashboard(run, config, success=True)


def start_run(run, config, algorithm):
    params = vars(config).copy()
    if is_remote(config.target):
        url = urlsplit(config.target)
        host = url.netloc.rsplit("@", 1)[-1]
        params["target"] = urlunsplit((url.scheme, host, url.path, "", ""))
    params["algorithm"] = algorithm
    run.params.set(**params)
    save_dashboard(run, config)
    run.files("config").save_json(params, to="params.json")
    run.logs.info("Vuer Lab training started")
