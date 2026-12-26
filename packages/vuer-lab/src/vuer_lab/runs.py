"""Test a policy on a task and keep the ledger, or judge a finished run again."""

import hashlib
import json
import os
from collections.abc import Mapping, Sequence
from pathlib import Path
from uuid import uuid4

from .agents import is_agent, solution
from .bundles import _task_id
from .config import check_seeds
from .episodes import run_seed
from .policy_process import PolicyProcess
from .tasks.scoring import BROKE, SCORE, VERIFIER, Ledger, judge

LEDGER, REWARD_FILE = "ledger", "reward.txt"


def _digest(path):
    return "sha256:" + hashlib.sha256(Path(path).read_bytes()).hexdigest()


def _describe(env, policy):
    """What exactly was tested, for the record. Fails if there is no such policy."""
    host = getattr(env, "unwrapped", env)
    name, about = str(policy.file), {"step_s": host.cfg.scene.step_dt}
    if is_agent(name):
        about["agent"] = name
        file = None if name == "nop" else solution(env, name.partition(":")[2] or None)
    else:
        file = policy.file
        if not file.is_file():
            raise FileNotFoundError(
                f"Expected a policy file, nop or oracle, not {name}"
            )
    if file is not None:
        about |= {"policy_file": file.name, "policy": _digest(file)}
    if host.scoring and host.scoring.folder:
        folder = host.scoring.folder
        about |= {
            "score": _digest(folder / SCORE),
            "verifier": _digest(folder / VERIFIER),
        }
    return about


class _Record:
    """The folder of a run: the ledger, and the share of fair starts that passed."""

    def __init__(self, out, task, seeds, context):
        try:
            from dreamlake_eval import Recorder
        except ImportError as error:
            raise ValueError("Storing a run needs vuer-lab[eval]") from error
        out = Path(out)
        self.reward, self.folder = out / REWARD_FILE, out / LEDGER
        if self.folder.exists() or self.reward.exists():
            raise FileExistsError(f"{out} already holds a run. Choose a new folder")
        trials = [
            {
                "id": f"seed-{seed}",
                "nodeId": f"{task}[seed-{seed}]",  # a column for each start
                "caseId": task,
                "selection": "selected",
                "parameters": {"seed": seed},
                "context": context,
            }
            for seed in seeds
        ]
        suite = {
            "schemaVersion": "dreamlake.eval/v1",
            "kind": "suite",
            "suiteId": task,
            "trials": trials,
            "collection": {"complete": True, "observations": []},
            "source": {"provider": "local"},
        }
        made = not out.exists()
        out.mkdir(parents=True, exist_ok=True)
        if made or os.geteuid() == 0:
            out.chmod(0o755)  # others may read it, but only this user may write
        self.recorder = Recorder(
            suite, self.folder, run_id=str(uuid4()), attempt_id="attempt-1"
        )
        self.folder.chmod(0o700)  # a policy must not read its score while it runs
        self.reward.write_text("0\n")  # stands if a policy manages to end this process

    def close(self, verdicts, stopped=None):
        """Every policy has ended, so everybody may read the ledger now."""
        if stopped is None:
            self.recorder.finish()
        else:
            self.recorder.finish(
                exit_code=2, interrupted=isinstance(stopped, KeyboardInterrupt)
            )
        self.folder.chmod(0o755)
        for file in self.folder.iterdir():
            file.chmod(0o644)
        rate = pass_rate(verdicts)
        if stopped is None and rate is not None:
            self.reward.write_text(f"{rate}\n")
            self.reward.chmod(0o644)
        else:
            self.reward.unlink()  # nothing was measured, which is not a 0


def pass_rate(verdicts) -> float | None:
    """The share of fair starts that passed, or ``None`` without a fair start."""
    fair = [verdict for verdict in verdicts if verdict != "not_evaluated"]
    return sum(verdict == "passed" for verdict in fair) / len(fair) if fair else None


def run_test(
    env,
    policy,
    seeds: Sequence[int],
    *,
    out=None,
    context: Mapping | None = None,
    max_steps: int | None = None,
    name: str | None = None,
    say=lambda result: None,
) -> list[dict]:
    """Run a policy file or an agent from each start, and judge every episode.

    ``out`` is a new folder for the ledger and ``reward.txt``, the share of fair starts
    that passed. ``context`` is stored with every trial, for example the exact versions
    of the task and the environment. ``name`` is what the task is called there, instead
    of its ID. ``say`` is called with each result.
    """
    host = getattr(env, "unwrapped", env)
    seeds = check_seeds("seeds", seeds)
    if not seeds:
        raise ValueError("Specify at least one start")
    policy = policy if isinstance(policy, PolicyProcess) else PolicyProcess(policy)
    name = name or host.task_id
    context = {**(context or {}), "task": name, **_describe(env, policy)}
    record = None if out is None else _Record(out, name, seeds, context)
    results, stopped = [], None
    try:
        for seed in seeds:
            trial = record and record.recorder.trial(f"seed-{seed}")
            if trial:
                trial.start()
            if host.scoring:
                host.scoring.trial = trial
            result = run_seed(
                env, policy, seed, max_steps or host.cfg.scene.episode_steps
            )
            if "verdict" not in result:
                result |= _outcome(result)
            if trial:
                trial.complete("completed", result["verdict"], reason=result["reason"])
            results.append(result)
            say(result)
    except BaseException as error:
        stopped = error
        raise
    finally:
        if host.scoring:
            host.scoring.trial = None
        if record:
            record.close([result["verdict"] for result in results], stopped)
    return results


def _outcome(result):
    """The verdict of a task that judges during the simulation."""
    if "error" in result:
        verdict, reason = judge(lambda _: ("failed", None), None, result["error"])
    elif result["success"] is None:
        verdict, reason = "not_evaluated", "no_verdict"
    else:
        verdict = "passed" if result["success"] else "failed"
        reason = None if result["success"] else "not_done"
    return {"verdict": verdict, "reason": reason, "results": {}}


def verify_run(out, verify, task: str | None = None) -> list[dict]:
    """Judge a finished run again from its ledger alone. Changes no file.

    Each result has the new ``verdict`` and ``reason``, and ``before``, the verdict that
    the run ended with. An episode that never ended is left out.
    """
    ledgers, results = {}, []
    for event in _events(Path(out) / LEDGER / "events.jsonl"):
        if event["type"] == "run.created":
            trials = {trial["id"]: trial for trial in event["snapshot"]["trials"]}
        elif event["type"] == "metric.samples":
            name = event["trialId"]
            if name not in ledgers:
                ledgers[name] = Ledger(trials[name]["context"]["step_s"])
            _extend(ledgers[name], event["samples"])
        elif event["type"] == "trial.finished":
            trial, attempt = event["trial"], event["trial"]["attempt"]
            ran = trial["context"]["task"]
            if task is not None and _task_id(ran) != _task_id(task):
                raise ValueError(f"This run is of the task {ran}, not {task}")
            if attempt["execution"] != "completed":
                continue
            if trial["id"] not in ledgers:
                raise ValueError(
                    "This run has no numbers to judge: its task had no score.py"
                )
            ledger = ledgers.pop(trial["id"])
            reason = attempt.get("reason") or ""
            error = reason.removeprefix(BROKE) if reason.startswith(BROKE) else None
            verdict, reason = judge(verify, ledger, error)
            results.append(
                {
                    "seed": trial["parameters"]["seed"],
                    "verdict": verdict,
                    "reason": reason,
                    "results": ledger.results,
                    "before": attempt["verdict"],
                }
            )
    return results


def _extend(ledger, samples):
    for values in zip(*samples.values(), strict=True):
        for name, value in zip(samples, values, strict=True):
            ledger.metric(name, value)
        ledger.next_step()


def _events(path):
    lines = path.read_text(encoding="utf-8").splitlines()
    for number, line in enumerate(lines, 1):
        try:
            yield json.loads(line)
        except json.JSONDecodeError:
            if number < len(lines):
                raise
            # The run was stopped in the middle of its last line.
