# Vuer Env

Vuer Env gives a policy one Python interface for simulation and robot runtimes. Install a provider for the environment you want to run locally, or connect to a service that already has one.

## Install

```sh
python -m pip install 'vuer-env @ git+https://github.com/fortyfive-labs/vuer-env.git@v0.1.3'
```

Use the version menu to switch between the published Python release and the documentation for the development branch.

- [Environment contract](environment.md) covers the policy loop.
- [Run locally or remotely](simulation.md) shows how to open an environment.
- [Register a provider](providers.md) explains how simulator and robot packages plug in.
