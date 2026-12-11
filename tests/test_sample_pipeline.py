import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest
from unittest import mock

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
from anything_to_godot import sample_pipeline as pipeline


class SamplePipelineTests(unittest.TestCase):
    def fixture(self, root):
        source = root / "source"
        (source / "Classes").mkdir(parents=True)
        (source / "LICENSE").write_text("synthetic source notice")
        text = "\n".join("bool GameScene::do" + name + "() { return false; }" for name in ("Up", "Down", "Left", "Right"))
        text += "\nvoid GameScene::checkGameOver() {\n    bool isGameOver = false;\n    if (isGameOver) {}\n}"
        (source / "Classes/GameScene.cpp").write_text(text)
        inputs = root / "inputs"
        profile = inputs / "profiles/cocos2dx_2048"
        profile.mkdir(parents=True)
        for name, text in {"source.json": "{}", "project.godot": "config_version=5", "Main.tscn": "scene",
                           "game.gd": "game", "board.gd": "score += value"}.items():
            (profile / name).write_text(text)
        (profile / "web-font.ttf").write_bytes(b"synthetic font; engine import is mocked")
        (profile / "WEB_FONT_LICENSE.txt").write_text("synthetic font permission")
        godot, cxx = root / "godot.exe", root / "cxx.exe"
        godot.write_bytes(b"synthetic engine")
        cxx.write_bytes(b"synthetic compiler")
        return source, inputs, profile, godot, cxx

    def run_fake(self, root, failure=None, export_web=False):
        source, inputs, profile, godot, cxx = self.fixture(root)
        before = (source / "Classes/GameScene.cpp").read_bytes()
        if failure == "missing-receipt":
            with pipeline.validation_workspace(root / "run"):
                pass
            stale = root / "run/work/bundle/checks/godot-validation.json"
            stale.parent.mkdir(parents=True)
            stale.write_text(json.dumps({"checks": 23, "parity_cases": 2, "failures": []}))
        def prepare(source, output):
            if failure == "prepare":
                raise ValueError("Source version mismatch")
            output.mkdir()
            for name in ("project.godot", "Main.tscn", "game.gd", "board.gd"):
                (output / name).write_bytes((profile / name).read_bytes())
            (output / "SOURCE_LICENSE.txt").write_bytes((source / "LICENSE").read_bytes())
            return {"source": {"source_sha256": {"LICENSE": pipeline.digest(source / "LICENSE")}}}
        def cases(command, output):
            output.write_text("[{},{ }]")
            return [{}, {}]
        def process(arguments, **kwargs):
            args = list(map(str, arguments))
            if "--version" in args:
                return subprocess.CompletedProcess(args, 0, b"4.6.3.stable.official.test\n", b"")
            if "--import" in args and failure == "import":
                return subprocess.CompletedProcess(args, 0, b"", b"SCRIPT ERROR: invalid script")
            if "--import" in args:
                project = Path(args[args.index("--path") + 1])
                self.assertNotIn("theme/custom_font", (project / "project.godot").read_text())
            if "--cases" in args:
                directory = Path(args[-1]).parent
                negative = directory.name == "negative"
                if failure != "missing-receipt":
                    failed = (negative and failure != "negative-accepted") or failure == "comparison"
                    result = {"checks": 23, "parity_cases": 2, "failures": ["wrong score"] if failed else []}
                    (directory / "godot-validation.json").write_text(json.dumps(result))
                    (directory / "godot-notices.json").write_text("{}")
                    return subprocess.CompletedProcess(args, 1 if failed else 0, b"", b"")
            if "--export-release" in args:
                if failure == "export":
                    return subprocess.CompletedProcess(args, 1, b"", b"Missing export templates")
                project = Path(args[args.index("--path") + 1])
                self.assertIn("theme/custom_font", (project / "project.godot").read_text())
                for name in ("index.html", "index.js", "index.wasm", "index.pck"):
                    (Path(args[-1]).parent / name).write_bytes(b"synthetic export")
            return subprocess.CompletedProcess(args, 0, b"", b"")
        with mock.patch.dict(os.environ, ANYTHING_TO_GODOT_VALIDATION_ROOT=str(inputs)), \
                mock.patch.object(pipeline, "migrate_sample", side_effect=prepare), \
                mock.patch.object(pipeline, "write_cases", side_effect=cases), \
                mock.patch.object(pipeline.subprocess, "run", side_effect=process):
            if failure:
                with self.assertRaises((ValueError, RuntimeError, FileNotFoundError)):
                    pipeline.run_sample(source, root / "output", root / "run", godot, cxx, export_web)
            else:
                result = pipeline.run_sample(source, root / "output", root / "run", godot, cxx, export_web)
                self.assertEqual(result["status"], "passed")
        self.assertEqual((source / "Classes/GameScene.cpp").read_bytes(), before)
        self.assertFalse((root / "run/work").exists())
        self.assertFalse((root / "run/.lock").exists())
        self.assertEqual((root / "output").exists(), not bool(failure))
        report = json.loads((root / "run/run-report.json").read_text())
        self.assertEqual(report["status"], "failed" if failure else "passed")

    def test_success_publishes_clean_project_and_separate_fresh_evidence(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            self.run_fake(root)
            self.assertFalse((root / "output/project/validate_2048.gd").exists())
            self.assertFalse((root / "output/project/.godot").exists())
            self.assertTrue((root / "output/checks/negative-score.json").is_file())
            self.assertTrue((root / "output/checks/SOURCE_LICENSE.txt").is_file())

    def test_failures_never_publish_and_clean_scratch(self):
        for failure in ("prepare", "import", "missing-receipt", "comparison", "negative-accepted", "export"):
            with self.subTest(failure=failure), tempfile.TemporaryDirectory() as directory:
                self.run_fake(Path(directory), failure, export_web=failure == "export")

    def test_web_font_override_happens_after_import_and_preserves_notices(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            self.run_fake(root, export_web=True)
            self.assertTrue((root / "output/web/licenses/WEB_FONT_LICENSE.txt").is_file())
            self.assertNotIn("theme/custom_font", (root / "output/project/project.godot").read_text())
            report = json.loads((root / "output/run-report.json").read_text())
            self.assertIn("not checked", report["web"])

    def test_existing_output_and_overlaps_preserve_user_content(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            source, inputs, profile, godot, cxx = self.fixture(root)
            output = root / "output"
            output.mkdir()
            (output / "user.txt").write_text("keep")
            with mock.patch.dict(os.environ, ANYTHING_TO_GODOT_VALIDATION_ROOT=str(inputs)):
                for target, workspace in [(output, root / "run"), (source / "new", root / "run"),
                                          (inputs / "new", root / "run"), (root / "new", root / "new/run")]:
                    with self.assertRaises(ValueError):
                        pipeline.run_sample(source, target, workspace, godot, cxx)
            self.assertEqual((output / "user.txt").read_text(), "keep")
            self.assertFalse((root / "run").exists())

    def test_receipt_rejects_wrong_case_counts_or_missing_flow_checks(self):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "result.json"
            for data in ({}, {"parity_cases": 2, "checks": 2, "failures": []},
                         {"parity_cases": 1, "checks": 5, "failures": []}):
                path.write_text(json.dumps(data))
                with self.assertRaises(ValueError):
                    pipeline.read_checks(path, 2)

    def test_web_without_font_notice_fails_before_native_execution(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            source, inputs, profile, godot, cxx = self.fixture(root)
            manifest = {"source_sha256": {"LICENSE": pipeline.digest(source / "LICENSE")}}
            (profile / "source.json").write_text(json.dumps(manifest))
            (profile / "WEB_FONT_LICENSE.txt").unlink()
            with mock.patch.dict(os.environ, ANYTHING_TO_GODOT_VALIDATION_ROOT=str(inputs)), \
                    mock.patch.object(pipeline.subprocess, "run") as process:
                with self.assertRaisesRegex(ValueError, "WEB_FONT_LICENSE"):
                    pipeline.run_sample(source, root / "output", root / "run", godot, cxx, True)
                process.assert_not_called()
            self.assertFalse((root / "output").exists())
            self.assertFalse((root / "run/work").exists())


if __name__ == "__main__":
    unittest.main()
