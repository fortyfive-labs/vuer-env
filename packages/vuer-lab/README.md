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

## Switch tasks on the same robot

You can ask the same robot to lift a cube or place it in a tray without
rebuilding the scene. Choose the task in one line. The host decides which
task providers and verifiers to trust.

```yaml
task: cube_lift
```

Install `vuer-lab[tasks]` for YAML. See the [lift](examples/tasks/cube_lift.yaml)
and [placement](examples/tasks/pick_place.yaml) files. The Python API also
accepts `{"task": "pick_place"}`.

The following host setup takes a composed simulation and the robot's
position `JointSpace`. Run it from `packages/vuer-lab`.

```python
from vuer_lab.robots import joint_positions
from vuer_lab.tasks import TaskRegistry, cube_lift, pick_place
from vuer_lab.verifiers import CubeLiftVerifier, PickPlaceVerifier

def make_host(scene, joint_space):
    tasks = TaskRegistry()
    tasks.register("cube_lift", cube_lift())
    tasks.register("pick_place", pick_place())
    return tasks.make(
        "examples/tasks/cube_lift.yaml",
        scene=scene,
        robot=joint_positions(joint_space),
        verifiers={
            "cube_lift": CubeLiftVerifier(rise_m=0.15, hold_s=0.25),
            "pick_place": PickPlaceVerifier(),
        },
    )
```

Call `host.select_task("examples/tasks/pick_place.yaml")` between episodes,
then `host.reset(seed=42)`. The same host, robot spaces and scene stay open.
Close the host when done. It owns the scene.

| Component | Contract |
|---|---|
| Scene | Exposes `config` (`SceneCfg`), `entities` and `robot`, plus the manager's reset, step and close methods. |
| Robot | `joint_positions` reads `scene.robot.joint_positions` and sends targets to `set_joint_positions`. A policy reads `obs["actor"]["qpos"]`. |
| Task | A provider declares required entities and builds commands, reset events, public rewards and stopping rules. The example tasks set `host.commands["instruction"]`. An optional `max_steps` can shorten the scene's episode limit. |
| Verifier | The host checks the raw scene after each control step. It stores the result in `host.verified`. The verdict stays out of observations, rewards and `info`. |

**Lift.** The cube must rise 15 cm above its reset height and stay there for
0.25 simulated seconds. The host reads `cube.position_m`. Timing starts on
the first qualifying sample. A drop restarts the interval. Once verified,
the result stays true until reset.

**Placement.** The host checks `cube.grasped` and `tray.supports(cube)`.
It requires a grasp followed by a release with support from the tray.
The host checks the scene's entities and verifier inputs before building a
task and again before reset. A missing tray stops placement before simulation.

**Installed providers.** A trusted package can publish a `TaskProvider`
object in the `vuer_lab.tasks` entry point group. Call
`tasks.load_installed("my_task")` in host code to register that provider,
and supply its verifier. Loading an entry point executes installed Python.
YAML selects one registered ID. It cannot name modules or change the
requirements. This in-process example assumes trusted code. Each host copies
the supplied verifiers. Run untrusted policies behind a separate process
boundary.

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
