# Run one Vuer Lab episode

Install Vuer Env, Vuer Lab, and the simulator provider in the same Python environment. Use the checkout's Vuer Lab package for the API documented here.

```sh
uv pip install . ./packages/vuer-lab
python packages/vuer-lab/examples/rollout.py <simulator-id> <checkpoint>
```

The [rollout script](https://github.com/fortyfive-labs/vuer-env/blob/main/packages/vuer-lab/examples/rollout.py) loads a Vuer Lab checkpoint with matching observation and action spaces. The task registry configures one simulator with manual reset, and `RolloutEnv` opens it. `VecEnv` adapts it for `PolicyRunner`, which loads the checkpoint and exposes an inference callable. The rollout steps the native simulator and reports termination, simulator truncation, and the caller's step budget separately.

## Run a DreamLake bundle

Install the provider wheel from the downloaded bundle. Register the bundle and run inference in the same process. The example below assumes a local Cartpole bundle and a checkpoint trained against it.

```python
from pathlib import Path
from runpy import run_path

from vuer_lab.bundles import register_bundle

task_id, _ = register_bundle(Path("./cartpole"), "balance")
rollout = run_path("packages/vuer-lab/examples/rollout.py")["rollout"]
print(rollout(task_id, "path/to/policy.pt", seed=7, device="cpu"))
```

## YAM Cube Lift operator view

**Proposed for teleoperation.** A color-changing box tells the operator how high to lift the cube and when the hold is complete. The operator sees it on a separate video stream. The robot cameras, policy and demonstration recorder receive clean data.

The [current YAM task](https://github.com/fortyfive-labs/vuer-yam-lift/blob/f5bf746/src/vuer_yam_lift/task.py#L199-L219) reports success when the cube center is less than 5 cm from a 3D goal in `fortyfive/yam-cube-lift@2#lift`. The proposed check measures vertical lift and hold time. Both thresholds are tunable.

**Read the target box.** Mark a height 15 cm above the cube's starting center. If the center starts 3 cm above the table, the mark is at 18 cm. The box's width and depth only help you see it. Moving sideways has no effect on this check.

| Operator view | What it means |
| --- | --- |
| Blue · Lift | The center is below the mark and the hold has yet to qualify. The timer is at zero. |
| Amber · Hold | The center reached the mark. Keep it there or higher for 0.25 seconds of simulated time. |
| Green · Confirmed | The hold succeeded. The box stays green for the rest of this attempt. |

Start timing at the first qualifying sample. At 50 Hz, 12 complete intervals give 0.24 seconds. The 13th gives 0.26 seconds and confirms the hold. Use simulation timestamps even if the video skips frames. A drop before confirmation resets the timer and turns the box blue. A drop after confirmation leaves it green. On episode reset or cube respawn, start a new attempt with a fresh height measurement and a cleared timer.

**Keep the guide out of training data.** Capture robot RGB and depth first. Draw the box on a separate copy for the operator after rendering. Keep it out of the scene so it cannot tint pixels, cast a shadow or change depth. Feed the policy and recorder directly from the clean sensor buffers.

The private evaluator sends the guide state only to the operator display. Keep scores and confirmation times private. Exclude all three from policy observations, rewards, `info` and demonstrations. Confirmation must leave public termination flags and episode length unchanged.

**Verify the separation.** Replay identical actions with the guide on and off from the same reset state. Compare RGB and depth byte for byte, policy inputs, recorded demonstrations and the public step sequence. Only the operator display should change.
