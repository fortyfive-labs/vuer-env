# Robots, policies and demonstrations

Suppose you have a recording of a robot placing a cube in a tray. You can watch the cube land in the tray, but can you get the same result by running the recorded commands? You need to know which simulation produced the recording, down to the hand mounted on the arm and how the controller interpreted each command.

These examples use the **Vuer Lab composition preview**. They require a preview checkout containing `examples/policy-sources/select_state.py` and `vuer_lab.sensors`, the DreamLake CLI and read access to the example bundles. From that checkout, use a Python 3.11 environment with

```sh
uv pip install -e . -e 'packages/vuer-lab[record,dash,mcap,compare]' mujoco==3.17.0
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
vuer-lab unroll yam --output trial
```

The command runs the built-in `yam/pick-place` policy. Omit `--output` to get just the score. To write a recording to an existing DreamLake Source, use the Source name followed by a fresh path. In this example `runs` is the Source name. Replace it and `my-team` with your own values.

```sh
vuer-lab unroll yam --target runs/episodes/trial-01 --namespace my-team
```

`--dump` is an alias for `--target`. The command saves a local copy before uploading. Use a fresh path because uploads can replace files. Open the local `trial` from the first command to compare playback and re-simulation.

```python
from pathlib import Path
from vuer_lab import Recording
from vuer_lab.examples import yam

scene, trial = Path("yam"), Path("trial")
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

## Swap the tray and keep the commands

What happens if you move the same cube into a wider tray? In the preview checkout, run

```sh
python examples/assembly/run.py yam
```

The example checks that the Python construction and `Env.from_yaml("examples/assembly/yam.yaml")` describe the same scene. It compiles the arm, table, cube and tray with MuJoCo, then swaps a 14 cm tray for a 19 cm tray. The controller issues the same 365 commands in each trial. Missing task dependencies fail before reset.

To compare engines on a small contact task, run `python examples/backend-comparison/run.py landing`. MuJoCo and PyBullet apply the same thrust commands to a falling sphere. Inspect `landing/comparison.json` for differences in measured position and speed during contact.

## Which measurements should you keep?

Suppose the policy saw two camera images and eight joint positions. If you want to inspect exactly what the policy saw, save those observations with their timestamps. Keep the issued actions alongside them if you need observation and action pairs for training. An observation-only recording (`capture="observations"`) can leave out the cube’s pose, velocities and anything outside the camera views. You can read those samples directly, but Vuer Lab won’t accept them as simulation state.

If you want to generate another view later, save the simulation state (`capture="state"`) for the parts of the scene that affect that view. A cube trajectory is enough to recover the cube’s world position. To render the grasp from a wrist camera, you also need the moving arm, fingers, camera calibration and anything that might occlude the cube. Save the original images too if you need to preserve exactly what reached the policy.

## Name signals in a recording

When you add a second robot, a joint can move to a different column in the recording. Give each signal a stable name so you can reuse the same plot across runs. Save the column and component index with each episode.

For example, use `robots.rizon.hand.joints.left_1.position` to compare two traces. Append `.target` for the requested angle or `.measured` for the angle the finger reached.

**Choose a prefix.** Start with the instance in the scene and follow its mounted parts. For example, `robots.rizon.hand` names the hand. If you mount two identical hands, give them separate names such as `left_hand` and `right_hand`.

Append the kind of item, its local ID, the quantity and the role. These examples all start with `robots.rizon.hand.`

| Signal | Append to the hand prefix |
| --- | --- |
| Finger angle | `joints.left_1.position.measured` |
| Setpoint | `joints.left_1.position.target` |
| Joint speed | `joints.left_1.velocity.measured` |
| Link pose | `links.hand_base.pose.measured` |
| Fingertip pose | `frames.left_tip.pose.measured` |
| Motor torque | `actuators.left_1.torque.target` |

Use the same rule for a sensor on the arm, such as `robots.rizon.sensors.wrist.force.measured`. An object can have its own pose, such as `entities.cube.pose.measured`.

**Keep the IDs stable.** Names are case-sensitive. Use dots between segments and keep spaces and slashes out of each segment. A prefix ending in `.left_1` skips `.left_10`. Give a simulator ID such as `hand/left_1` the local name `left_1` under `hand`. Save the original ID and order with the episode.

**Match the command to the quantity.** Use `position.target` only when the controller sets a position. A torque command belongs under `torque.target`. Bind each vector in its own order. YAM has eight joint positions and seven controls. A single gripper command does not give you two independent finger targets.

**Read a pair of traces.** Try this with [Vuer Lab from the main branch](https://github.com/fortyfive-labs/vuer-env/tree/main/packages/vuer-lab#read-a-recorded-joint-by-name). Here the first joint in the measured positions is the second joint in the commands.

```python
import numpy as np
from vuer_lab.signals import joint_signals, read_signals, recording_signals

hand = "robots.rizon.hand"
q = "/robots/rizon/hand/joints"
u = "/robots/rizon/hand/ctrl"
columns = {
    q: np.array([[0.10, 0.20], [0.32, 0.24]]),
    u: np.array([[0.25, 0.40], [0.25, 0.40]]),
}
signals = recording_signals(
    columns,
    joint_signals(hand, q, ["left_1", "right_1"], role="measured", unit="rad"),
    joint_signals(hand, u, ["right_1", "left_1"], role="target", unit="rad"),
)
prefix = hand + ".joints.left_1.position"
pair = read_signals(columns, signals, prefix)
print(pair[prefix + ".target"][0, 0], pair[prefix + ".measured"][1, 0])
```

You should see `0.4 0.32`. The first command requested 0.40 rad. At the next sample, the joint had reached 0.32 rad. Each array has one row per sample and one column per component.

**Check the recording before a long run.** Pass each group separately to `recording_signals`. It checks that every numeric component has exactly one binding, with a name, width and units. Reopen a short trial and compare the traces with the source at the same timestamps. A width check alone cannot catch two joints in the wrong order.

**Save and reopen the recording.** With the composition preview, pass the same bindings to `Recorder`. Run this in a fresh directory.

```python
from vuer_lab import Recorder, Recording

writer = Recorder(metadata={"signals": signals})
for i, t in enumerate([0.00, 0.02]):
    writer.add({q: columns[q][i], u: columns[u][i]}, time=t)
writer.save("finger-trial")

trial = Recording.open("finger-trial")
saved = recording_signals(trial.columns, trial.metadata["signals"])
loaded = read_signals(trial.columns, saved, prefix)
for name, values in pair.items():
    np.testing.assert_array_equal(loaded[name], values)
```

The dotted names live in `composition.yaml` under `metadata.signals`. Each entry identifies a column in `episode.parquet`, its width and, for one component, its zero-based index. The original column names stay intact for replay. When reading an older recording, leave a signal unbound if you cannot recover the order.

**Save a link pose.** Omit `index` to read the whole vector. Store its reference frame, units and component order. The Rizon bench records the hand base relative to the world. Its first three values are meters and the last four form a unit quaternion.

```yaml
metadata:
  signals:
    robots.rizon.hand.links.hand_base.pose.measured:
      column: /robots/rizon/hand/pose
      width: 7
      frame: world
      components: [x, y, z, qx, qy, qz, qw]
      units: [m, m, m, "1", "1", "1", "1"]
```

## Replay one entity, robot or joint

Start with the `trial` recorded above. Each selection keeps the original timestamps. The keys refer to names in the recording, so you can change the order of the entities in a new analysis without counting columns.

```python
from pathlib import Path
from vuer_lab import Recording
from vuer_lab.examples import yam

demo = Recording.open("trial")
cube = demo.select(entity="cube")
arm = demo.select(robot="yam")
joint = demo.select(joint="yam/joint2")
state = demo.select(entity="cube", joint="yam/joint2")

for sim in yam.replay_state(Path("yam"), state):
    cube_xyz = sim.data.body("cube").xpos.copy()
print(cube_xyz)
```

The last selection combines the cube’s pose and velocity with the second joint’s position and velocity. Joint selection uses the saved joint order. If an older trial lacks that metadata, record a fresh trial with the preview.

The example restores those measurements at each timestamp and runs forward kinematics. The other joints stay at their reset values. This lets you derive the cube’s position without running a policy or stepping physics. Keep the full trial if you also want to re-simulate the commands. The selected state omits the control channels.

To save and verify both recordings, choose a fresh output directory such as `derived`.

```sh
python examples/policy-sources/select_state.py yam trial derived
```

The example checks all 366 frames against the original trial. Open `derived/state` to replay the selected channels or `derived/observations` to read the new `/observations/cube_xyz` samples. To compare them in DreamLake Dash, append `--dash-prefix namespace/project/path/run` to the command, substituting a fresh path you own. The script creates separate `state` and `observations` runs under that path.

## Open the motion outside Python

```sh
python examples/mcap/export_yam.py trial episode.mcap --replay yam
```

This writes measured arm and cube states to four numeric MCAP topics, reads them back and restores them in MuJoCo. Use `--include-controls` when the recipient also needs permissioned access to the original commands. Camera images and wrist targets would need to be recorded separately.

**Keep the same names in MCAP and Dash.** The numeric exporter keeps the original column paths as MCAP topics. One topic such as `/robots/rizon/hand/joints` carries several angles. The dotted name selects one of them. Replacing each slash with a dot would lose the joint ID and the quantity.

For a Vuer Lab numeric MCAP exported from a recording that has `metadata.signals`, use the [standalone checker](https://github.com/fortyfive-labs/vuer-env/blob/main/packages/vuer-lab/src/vuer_lab/check_signals.py) from the source checkout. Install `pyyaml` and `mcap` for these two formats. This writes a new file with just the bindings for the exported topics.

```sh
python -m vuer_lab.check_signals trial/composition.yaml \
    --mcap episode.mcap --out episode.signals.json
```

Open the MCAP with `read_mcap`. Pass its columns and the JSON file’s `metadata.signals` to `read_signals`. The checker verifies the topic list and declared widths. Compare the samples and timestamps after loading.

For a Dash chart, a track named `robots` and a field named `rizon.hand.joints.left_1.position.measured` give you the same chart key, `robots.rizon.hand.joints.left_1.position.measured`. Slashes still separate parts of the run path. [Dash chart fields](https://docs.dreamlake.ai/ml-dash/reference/native-charts/)

## Check the policy before running it

The built-in YAM example issues seven targets at 50 Hz. A policy expecting eight targets at 25 Hz needs a different interface, even if the robot is also called YAM. The servo can still run at 50 Hz while a policy issues a new command every other tick.

If you have a policy package and a provider declaration, compare them before loading any code. Here is a minimal pair of files you can try in a fresh directory.

```sh
cat > manifest.json <<'JSON'
{
  "format": "policy-package/1",
  "requires": {
    "interface": "pick-place/1",
    "action": {"width": 7, "mode": "absolute_position"},
    "runner": {"action_hz": 50}
  }
}
JSON
cat > provider.json <<'JSON'
{
  "interface": "pick-place/1",
  "action": {"width": 7, "mode": "absolute_position"},
  "runner": {"action_hz": 50}
}
JSON
vuer-lab check manifest.json provider.json
```

You should see `Compatible declared interfaces`. Change the provider’s `action_hz` to 25 and run the check again. It exits with an error identifying `runner.action_hz`. The CLI compares only the declared requirements. Include the joint order, units, observation layout and calibration requirements to check them too. A passing result says nothing about the quality of the policy or whether the physical camera matches its calibration.

## Model a sensor offset and delivery delay

When you collect observations from a synchronous `vuer-env` environment with a sensor called `head`, you can model a one-centimetre measurement offset and a 40 ms delivery delay together.

```python
from vuer_env.perturb import Perturb
from vuer_lab import Offset, Sensor

head = Sensor(
    "head",
    offset=Offset(position=(0.01, 0, 0), quaternion=(0, 0, 0, 1)),
    delay_s=0.04,
)
env = Perturb(env, [head.perturbation()])
```

`head.offset.position` is in metres. `head.offset.quaternion` is a unit quaternion in `(x, y, z, w)` order. The spatial offset affects point clouds and the rotation applies to IMU readings. RGB and depth images retain their original pixels.

`head.delay_s` delays the measurement and its timestamp together. At 50 Hz, the policy receives data from two samples earlier once the buffer fills. During startup it receives the oldest available sample. To shift only the timestamp, see [sensor clock offsets](guide-perturbations.md).

## Which simulation recorded this episode?

Keep `composition.yaml` with `episode.parquet`. The YAM example checks the bundle snapshot, inputs, MuJoCo version, quaternion convention and task before replay. It also records the seed and planner name. You can iterate over `saved.actions("/robots/yam/ctrl")` for the targets and durations. Each of the 365 commands specifies seven absolute targets for 20 ms. A controller expecting seven deltas would accept the same shape and move the arm differently.

When publishing a dataset, copy the resolved entry pins and hashes into the source metadata along with the simulator build, task and policy revisions, reset state or seed, joint order, units and control convention. Record a checkpoint digest for learned policies. This is a recommended publishing convention. The preview does not automatically populate all these fields.

If two sources used different builds, keep their versions separate and associate each episode with its source. Preserve the original when you try a different scene and record the new run with a link back to the episode. Keep the trajectories in a dataset where you can browse them. A small reference trajectory can travel with a bundle when a standalone example needs it.
