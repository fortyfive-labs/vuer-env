"""Run each trial of a plan in its own process and record every outcome."""

import fcntl
import json
import os
import re
import signal
import subprocess
import sys
import threading
import time
import traceback
from collections import Counter, deque
from contextlib import suppress
from dataclasses import dataclass, field
from datetime import UTC, datetime
from hashlib import sha256
from pathlib import Path
from tempfile import TemporaryFile
from typing import IO
from urllib.parse import urlsplit
from uuid import uuid4

from .config import Training, configured

GRACE_SECONDS = 10
STATUSES = ("succeeded", "failed", "interrupted", "not_started")
_SECRET_NAME = re.compile(r"(TOKEN|SECRET|PASSWORD|API_KEY|ACCESS_KEY)$", re.IGNORECASE)
# The trial arrives on stdin: a command line would show its parameters in `ps`.
_CHILD = (
    "import json, sys; job = json.loads(sys.stdin.buffer.readline()); "
    "sys.path[:] = job['path']; "
    "from vuer_lab.launcher import run_trial; run_trial(job)"
)


@dataclass
class Trial:
    key: str
    label: str
    config: Training

    @property
    def log(self) -> Path:
        return Path(f"{self.config.output}.log")

    @property
    def used(self) -> bool:
        return Path(self.config.output).exists() or self.log.exists()


@dataclass
class Running:
    trial: Trial
    process: subprocess.Popen
    outcome: IO[bytes]
    copier: threading.Thread
    secrets: list[bytes]
    started_at: str
    started: float = field(default_factory=time.monotonic)

    def signal(self, number):
        # A group that has already exited raises PermissionError on macOS.
        with suppress(ProcessLookupError, PermissionError):
            os.killpg(self.process.pid, number)


def results_path(plan: Path) -> Path:
    return plan.with_name(plan.name.removesuffix(".jsonl") + ".results.jsonl")


def save_plan(runs: list[Training]) -> Path:
    """Save a sweep that is about to run, so that its failures can be rerun."""
    _reject_used(runs)
    folder = Path(
        os.path.commonpath([Path(cfg.output).absolute().parent for cfg in runs])
    )
    folder.mkdir(parents=True, exist_ok=True)
    stamp = datetime.now(UTC).strftime("%Y%m%d-%H%M%S")
    path = folder / f"sweep-{stamp}-{uuid4().hex[:8]}.jsonl"
    path.write_text("".join(json.dumps(vars(cfg)) + "\n" for cfg in runs))
    return path


def launch(
    plan: Path,
    records: list[dict],
    runs: list[Training],
    *,
    results: Path | None = None,
    jobs: int = 1,
    rerun_failed: bool = False,
    bundle: Path | None = None,
    task: str | None = None,
) -> int:
    """Run validated trials and return the exit code for the whole launch.

    ``runs`` holds this launch's locations. ``records`` holds the matching plan rows,
    whose content identifies a trial across launches.
    """
    trials = [
        Trial(key, f"[{number}/{len(runs)}]", cfg)
        for number, (key, cfg) in enumerate(
            zip(_trial_keys(records), runs, strict=True), 1
        )
    ]
    results = results or results_path(plan)
    if rerun_failed:
        latest = _latest_statuses(results)
        if not any(trial.key in latest for trial in trials):
            raise ValueError(f"No results for the trials of {plan} in {results}")
        trials = [t for t in trials if latest.get(t.key) != "succeeded"]
        for trial in trials:
            if trial.used:
                _relocate(trial.config)
    else:
        _reject_used(runs)
    if not trials:
        _progress("Every trial in the plan has succeeded.")
        return 0

    job = {"bundle": str(bundle.resolve()) if bundle else None, "task": task}
    with results.open("a+b") as ledger:
        try:
            fcntl.flock(ledger, fcntl.LOCK_EX | fcntl.LOCK_NB)
        except BlockingIOError:
            raise ValueError(f"Another launch is writing to {results}") from None
        # A launcher that was killed may have left a partial last line.
        if ledger.tell() and os.pread(ledger.fileno(), 1, ledger.tell() - 1) != b"\n":
            ledger.write(b"\n")
        counts, stopped_by = _run(trials, ledger, jobs, job)

    summary = ", ".join(
        f"{counts[status]} {status.replace('_', ' ')}"
        for status in STATUSES
        if counts[status]
    )
    _progress(f"{summary}. Results: {results}")
    if counts["succeeded"] == len(trials) and not stopped_by:
        return 0
    location = "" if results == results_path(plan) else f" --results {results}"
    _progress(f"To retry the rest: vuer-lab launch {plan} --rerun-failed{location}")
    return 128 + stopped_by if stopped_by else 1


def _run(trials, ledger, jobs, job):
    pending, running = deque(trials), []
    counts, signals = Counter(), []
    deadline = None

    def finish(trial, status, **details):
        counts[status] += 1
        _record(ledger, trial, status, **details)
        error = (details.get("error") or "").partition("\n")[0]
        _progress(
            f"{trial.label} {status.replace('_', ' ')} {trial.config.output}"
            + (f": {error}" if error else "")
        )
        if status == "succeeded":
            print(details["checkpoint"], flush=True)

    # Only record the signal here, so that a trial is never lost while it starts.
    previous = {}
    if threading.current_thread() is threading.main_thread():
        for number in (signal.SIGINT, signal.SIGTERM, signal.SIGHUP):
            if signal.getsignal(number) != signal.SIG_IGN:
                previous[number] = signal.signal(
                    number, lambda received, _: signals.append(received)
                )
    try:
        while pending or running:
            if signals and deadline is None:
                deadline = time.monotonic() + GRACE_SECONDS
                _progress("Stopping the running trials. Interrupt again to kill them.")
                for item in running:
                    item.signal(signal.SIGINT)
                while pending:
                    finish(pending.popleft(), "not_started")
            if signals and (len(signals) > 1 or time.monotonic() > deadline):
                for item in running:
                    item.signal(signal.SIGKILL)
            while pending and len(running) < jobs and not signals:
                trial = pending.popleft()
                try:
                    running.append(_start(trial, job))
                except OSError as error:
                    finish(trial, "failed", error=f"Could not start: {error}")
                    continue
                _record(ledger, trial, "running", started_at=running[-1].started_at)
                _progress(f"{trial.label} started {trial.config.output}")
            for item in [item for item in running if item.process.poll() is not None]:
                status, details = _collect(item, interrupted=bool(signals))
                running.remove(item)
                finish(item.trial, status, **details)
            time.sleep(0.05)
    finally:
        for item in running:
            item.signal(signal.SIGKILL)
        for number, handler in previous.items():
            signal.signal(number, handler)
    return counts, signals[0] if signals else 0


def _start(trial, job):
    trial.log.parent.mkdir(parents=True, exist_ok=True)
    secrets = _secrets(trial.config.target)
    log = trial.log.open("xb", buffering=0)
    outcome = TemporaryFile()  # noqa: SIM115
    try:
        process = subprocess.Popen(
            [sys.executable, "-u", "-P", "-c", _CHILD, trial.config.output],
            stdin=subprocess.PIPE,
            stdout=outcome,
            stderr=subprocess.PIPE,
            start_new_session=True,
        )
    except OSError:
        log.close()
        outcome.close()
        raise
    copier = threading.Thread(
        target=_copy_log, args=(process.stderr, log, secrets), daemon=True
    )
    copier.start()
    item = Running(
        trial,
        process,
        outcome,
        copier,
        secrets,
        datetime.now(UTC).isoformat(timespec="seconds"),
    )
    # Keep stdin open afterwards: its end tells the trial that the launcher is gone.
    payload = {**job, "path": sys.path, "config": vars(trial.config)}
    with suppress(BrokenPipeError):
        process.stdin.write(json.dumps(payload).encode() + b"\n")
        process.stdin.flush()
    return item


def _collect(item, *, interrupted):
    """Turn an exited process into a status and the details of its record."""
    item.signal(signal.SIGKILL)  # Helpers that the trial left behind.
    item.copier.join(timeout=5)
    with suppress(BrokenPipeError):
        item.process.stdin.close()
    with item.outcome:
        item.outcome.seek(0)
        try:
            outcome = json.loads(item.outcome.read())
        except ValueError:
            outcome = {}
    code = item.process.returncode
    name = None
    if code < 0:
        try:
            name = signal.Signals(-code).name
        except ValueError:
            name = f"signal {-code}"
    checkpoint, error = outcome.get("checkpoint"), outcome.get("error")
    if error:
        error = _redact(os.fsencode(error), item.secrets).decode(errors="replace")
    if name and not error:
        error = f"Killed by {name}"
        if checkpoint:
            error += " after saving the policy"
        elif name == "SIGKILL" and not interrupted:
            error += " (possibly out of memory)"
    elif not checkpoint and not error:
        error = f"Exited with code {code} before training finished"
    if checkpoint:
        status = "succeeded"
    else:
        status = "interrupted" if interrupted else "failed"
    return status, {
        "checkpoint": checkpoint,
        "exit_code": code if code >= 0 else None,
        "signal": name,
        "error": error,
        "started_at": item.started_at,
        "duration_seconds": round(time.monotonic() - item.started, 3),
    }


def run_trial(job: dict) -> None:
    """Train one configuration. This runs in the child process."""
    import faulthandler

    # Reserve stdout for the outcome. Everything the trial prints goes to its log.
    outcome_fd = os.dup(1)
    os.dup2(2, 1)
    control = os.dup(0)
    with open(os.devnull) as null:
        os.dup2(null.fileno(), 0)
    signal.signal(signal.SIGINT, signal.default_int_handler)
    faulthandler.enable()
    threading.Thread(target=_stop_with_launcher, args=(control,), daemon=True).start()

    outcome = {}
    try:
        if job["bundle"]:
            from .bundles import register_bundle

            register_bundle(Path(job["bundle"]), job["task"])
        from .training import train

        outcome["checkpoint"] = str(train(configured(job["config"])))
    except BaseException as error:
        outcome["error"] = "".join(traceback.format_exception_only(error)).strip()
        raise
    finally:
        with os.fdopen(outcome_fd, "w") as stream:
            json.dump(outcome, stream)


def _stop_with_launcher(control):
    while os.read(control, 4096):
        pass
    os.killpg(0, signal.SIGINT)
    time.sleep(GRACE_SECONDS)
    os.killpg(0, signal.SIGKILL)


def _trial_keys(records):
    seen = Counter()
    for row in records:
        key = sha256(json.dumps(row, sort_keys=True).encode()).hexdigest()[:12]
        seen[key] += 1
        yield key if seen[key] == 1 else f"{key}-{seen[key]}"


def _latest_statuses(results):
    latest = {}
    with suppress(FileNotFoundError):
        for line in results.read_text(errors="replace").splitlines():
            with suppress(ValueError, KeyError, TypeError):
                row = json.loads(line)
                latest[row["trial"]] = row["status"]
    return latest


def _reject_used(runs):
    for cfg in runs:
        if Trial("", "", cfg).used:
            raise ValueError(
                f"{cfg.output} already has a run or a log. Choose a new output, "
                "or use launch --rerun-failed to retry unsuccessful trials"
            )


def _relocate(cfg):
    """Move a retry with a fixed path beside the earlier attempt."""
    run_id = uuid4().hex[:8]
    cfg.output = f"{cfg.output}-{run_id}"
    if cfg.dash_prefix and not cfg.generated_run_id:
        head, _, leaf = cfg.dash_prefix.rpartition("/")
        seed = cfg.dash_prefix if leaf == f"seed-{cfg.seed}" else head
        cfg.dash_prefix = f"{seed}/{run_id}"


def _record(ledger, trial, status, **details):
    row = {
        "trial": trial.key,
        "status": status,
        "output": str(Path(trial.config.output).absolute()),
        "log": str(trial.log.absolute()) if status != "not_started" else None,
        **dict.fromkeys(("checkpoint", "exit_code", "signal", "error")),
        "started_at": None,
        "duration_seconds": None,
        **details,
    }
    if row["checkpoint"]:
        row["checkpoint"] = str(Path(row["checkpoint"]).absolute())
    ledger.write(json.dumps(row).encode() + b"\n")
    ledger.flush()
    os.fsync(ledger.fileno())


def _progress(message):
    with suppress(OSError):
        print(message, file=sys.stderr, flush=True)


def _secrets(target):
    url = urlsplit(target)
    values = [value for name, value in os.environ.items() if _SECRET_NAME.search(name)]
    values += [url.password or "", url.query]
    # Shorter values would blank out ordinary text.
    return sorted(
        {os.fsencode(v) for v in values if len(v) >= 4}, key=len, reverse=True
    )


def _redact(data, secrets):
    for secret in secrets:
        data = data.replace(secret, b"[redacted]")
    return data


def _copy_log(stream, log, secrets):
    data = b""
    with stream, log:
        while chunk := os.read(stream.fileno(), 65536):
            data = _redact(data + chunk, secrets)
            # Hold back the start of a secret that the next chunk may complete.
            held = max(
                (
                    size
                    for secret in secrets
                    for size in range(1, len(secret))
                    if data.endswith(secret[:size])
                ),
                default=0,
            )
            ready, data = data[: len(data) - held], data[len(data) - held :]
            # Keep draining when the disk is full, or the trial would block.
            with suppress(OSError):
                log.write(ready)
        with suppress(OSError):
            log.write(data)
