"""An unrelated project must be rejected before Godot or output mutation."""

from pathlib import Path
import os
import subprocess
import sys
import tempfile
import unittest
from test_cli import ROOT
from fixture_inputs import creator_inputs


class CreatorProfileTests(unittest.TestCase):
    def test_mismatched_project_preserves_source_and_existing_or_new_output(self):
        with tempfile.TemporaryDirectory() as temporary:
            base = Path(temporary)
            source, inputs = creator_inputs(base)
            environment = dict(os.environ, ANYTHING_TO_GODOT_VALIDATION_ROOT=str(inputs))
            existing = base / "existing"
            existing.mkdir()
            (existing / "manual.txt").write_text("Keep my work", encoding="utf-8")
            for output in [base / "new", existing]:
                result = subprocess.run([sys.executable, str(ROOT / "scripts/prepare_creator_airplane.py"),
                                         "--project", str(source), "--inspection", str(base / "absent"),
                                         "--output", str(output), "--godot", str(base / "not-an-engine")],
                                        env=environment, capture_output=True, text=True, encoding="utf-8", timeout=10)
                self.assertEqual(result.returncode, 2)
                self.assertIn("source mismatch", result.stderr)
            self.assertFalse((base / "new").exists())
            self.assertEqual((existing / "manual.txt").read_text(encoding="utf-8"), "Keep my work")
            self.assertEqual((source / "package.json").read_text(encoding="utf-8"), "{}")
