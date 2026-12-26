"""Score a task in two steps: ``score.py`` writes a ledger, ``verifier.py`` judges it.

``score.py`` runs inside the simulation after every step and only writes numbers.
``verifier.py`` runs once, after the episode, and sees only those numbers. So the rule
can change later, and a finished run can be judged again without the simulation.
"""

import math
from pathlib import Path

import numpy as np

SCORE, VERIFIER = "score.py", "verifier.py"
REWARD = "reward"  # the metric that a learner gets as the reward of each step
BROKE = "policy_error: "  # how the reason starts when the policy itself failed
VERDICTS = ("passed", "failed", "not_evaluated")
GROUP = 100  # steps in one event: each event is flushed to disk, which takes a while


class Ledger:
    """What happened in one episode of one world, one number per metric and step.

    ``trial`` is a ``dreamlake_eval`` trial that stores it, or ``None`` to keep it in
    memory only.
    """

    def __init__(self, step_s, trial=None):
        self.step_s = step_s
        self.results = {}
        self.columns = {}
        self.steps = 0
        self._row, self._trial, self._saved = {}, trial, 0

    def metric(self, name, value):
        """Write one number for the current step."""
        self._row[name] = _number(name, value)

    def result(self, name, value):
        """Write one number for the whole episode, for the report."""
        self.results[name] = _number(name, value)
        if self._trial is not None:
            self._trial.metric(name, self.results[name])

    def next_step(self):
        """Close the current step. The first one is the start, before the policy acts."""
        if self.steps == 0:
            self.columns = {name: [] for name in self._row}
        if self._row.keys() != self.columns.keys():
            raise ValueError("score.py must write the same metrics at every step")
        for name, value in self._row.items():
            self.columns[name].append(value)
        self._row = {}
        self.steps += 1
        if self.steps - self._saved >= GROUP:
            self.save()

    def save(self):
        """Store the steps that are not stored yet."""
        if self._trial is not None and self.columns and self.steps > self._saved:
            samples = {name: all_[self._saved :] for name, all_ in self.columns.items()}
            if hasattr(self._trial, "samples"):
                self._trial.samples(samples, step=self._saved)
            else:  # dreamlake-eval 0.1 writes the same event, but has no public call
                self._trial._save(
                    "metric.samples",
                    self._trial._copy(running=True),
                    step=self._saved,
                    samples=samples,
                )
        self._saved = self.steps

    def __getitem__(self, name):
        """All values of a metric, one for each step."""
        if name not in self.columns:
            raise KeyError(f"score.py wrote no {name!r}, only {sorted(self.columns)}")
        return np.array(self.columns[name])

    def longest_s(self, true):
        """The longest time in seconds that something stayed true.

        For example ``ledger.longest_s(ledger["speed_m_s"] < 0.5)``.
        """
        best = now = 0
        for value in true:
            now = now + 1 if value else 0
            best = max(best, now)
        return round(best * self.step_s, 6)


def _number(name, value):
    if np.ndim(value) != 0:
        raise TypeError(
            f"{name} must be one number, not an array. A ledger holds one world: "
            "for a batch, open one environment for each world"
        )
    value = float(value)
    if not math.isfinite(value):
        raise ValueError(f"{name} is not a finite number")
    return value


def judge(verify, ledger, error=None):
    """The verdict on a finished episode and the reason, which is ``None`` for a pass.

    A policy that broke has failed, unless the start was not a fair one.
    """
    answer = verify(ledger)
    if not isinstance(answer, tuple) or len(answer) != 2 or answer[0] not in VERDICTS:
        raise ValueError(
            f"verify() must return a verdict ({', '.join(VERDICTS)}) and a reason, "
            f"not {answer!r}"
        )
    verdict, reason = answer
    if error is not None and verdict != "not_evaluated":
        return "failed", BROKE + _one_line(error)
    return verdict, None if reason is None else _one_line(reason)


def _one_line(text):
    """The first and the last line, as plain text. A policy may have written them."""
    lines = [line.strip() for line in str(text).splitlines() if line.strip()] or [
        "none"
    ]
    line = lines[0] if len(lines) == 1 else f"{lines[0]}: {lines[-1]}"
    return "".join(c if c.isprintable() else " " for c in line)[:500]


class Scoring:
    """The ``score.py`` and ``verifier.py`` of a task, where a host expects a verifier."""

    def __init__(self, Score, verify, folder: Path | None = None):
        self.Score, self.verify, self.folder = Score, verify, folder
        self.trial = None  # set it before a reset to store the next episode
        self.ledger = self.outcome = self._score = None

    def validate(self, scene):
        pass  # Score.needs names the entities, and the host checks them

    def reset(self, scene):
        self.outcome = None
        self.ledger = Ledger(scene.config.step_dt, self.trial)
        self._score = self.Score(scene)
        self.check(scene)

    def check(self, scene):
        """Write down one step. There is no verdict before the episode is over."""
        self._score.step(scene, self.ledger)
        self.ledger.next_step()
        return False

    @property
    def reward(self):
        """What the learner gets for the latest step."""
        return self.ledger.columns.get(REWARD, [0.0])[-1]

    def judge(self, error=None):
        """End the episode and return its verdict and reason. The rule runs only once."""
        if self.outcome is None:
            self.ledger.save()
            self.outcome = judge(self.verify, self.ledger, error)
        return self.outcome

    def failed(self, scene):
        verdict, reason = self.outcome or ("not over", "not_over")
        return [] if verdict == "passed" else [reason or verdict]
