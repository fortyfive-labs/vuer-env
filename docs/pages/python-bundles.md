# Python package bundles

## Python-enabled bundle

```text
yam-table/
├── bundles.json
├── pyproject.toml
├── src/
│   └── fortyfive_yam_table/
│       ├── __init__.py
│       ├── backends/
│       ├── robots/
│       └── tasks/
├── assets/
├── scripts/
└── tests/
```

- `scripts/` contains developer utilities at the repository root.
- `src/` contains importable runtime code.
- `assets/` contains models, textures and scene definitions.

**Naming convention:** For `fortyfive/yam-table`, require the Python distribution name `fortyfive-yam-table` and import name `fortyfive_yam_table`. Also verify package ownership and artifact hashes before loading code.

This is the proposed publishing convention for new Python bundles. Validate the normalized distribution name against the locked publisher and release. Reject collisions before installation. **[Python name normalization](https://packaging.python.org/en/latest/specifications/name-normalization/) · [Secure installs](https://pip.pypa.io/en/stable/topics/secure-installs/)**

For example, the registration hook in `src/fortyfive_yam_table/backends/mujoco.py` is exposed by the root `pyproject.toml`.

```toml
[project.entry-points."vuer_env.envs"]
fortyfive_yam_table = "fortyfive_yam_table.backends.mujoco:register_tasks"
```

Keep one-off commands such as `scripts/validate_assets.py` outside the import package. A worker can load the installed backend without running those scripts.

See [Register a provider](providers.md) and [Develop a Python bundle](https://docs.dreamlake.ai/bundles/develop).
