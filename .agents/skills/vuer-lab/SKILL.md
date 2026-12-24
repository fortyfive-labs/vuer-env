---
name: vuer-lab
description: Train or evaluate Vuer Lab policies in registered simulators, including single-episode checkpoint rollouts and DreamLake bundle-backed tasks.
---

# Vuer Lab

Start with the Vuer Env checkout and read `packages/vuer-lab/README.md` and
`packages/vuer-lab/examples/rollout.py`. Install the checkout's `vuer-env` and
`vuer-lab` packages plus the simulator provider in the same Python environment.
A released wheel might predate the native rollout API.

- For one episode, use the Python example. Set `num_envs=1` and
  `auto_reset=False` in `load_env_cfg`. Open it with `vuer_lab.envs.RolloutEnv`,
  then use `VecEnv` and `PolicyRunner` from `vuer_lab.rl`. Step the native
  simulator and keep `terminated`, `truncated`, and the caller's step budget
  separate. Pick `device="cpu"` for a CPU smoke test.
- For a bundle, install its provider wheel and call `register_bundle` in
  the same process. Use the returned simulator ID, which may differ from the
  bundle reference. Use a Vuer Lab checkpoint with matching spaces.
- For fixed-step playback that can span episodes, use `vuer-lab play`.
  The README covers training a smoke-test checkpoint if one is unavailable.

Verify with a real simulator rollout when available. Report the checkpoint,
seed, step count, and stop reason. Treat episode return and task success as
separate measures.
