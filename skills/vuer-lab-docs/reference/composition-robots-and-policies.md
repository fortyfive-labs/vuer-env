# Robots, policies and demonstrations

Suppose you have a recording of a robot placing a cube in a tray. You can watch the cube land in the tray, but can you get the same result by running the recorded commands? You need to know which simulation produced the recording, down to the hand mounted on the arm and how the controller interpreted each command.

These examples use the **Vuer Lab composition preview**. They require a checkout containing `vuer_lab.examples.rizon` and `vuer_lab.examples.yam`, the DreamLake CLI and read access to the example bundles. From that checkout, use a Python 3.11 environment with

```sh
uv pip install -e . -e 'packages/vuer-lab[record,dash]' mujoco==3.17.0
```

## Load a Rizon with its hand

If you want to run the workcell as it was tested, pull the assembled bench. It already includes the arm, hand, desk and mount.

```sh
dl bundle pull 'fortyfive/rizon-bench@9#bench-hand-v2' -o rizon
```

```python
from pathlib import Path
from vuer_lab.examples.rizon import Bench

bench = Bench(Path("rizon"))
print(bench.snapshot)
```

The bench checks the entry, opens the assembled MuJoCo model and resets it to its home pose. The snapshot identifies the resolved build. To reuse the hand on another arm, start with the two component entries instead. Here is how the preview describes the mounting pose for this bench.

```python
from vuer_lab import Robot, load
from vuer_lab.mounts import IDENTITY, from_wxyz

arm = Robot.load("fortyfive/flexiv@9#rizon4s", frames={"wrist": "vendor_flange"})
seat = from_wxyz((-3.01643e-7, 2.03201e-5, 0, 0, -0.382683, 0.92388, 0))
hand = load(
    "fortyfive/rizon-hands@4#v2-d405", name="hand", frames={"base": IDENTITY}
).weld_to(arm.frames["wrist"], position=seat[:3], orientation=seat[3:])
robot = arm
```

The wrist names the flange on the arm. The seating transform places the hand’s base relative to that flange. Calling `weld_to` updates the arm and returns the hand. These calls describe the assembly in memory. The earlier pull retrieves the files. [Inspect the wrist and the exported fixed joint](composition-weld-a-tool.md).

## Run a policy and load its recording

YAM’s pick-and-place planner computes joint targets from the reset pose. Pull the scene and choose a fresh recording directory.

```sh
dl bundle pull 'fortyfive/yam-cube-lift@2#lift:vuer-env' -o yam
```

```python
from pathlib import Path
from vuer_lab import Recording
from vuer_lab.examples import yam

scene, trial = Path("yam"), Path("trial")
demo, score = yam.run(scene, trial, "record", policy="yam/pick-place")
saved = Recording.open(trial)
print(saved.metadata)
playback, original = yam.run(scene, trial, "playback")
rerun, changed = yam.run(scene, trial, "resimulate", box=True)
```

The name `yam/pick-place` selects a planner installed with the example. For a trained policy, use `vuer_lab.training.load_policy(env, checkpoint, target)` with the matching environment and checkpoint. Opening a recording reads data without importing policy code.

Playback restores measured poses by entity and timestamp. Re-simulation starts from the recorded initial state and applies the controls again. With seed zero, the added box intercepts the transfer. You can still watch the original successful motion in playback.

To send a fresh run to DreamLake Dash, substitute a run path you own and use a new path for each run.

```sh
python examples/policy-sources/run.py record yam trial-dash --policy yam/pick-place --dash-prefix namespace/project/path/run
```

## Which simulation recorded this episode?

Keep `composition.yaml` with `episode.parquet`. The YAM example checks the bundle snapshot, inputs, MuJoCo version, quaternion convention and task before replay. It also records the seed and planner name. You can iterate over `saved.actions("/robots/yam/ctrl")` for the targets and durations. Each of the 365 commands specifies seven absolute targets for 20 ms. A controller expecting seven deltas would accept the same shape and move the arm differently.

When publishing a dataset, copy the resolved entry pins and hashes into the source metadata along with the simulator build, task and policy revisions, reset state or seed, joint order, units and control convention. Record a checkpoint digest for learned policies. This is a recommended publishing convention. The preview does not automatically populate all these fields.

If two sources used different builds, keep their versions separate and associate each episode with its source. Preserve the original when you try a different scene and record the new run with a link back to the episode. Keep the trajectories in a dataset where you can browse them. A small reference trajectory can travel with a bundle when a standalone example needs it.
