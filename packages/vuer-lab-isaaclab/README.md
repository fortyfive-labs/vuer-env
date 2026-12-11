# vuer-lab-isaaclab

Run Vuer Lab tasks on Isaac Lab physics. Vuer Lab keeps the task: actions,
observations, rewards, terminations and the training loop. Isaac Lab only
loads the scene and steps physics.

`IsaacLabScene` implements Vuer Lab's `Scene` protocol. Pass it as the scene
factory of a task environment:

```python
from vuer_lab.envs import ManagerBasedRLEnv
from vuer_lab_isaaclab import IsaacLabScene

env = ManagerBasedRLEnv(task_cfg, IsaacLabScene)
```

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
builds the same task with `IsaacLabScene`:

```python
from vuer_env import register
from vuer_lab.envs import ManagerBasedRLEnv
from vuer_lab_isaaclab import IsaacLabScene

from task import task_cfg  # the bundle's task definition


def register_tasks():
    register("example/reach-isaaclab-v0", lambda: ManagerBasedRLEnv(task_cfg(), IsaacLabScene))
    return "example/reach-isaaclab-v0"
```

## Limits

- One open scene per process: Isaac Lab has one simulation context per
  process. A new scene can open after the last one closes. For several clients
  of `shm_server`, run one server per client.
- One environment per scene: Vuer Lab's task env steps a single environment,
  so Isaac Lab's GPU batching is not used yet.
- The unit tests use a fake Isaac Lab runtime. All calls to Isaac Lab are in
  `runtime.py`; `examples/cartpole.py` checks them against a real install.
