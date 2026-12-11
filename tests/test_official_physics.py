"""Preparation preserves pinned source; trace checks reject misleading comparisons."""

import json
import os
from pathlib import Path
import sys
import tempfile
import unittest
from unittest.mock import patch

from test_cli import ROOT
from fixture_inputs import physics_inputs

sys.path.insert(0, str(ROOT / "scripts"))
from prepare_official_physics import prepare
from compare_physics_traces import compare


class OfficialPhysicsTests(unittest.TestCase):
    def test_prepared_scene_is_reproducible_and_never_overwrites(self):
        with tempfile.TemporaryDirectory() as directory:
            inputs, profile = physics_inputs(Path(directory))
            environment = patch.dict(os.environ, ANYTHING_TO_GODOT_VALIDATION_ROOT=str(inputs))
            environment.start()
            self.addCleanup(environment.stop)
            first, second = Path(directory) / "first", Path(directory) / "second"
            report = prepare(first)
            self.assertEqual(report, prepare(second))
            self.assertEqual(report["verification"], "not_run")
            self.assertTrue(report["differences"])
            self.assertEqual(report["target_files"], json.loads((first / "migration-report.json").read_text())["target_files"])
            for name in report["target_files"]:
                self.assertEqual((first / name).read_bytes(), (second / name).read_bytes())
            self.assertEqual((first / "Images/fixture.txt").read_bytes(), (profile / "source/Images/fixture.txt").read_bytes())
            with self.assertRaises(ValueError):
                prepare(first)
            (profile / "source/Fixture.cpp").write_text("changed input", encoding="utf-8")
            with self.assertRaisesRegex(ValueError, "Pinned source mismatch"):
                prepare(Path(directory) / "changed")
            self.assertFalse((Path(directory) / "changed").exists())

    def test_trace_comparison_detects_contact_error_and_rejects_unaligned_data(self):
        source = [{"frame": i, "x": 0, "y": i, "vx": 0, "vy": 1} for i in range(3)]
        target = [dict(frame) for frame in source]
        self.assertEqual(compare(source, target, 0, 0)["mismatches"], [])
        target[1]["y"] += 0.6
        result = compare(source, target, 0.5, 2)
        self.assertEqual([error["frame"] for error in result["mismatches"]], [1])
        with self.assertRaises(ValueError):
            compare(source, target[:-1], 0.5, 2)
        target[2]["frame"] = 4
        with self.assertRaises(ValueError):
            compare(source, target, 0.5, 2)
        with self.assertRaises(ValueError):
            compare(source, source, float("nan"), 2)


if __name__ == "__main__":
    unittest.main()
