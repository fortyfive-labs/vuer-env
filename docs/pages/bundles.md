# Bundle (default)

We should explicitly support **both asset-only bundles and Python-enabled bundles**.

## Asset-only bundle

```text
folded-towels/
├── bundles.json
├── assets/
├── states/
└── scripts/
```

No `pyproject.toml` required.


A bundle is asset-only by default. Add a Python package when the bundle supplies importable runtime code, such as a simulator backend or a task factory. See [Python package bundles](python-bundles.md).
