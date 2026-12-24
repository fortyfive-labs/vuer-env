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

## Depth cameras

[Choose a depth measurement and encoding](depth-camera.md) for live observations, recording and replay.
