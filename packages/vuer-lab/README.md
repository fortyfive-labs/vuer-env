# vuer-lab

Train and evaluate policies against a local `vuer-env` provider or a remote
environment service. Training parameters and sweeps use `params-proto`.

Install Vuer Lab from PyPI. Its dependencies include Vuer Env.

```sh
python -m pip install vuer-lab
```

To install both packages from source, run `uv pip install . ./packages/vuer-lab` from the repository root.

Supply one of three targets in `run.json`:

- a registered environment ID, to run the simulation in the training process;
- `shm:///path/to/socket`, to reach a simulation in another process or
  container on the same machine through shared memory;
- a `ws://` or `wss://` URL, to reach a simulation on another machine.

Local training can run several independent environments in one process. A
shared-memory target opens one simulation per environment, up to the server's
`--max-clients`. A remote URL identifies one simulation environment. Set
`VUER_ENV_TOKEN` on the machine running `vuer-lab` to authenticate a remote
connection, or a shared-memory one when its server requires a token.

```json
{
  "target": "wss://simulation.example.com/env",
  "seed": 7,
  "num_envs": 1,
  "learning_rate": 0.0003,
  "experiment": "baseline"
}
```

```sh
vuer-lab envs
vuer-lab train run.json
vuer-lab play "runs/baseline/env/seed-7/<id>/policy.pt" --steps 1000
```

By default, local runs live under `runs/<experiment>/<environment>/seed-<seed>/<id>`.
Each launch creates a fresh ID. Set `run_suffix` to `""` for a baseline whose
path ends at `seed-<seed>`.
The CLI mirrors the config path under `experiments/` unless the config sets
`experiment`. For example, `experiments/locomotion/flat.json` maps to
`locomotion/flat`. Configs elsewhere use their filename stem. Set `output`
to select an explicit directory for a single run.

To sweep, write axes such as `{"seed": [100, 200], "learning_rate": [0.0003, 0.001]}`
to `axes.json`. The swept settings form folders above the seed, such as
`baseline/cartpole-balance-v0/learning-rate-0.0003/seed-100/<id>`.

```sh
vuer-lab sweep run.json axes.json > plan.jsonl
vuer-lab launch plan.jsonl
```

`launch` and `sweep --run` train each trial in its own process, so a crash,
including a simulator segfault or an out-of-memory kill, ends only that trial.
Trials run one at a time unless you set `--jobs N`. Before raising N, check how
many clients the simulation accepts: a `ws://` or `shm://` server takes one
unless it was started with a higher `--max-clients`, and each shared-memory
trial uses `num_envs` of them. Local trials share the machine's memory and GPU.

```sh
vuer-lab launch plan.jsonl --jobs 4
vuer-lab launch plan.jsonl --rerun-failed
```

- Standard output has one checkpoint path per successful trial, in the order
  they finish. Progress and a summary go to standard error. The exit code is 0
  if every trial succeeded, 1 if any did not, and 128 plus the signal number
  after an interrupt (130 for Ctrl-C).
- `plan.results.jsonl`, beside the plan, gets one JSON line when a trial starts
  and one when it ends. Each has the status, output and log paths, exit code or
  signal, error, and duration. The last line for a trial is its current state.
  Use `--results` to put the file elsewhere.
- Each trial's output is saved in `<output>.log`, next to its run directory.
  Values of environment variables whose names end in `TOKEN`, `SECRET`,
  `PASSWORD`, `API_KEY`, or `ACCESS_KEY` are replaced with `[redacted]`.
- `--rerun-failed` runs every trial whose latest status is not `succeeded`,
  including interrupted ones. It recognizes a trial by its line in the plan, so
  keep the plan unchanged. Retries never reuse a run directory: they get a
  fresh ID, or an added suffix when the plan sets a fixed path that was used.
- Ctrl-C lets running trials close for up to 10 seconds, then kills them. Press
  it again to kill them at once.

`sweep --run` saves its plan beside the runs. If any trial does not succeed, it
prints the `launch --rerun-failed` command for that plan. Repeat `--bundle` and
`--task` when you retry. Launching trials needs a POSIX system such as Linux.

The saved plan contains the resolved local and Dash locations for every trial.
One launcher can consume plans from different experiments. An experiment
entrypoint can build its own plan with `sweep(config, axes, source=__file__)`
or start a single run with `configured(config, source=__file__)`.

The runner includes a native PPO algorithm and accepts an alternate on-policy optimizer. Environments can expose Box or Discrete actions, or
dictionaries of continuous Box actions. Observations are flattened before being
passed to the policy. Runs save the resolved parameters and trained policy locally.

## Building tasks

`vuer_lab.envs.ManagerBasedRLEnv` assembles named observation, action, reward,
termination, reset, and command terms around a scene factory. The factory
receives a `vuer_lab.scene.SceneCfg` with the model path, physics step,
decimation, episode horizon, and backend-specific settings. Bundle publishers
can declare these settings in a static physics entry. The consuming provider
reads that entry and passes it to the factory when constructing a task.

The CLI can register a task from a materialized bundle. Install the provider
wheel in the same Python environment as Vuer Lab, then pass the local bundle
path when listing environments, training, or playing a policy.

```sh
dl bundle pull 'fortyfive/cartpole-balance@2#balance' -o ./cartpole
uv pip install ./cartpole/wheels/*.whl
vuer-lab --bundle ./cartpole envs
vuer-lab --bundle ./cartpole train run.json
```

In this mode, `run.json` can omit `target` and the runner records the pinned
bundle reference automatically.

## DreamLake Dash

Install logging support from the repository root.

```sh
uv pip install . './packages/vuer-lab[dash]'
dl login
```

Set `dash_prefix` to `namespace/project` to use the same experiment,
environment, and seed hierarchy in Dash. For example, a config named
`baseline.json` can write to
`fortyfive/vuer-lab/baseline/cartpole-balance-v0/seed-100/<id>`. You can supply a
qualified run path such as `fortyfive/vuer-lab/bench/native/seed-100`, or supply
its parent `fortyfive/vuer-lab/bench/native` and let Vuer Lab add the seed and ID.
Use `{id}` or `{uuid}` at the end of `dash_prefix` to specify the ID placeholder
explicitly. Reusing a saved plan generates fresh IDs for the runs with generated leaves.
Append a hexadecimal hash after the seed, such as `seed-100/a1b2c3d`, to keep
a separate version of that run. Local output uses the same hash when `output`
is omitted.
Set `dash_root` to record locally.

Dash records resolved training parameters, environment-step curves for PPO
updates and rollout returns, plus the policy checkpoint and a per-run dashboard.
The Compute view shows throughput, seconds per training iteration, and elapsed
time. Set `eval_steps` to record a separate fixed-budget evaluation
of the saved policy. The simulator uses `VUER_ENV_TOKEN` at connection time.
For a bundle-backed run, include the pinned `bundle_ref` and the resolved
`scene_config` in the training JSON to preserve its simulation provenance.

## Serving a task

Install the task provider and both packages on the simulation machine. Set
`VUER_ENV_TOKEN` there and start the service with the downloaded task bundle.

```sh
vuer-lab --bundle ./cartpole serve
```

The trainer uses `ws://127.0.0.1:8767` on the same machine or a `wss://` URL
when the service is configured with a certificate and key. The service owns
physics and the task, and returns observations and rewards to the trainer.
Set `VUER_ENV_TOKEN` in the trainer's environment before connecting.

When the trainer runs in another container on the same machine, serve the task
on a Unix socket in a directory that both containers mount. The trainer then
uses `shm:///run/vuer/cartpole.sock` and may set `num_envs` up to
`--max-clients`. `VUER_ENV_TOKEN` is optional in this mode.

```sh
vuer-lab --bundle ./cartpole serve --socket /run/vuer/cartpole.sock --max-clients 4
```

### CI and evaluation

Run the runtime unit tests and a short training smoke run on pull requests.
Use a DreamLake CI/CT runner for the full pinned config and seed matrix.
Evaluate saved checkpoints in a separate
step using the fixed held-out reset seeds. Publish the checkpoint, per-seed
evaluation results, and timing alongside the Dash runs. Measure throughput on
the same runner and workload when using it to check for regressions. [DreamLake CI/CT](https://docs.dreamlake.ai/lakeshore/cict)

## Run one episode from Python

Use [examples/rollout.py](examples/rollout.py) with a Vuer Lab checkpoint and a
matching simulator. The native API uses PyTorch tensors and Vuer Env. It does
not require Gymnasium, mjlab, Isaac Lab, or RSL-RL.

```sh
python packages/vuer-lab/examples/rollout.py <registered-simulator-id> <policy.pt>
```

Register a materialized bundle in the same Python process that runs the
rollout. After installing the bundle's provider wheel, run from the repository
root and replace `path/to/policy.pt` with a checkpoint trained on that task.

```python
from pathlib import Path
from runpy import run_path

from vuer_lab.bundles import register_bundle

task_id, _ = register_bundle(Path("./cartpole"), "balance")
rollout = run_path("packages/vuer-lab/examples/rollout.py")["rollout"]
print(rollout(task_id, Path("path/to/policy.pt"), seed=7, device="cpu"))
```

- `load_env_cfg(task_id, num_envs=1, auto_reset=False)` configures a single
  simulator with manual reset.
- `ManagerBasedRlEnv` opens the registered provider. It exposes a leading batch
  dimension of one, flattened `actor` and `critic` observations, and separate
  boolean termination and truncation tensors.
- `VecEnv` adapts the simulator for `PolicyRunner`. Load the checkpoint before
  requesting the inference callable. The runner validates the checkpoint's
  observation and action spaces against the provider's spaces.
- Stop at the first termination or truncation. Track the caller's step budget
  independently. The `play` command reports over a step budget and can reset
  across multiple episodes.

The backend simulation and the checkpoint's tensor device are independent.
The example uses CUDA for policy inference when available and accepts
`device="cpu"` for CPU runs.
