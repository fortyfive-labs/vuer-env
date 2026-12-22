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

## Run async policies in one environment

Use `run_episode` when two arms share one simulation. Each policy gets its
arm's observation from the same tick. The runner waits for both actions and
checks them before it advances the world once.

Pass an open synchronous environment and two async functions. Here the
observation and action dictionaries use `left` and `right` as arm names.

```python
from vuer_lab.evaluation import run_episode

async def evaluate_pair(env, left, right):
    result = await run_episode(
        env, policies={"left": left, "right": right}, seed=42, timeout_s=0.2
    )
    return result.steps
```

For a single policy, use `await run_episode(env, policy=both_arms, seed=42)`.
It receives the whole observation and returns the complete action. Each
callable takes one argument. The runner never passes reward or `info` to
a policy. It stops on termination or truncation and reports the step count
and both flags. The caller closes the environment.

`timeout_s` gives all policies one shared deadline per tick. If a policy
raises, supplies an invalid action or misses the deadline, the runner
cancels outstanding calls and raises before stepping. Reset and step are
synchronous and outside that deadline.

Use this helper for trusted policies that cooperate with async cancellation.
They run in the same process as the environment. Choose the observation
fields before calling the helper and keep private scoring separate.

## Schedule independent robots in one simulation

A fast arm can update its target while a slower arm keeps its last position.
`ScheduledWorld` counts fixed simulation steps. It never waits for a policy
or advances physics on a timer. Each call to `step()` closes the current
decision window and advances the shared world once if all required targets
are available.

For a simulation with two one-joint arms, give each arm an initial target.
Call the left policy on cycles 0, 2, 4, … and the right policy on 1, 5, 9, … .

```python
from vuer_lab.scheduling import Schedule, ScheduledWorld

world = ScheduledWorld(
    env,
    schedules={"left": Schedule(period=2), "right": Schedule(period=4, phase=1)},
    initial_actions={"left": [0.0], "right": [0.0]},
    fallback_actions={"right": [0.2]},
)
world.reset(seed=42)
left = world.due["left"]
world.submit(left, [0.1])
tick = world.step()  # cycle 0, left applied and right held at its initial target

right = world.due["right"]
tick = world.step()  # cycle 1, right missed its deadline and receives [0.2]
assert tick.status == {"left": "scheduled_hold", "right": "missed_deadline"}
assert not world.submit(right, [0.3])  # stale reply
```

Keep each handle from `world.due.items()` on the host. Dispatch only its
`request.observation` to a worker. On the host thread, submit replies as they
arrive. Each handle belongs to one cycle of one episode. Only the first valid
reply is accepted. The host chooses the cutoff and calls `step()` even if
some workers are still busy. Stop on `tick.terminated` or `tick.truncated`.

**Missing commands.** Without a configured fallback, a missing target raises
`MissedDeadline` before the simulation advances. Reset to start another
episode. An explicit fallback replaces the missed target until the next
scheduled update. Choose fallback values for the specific simulation.

**Synchronized interactions.** To require a joint update every fourth cycle,
set the right phase to zero and pass `sync_groups=({"left", "right"},)`.
On cycles 0, 4, 8, … both replies must arrive. A missing reply aborts that
episode even if a fallback is configured. On cycle 2 the left arm updates
alone. The scheduler rejects groups whose schedules never coincide.

**Clock boundaries.** Use separate environments and separate `ScheduledWorld`
instances for independent simulation clocks. This prototype assumes one
fixed-duration step per cycle and repeatable absolute position targets.
Use a position `JointSpace` or a `Box` with `joint_position` declared
in `env.spec.actions.parts()`. All target values must be finite and within
the action bounds. A declared action mode must be `joint_position`.
Delta commands, variable-duration goals, worker isolation and hardware
control are outside its scope. The host owns worker scheduling and cleanup.
