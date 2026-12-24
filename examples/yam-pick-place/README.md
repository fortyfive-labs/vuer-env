# Teach YAM to place a cube in a tray

Use recorded demonstrations to teach a policy the motion. Then replay a trial
with an obstacle to see where that motion breaks down.

The commands in this section do not use Vuer Lab. They require Python 3.11+, the
Dreamlake CLI (`dl`) and access to the YAM bundle. Start in the repository root with an active virtual environment.

```sh
uv pip install -r examples/yam-pick-place/requirements.txt
cp -r examples/yam-pick-place yam-demo
cd yam-demo
dl bundle pull 'fortyfive/yam-cube-lift@2#lift:vuer-env' -o yam

cfg=yam-pick-place.yaml
python run.py record "$cfg" --source expert
python run.py replay "$cfg" --episode 001
python run.py replay "$cfg" --episode 001 --add box --mode resimulate
python run.py train "$cfg"
python run.py evaluate "$cfg" --compare expert --split test
python run.py replay "$cfg" --episode clone-8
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
the example directory with its recordings, pull the same bundle and use the same
MuJoCo version. The loader checks both seed lists, the bundle
index root hash and a digest of the scene code, model, meshes and simulation settings.

## Switch tasks with Vuer Lab

One host can lift the cube in one episode and place it in the tray in the next.
The robot, scene and MuJoCo model stay the same. From the repository root,
install both packages and pass the pulled bundle.

```sh
uv pip install . ./packages/vuer-lab -r examples/yam-pick-place/requirements.txt
python examples/yam-pick-place/switch_tasks.py yam-demo/yam
```

`scene.py` presents the workcell to Vuer Lab's
[task registry](../../packages/vuer-lab/README.md#switch-tasks-on-the-same-robot).
The host reads contacts and the cube height from MuJoCo and decides whether each
episode succeeded. The lift needs a 15 cm rise held for 0.25 simulated seconds.
With the gripper pointing straight down, this arm reaches a rise of about 18 cm
at most, so the scripted lift tilts it slightly.

## Teach one network both tasks

`learn_tasks.py` trains a Vuer Lab policy on both tasks and switches between
them on one host. Training takes about a minute on a desktop CPU with 16 free cores.

```sh
python examples/yam-pick-place/learn_tasks.py train yam-demo/yam policy.pt
python examples/yam-pick-place/learn_tasks.py evaluate yam-demo/yam policy.pt
python examples/yam-pick-place/learn_tasks.py switch yam-demo/yam policy.pt
```

**What the policy sees.** Joint positions alone do not show where the cube is or
which task is selected. The example adds the cube position, a task flag and the
episode progress to the robot's observations. These come from simulator state.
There is no camera input.

**How it learns.** The network first copies the scripted expert. That policy
carries the cube to the tray and then never opens the gripper, because in the
demonstrations a closed gripper almost always stays closed. In each correction
round the policy drives the arm, and the expert supplies the right target for
every state it reaches (DAgger). Placement works only after these rounds.

**Results.** Three networks were trained from different seeds and tested on 200,
100 and 100 cube positions outside the training set. Each completed every lift
and every placement. The cube always starts within 3.5 cm of the same point.
The policy fails if the progress input is frozen. Treat this as a check of the
task pipeline, not as a robust controller.

## Tests

To run the physics test from the repository root, set `VUER_YAM_BUNDLE` to the
absolute path of the pulled `yam` directory and run
`python -m pytest examples/yam-pick-place`.
