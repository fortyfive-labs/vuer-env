# vuer-env

`vuer-env` (import `vuer_env`) provides a common Python environment API for
simulators and real robots. It includes synchronous and asynchronous interfaces,
spaces, wrappers, a registry, vector environments, streaming, and a remote client.

Robot and simulator packages register their environments through the entry-point
groups `vuer_env.envs` and `vuer_env.vec_envs`. The
`vuer_env.sensors` module provides typed camera intrinsics, optical poses,
vignettes, and named sensor suites.

Install the integration layer in your Python environment:

```sh
python -m pip install .
```

For local simulation, also install the environment provider for your simulator
and model. The provider registers an environment ID, which you pass to
`vuer_env.make(env_id)`. Applications can use the same reset, step, and close
interface when a provider implements the same environment contract.
