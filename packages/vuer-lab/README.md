# vuer-lab

Train and evaluate policies against a local `vuer-env` provider or a remote
environment service. Training parameters and sweeps use `params-proto`.

Install Vuer Lab from PyPI. Its dependencies include Vuer Env.

```sh
python -m pip install vuer-lab
```

To install both packages from source, run `uv pip install . ./packages/vuer-lab` from the repository root.

To learn from demonstrations instead of rewards, see the standalone
[YAM pick-and-place example](https://github.com/fortyfive-labs/vuer-env/tree/main/examples/yam-pick-place).

## Read a recorded joint by name

Use the same signal name across runs, even when the simulator lists the joints in a different order. Save the bindings in the episode metadata. Each recorded vector supplies its own order.

```python
import numpy as np
from vuer_lab.signals import joint_signals, read_signals, recording_signals

hand = "robots.rizon.hand"
measured = joint_signals(hand, "q", ["right_1", "left_1"], role="measured", unit="rad")
columns = {"q": np.array([[0.1, 0.4], [0.2, 0.5]])}
signals = recording_signals(columns, measured)
left = read_signals(columns, signals, hand + ".joints.left_1")
print(left[hand + ".joints.left_1.position.measured"][:, 0])  # [0.4 0.5]
```

`read_signals` returns views with shape `[samples, components]`. A prefix ends at a dot boundary, so `left_1` never selects `left_10`. Use `role="target"` for a joint setpoint. See [Name signals in a recording](https://vuer-lab.dreamlake.ai/composition/robots-and-policies#name-signals-in-a-recording) for link poses, units and a save and load example.

For a new recording, pass each group of bindings separately to `recording_signals(columns, measured, targets)`. It checks the actual array widths and rejects missing or duplicate components. Use `read_signals` directly for a partial mapping from an older run. You can also run `python -m vuer_lab.check_signals --help` to check a saved manifest or export a name map for a numeric MCAP.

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
`VUER_ENV_` value takes precedence. If the two prefixes name different URIs,
each token is used only with its own URI.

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

`play --steps` sums rewards over a fixed step budget. To compare policies, run
complete episodes on the same held-out seeds instead; see
[Evaluating complete episodes](#evaluating-complete-episodes).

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

## Depth cameras

[Keep depth consistent across capture and replay](../../docs/pages/depth-camera.md). Compare the five Unity encodings and check which measurement your policy receives.

## Evaluating complete episodes

```sh
vuer-lab play policy.pt --target my/task-v0 --seeds 100,101,102 --output report.json
vuer-lab play policy.pt --target my/task-v0 --seed 100 --episodes 50 --max-episode-steps 500
```

Each seed resets the environment and runs one episode with the policy's
deterministic actions, until the environment terminates or truncates it. An
episode that reaches the step cap first (1000 by default) is marked
`step_capped`. The report lists the return, length, ending and success of every
seed under `results`, and the aggregates under `summary`. Return and length
statistics include step-capped episodes, so compare policies with the same seeds
and cap, and check the `step_capped` count. `return_std` is the population
standard deviation.

Success comes only from the task. In a `ManagerBasedRLEnv`, add a `success` term
to its config. Any other environment sets `info["success"]` to `True` or `False`
on the step that ends the episode. If the key is missing or `None`, or the episode
was step-capped, success is unknown (`null`). `success_rate` covers the
`success_known` episodes and is `null` when there are none. It is never inferred
from the return or from `terminated`.

To run this after training, set `eval_episodes` to a count or `eval_seeds` to an
explicit list, and optionally `eval_max_episode_steps`. A count starts at
`eval_seed`, or at the first seed after the training seeds. Seeds that training
used to reset its environments are rejected. The report is saved as
`evaluation.json`, and to Dash when enabled. `eval_steps` still runs the
fixed-step evaluation, and both can be set.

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

## Resuming a run

A run that crashed, or that finished and needs a larger budget, continues in a
new child run. The parent's files are not changed.

```sh
vuer-lab train run.json --resume "runs/baseline/env/seed-7/<id>/checkpoints/step-2400.train.pt"
```

Pass the parent's own config or its `params.json`. If that config sets `output`,
add `--output <new directory>`. If it sets `run_suffix` to `""` and logs to Dash,
set the suffix to `"{id}"`. From Python, set `resume` in the config.

Every `checkpoint_interval` policy updates (50 by default), a run writes two files:

- `step-<step>.pt` holds the policy only, like `policy.pt`. Use it for `play`.
- `step-<step>.train.pt` also holds the optimizer with its adaptive learning
  rate, the counters, recent episode statistics and PyTorch random state.
  Only this file can be resumed. One is also written at the last step.

Work after the last checkpoint is lost in a crash. Setting `checkpoint_interval`
to `0` writes neither file, so that run cannot be resumed.

The child continues from the parent's step. `total_steps` is the absolute budget,
including the parent's steps. `params.json` and Dash record the checkpoint's path,
step and SHA-256 under `parent`. Training stops with an error if the checkpoint is
corrupt or incomplete, if the parent already reached the budget, or if the settings
do not match. You always name the checkpoint; Vuer Lab never picks one for you.

A child may change `total_steps`, `checkpoint_interval`, the `eval_*` settings,
`device`, `experiment`, `output`, and the run ID and Dash settings. All other
settings must match, including `seed`, `num_envs`, `learning_rate` and the network.
A `ws://`, `wss://` or `shm://` address may change because a service can move, so
check that it serves the same task: only the spaces are compared.

**Environments restart.** The environment API does not expose simulator state, so
every environment resets on resume and unfinished episodes are dropped. A resumed
run is therefore not generally identical to an uninterrupted one. Environment `i`
resets with a new seed derived from the run seed and the resume step, plus `i`.
This avoids replaying the parent's first episodes, and resuming the same checkpoint
twice uses the same seeds. Moving between CPU and CUDA also changes the random
sequence.

A custom algorithm can be resumed if it implements `state_dict` and
`load_state_dict`. Without them it still trains, but resuming it is an error.

Resume reads local checkpoints only. Finding a parent run in DreamLake Dash is not
supported yet, and training checkpoints are not uploaded there.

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
Use a DreamLake CI/CD runner for the full pinned config and seed matrix.
Evaluate saved checkpoints in a separate
step using the fixed held-out reset seeds. Publish the checkpoint, per-seed
evaluation results, and timing alongside the Dash runs. Measure throughput on
the same runner and workload when using it to check for regressions. [DreamLake CI/CD](https://docs.dreamlake.ai/lakeshore/cicd)

## Open an environment and pick a task written as text

One environment can host many tasks. A task is a folder with texts, pictures and a little
code. The robot and the scene stay in the environment.

```text
yam-tasks/
├── bundles.json
├── envs/yam-workbench/env.py   # make_scene(): the robot, scene and resets
└── tasks/
    ├── cube-lift/
    │   ├── instruction.md      # what the robot is told
    │   ├── figures/            # pictures for both texts
    │   ├── verifier.md         # when an attempt passes, in words
    │   ├── score.py            # after every step: writes numbers to the ledger
    │   ├── verifier.py         # once, at the end: reads the ledger, gives the verdict
    │   └── oracles/lift.py     # optional: a policy that solves the task
    └── pick-place/...
```

```python
from pathlib import Path

from vuer_lab.bundles import open_env

with open_env(Path("yam-tasks"), task="cube_lift") as env:
    observation, info = env.reset(seed=0)
    print(env.commands["instruction"])
    ...
    env.end_episode()
    env.select_task({"task": "pick_place"})
    env.reset(seed=0)
```

`open_env` runs Python code from the bundle. Open only bundles you trust.

`bundles.json` needs one short entry for each folder:

```json
{
  "entries": {
    "yam-workbench": { "kind": "env", "uses": ["envs/yam-workbench/"] },
    "cube-lift": {
      "kind": "task",
      "uses": ["tasks/cube-lift/"],
      "deps": { "#yam-workbench": {} }
    }
  }
}
```

The task runs in the environment that its `deps` name.

**The environment** is a folder with `env.py`. It returns the scene and the
robot, and knows no task.

```python
def make_scene():
    scene = YamScene(ROOT)
    return scene, joint_positions(scene.joint_space)
```

A policy file is built from what `policy_inputs` gives and sees the `actor` observations:

```python
robot = joint_positions(scene.joint_space)
robot = replace(robot, policy_inputs=lambda env: {"model": env.scene.model})
```

Here `Policy(model)` gets its own copy of a MuJoCo model. Files, numbers, texts and arrays
work too.

**`score.py`** runs inside the simulation, once at the start and then after every step. It
writes down what happens and judges nothing.

```python
class Score:
    needs = {"cube"}                   # entities the scene must have

    def __init__(self, scene):         # the start, before the policy acts
        self.table_z = scene.entities["cube"].position_m[2]

    def step(self, scene, ledger):     # the same metrics at every step
        cube = scene.entities["cube"]
        ledger.metric("height_m", cube.position_m[2] - self.table_z)
        ledger.metric("grasped", cube.grasped)
        ledger.metric("reward", 1.0 * cube.grasped)
```

The metric called `reward` is the reward for learning. The environment returns it from
`step()`. The policy under test does not see it.

**`verifier.py`** runs once, when the episode is over. It sees the ledger and nothing else.

```python
def verify(ledger):
    grasped, height = ledger["grasped"] > 0, ledger["height_m"]    # one value per step
    if grasped[0]:
        return "not_evaluated", "cube_already_held"   # not a fair start: does not count
    held_s = ledger.longest_s(grasped & (height > 0.10))
    ledger.result("held_s", held_s)                   # one number for the report
    return ("passed", None) if held_s >= 1.0 else ("failed", "not_held_above_table")
```

`verifier.py` can read a file beside it:

```python
from pathlib import Path

import yaml

ANSWERS = yaml.safe_load((Path(__file__).parent / "answers.yaml").read_text())
```

Start the name of such a file or folder with `verifier` or `answer`. Then an agent
[never gets it](#test-a-policy-on-a-task).

Keep limits such as `0.10` in `verifier.py`. Then you can change the rule and judge old runs
again, without the simulation.

A ledger holds one world. To run a batch, open one environment for each world, for example
with `SyncVecEnv`. A scene that steps many worlds at once is not supported, and
`ledger.metric` raises an error if it gets an array.

**Older tasks** have `tests/verifier.py` instead of these two files. It judges during the
simulation, and it still works:

```python
class Verifier:
    requires = {"cube"}         # entities the scene must have

    def validate(self, scene): ...   # can this scene be checked?
    def reset(self, scene): ...      # check and remember the start
    def check(self, scene): ...      # return True once the task is done
    def failed(self, scene): ...     # optional: names of the checks not met, for env.failed
```

| Need | Do |
|---|---|
| Use a task from another checkout | Pass `tasks={"cube_lift": "path/to/cube-lift"}`. |
| Score with files from another folder | Pass `tasks={"cube_lift": load_task(folder, scoring="my-scoring")}`, or `verifier="pinned.py"` for an older task. |
| Add training rewards or a step limit | Add `task.py` with `build(instruction)` that returns a `Task`. |
| Run one env in several simulators | Name a file for each in the env's `backends`. |
| Open it by ID, as in Gym | `register("yam/cube-lift", partial(open_env, root, task="cube_lift"))` from `vuer_env`. |

An entry named `cube-lift` has the task ID `cube_lift`.

## Evaluate a policy on a task

```sh
pip install 'vuer-lab[eval]'
vuer-lab --bundle . --task cube-lift evaluate policy.py --episodes 20 --out runs/1
```

```text
seed 0: passed  held_s=16.34  max_height_m=0.1921
seed 1: failed  not_held_above_table  held_s=0  max_height_m=0
...
19 of 20 fair starts passed
```

Instead of `policy.py` you can name `nop`, `oracle` or `oracle:NAME`, see
[below](#check-a-task-before-you-publish-it). Without `--out` nothing is stored,
except on a DreamLake machine.

`runs/1` then holds:

- `reward.txt`, the share of fair starts that passed
- `ledger/`, every number of every step
- `aggregate.json` and the heatmaps that DreamLake shows

The ledger is a [`dreamlake-eval`](https://pypi.org/project/dreamlake-eval/) record. While
policies run, only your user can open it. Afterwards everybody can. If the simulation
breaks or the run is cancelled, there is no `reward.txt`, because that is not a 0. After a hard
kill (`SIGKILL`) the finished episodes are still in the report, but `reward.txt` says 0.

**Show it in DreamLake, from your own computer.** This makes the private Source if there is
none. It needs the `dl` command and a login.

```sh
vuer-lab upload runs/1 my-team/my-evaluations
```

**Save the curves to Dash.** Install `vuer-lab[eval,dash]` and add a project:

```sh
vuer-lab --bundle . --task cube-lift evaluate oracle --out runs/2 --dash my-team/my-project
```

Every episode becomes one Dash run, and the ledger keeps its address. Evaluations then shows
**Open in Dash** for that start. If Dash cannot be reached, the score still counts and the
command says which part is missing.

**In a GitHub job on a DreamLake machine** nothing has to be uploaded. The machine finds the
folder after the job, also when the job failed or was stopped:

```yaml
- run: dl login --github my-team
- run: vuer-lab --bundle . --task cube-lift evaluate oracle
```

There, `--out` defaults to `outputs/cube-lift`, and `--dash` to `$DREAMLAKE_DASH`, which the
login sets if it may write to exactly one Dash project. Your own options win. Each Dash run
also stores its origin as parameters: the DreamLake run, the repository, the commit and the
GitHub run.

**Judge a finished run again** after you change `verifier.py`. This takes no simulation and
changes no file. It says which verdicts differ from the run.

```sh
vuer-lab --bundle . --task cube-lift verify runs/1
```

**Let a coding agent write the policy.** `handout` makes the folder that it may see:

```sh
vuer-lab --bundle . --task cube-lift handout OUT
```

It holds the instruction, the files in the task's folder that the instruction links, and the
environment. Nothing else is copied.

Some names are never for the agent, in upper or lower case: everything that starts with
`verifier` or `answer`, such as `verifier_limits.yaml` or `answers/`, and also `score.py` and
`oracles/`. If the instruction links such a file, or the environment holds one, `handout`
stops and names it.

Give the agent only this folder, and test its `policy.py` in a container that it never
enters. Look through the folder first: the command cannot tell whether a text in the
environment gives the rule away. To practise, the agent writes its own `score.py` and
`verifier.py` and adds `--scoring FOLDER` to `evaluate`.

## Keep a policy apart from the simulation and the verifier

A score only means something if the policy cannot touch what produces it.
`PolicyProcess` runs the policy in its own process. It receives observations and returns
actions. The simulation, the verifier and the score stay with the scorer.

```python
from pathlib import Path

from vuer_lab.bundles import open_env
from vuer_lab.episodes import evaluate_episodes
from vuer_lab.policy_process import PolicyProcess

with open_env(Path("yam-tasks"), task="cube_lift") as env:
    policy = PolicyProcess("policy.py", inputs={"model": Path("scene.mjb")})
    report = evaluate_episodes(env, policy, seeds=range(20))
print(report["summary"]["success_rate"])
```

`policy.py` defines `Policy`. It is built once per episode, in a new process. `inputs`
is what you build it from, for example weights, a text, or a MuJoCo model saved with
`mj_saveModel`. Leave it out if the policy needs nothing.

```python
class Policy:
    def __init__(self, model):      # the names in inputs
        self.model = model          # a Path in inputs arrives as the path of a copy

    def __call__(self, observation):
        return observation["qpos"]  # one action inside the action space
```

**What the policy sees.** The `actor` group of the environment's observations, and
nothing else. This is the group that training uses too, and `policy` is accepted as its
name. Put what only the host may see in another group, such as `critic`. The verifier
needs no group, because it reads the scene itself. To show the policy more, add a term
where the environment builds its robot:

```python
from dataclasses import replace

import numpy as np
from vuer_env.spaces import Box
from vuer_lab.envs import ObservationTermCfg

def show_cube(robot):
    cube = ObservationTermCfg(
        lambda env: env.scene.entities["cube"].position_m.copy(),
        Box(-np.inf, np.inf, (3,)),
    )
    actor = {**robot.observations["actor"], "cube": cube}
    return replace(robot, observations={**robot.observations, "actor": actor})
```

An environment without an `actor` or `policy` group shows its whole observation.

**What can cross.** Finite numbers, strings, arrays, lists and dicts with string keys.
Arrays arrive as arrays with the same type, shape and values. Nothing that crosses can
run code in the scorer. An answer may be up to 1 MiB.

**When the policy fails.** It may raise, end, answer too late or return an action
outside the action space. Its episode then counts as failed and has an `error` in the
report. The policy has 60 seconds to load and 20 for each action. Change them with
`load_s` and `answer_s`. What it prints is not shown, except the end of it when the
process ends early.

In your own loop, use it as a context manager. It raises `PolicyError` when the policy
fails. Here you choose what to send, so pick the group yourself.

```python
from vuer_lab.policy import policy_observation

with PolicyProcess("policy.py") as policy:
    action = policy(policy_observation(env.observation_space, observation))
```

**Run the scorer as root in a Linux container** to score a policy you do not trust. The
policy then runs as user 10001, who has no rights, and everything it leaves running is
ended after each episode. That user must be able to open Python and its packages.
Policies that run at the same time each need their own `user`.

Without root, and on macOS, the policy runs as you. It is only kept out of the scorer's
memory, and a warning says so. Windows is not supported.

This is what you still have to take care of:

- **Files.** The policy can read every file that is open to all users. Make the folders
  of the tests, the solutions and the score accessible to root only. That is the whole
  bundle, and runs that you tested before.
- **The command line.** It can read the arguments the scorer was started with, so keep
  seeds and secrets out of them.
- **Network.** It can use the container's network. Start the container without one.
- **Notes.** It can save files in `/tmp` and read them in the next episode. Use one
  container per episode if that matters.
- **Computer time, memory and disk.** Limit them on the container.

A step costs about 0.1 ms more than a direct call, or 2 ms with a 480×640 colour image.
Starting and ending a policy takes about 0.1 s, plus what it imports.

## Check a task before you publish it

```sh
vuer-lab --bundle yam-tasks --task cube-lift check
```

```text
nop: 0 of 10 starts passed
oracle:lift: 8 of 10 starts passed
```

`check` runs two built-in agents, named as in Harbor.

- **`nop`** leaves the robot where it is. It must fail. If it passes, `check` says that
  the verifier accepts doing nothing, and exits with code 1.
- **`oracle`** runs a policy from the task's `oracles/` folder, a policy file like any other.
  A task may have none, or one that passes only some starts. `check` reports how many
  passed. The verifier is never given an oracle.

A task can have several. `oracle:fast` runs `oracles/fast.py`, and `check` runs them all. An
older task may keep them in `solution/`. The verdict at the end of the episode counts.

To score one policy, use `play` with an agent or your own file. The result is JSON.

```sh
vuer-lab --bundle yam-tasks --task cube-lift play nop
vuer-lab --bundle yam-tasks --task cube-lift play oracle:fast --episodes 20
vuer-lab --bundle yam-tasks --task cube-lift play policy.py --input model=scene.mjb
```

To run in another environment than the task's own, add `--env NAME`. For a registered environment,
use `--target ID` instead of `--bundle` and `--task`.

In Python, an agent goes wherever a policy file does: `evaluate_episodes(env, "nop", seeds)`.
In your own loop, use `policy_for(env, "nop")` from `vuer_lab.agents` after the reset.
`check_task(env, seeds)` from `vuer_lab.episodes` returns the full check.

**What "stay" means depends on the robot.** With joint position targets, zeros would move
the arm, so `nop` repeats the positions measured at the start. `joint_positions` does this
for you. With velocities, or with `DeltaJointAction` and `DeltaPoseAction`, it sends zeros.
For torques and other controls there is no safe default and `nop` raises an error. Say it
yourself with `ActionTermCfg(apply, stay=lambda env: ...)`, or define `stay_action()` on
your environment.

## Switch tasks on the same robot

You can ask the same robot to lift a cube or place it in a tray without
rebuilding the scene. Choose the task in one line. The host decides which
task providers and verifiers to trust.

```yaml
task: cube_lift
```

Install `vuer-lab[tasks]` for YAML. See the [lift](examples/tasks/cube_lift.yaml)
and [placement](examples/tasks/pick_place.yaml) files. The Python API also
accepts `{"task": "pick_place"}`. The tasks and verifiers in that directory are
examples. Copy them to start your own. Vuer Lab itself contains no tasks.

The following host setup takes a composed simulation and the robot's
position `JointSpace`. Run it from `packages/vuer-lab/examples/tasks`.

```python
from cube_lift import cube_lift
from pick_place import pick_place
from verifiers import CubeLiftVerifier, PickPlaceVerifier

from vuer_lab.robots import joint_positions
from vuer_lab.tasks import TaskRegistry

def make_host(scene, joint_space):
    tasks = TaskRegistry()
    tasks.register("cube_lift", cube_lift())
    tasks.register("pick_place", pick_place())
    return tasks.make(
        "cube_lift.yaml",
        scene=scene,
        robot=joint_positions(joint_space),
        verifiers={
            "cube_lift": CubeLiftVerifier(rise_m=0.15, hold_s=0.25),
            "pick_place": PickPlaceVerifier(),
        },
    )
```

Call `host.select_task("pick_place.yaml")` between episodes,
then `host.reset(seed=42)`. The same host, robot spaces and scene stay open.
To switch before the step limit, for example once `host.verified` is true, call
`host.end_episode()` first. Close the host when done. It owns the scene.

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
It requires a grasp, then a release with support from the tray for 0.25
simulated seconds. A new grasp or lost support restarts the interval. The
result becomes false again if the cube leaves the tray.
The host checks the scene's entities and verifier inputs before building a
task and again before reset. A missing tray stops placement before simulation.

**Scoring.** Host code can read `host.last_verified` after a step, even when a
vector environment has already started the next episode. `vuer-lab play --seeds`
uses it as the episode's success when the host runs in the same process. A
remote client reports success as unknown, because the verdict stays on the host.

**Installed providers.** A trusted package can publish a `TaskProvider`
object in the `vuer_lab.tasks` entry point group. Call
`tasks.load_installed("my_task")` in host code to register that provider,
and supply its verifier. Loading an entry point executes installed Python.
YAML selects one registered ID. It cannot name modules or change the
requirements. This in-process example assumes trusted code. Each host copies
the supplied verifiers. Run untrusted policies in a
[`PolicyProcess`](#keep-a-policy-apart-from-the-simulation-and-the-verifier).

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
- `RolloutEnv` opens the registered provider. It exposes a leading batch
  dimension of one, flattened `actor` and `critic` observations, and separate
  boolean termination and truncation tensors. Its former name,
  `ManagerBasedRlEnv`, still works with a `DeprecationWarning`.
- `VecEnv` adapts the simulator for `PolicyRunner`. Load the checkpoint before
  requesting the inference callable. The runner validates the checkpoint's
  observation and action spaces against the provider's spaces.
- Stop at the first termination or truncation. Track the caller's step budget
  independently. The `play --steps` command reports over a step budget and can
  reset across multiple episodes.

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

`tick.reward` and `tick.info` hold the simulator's results for that step. Read
`tick.info.get("success")` to score an episode. Keep both on the host. A
`Request` never includes them.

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
