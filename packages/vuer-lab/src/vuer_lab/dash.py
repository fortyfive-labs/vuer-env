"""Record training runs and evaluated episodes with the native Experiment SDK."""

import json
import os
import re
from contextlib import nullcontext, redirect_stderr, redirect_stdout
from io import StringIO
from urllib.parse import quote, urlsplit, urlunsplit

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


def origin():
    """Where this process runs, for a Dash run to point back to. Empty on your own computer.

    Only these variables are read. The rest of the environment may hold secrets.
    """
    get = os.environ.get
    repository, run = get("GITHUB_REPOSITORY"), get("GITHUB_RUN_ID")
    github = None
    if repository and run:
        server = get("GITHUB_SERVER_URL", "https://github.com")
        github = f"{server}/{repository}/actions/runs/{run}"
    known = {
        "dreamlake_run": get("DREAMLAKE_RUN_URL"),
        "repository": repository,
        "commit": get("GITHUB_SHA"),
        "github_run": github,
    }
    return {f"origin.{name}": value for name, value in known.items() if value}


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
    run.params.set(**params, **origin())
    save_dashboard(run, config)
    run.files("config").save_json(params, to="params.json")
    run.logs.info("Vuer Lab training started")


def dash_episodes(project, task):
    """Return a function that saves one episode as one Dash run and returns its address.

    ``project`` is ``NAMESPACE/PROJECT``. Evaluations shows "Open in Dash" for a test
    with exactly one such address.
    """
    parts = project.split("/")
    if len(parts) != 2 or not all(re.fullmatch(r"[\w.-]+", part) for part in parts):
        raise ValueError(f"--dash takes NAMESPACE/PROJECT, not {project!r}")
    try:
        from dreamlake import Experiment
    except ImportError as error:
        raise ValueError("--dash needs vuer-lab[dash]") from error
    server = os.environ.get("DREAMLAKE_REMOTE", "https://api.dreamlake.ai")

    def save(evaluation, result, ledger):
        name = f"seed-{result['seed']}"
        with redirect_stdout(StringIO()), redirect_stderr(StringIO()):  # its banners
            experiment = Experiment(
                prefix=f"{project}/{task}/{evaluation[:8]}/{name}",
                tags=["vuer-lab", "evaluation", task],
                metadata={"runner": "vuer-lab", "evaluation": evaluation},
                root=None,
                url=server,
            )
            with experiment.run as run:
                run.params.set(
                    task=task,
                    seed=result["seed"],
                    verdict=result["verdict"],
                    reason=result["reason"] or "",
                    **origin(),
                )
                charts = [
                    {
                        "ctype": "line",
                        "section": "episode",
                        "title": metric,
                        "xKey": "steps.time_s",
                        "yKey": f"steps.{metric}",
                    }
                    for metric in ledger.columns
                ]
                run.files().save_text(
                    json.dumps({"charts": charts}, indent=2) + "\n", to=".dreamrc"
                )
                steps = run.metrics("steps")
                for step, row in enumerate(zip(*ledger.columns.values(), strict=True)):
                    values = dict(zip(ledger.columns, row, strict=True))
                    steps.log(time_s=round(step * ledger.step_s, 6), **values)
                if ledger.results:
                    run.metrics("result").log(**ledger.results)
            if not experiment.id:
                raise RuntimeError(f"Dash gave no address for {name}")
        path = "/".join(quote(part, safe="") for part in (*parts[1:], experiment.id))
        return f"https://dreamlake.ai/{quote(parts[0], safe='')}/dash/{path}"

    return save
