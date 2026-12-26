# Local Python

Pass a registered environment ID to `vuer_env.make`. The registry
loads the function that creates the environment. The engine and policy
run in the same Python process.

## Run the MuJoCo reference environment

Follow [Install vuer-env](guide-install.md#run-a-local-simulation) to install the
workspace and run the slider example. The workspace includes `vuer-mujoco`
by default. The plugin registers `vuer/slider-mujoco-v0`.

For the Astribot S1 example, see [Run a first simulation](examples-first-simulation.md).
To export rollout logs and frames, see `examples/sim_unroll.py`.
See [simulator plugins](guide-codebase.md#simulator-plugins) for the package boundary.
