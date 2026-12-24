# Environment contract

An `Env` exposes `spec`, `action_space`, `observation_space`, `reset()`, `step()`, and `close()`. `AsyncEnv` provides the same operations with awaitable lifecycle methods. The spaces describe which values the policy can send and which values to expect back.

```python
from vuer_env import make

with make("example/counter-v0") as env:
    obs, info = env.reset(seed=100)
    action = env.action_space.sample()
    obs, reward, terminated, truncated, info = env.step(action)
```

`terminated` indicates a terminal task state. `truncated` indicates an external episode limit, such as a time horizon. Call `reset()` to begin a new episode after either condition.

A local provider owns its environment resources. `close()` releases them. On a remote connection, it also closes the transport.

For multiple robots, see [Coordinate robots in one simulation](robot-clocks.md) to choose when each controller acts and which process advances the world.

## Camera depth modes

Set each camera's `depth_mode` to `axial_z` (the default) for optical-axis depth
or `ray_range` for distance along each calibrated ray. Supply input in metres.
The provider must label its source convention and decode any hardware-specific
invalid values into the validity mask.

```python
from vuer_env.sensors import SensorSuite

suite = SensorSuite((camera,))
depth_m, valid = suite.depth(
    camera.name, ranges_m, source="ray_range", valid=sensor_mask, ray_z=ray_z
)
```

For conversion, `ray_z` is the forward component of each unit ray in the optical
frame, computed with the camera's lens calibration. It has the same height and
width as the depth raster. A range of 4 m along a ray with forward component
0.5 corresponds to 2 m of axial depth. Non-forward rays cannot be converted.
When the two modes match, omit `ray_z`.

The returned float32 array and boolean mask are owned by the caller.
Invalid pixels have value zero and a false mask. Save the output mode, calibration
and mask with the measurements so loaders can reproduce the observation.
