# Examples

Run these tutorials with the Astribot S1 MuJoCo environment. Each tutorial has a complete Sync script and a complete Async script. Run `uv sync --locked` in the repository before running the scripts.

| Tutorial | Result |
| --- | --- |
| [Run a first simulation](examples-first-simulation.md) | Open an environment, reset it, and advance the simulation. |
| [Control a robot joint](examples-joint-control.md) | Hold the start pose, send a goal, and follow a timed trajectory. |
| [Run a controller at a fixed rate](examples-fixed-rate-control.md) | Run a 30 Hz loop over 250 Hz physics and verify the tick count. |

The tutorials use the simulation backend. Cameras are off so the scripts can run without a graphics context.

The tutorial structure follows the progression in [Hello, Genesis World](https://genesis-world.readthedocs.io/en/latest/user_guide/getting_started/hello_genesis.html) and [Control your robot](https://genesis-world.readthedocs.io/en/latest/user_guide/getting_started/control_your_robot.html).

See the [Astribot S1 design memo](https://dreamlake.ai/fortyfive/memos/6aff96480449308f442caa18) for the remaining design exercises.
