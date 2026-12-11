"""Preparation preserves input projects; preflight rejects incomplete or fake pixels."""
import importlib.util
import json
from pathlib import Path
import sys
import tempfile
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
from prepare_player_capture import prepare, manifest
from check_player_capture import inspect


class PreparationTests(unittest.TestCase):
    def test_copy_records_changes_preserves_autoloads_and_rejects_overwrite(self):
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            source = root / "source"
            source.mkdir()
            (source / "project.godot").write_text('config_version=5\n[autoload]\nExisting="*res://old.gd"\n', encoding="utf-8")
            (source / "old.gd").write_text('extends Node\n', encoding="utf-8")
            before = manifest(source)
            result = prepare(source, root / "scratch")
            self.assertEqual(manifest(source), before)
            self.assertEqual(result["changed_files"], ["project.godot"])
            self.assertEqual(list(result["added_files"]), ["atg_validation/player_capture.gd"])
            config = (root / "scratch/project.godot").read_text(encoding="utf-8")
            self.assertEqual(config.count("[autoload]"), 1)
            self.assertIn('Existing="*res://old.gd"', config)
            with self.assertRaises(ValueError):
                prepare(source, root / "scratch")
            with self.assertRaises(ValueError):
                prepare(source, source / "nested")


@unittest.skipUnless(importlib.util.find_spec("PIL"), "Pillow required")
class CaptureGateTests(unittest.TestCase):
    def test_rendered_frames_and_failure_controls(self):
        from PIL import Image
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            capture = root / "frames"
            capture.mkdir()
            launch = root / "launch.json"
            run = {"status": "exited", "returncode": 0, "foreground_violations": 0,
                   "foreground_probe_count": 2, "switch_desktop_called": False, "cleanup": "completed",
                   "inputs_preserved": True, "arguments": ["--atg-capture-dir", str(capture)]}
            launch.write_text(json.dumps(run))
            (root / "process.log").write_text("OpenGL Compatibility\n")
            receipt = {"status": "captured", "instrumented": True, "display_driver": "Windows",
                       "rendering_driver": "opengl3", "rendering_method": "gl_compatibility",
                       "frames": [{"name": "frame-0000.png"}]}
            metadata = capture / "capture.json"
            metadata.write_text(json.dumps(receipt))
            image = Image.new("RGB", (4, 3))
            image.putpixel((1, 1), (255, 0, 0))
            image.save(capture / "frame-0000.png")
            self.assertTrue(inspect(capture, launch, 4, 3, 1)["passed"])
            with self.assertRaises(ValueError):
                inspect(capture, launch, 5, 3, 1)
            for field, value in [("cleanup", "failed"), ("foreground_violations", 1), ("returncode", 139)]:
                launch.write_text(json.dumps({**run, field: value}))
                with self.assertRaises(ValueError):
                    inspect(capture, launch, 4, 3, 1)
            launch.write_text(json.dumps(run))
            metadata.write_text(json.dumps({**receipt, "display_driver": "headless"}))
            with self.assertRaises(ValueError):
                inspect(capture, launch, 4, 3, 1)
            metadata.write_text(json.dumps(receipt))
            (root / "process.log").write_text("SCRIPT ERROR: invalid script")
            with self.assertRaises(ValueError):
                inspect(capture, launch, 4, 3, 1)
            (root / "process.log").write_text("")
            Image.new("RGB", (4, 3)).save(capture / "frame-0000.png")
            with self.assertRaises(ValueError):
                inspect(capture, launch, 4, 3, 1)


if __name__ == "__main__":
    unittest.main()
