"""Exercise sample preparation contracts with self-contained synthetic inputs."""

import hashlib
import json
from pathlib import Path
import shutil
import tempfile
import unittest
from unittest.mock import patch
import os

from test_cli import invoke
from fixture_inputs import sample_inputs


def snapshot(directory: Path) -> dict:
    return {p.relative_to(directory).as_posix(): hashlib.sha256(p.read_bytes()).hexdigest()
            for p in directory.rglob("*") if p.is_file()}


class SampleTests(unittest.TestCase):
    def setUp(self):
        temporary = tempfile.TemporaryDirectory()
        self.addCleanup(temporary.cleanup)
        self.source, inputs = sample_inputs(Path(temporary.name))
        environment = patch.dict(os.environ, ANYTHING_TO_GODOT_VALIDATION_ROOT=str(inputs))
        environment.start()
        self.addCleanup(environment.stop)

    def test_materializes_reproducibly_without_touching_source(self):
        before = snapshot(self.source)
        with tempfile.TemporaryDirectory() as directory:
            outputs = [Path(directory) / "first", Path(directory) / "second"]
            for output in outputs:
                result = invoke("migrate-sample", "cocos2dx-2048", "--source", str(self.source), "--output", str(output))
                self.assertEqual(result.returncode, 0, result.stderr)
                report = json.loads(result.stdout)
                self.assertEqual(report["output_mode"], "code")
                self.assertIn("no runtime C++ translation", report["method"])
                self.assertTrue((output / "project.godot").is_file())
                self.assertEqual((output / "SOURCE_LICENSE.txt").read_bytes(), (self.source / "LICENSE").read_bytes())
            self.assertEqual(snapshot(outputs[0]), snapshot(outputs[1]))
        self.assertEqual(snapshot(self.source), before)

    def test_rejects_modified_and_missing_source_files(self):
        with tempfile.TemporaryDirectory() as directory:
            source = Path(directory) / "source"
            shutil.copytree(self.source, source)
            path = source / "Classes/GameScene.cpp"
            original = path.read_bytes()
            path.write_bytes(original + b"\n// changed\n")
            output = Path(directory) / "output"
            result = invoke("migrate-sample", "cocos2dx-2048", "--source", str(source), "--output", str(output))
            self.assertEqual(result.returncode, 1)
            self.assertIn("version mismatch", result.stderr)
            self.assertFalse(output.exists())
            path.unlink()
            result = invoke("migrate-sample", "cocos2dx-2048", "--source", str(source), "--output", str(output))
            self.assertEqual(result.returncode, 1)
            self.assertFalse(output.exists())

    def test_rejects_existing_and_nested_output(self):
        with tempfile.TemporaryDirectory() as directory:
            source = Path(directory) / "source"
            shutil.copytree(self.source, source)
            marker = Path(directory) / "keep.txt"
            marker.write_text("manual work", encoding="utf-8")
            for output in [source, source / "nested", Path(directory)]:
                with self.subTest(output=output):
                    result = invoke("migrate-sample", "cocos2dx-2048", "--source", str(source), "--output", str(output))
                    self.assertEqual(result.returncode, 1)
            existing = Path(directory) / "existing"
            existing.mkdir()
            (existing / "keep.txt").write_text("manual work", encoding="utf-8")
            result = invoke("migrate-sample", "cocos2dx-2048", "--source", str(source), "--output", str(existing))
            self.assertEqual(result.returncode, 1)
            self.assertEqual((existing / "keep.txt").read_text(), "manual work")
            self.assertEqual(marker.read_text(), "manual work")


if __name__ == "__main__":
    unittest.main()
