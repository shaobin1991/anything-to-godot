"""External inputs are explicit and cannot escape their configured root."""

import os
from pathlib import Path
import sys
import tempfile
import unittest
from unittest.mock import patch
from test_cli import ROOT

sys.path.insert(0, str(ROOT / "src"))
from anything_to_godot.validation_inputs import validation_path


class ValidationInputTests(unittest.TestCase):
    def test_missing_configuration_fails_without_creating_inputs(self):
        with patch.dict(os.environ, {}, clear=True):
            with self.assertRaisesRegex(ValueError, "ANYTHING_TO_GODOT_VALIDATION_ROOT"):
                validation_path("samples/project")

    def test_existing_input_is_resolved_and_parent_escape_is_rejected(self):
        with tempfile.TemporaryDirectory() as temporary:
            base = Path(temporary)
            root = base / "validation"
            root.mkdir()
            (root / "manifest.json").write_text("{}")
            (base / "outside.json").write_text("{}")
            with patch.dict(os.environ, {"ANYTHING_TO_GODOT_VALIDATION_ROOT": str(root)}):
                self.assertEqual(validation_path("manifest.json"), (root / "manifest.json").resolve())
                for value in ["../outside.json", str(base / "outside.json")]:
                    with self.assertRaisesRegex(ValueError, "escapes"):
                        validation_path(value)
                with self.assertRaises(FileNotFoundError):
                    validation_path("missing.json")

    def test_file_cannot_be_used_as_the_input_root(self):
        with tempfile.TemporaryDirectory() as temporary:
            file = Path(temporary) / "file"
            file.touch()
            with patch.dict(os.environ, {"ANYTHING_TO_GODOT_VALIDATION_ROOT": str(file)}):
                with self.assertRaisesRegex(ValueError, "directory"):
                    validation_path("anything")
