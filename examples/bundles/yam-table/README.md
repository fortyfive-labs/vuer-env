# A Python backend for YAM Lift

This example packages the registration code. The YAM model remains in its pinned DreamLake asset checkout. Use a clean host environment with Vuer Env 0.1.4 and vuer-yam-lift 0.2.0 installed. Review entry points before installation since the registry loads installed providers on first lookup.

```sh
dl bundle pull 'fortyfive/yam-cube-lift@2#lift:vuer-env' -o ./lift-v2
uv pip install .
python scripts/smoke.py ./lift-v2
```

The wheel maps the source directory src/example_yam_table/backends to example_yam_table.backends so two bundles can have backends/mujoco.py without shadowing one another. Only the installed package registers example/yam-table-v0. The smoke test runs the existing native task. It does not publish a new DreamLake release or change the native success rule.

For the illustrative bundle `example/yam-table`, check the layout with
`python3.11 scripts/check_layout.py . example`. The same checker accepts an
asset-only directory with a named `bundles.json` and no Python project.
It checks source names only. Verify the namespace owner and locked wheel
digest separately before installation. The checkout and the wheel are
independent inputs to this smoke test.
