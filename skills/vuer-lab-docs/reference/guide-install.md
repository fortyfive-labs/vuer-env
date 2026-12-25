# Install vuer-env

Get access to the private `robot-infra` checkout. Install [uv](https://docs.astral.sh/uv/getting-started/installation/).
Open a terminal at the checkout root. Run all commands from this directory.
The core and engine plugins are currently available from the workspace.

Choose one path:

- To run a local simulation, go to [Run a local simulation](#run-a-local-simulation).
- To connect to a remote server, go to [Install the remote client only](#install-the-remote-client-only).

## Run a local simulation

1. Install the workspace. It includes the MuJoCo plugin.

   ```sh
   uv sync --locked
   ```

2. Save this code as `first_step.py` at the checkout root.

   ```python
   import vuer_env

   with vuer_env.make("vuer/slider-mujoco-v0") as env:
       env.reset(seed=0)
       _, _, _, _, info = env.step({"axis": [0.1]})
       print(f"Physics steps: {info['physics_steps']}")
   ```

3. Run the script.

   ```sh
   uv run --no-sync python first_step.py
   ```

The expected output is `Physics steps: 2`. One action advances the model by
two physics steps. The example runs on a CPU and needs no robot assets.

For the Astribot S1 example, see [Run a first simulation](examples-first-simulation.md).
See [Simulator engines](simulation.md#simulator-engines) for the engine integrations.

## Install the remote client only

Use this setup if a robot or simulator server already runs on another machine.
The separate `.venv-client` directory keeps the workspace install intact.

1. Install the core package in the client environment.

   ```sh
   UV_PROJECT_ENVIRONMENT=.venv-client uv sync --locked --no-dev --package vuer-env
   ```

2. Check the import from that environment.

   ```sh
   UV_PROJECT_ENVIRONMENT=.venv-client uv run --no-sync --package vuer-env python -c "import vuer_env; print('vuer-env ready')"
   ```

The output is `vuer-env ready`. This environment contains the client and its
dependencies. It has no simulator or `rigs` package.

[Connect over WebSocket](simulation-remote.md)
