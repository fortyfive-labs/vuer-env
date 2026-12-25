{/* Hand-written page. Keep it in sync with CONTRIBUTING.md. */}

# Tests and CI

CI runs only cheap checks on every PR and push: `ruff check .`, `ruff format --check`
on the changed `.py` files, and `pytest -m "not sim"` (workflow `Checks`). The studio
checks (typecheck, vitest, build) run only when `studio/` changes (workflow `Studio`).
Docs-only changes skip CI.

The MuJoCo sim and rendering tests carry the `sim` marker; `tests/conftest.py` adds it
automatically to tests that import `mujoco` or `rigs.sim*`, use a fixture from such a
file, or are parametrized with a `-mujoco-` env id. GPU tests (Warp, Newton, Isaac,
CUDA) carry `gpu` and skip without a GPU. CI does not run `sim` or `gpu` by default.
Run them locally before review:

```sh
scripts/test-local.sh          # ruff, pytest (not sim + sim), studio checks; prints a summary
scripts/test-local.sh --no-studio
```

Paste the summary line into the PR template. To run `pytest -m "sim and not gpu"` in CI
(needs EGL), add the `run-sim` label to the PR or start the `Sim` workflow by hand.

## Docs browser check Chromium production build on Nov 24, 2026.

The browser check covers navigation between tabs, Sync and Async selection, the Visualization section, and the two side panels. It verifies mouse and keyboard input and checks that the sidebar width and TOC state persist after navigation.

## Packages

The repo holds two distributions in one uv workspace. `vuer-env` (import `vuer_env`,
in `packages/vuer-env/src/vuer_env`) is the generic env API. `rigs` (import `rigs`,
in `packages/rigs/src/rigs`, the workspace root) holds the robot integrations: the Astribot S1, the
sim backends, the servers, navigation, calibration and the CLI. `rigs` depends on
`vuer-env`. `vuer_env` must not import `rigs`: `tests/test_package_boundary.py`
scans its sources in CI. Put robot- or sim-specific code in `rigs`, and register it
with `vuer_env` through the `vuer_env.envs` / `vuer_env.vec_envs` entry points.

Three CI checks guard the split:

- `tests/test_package_boundary.py`: `vuer_env` never imports `rigs` (an AST scan).
- `scripts/check_dists.py`: each distribution builds as a wheel, installs in a clean
  venv and imports on its own (`vuer-env` without `rigs`; `rigs` with its package
  data, entry points and commands).
- `tests/test_cli_aliases.py`: the commands `rigs`, `robot-viewer`, `robot-env`,
  `robot-env-server` and `rigs-convert` stay installed, and the command line of
  the real dashboard scripts (`run-ros.sh`) still parses.

A branch from before the split can add files under the old path `src/vuer_env`.
After you merge it, run `python scripts/split_packages.py` to move them.
