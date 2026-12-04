# Vuer Env

Vuer Env gives a policy one Python interface for simulation and robot runtimes. Install a provider for the environment you want to run locally, or connect to a service that already has one.

## Install

```sh
python -m pip install 'vuer-env @ git+https://github.com/fortyfive-labs/vuer-env.git@feat/vuer-lab'
```

This version documents the development branch. Use the version menu to read the guides for a published Vuer Env release.

- [Environment contract](environment.md) covers the policy loop.
- [Run locally or remotely](simulation.md) shows how to open an environment.
- [Register a provider](providers.md) explains how simulator and robot packages plug in.
