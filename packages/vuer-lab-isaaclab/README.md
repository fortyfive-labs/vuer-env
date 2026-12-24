# vuer-lab-isaaclab

Run Vuer Lab tasks on Isaac Lab physics. Vuer Lab keeps the task: actions,
observations, rewards, terminations and the training loop. Isaac Lab only
loads the scene and steps physics.

`IsaacLabScene` implements Vuer Lab's `Scene` protocol. `make_task_env` builds
a Vuer Lab task env with it:

```python
from vuer_lab_isaaclab import make_task_env

env = make_task_env(task_cfg)  # ManagerBasedRLEnv(task_cfg, IsaacLabScene)
```

Isaac Sim must be used from the thread that started it, for the life of the
process: a simulation built later on another thread crashes Kit. The Vuer Env
servers build and step each session's env on a new worker thread. So
`make_task_env` runs the env, and the task terms inside `reset` and `step`, on
one process-wide thread. To touch Isaac Lab from outside `reset` and `step`, for
example to read a sensor, use `on_isaac_thread(fn)`. A scene used from the
wrong thread raises an error instead of crashing.

## Install

This package targets Isaac Lab 3.0 (Isaac Sim 6.2, Python 3.12). Install Isaac
Lab from a checkout with its Isaac Sim extra, then add the Vuer packages to the
same environment:

```sh
cd IsaacLab && uv sync --extra isaacsim
uv pip install -p .venv/bin/python -e path/to/vuer-env \
  -e path/to/vuer-env/packages/vuer-lab -e path/to/vuer-env/packages/vuer-lab-isaaclab
```

Isaac Lab is not a pip dependency of this package, so install it first. Its
torch build satisfies Vuer Lab's `torch` requirement, so the installer keeps
it; do not let a resolver replace it with another build. Without Isaac Lab,
building a scene raises `ModuleNotFoundError` with these steps.

Importing `vuer_lab_isaaclab` does not import Isaac Lab. The simulation runtime
starts when the first scene is built, through Isaac Lab's `launch_simulation`.
It starts Kit only when the scene needs it.

## Configure the scene

`IsaacLabScene` reads the task's `SceneCfg`. `physics_dt` becomes the Isaac
Lab simulation step, and the task env steps physics `decimation` times per
action. Isaac Lab settings go in `SceneCfg.backend_options`:

| Option | Default | Meaning |
| --- | --- | --- |
| `device` | `"cuda:0"` | Simulation device; `"cpu"` also works |
| `physics` | PhysX | `physx`, `isaacsim_physx`, `ovphysx`, `newton_mjwarp` or `newton_vbd` |
| `render` | `false` | Render on every physics tick; needed for camera sensors |
| `scene` | none | `module:function` that takes the `SceneCfg` and returns an `InteractiveSceneCfg` |
| `launcher` | `{"visualizer": "none"}` | Extra `launch_simulation` arguments, such as `{"visualizer": "kit"}` |

Without `scene`, `SceneCfg.model` must be a USD file. It is spawned as one
static asset named `model`. To use a robot, write a `scene` function that
returns an `InteractiveSceneCfg` with `num_envs=1` and the robot as an
`ArticulationCfg`, for example one built from `SceneCfg.model`.

## Write task terms

Task terms read Isaac Lab entities through `env.scene`, which returns them by
name. Their data are batched arrays on `device`, one row per copy of the
environment. `env.scene.numpy(x)` returns the row of the term's own copy as a
NumPy array, and `env.scene.tensor(action)` turns an action array into a batch
of one on `device`. A term that writes to the simulation passes
`env_ids=env.scene.env_ids`, so it changes only its own copy:

```python
def joint_pos(env):
    return env.scene.numpy(env.scene["robot"].data.joint_pos).astype("float32")


def apply_efforts(env, action):
    env.scene["robot"].actuators.target_command.set_effort_index(
        value=env.scene.tensor(action, dtype=torch.float32), env_ids=env.scene.env_ids
    )
```

The same terms then run on one environment or on many copies.

`examples/cartpole.py` is a complete task, Isaac Lab's cart-pole written as
Vuer Lab terms, and the smoke test for this package on a GPU:

```sh
python examples/cartpole.py check                          # PhysX
python examples/cartpole.py check --physics newton_mjwarp  # Newton
python examples/cartpole.py train --num-envs 64 --steps 200000  # PPO, then evaluate
```

On `reset`, every articulation and rigid object returns to its default state.
The task's `reset_events` run after that.

## Train many copies in one scene

`make_task_vec_env(task_cfg, num_envs)` builds a Vuer Env `VecEnv`: `num_envs`
copies of the task in one Isaac Lab scene. One `step` call takes an action for
every copy, steps the GPU simulation once for all of them, and resets the
copies that finished. Each copy computes its terms exactly as `make_task_env`
does; with one copy, the results are equal.

`vuer-lab` trains through it when the target is registered as a `VecEnv`, and
`register_task` registers both kinds under one id. The copies share one random
stream: `reset(seed=s)` seeds it once, rather than copy `i` with `s + i`.

## Register a task with an Isaac Lab backend

A bundle task names one registration file per backend. The Isaac Lab file
registers the task with `register_task`:

```python
from vuer_lab_isaaclab import register_task

from task import task_cfg  # the bundle's task definition


def register_tasks():
    # vuer_env.make(id) builds one environment; vuer_env.make_vec(id, N), N copies.
    return register_task("example/reach-isaaclab-v0", task_cfg)
```

Settings given to `make` or `make_vec`, such as `make(id, episode_steps=100)`, go to
`task_cfg` as keyword arguments; one that it does not take raises `TypeError`.

Then `vuer-lab --bundle <folder> train|play|serve` uses Isaac Lab physics, and
`"num_envs": 64` in `run.json` trains 64 copies in one scene.

## Install Isaac Lab as the engine of existing task ids

A task id that another engine already registers can run on Isaac Lab without
any change to the applications that use it. Vuer Env replaces the simulator
behind an id when an installed package declares a `vuer_env.sim_backends`
entry point. Declare one `TaskBackend` per id, in the package that holds the
Isaac Lab version of the task:

```python
# my_tasks/isaaclab.py
from vuer_lab_isaaclab import TaskBackend, vec_registrar

from .cartpole import isaaclab_task_cfg  # the task written for Isaac Lab

cartpole = TaskBackend("example/cartpole-v0", isaaclab_task_cfg)
SIMULATION_FACTORIES = {"example/cartpole-v0": "my_tasks.isaaclab:cartpole"}
register_vec_envs = vec_registrar(cartpole)
```

```toml
[project.entry-points."vuer_env.sim_backends"]
my-tasks-isaaclab = "my_tasks.isaaclab:SIMULATION_FACTORIES"

[project.entry-points."vuer_env.vec_envs"]
my-tasks-isaaclab = "my_tasks.isaaclab:register_vec_envs"
```

With the package installed, `vuer_env.make("example/cartpole-v0")`, servers of
that id and `vuer-lab` training all run Isaac Lab. The stock registration still
defines the id: `isaaclab_task_cfg` receives its defaults, or its typed config,
so both engines use the same settings. The `vuer_env.vec_envs` entry point adds
the batched form, so training with `num_envs` above 1 puts the copies in one
scene; without it, a second environment cannot open.

Each task needs its own Isaac Lab version: a `scene` function that builds the
robot as Isaac Lab assets, and terms that read and write Isaac Lab data. Vuer
Env cannot derive these from another engine's task.

## Limits

- One open scene per process: Isaac Lab has one simulation context per
  process. A new scene can open after the last one closes. For several clients
  of `shm_server`, run one server per client. To train many environments, use
  one scene with many copies, as above.
- Isaac Sim stays on one thread, and all calls into it run there in turn.
- Task terms run in Python once per copy, so a step takes longer as copies are
  added, even though the GPU steps them together. On an RTX 5090, the
  cart-pole runs about 560 environment steps per second with one copy and
  levels off near 4,800 from 64 copies up (64: 15 ms a step; 4,096: 850 ms).
  Training 200,000 steps with 64 copies takes about 80 seconds.
- One environment learns slowly. On the cart-pole, PPO with one environment
  does not learn to balance in 200,000 steps, with Vuer Lab's PPO or with
  Isaac Lab's RSL-RL; with 64 copies, both do.
- A rendering scene, such as one with a camera, must be built on the main
  thread, so it cannot run in a `vuer-lab serve` session.

## Test

`tests/` runs without Isaac Lab, against a fake runtime. `gpu_tests/` runs
against a real Isaac Lab install on a GPU, each stage in its own process:

```sh
PY=IsaacLab/.venv/bin/python WORK=/scratch/suite gpu_tests/suite.sh            # all stages
PY=... WORK=... gpu_tests/suite.sh parity serve_shm                            # some stages
sbatch -p <gpu partition> --export=ALL,PY=...,WORK=... gpu_tests/suite.sbatch  # on Slurm, from this folder
```

The stages check the cart-pole task on PhysX, Newton and CPU; that the same seed
and actions repeat exactly; that it matches Isaac Lab's own `Isaac-Cartpole-v0`
step for step; resets of rigid objects; a plain USD model; a camera; error
handling; a 30,000-step soak; many copies in one scene (equal to one
environment, independent, and their speed); PPO training with 1 and 64 copies;
the `vuer-lab --bundle` CLI; Isaac Lab installed as the engine of a stock
task id (`sim_backends`); and serving over shared memory and WebSocket.

If editable installs resolve a symlinked path, such as `/work` to
`/export/work`, compute nodes that mount only `/work` cannot import Isaac Lab.
Install from the path the nodes mount, or rewrite the paths in the
environment's `site-packages/__editable__*` files.
