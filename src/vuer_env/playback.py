"""Timestamped actions and measured-state playback for synchronous environments.

Like rigs.record.Playback.resimulate, hold row i over [t_i, t_{i+1}).
The caller supplies the initial state and an explicit last hold boundary.
No wall clock sleeps or implicit resets. Each result retains its source row.
"""

from collections.abc import Mapping
from copy import deepcopy
import math
from numbers import Real


def _time(value):
    if (
        isinstance(value, bool)
        or not isinstance(value, Real)
        or not math.isfinite(value)
        or value < 0
    ):
        raise ValueError("expected finite nonnegative seconds")
    return float(value)


def ticks(duration_s, tick_s):
    """Validate one interval without accumulating fractional steps."""
    tick_s = _time(tick_s)
    if tick_s == 0:
        raise ValueError("tick_s must be positive")
    duration_s = _time(duration_s)
    count = round(duration_s / tick_s)
    if count < 1 or abs(count * tick_s - duration_s) > 1e-9:
        raise ValueError("interval must be a positive whole number of ticks")
    return count


def playback(env, rows, *, end_s=None, mode="actions"):
    """Yield source row and result for each interval or measured state.

    Action rows have time_s and action. The first timestamp is the time origin
    of this clip. Pass an adapter exposing tick_s and step(action, dt_s=...).
    State rows are observations. restore_measured(row) must apply measured
    positions without integrating dynamics. Original timestamps stay in row.
    """
    if mode not in ("actions", "states"):
        raise ValueError("expected actions or states")
    rows = [deepcopy(row) for row in rows]
    if not rows:
        raise ValueError("empty recording")
    times = [_time(row["time_s"]) for row in rows]
    if any(b <= a for a, b in zip(times, times[1:])):
        raise ValueError("timestamps must strictly increase")
    if mode == "states":
        if end_s is not None:
            raise ValueError("end_s applies only to action holds")
        restore = getattr(env, "restore_measured", None)
        if not callable(restore):
            raise NotImplementedError("no measured-state playback")
        for row in rows:
            yield row, restore(deepcopy(row))
        return

    boundaries = times[1:] + [_time(end_s)]
    intervals = []
    for row, start, stop in zip(rows, times, boundaries, strict=True):
        if not isinstance(row.get("action"), Mapping):
            raise ValueError("expected an action mapping")
        intervals.append(ticks(stop - start, env.tick_s) * env.tick_s)
    for row, dt in zip(rows, intervals, strict=True):
        yield row, env.step(deepcopy(row["action"]), dt_s=dt)
