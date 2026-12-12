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
name. Their data are batched arrays on `device`. `env.scene.numpy(x)`
returns environment 0 as a NumPy array, and `env.scene.tensor(action)` turns an
action array into a batch of one on `device`.

```python
def joint_pos(env):
    return env.scene.numpy(env.scene["robot"].data.joint_pos).astype("float32")


def apply_efforts(env, action):
    env.scene["robot"].actuators.target_command.set_effort_index(
        value=env.scene.tensor(action, dtype=torch.float32)
    )
```

`examples/cartpole.py` is a complete task, Isaac Lab's cart-pole written as
Vuer Lab terms, and the smoke test for this package on a GPU:

```sh
python examples/cartpole.py check                          # PhysX
python examples/cartpole.py check --physics newton_mjwarp  # Newton
python examples/cartpole.py train --steps 50000            # PPO, then evaluate
```

On `reset`, every articulation and rigid object returns to its default state.
The task's `reset_events` run after that.

## Register a task with an Isaac Lab backend

A bundle task names one registration file per backend. The Isaac Lab file
builds the same task with `make_task_env`:

```python
from vuer_env import register
from vuer_lab_isaaclab import make_task_env

from task import task_cfg  # the bundle's task definition


def register_tasks():
    register("example/reach-isaaclab-v0", lambda **_: make_task_env(task_cfg()))
    return "example/reach-isaaclab-v0"
```

Then `vuer-lab --bundle <folder> train|play|serve` uses Isaac Lab physics.

## Limits

- One open scene per process: Isaac Lab has one simulation context per
  process. A new scene can open after the last one closes. For several clients
  of `shm_server`, run one server per client.
- One environment per scene, and one scene per process: Vuer Lab training
  with Isaac Lab must use `num_envs=1`, and Isaac Lab's GPU batching is not
  used yet.
- Isaac Sim stays on one thread, and all calls into it run there in turn.
- One environment learns slowly. On the cart-pole, Vuer Lab's PPO improves
  from about -93 (no push) to about -20 per 600 steps, but does not learn to
  balance (about +10) in 200,000 steps. Isaac Lab's own RSL-RL PPO also fails
  with one environment and learns in 150 iterations with 4,096.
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
handling; a 30,000-step soak; PPO training; the `vuer-lab --bundle` CLI; and
serving over shared memory and WebSocket.

If editable installs resolve a symlinked path, such as `/work` to
`/export/work`, compute nodes that mount only `/work` cannot import Isaac Lab.
Install from the path the nodes mount, or rewrite the paths in the
environment's `site-packages/__editable__*` files.
