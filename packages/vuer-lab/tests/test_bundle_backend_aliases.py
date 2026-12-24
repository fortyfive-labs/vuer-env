"""A checkout selection takes priority over a backend default."""

import json
import os
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from vuer_lab.bundles import register_bundle


class BundleBackends(unittest.TestCase):
    def setUp(self):
        directory = tempfile.TemporaryDirectory()
        self.addCleanup(directory.cleanup)
        self.root = Path(directory.name)
        entries = {
            "lift": {
                "kind": "task",
                "backends": {"a": "#a", "b": "#b"},
                "defaultBackend": "a",
            }
        }
        for name in ("a", "b"):
            entries[name] = {"kind": "backend", "path": f"{name}.py"}
            (self.root / f"{name}.py").write_text(f'def register_tasks(): return "{name}"\n')
        (self.root / "bundles.json").write_text(json.dumps({"entries": entries}))

    def test_aliases_override_manifest_default(self):
        with patch.dict(os.environ, {}, clear=True):
            self.assertEqual(register_bundle(self.root), ("a", ""))
            os.environ.update(VUER_ENV_BACKEND="", DL_ENV_BACKEND="b")
            self.assertEqual(register_bundle(self.root), ("b", ""))
            os.environ.update(VUER_ENV_BACKEND="a")
            self.assertEqual(register_bundle(self.root), ("a", ""))
            os.environ.update(VUER_ENV_BACKEND="missing")
            with self.assertRaisesRegex(ValueError, "Unknown backend"):
                register_bundle(self.root)

    def test_index_selection_wins(self):
        index = self.root / ".dreamlake" / "bundle-index.json"
        index.parent.mkdir()
        ref = "example/task@1#lift"
        with patch.dict(os.environ, {"VUER_ENV_BACKEND": "a"}):
            for selection in ("b", {"name": "b"}):
                index.write_text(json.dumps({"entry": "lift", "backend": selection, "ref": ref}))
                self.assertEqual(register_bundle(self.root), ("b", ref))
