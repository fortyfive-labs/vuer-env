# Plans

Each plan is a decision that is deferred. The plan names the data that decides
it. When the data is available, the owner decides and updates the entry.

| Plan | Status | Owner | Date |
| --- | --- | --- | --- |
| [Rust control worker](#rust-control-worker) | Deferred: waiting for data | Ge | 2026-11-22 |

## Rust control worker

**Decision:** Do we replace the Python SDK worker (`rigs.control_worker`, 250 Hz)
with a Rust worker? Deferred. Decide from the measured loop timing on the real S1.

**Data that decides it:** the loop timing that the worker records
(`rigs.loop_timing`), on the real S1, idle and while the operator moves the
robot:

- the period jitter `|actual period - 4 ms|`: p50, p99 and maximum;
- the overruns: cycles longer than 1.5 periods (6 ms), per minute;
- the latency from a `step` request to the SDK call that applies it;
- the GC pauses of the worker.

Compare the same numbers in the simulator, where the same worker code runs on
sim time.

**How to read the data:**

- `rigs control-stats` (read-only) prints the numbers of the running worker.
- `control_status` has them in `loop_timing`. The worker updates them every 5 s.
- The worker writes one `loop_timing` line to the server log every 30 s.

The recording costs about 1 µs per tick (0.03 % of the 4 ms period).

**Status:** waiting for data. **Owner:** Ge. **Date:** 2026-11-22.
