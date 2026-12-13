"""Task packages fail closed on changed inputs and never automatically retry failures."""
import json
import hashlib
import importlib.util
from pathlib import Path
import sys
import tempfile
import unittest
import zipfile
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
import validate_player as task


class PlayerTaskTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name).resolve()
        self.project = self.root / "input"
        self.project.mkdir()
        (self.project / "project.godot").write_text('config_version=5\n', encoding="utf-8")
        self.editor = self.root / "editor.exe"
        self.editor.write_bytes(b"original-editor")
        self.workspace = self.root / "task's output"

    def prepare(self, **kwargs):
        return task.prepare(self.project, self.editor, self.workspace, **kwargs)

    def test_managed_capture_reuses_slot_and_retains_only_evidence(self):
        for status in ("passed", "failed"):
            evidence = self.root / status

            def execute(work, *, managed):
                self.assertTrue(managed)
                (work / "player/Game.exe").write_bytes(b"temporary")
                (work / "export.log").write_bytes(b"keep")
                task.write(work / "result.json", {"status": status})
                return {"status": status}

            with patch.object(task, "execute", execute), patch.object(
                    task, "inspect_task", return_value={"status": status}) as inspect:
                result = task.check(self.workspace, evidence, project=self.project, editor=self.editor)
            self.assertEqual(inspect.called, status == "passed")
            self.assertEqual(result["status"], status)
            self.assertEqual(result["scratch_retention"], "removed")
            self.assertFalse((self.workspace / "work").exists())
            self.assertEqual((evidence / "export.log").read_bytes(), b"keep")
            self.assertFalse((evidence / "player").exists())
            self.assertFalse((evidence / "project").exists())
            with self.assertRaises(ValueError):
                task.check(self.workspace, evidence, project=self.project, editor=self.editor)

    def test_managed_import_failure_distinguishes_cleanup_from_execution(self):
        from anything_to_godot.helpers import validation_workspace
        from types import ModuleType

        with patch.dict(sys.modules, {"PIL": ModuleType("PIL")}), patch.object(task, "WINDOWS", True), \
                patch.object(task.subprocess, "run", return_value=type("Result", (), {"returncode": 1})()):
            evidence = self.root / "failed"
            result = task.check(self.workspace, evidence, project=self.project, editor=self.editor)
            stage = json.loads((evidence / "result.json").read_bytes())
            self.assertEqual(stage["scratch_retention"], "pending-cleanup")
            self.assertEqual(result["scratch_retention"], "removed")
            self.assertEqual(result["status"], "failed")
            evidence = self.root / "interrupted"
            with patch.object(validation_workspace, "_remove_scratch", side_effect=PermissionError("busy")):
                with self.assertRaises(PermissionError):
                    task.check(self.workspace, evidence, project=self.project, editor=self.editor)
            self.assertFalse((evidence / "summary.json").exists())
            self.assertTrue((self.workspace / "work").is_dir())

    def test_console_wrapper_tracks_delegated_editor(self):
        wrapper = self.root / "Godot_console.exe"
        wrapper.write_bytes(b"wrapper")
        with self.assertRaisesRegex(ValueError, "sibling main"):
            task.prepare(self.project, wrapper, self.workspace)
        self.assertFalse(self.workspace.exists())
        main = self.root / "Godot.exe"
        main.write_bytes(b"engine")
        task.prepare(self.project, wrapper, self.workspace)
        _, plan, _ = task.load(self.workspace)
        self.assertEqual(set(plan["editor_files"]), {str(wrapper), str(main)})
        main.write_bytes(b"replaced engine")
        with self.assertRaisesRegex(ValueError, "identity changed"):
            task.load(self.workspace)

    @unittest.skipUnless(importlib.util.find_spec("PIL"), "Pillow required")
    def test_reference_replacement_during_comparison_cannot_pass(self):
        from types import SimpleNamespace
        archive = self.root / "source.zip"
        with zipfile.ZipFile(archive, "w") as stream:
            stream.writestr("frame-0000.png", b"original")
        self.prepare(source_frames=archive)
        def launch(*args):
            (self.workspace / "launch").mkdir()
            task.write(self.workspace / "launch/launch.json", {"status": "exited"})
            return {"status": "exited"}
        def compare(*args):
            with zipfile.ZipFile(archive, "w") as stream:
                stream.writestr("frame-0000.png", b"replacement")
            return {"passed": True}
        with patch.object(task, "WINDOWS", True), \
                patch.object(task.subprocess, "run", return_value=SimpleNamespace(returncode=0)), \
                patch.object(task, "run_offscreen", side_effect=launch), \
                patch.object(task, "inspect_capture", return_value={"passed": True}), \
                patch.object(task, "compare_frames", side_effect=compare):
            result = task.execute(self.workspace)
        self.assertEqual(result["status"], "failed")
        self.assertEqual(result["failed_stage"], "comparison")
        self.assertIn("changed during execution", result["error"])
        self.assertTrue((self.workspace / "comparison.json").exists())

    def test_new_export_preset_accepts_unicode_name(self):
        name = "Windows 测试"
        self.prepare(preset=name)
        _, plan, _ = task.load(self.workspace)
        self.assertEqual(plan["preset"], name)
        config = (self.workspace / "project/export_presets.cfg").read_text(encoding="utf-8")
        self.assertIn('name="' + name + '"', config)
        self.assertFalse((self.project / "export_presets.cfg").exists())

    @unittest.skipUnless(importlib.util.find_spec("PIL"), "Pillow required")
    def test_source_verification_error_prevents_success(self):
        from types import SimpleNamespace
        self.prepare()
        original = task.manifest
        reads = 0
        def unavailable(path):
            nonlocal reads
            if Path(path) == self.project:
                reads += 1
                if reads > 1:
                    raise PermissionError("source unavailable")
            return original(path)
        def launch(*args):
            (self.workspace / "launch").mkdir()
            task.write(self.workspace / "launch/launch.json", {"status": "exited"})
            return {"status": "exited"}
        with patch.object(task, "WINDOWS", True), patch.object(task, "manifest", side_effect=unavailable), \
                patch.object(task.subprocess, "run", return_value=SimpleNamespace(returncode=0)), \
                patch.object(task, "run_offscreen", side_effect=launch), \
                patch.object(task, "inspect_capture", return_value={"passed": True}):
            result = task.execute(self.workspace)
        self.assertEqual(result["status"], "failed")
        self.assertEqual(result["failed_stage"], "source_verification")
        self.assertIsNone(result["source_preserved"])
        self.assertEqual(result["source_verification_error"], "source unavailable")
        self.assertTrue(result["stages"]["preflight"]["passed"])
        self.assertEqual(json.loads((self.workspace / "result.json").read_text()), result)

    @unittest.skipUnless(importlib.util.find_spec("PIL"), "Pillow required")
    def test_source_verification_error_preserves_original_failure(self):
        from types import SimpleNamespace
        self.prepare()
        original = task.manifest
        reads = 0
        def unavailable(path):
            nonlocal reads
            if Path(path) == self.project:
                reads += 1
                if reads > 1:
                    raise PermissionError("source unavailable")
            return original(path)
        with patch.object(task, "WINDOWS", True), patch.object(task, "manifest", side_effect=unavailable), \
                patch.object(task.subprocess, "run", return_value=SimpleNamespace(returncode=1)):
            result = task.execute(self.workspace)
        self.assertEqual(result["status"], "failed")
        self.assertEqual(result["failed_stage"], "import")
        self.assertIn("import failed", result["error"])
        self.assertIsNone(result["source_preserved"])
        self.assertEqual(result["source_verification_error"], "source unavailable")
        self.assertIn("finished_utc", result)
        self.assertEqual(json.loads((self.workspace / "result.json").read_text()), result)

    @unittest.skipUnless(importlib.util.find_spec("PIL"), "Pillow required")
    def test_zip_comparison_error_records_failed_stage(self):
        from types import SimpleNamespace
        archive = self.root / "source.zip"
        with zipfile.ZipFile(archive, "w") as stream:
            stream.writestr("frame-0000.png", b"indexed frame")
        self.prepare(source_frames=archive)
        def launch(*args):
            (self.workspace / "launch").mkdir()
            task.write(self.workspace / "launch/launch.json", {"status": "exited"})
            return {"status": "exited"}
        with patch.object(task, "WINDOWS", True), \
                patch.object(task.subprocess, "run", return_value=SimpleNamespace(returncode=0)) as run, \
                patch.object(task, "run_offscreen", side_effect=launch), \
                patch.object(task, "inspect_capture", return_value={"passed": True}), \
                patch.object(task, "compare_frames", side_effect=zipfile.BadZipFile("Bad CRC-32")):
            result = task.execute(self.workspace)
            self.assertEqual(result["status"], "failed")
            self.assertEqual(result["failed_stage"], "comparison")
            self.assertIn("Bad CRC-32", result["error"])
            self.assertTrue(result["source_preserved"])
            self.assertTrue((self.workspace / "preflight.json").exists())
            self.assertEqual(json.loads((self.workspace / "result.json").read_text()), result)
            with self.assertRaisesRegex(ValueError, "not ready"):
                task.execute(self.workspace)
            self.assertEqual(run.call_count, 2)

    def test_invalid_source_frames_fail_before_copy_or_engine(self):
        empty = self.root / "empty"
        empty.mkdir()
        invalid = self.root / "invalid.zip"
        invalid.write_bytes(b"not a zip")
        empty_zip = self.root / "empty.zip"
        with zipfile.ZipFile(empty_zip, "w") as archive:
            archive.writestr("notes.txt", "no frames")
        ambiguous = self.root / "ambiguous.zip"
        with zipfile.ZipFile(ambiguous, "w") as archive:
            archive.writestr("a/frame-0000.png", b"first")
            archive.writestr("b/frame-0000.png", b"second")
        for source in (empty, invalid, empty_zip, ambiguous):
            with self.subTest(source=source), patch.object(task, "prepare_copy") as copy, patch.object(task.subprocess, "run") as run:
                with self.assertRaises(ValueError):
                    self.prepare(source_frames=source)
                copy.assert_not_called()
                run.assert_not_called()
                self.assertFalse(self.workspace.exists())

    def test_source_frame_index_and_identity_are_retained(self):
        source = self.root / "frames"
        source.mkdir()
        (source / "frame-0000.PNG").write_bytes(b"frame identity")
        self.prepare(source_frames=source)
        _, plan, _ = task.load(self.workspace)
        self.assertEqual(plan["source_frame_files"], {"frame-0000.PNG": task.sha(source / "frame-0000.PNG")})
        (source / "frame-0000.PNG").write_bytes(b"changed")
        with self.assertRaisesRegex(ValueError, "Source frame evidence changed"):
            task.load(self.workspace)

    def test_task_has_explicit_paths_and_preserves_original(self):
        before = task.manifest(self.project)
        self.prepare()
        self.assertEqual(task.manifest(self.project), before)
        _, plan, result = task.load(self.workspace)
        self.assertEqual(result["status"], "ready")
        self.assertEqual(plan["scratch_files"], task.manifest(self.workspace / "project"))
        script = (self.workspace / "run.ps1").read_text(encoding="utf-8-sig")
        self.assertIn("task''s output", script)
        self.assertNotIn("ExecutionPolicy", script)
        preset = (self.workspace / "project/export_presets.cfg").read_text(encoding="utf-8")
        self.assertIn('include_filter=""', preset)
        self.assertIn('exclude_filter="capture-preparation.json"', preset)
        with self.assertRaises(ValueError):
            self.prepare()

    def test_changed_editor_source_plan_or_tool_is_rejected_before_execution(self):
        self.prepare()
        original = self.editor.read_bytes()
        self.editor.write_bytes(b"changed")
        with self.assertRaisesRegex(ValueError, "identity changed"):
            task.execute(self.workspace)
        self.editor.write_bytes(original)
        path = self.workspace / "task.json"
        raw = path.read_bytes()
        path.write_bytes(raw + b" ")
        with self.assertRaisesRegex(ValueError, "Task changed"):
            task.execute(self.workspace)
        path.write_bytes(raw)
        with patch.object(task, "sha", side_effect=lambda p: "changed" if Path(p) == task.ROOT / task.HELPERS[0]
                          else hashlib.sha256(Path(p).read_bytes()).hexdigest()):
            with self.assertRaisesRegex(ValueError, "Tool changed"):
                task.execute(self.workspace)
        (self.project / "project.godot").write_text("changed")
        with self.assertRaisesRegex(ValueError, "Original project changed"):
            task.execute(self.workspace)

    def test_import_failure_retains_log_and_refuses_second_execution(self):
        from types import ModuleType
        self.prepare()

        def failed(command, **kwargs):
            self.assertEqual(Path(kwargs["env"]["APPDATA"]), self.workspace / "editor-user-data/roaming")
            self.assertEqual(Path(kwargs["env"]["LOCALAPPDATA"]), self.workspace / "editor-user-data/local")
            self.assertTrue(Path(kwargs["env"]["LOCALAPPDATA"]).is_dir())
            kwargs["stdout"].write(b"ERROR: controlled import failure\n")
            return type("Result", (), {"returncode": 0})()

        with patch.dict(sys.modules, {"PIL": ModuleType("PIL")}), \
                patch.object(task, "WINDOWS", True), patch.object(task.subprocess, "run", side_effect=failed) as run:
            result = task.execute(self.workspace)
            self.assertEqual(result["failed_stage"], "import")
            self.assertEqual(result["scratch_retention"], "retained-for-review")
            self.assertTrue(result["source_preserved"])
            self.assertEqual(run.call_count, 1)
            with self.assertRaisesRegex(ValueError, "not ready"):
                task.execute(self.workspace)
            self.assertEqual(run.call_count, 1)
        self.assertEqual(task.inspect_task(self.workspace)["status"], "failed")

    def test_selected_preset_override_does_not_change_other_presets(self):
        cfg = self.project / "export_presets.cfg"
        cfg.write_text('[preset.0]\nname="Windows Desktop"\nplatform="Windows Desktop"\n'
                       '[preset.0.options]\ncustom_template/release="old"\n'
                       '[preset.1]\nname="Other"\nplatform="Web"\n', encoding="utf-8")
        template = self.root / "matching template.exe"
        template.write_bytes(b"template")
        original = cfg.read_bytes()
        self.prepare(template=template)
        text = (self.workspace / "project/export_presets.cfg").read_text(encoding="utf-8")
        self.assertIn(template.as_posix(), text)
        self.assertIn('[preset.1]\nname="Other"\nplatform="Web"', text)
        self.assertEqual(cfg.read_bytes(), original)

    @unittest.skipUnless(importlib.util.find_spec("PIL"), "Pillow required")
    def test_completed_task_rechecks_pixels_instead_of_trusting_passed_flag(self):
        from PIL import Image
        self.prepare()
        _, _, result = task.load(self.workspace)
        capture = self.workspace / "frames"
        capture.mkdir()
        image = Image.new("RGB", (960, 640))
        image.putpixel((1, 1), (255, 0, 0))
        image.save(capture / "frame-0000.png")
        task.write(capture / "capture.json", {"status": "captured", "instrumented": True,
                   "display_driver": "Windows", "rendering_driver": "opengl3",
                   "rendering_method": "gl_compatibility", "frames": [{"name": "frame-0000.png"}]})
        launch = self.workspace / "launch"
        launch.mkdir()
        (launch / "process.log").write_text("OpenGL\n", encoding="utf-8")
        exe = self.workspace / "player/Game.exe"
        exe.write_bytes(b"synthetic player evidence")
        task.write(launch / "launch.json", {"status": "exited", "returncode": 0,
                   "foreground_violations": 0, "foreground_probe_count": 1,
                   "switch_desktop_called": False, "cleanup": "completed", "inputs_preserved": True,
                   "input_files": {str(exe): task.sha(exe)}, "arguments": ["--atg-capture-dir", str(capture)]})
        preflight = task.inspect_capture(capture, launch / "launch.json", 960, 640, 1)
        task.write(self.workspace / "preflight.json", preflight)
        for stage in ["import", "export"]:
            log = self.workspace / (stage + ".log")
            log.write_text("successful synthetic log", encoding="utf-8")
            result["stages"][stage] = {"log_sha256": task.sha(log)}
        result["stages"]["preflight"] = {"sha256": task.sha(self.workspace / "preflight.json")}
        result["status"] = "passed"
        task.write(self.workspace / "result.json", result)
        self.assertEqual(task.inspect_task(self.workspace)["status"], "passed")
        image.putpixel((1, 1), (0, 255, 0))
        image.save(capture / "frame-0000.png")
        with self.assertRaisesRegex(ValueError, "pixels/log/metadata changed"):
            task.inspect_task(self.workspace)


if __name__ == "__main__":
    unittest.main()
