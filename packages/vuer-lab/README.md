# vuer-lab

Train and evaluate policies against a local `vuer-env` provider or a remote
environment service. Training parameters and sweeps use `params-proto`.

From the repository root, install both packages in a Python environment.

```sh
uv pip install . ./packages/vuer-lab
```

Supply a registered local environment ID or a WebSocket URL in `run.json`.
Local training can run several independent environments in one process. A
remote URL identifies one simulation environment. Set `VUER_ENV_TOKEN` on the
machine running `vuer-lab` to authenticate that connection.

```json
{
  "target": "wss://simulation.example.com/env",
  "seed": 7,
  "num_envs": 1,
  "learning_rate": 0.0003,
  "output": "runs/baseline"
}
```

```sh
vuer-lab envs
vuer-lab train run.json
vuer-lab play runs/baseline/policy.pt --steps 1000
```

To sweep, write axes such as `{"seed": [0, 1], "learning_rate": [0.0003, 0.001]}`
to `axes.json`. Each configuration gets its own output directory.

```sh
vuer-lab sweep run.json axes.json > plan.jsonl
vuer-lab sweep run.json axes.json --run
```

The runner includes a native PPO algorithm and accepts an alternate on-policy optimizer. Environments can expose Box or Discrete actions, or
dictionaries of continuous Box actions. Observations are flattened before being
passed to the policy. Runs save the resolved parameters and trained policy locally.

## Building tasks

`vuer_lab.envs.ManagerBasedRLEnv` assembles named observation, action, reward,
termination, reset, and command terms around a scene factory. The factory
receives a `vuer_lab.scene.SceneCfg` with the model path, physics step,
decimation, episode horizon, and backend-specific settings. Bundle publishers
can declare these settings in a static physics entry. The consuming provider
reads that entry and passes it to the factory when constructing a task.

The CLI can register a task from a materialized bundle. Install the provider
wheel in the same Python environment as Vuer Lab, then pass the local bundle
path when listing environments, training, or playing a policy.

```sh
dl bundle pull 'fortyfive/cartpole-balance@2#balance' -o ./cartpole
uv pip install ./cartpole/wheels/*.whl
vuer-lab --bundle ./cartpole envs
vuer-lab --bundle ./cartpole train run.json
```

In this mode, `run.json` can omit `target` and the runner records the pinned
bundle reference automatically.

## DreamLake Dash

Install logging support from the repository root.

```sh
uv pip install . './packages/vuer-lab[dash]'
dl login
```

Set `dash_prefix` in the training JSON to a fresh
`namespace/project/run-name` path. Set `dash_root` to a local directory to
exercise the same recorder without contacting the service. Sweeps append
`run-NNNN` to each run's prefix.

Dash records resolved training parameters, environment-step curves for PPO
updates, rollout returns, and throughput, plus the policy checkpoint and a
per-run dashboard. Set `eval_steps` to record a separate fixed-budget evaluation
of the saved policy. The simulator uses `VUER_ENV_TOKEN` at connection time.
For a bundle-backed run, include the pinned `bundle_ref` and the resolved
`scene_config` in the training JSON to preserve its simulation provenance.
