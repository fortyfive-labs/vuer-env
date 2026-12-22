# vuer-lab

Train and evaluate policies against a local `vuer-env` provider or a remote
environment service. Training parameters and sweeps use `params-proto`.

Install Vuer Lab from PyPI. Its dependencies include Vuer Env.

```sh
python -m pip install vuer-lab
```

To install both packages from source, run `uv pip install . ./packages/vuer-lab` from the repository root.

## Teach YAM to place a cube in a tray

Use recorded demonstrations to teach a policy the motion. Then replay a trial
with an obstacle to see where that motion breaks down.

This local example requires Python 3.11+, the Dreamlake CLI (`dl`) and access
to the YAM bundle. Start in the repository root with an active virtual environment.

```sh
uv pip install . './packages/vuer-lab[pick-place]'
mkdir yam-demo
cp packages/vuer-lab/examples/*-pick-place.yaml yam-demo/
cd yam-demo
dl bundle pull 'fortyfive/yam-cube-lift@2#lift:vuer-env' -o yam

cfg=yam-pick-place.yaml
vuer-lab record "$cfg" --source expert
vuer-lab replay "$cfg" --episode 001
vuer-lab replay "$cfg" --episode 001 --add box --mode resimulate
vuer-lab train "$cfg"
vuer-lab evaluate "$cfg" --compare expert --split test
vuer-lab replay "$cfg" --episode clone-8
```

**Record.** The expert plans a grasp from the initial cube pose. A MuJoCo
simulation runs the YAM arm with position servos, gravity compensation and a
fixed tray. Only contact moves the cube. Each episode saves 50 Hz states,
contacts and seven targets per step (six joint angles in radians and one
coupled finger position in meters). Use a new `dataset` directory for a new run.

**Replay.** Playback restores recorded states and prints a summary. Use
`--mode resimulate` to run the commands through physics again. With `--add box`,
check `box_contact` and the maximum change in cube position. The original
recording stays intact.

**Train and evaluate.** The clone fits an affine map from the initial cube
XY coordinates to the full sequence of joint targets. It uses simulator state
and runs open loop. The stationary arm, clone and expert each start from the
same two held-out poses. Success requires a two-finger lift above 10 cm and
a released cube resting in the tray for the final ten samples. Treat these
two trials as a smoke test. This example runs headless and supports simulated
state only. It does not control hardware.

Find recordings (`001.npz` onward), weights (`clone.npz`), trial traces and
`evaluation.json` under `episodes/yam-pick-place/`. To replay elsewhere, copy
both YAML files and this directory, pull the same bundle and use the same
MuJoCo version and example code. The loader checks both seed lists, the bundle
index root hash and a digest of the scene code, model, meshes and simulation settings.

To run the physics test from the repository root, set `VUER_YAM_BUNDLE` to the
absolute path of the pulled `yam` directory and run `python -m pytest packages/vuer-lab/tests`.

## Train a policy with PPO

Supply one of three targets in `run.json`:

- a registered environment ID, to run the simulation in the training process;
- `shm:///path/to/socket`, to reach a simulation in another process or
  container on the same machine through shared memory;
- a `ws://` or `wss://` URL, to reach a simulation on another machine.

Local training can run several independent environments in one process. A
shared-memory target opens one simulation per environment, up to the server's
`--max-clients`. A remote URL identifies one simulation environment. Set
`VUER_ENV_TOKEN` or `DL_ENV_TOKEN` on the machine running `vuer-lab` to
authenticate a remote connection, or a shared-memory one when its server
requires a token. If you set `VUER_ENV_URI` or `DL_ENV_URI`, the target must
match that URI to use the token. For either setting, the first nonempty
`VUER_ENV_` value takes precedence.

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
