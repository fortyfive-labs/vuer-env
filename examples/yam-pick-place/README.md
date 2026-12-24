# Teach YAM to place a cube in a tray

Use recorded demonstrations to teach a policy the motion. Then replay a trial
with an obstacle to see where that motion breaks down.

This standalone example does not use Vuer Lab. It requires Python 3.11+, the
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

To run the physics test from the repository root, set `VUER_YAM_BUNDLE` to the
absolute path of the pulled `yam` directory and run
`python -m pytest examples/yam-pick-place`.
