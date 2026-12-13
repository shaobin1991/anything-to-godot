"""Exercise publication, inventory and cleanup without an installed editor."""

import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest
import zipfile
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))
from anything_to_godot.helpers import managed_export as managed
from anything_to_godot.helpers.cleanup_workspace import apply_plan, create_plan


class ManagedExportTests(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.root = Path(temp.name).resolve()
        self.project = self.root / "Game"
        self.project.mkdir()
        (self.project / "project.godot").touch()
        self.presets = self.project / "export_presets.cfg"
        self.presets.write_text('[preset.2]\nname="Web"\nplatform="Web"\n'
                                '[preset.3]\nname="Android"\nplatform="Android"\n'
                                '[preset.0]\nname="Windows Desktop"\nplatform="Windows Desktop"\n'
                                '[preset.0.options]\nbinary_format/embed_pck=false\n', encoding="utf-8")
        self.editor = self.root / "editor"
        self.editor.touch()
        self.workspace = self.root / "Game-migration"
        self.entry = self.workspace / "build/windows-debug/Game.exe"
        self.payload = b"first"
        runner = patch.object(managed.subprocess, "run", side_effect=self.build)
        self.run_editor = runner.start()
        self.addCleanup(runner.stop)

    def build(self, command, **kwargs):
        path = Path(command[-1])
        if path.suffix == ".apk":
            with zipfile.ZipFile(path, "w") as apk:
                apk.writestr("AndroidManifest.xml", b"manifest")
            return subprocess.CompletedProcess(command, 0, stdout=b"")
        path.write_bytes(b"engine")
        if path.suffix == ".html":
            path.with_suffix(".js").write_bytes(b"loader")
            path.with_suffix(".wasm").write_bytes(b"runtime")
        path.with_suffix(".pck").write_bytes(self.payload)
        return subprocess.CompletedProcess(command, 0, stdout=b"")

    def export(self, platform="windows", mode="debug"):
        return managed.export(self.project, self.workspace, self.editor, platform, mode)

    def test_wrong_platform_never_runs_editor(self):
        for platform, preset in [("android", "Windows Desktop"), ("web", "Android"), ("windows", "Web")]:
            with self.subTest(platform=platform), self.assertRaisesRegex(ValueError, "targets"):
                managed.export(self.project, self.workspace, self.editor, platform, "debug", preset)
        self.run_editor.assert_not_called()
        self.assertFalse((self.workspace / "build").exists())

    def test_preset_names_must_be_unique_and_present(self):
        with self.presets.open("a", encoding="utf-8") as stream:
            stream.write('[preset.4]\nname="Web"\nplatform="Windows Desktop"\n')
        for name in ("Missing", "Web"):
            with self.assertRaisesRegex(ValueError, "exactly one"):
                managed.export(self.project, self.workspace, self.editor, "web", "debug", name)
        self.run_editor.assert_not_called()

    def test_comments_and_quoted_semicolons(self):
        name = 'Build; "test"'
        self.presets.write_text('[preset.0] ; target\nname=' + json.dumps(name) + ' ; name\n'
                                'platform="Windows Desktop"; platform\n[preset.0.options] ; flags\n'
                                'binary_format/embed_pck=false ; external pack\n'
                                'binary_format/architecture="x86_64" ; arch\n'
                                '[preset.1]\nname="Other"\nplatform="Web"\n[preset.1.options]\n'
                                'binary_format/embed_pck=unrelated\n', encoding="utf-8")
        managed.export(self.project, self.workspace, self.editor, "windows", "debug", name)
        record = managed.verified_build(self.entry.parent)
        self.assertEqual(record["preset"], name)
        self.assertEqual(record["options"], {"architecture": "x86_64", "embed_pck": False})

    def test_trailing_junk_is_not_a_comment(self):
        self.presets.write_text(self.presets.read_text().replace("false", "false garbage"), encoding="utf-8")
        with self.assertRaisesRegex(ValueError, "embed_pck"):
            self.export()
        self.run_editor.assert_not_called()

    def test_invalid_apk_keeps_previous_build(self):
        target = Path(self.export("android")["entry"])
        before = target.read_bytes()

        def invalid(cmd, **kwargs):
            if kind == "exe":
                Path(cmd[-1]).write_bytes(b"MZ")
            else:
                with zipfile.ZipFile(cmd[-1], "w") as apk:
                    if kind == "empty":
                        apk.writestr("AndroidManifest.xml", b"")
                    else:
                        apk.writestr("nested/AndroidManifest.xml", b"manifest")
            return subprocess.CompletedProcess(cmd, 0, stdout=b"")

        self.run_editor.side_effect = invalid
        for kind in ("exe", "empty", "nested"):
            with self.subTest(kind=kind), self.assertRaisesRegex(ValueError, "APK"):
                self.export("android")
            self.assertEqual(target.read_bytes(), before)

    def test_replace_and_isolate(self):
        self.assertEqual(self.export()["replaced_bytes"], 0)
        self.payload = b"second"
        result = self.export()
        self.assertEqual(result["entry"], str(self.entry))
        self.assertEqual(result["replaced_bytes"], 11)
        self.assertEqual(self.entry.with_suffix(".pck").read_bytes(), self.payload)
        self.assertFalse((self.workspace / "scratch/windows-debug/work").exists())
        self.assertEqual(len(list((self.workspace / "build").iterdir())), 1)
        for platform, name in [("windows", "Game.exe"), ("web", "index.html"), ("android", "Game.apk")]:
            path = self.workspace / "build" / (platform + "-release") / name
            self.assertEqual(self.export(platform, "release")["entry"], str(path))
        self.assertTrue(self.entry.exists())

    def test_failed_process_and_logged_error_keep_previous(self):
        self.export()
        self.payload = b"broken"
        for code, message in [(1, b""), (0, b"ERROR: failed")]:
            self.run_editor.side_effect = lambda cmd, **kw: subprocess.CompletedProcess(cmd, code, stdout=message)
            with self.assertRaises(ValueError):
                self.export()
            self.assertEqual(self.entry.with_suffix(".pck").read_bytes(), b"first")
            self.assertFalse((self.workspace / "scratch/windows-debug/work").exists())

    def test_long_progress_output_preserves_first_error(self):
        log = b"ERROR: invalid template\n" + b"ADDING: asset\n" * 500
        self.run_editor.side_effect = lambda cmd, **kw: subprocess.CompletedProcess(cmd, 0, stdout=log)
        with self.assertRaisesRegex(ValueError, "invalid template"):
            self.export("android")

    def test_missing_companion_and_interrupted_backup(self):
        self.export()

        def incomplete(cmd, **kwargs):
            Path(cmd[-1]).write_bytes(b"new")
            return subprocess.CompletedProcess(cmd, 0, stdout=b"")

        self.run_editor.side_effect = incomplete
        with self.assertRaisesRegex(ValueError, "PCK"):
            self.export()
        self.assertEqual(self.entry.read_bytes(), b"engine")
        (self.entry.parent.parent / ".windows-debug.previous").mkdir()
        with self.assertRaisesRegex(ValueError, "interrupted"):
            self.export()

    def test_preset_and_architecture_changes_do_not_replace_build(self):
        self.export()
        with self.assertRaisesRegex(ValueError, "Different export preset"):
            managed.export(self.project, self.workspace, self.editor, "windows", "debug", "Alternate")
        with self.presets.open("a", encoding="utf-8") as stream:
            stream.write('binary_format/architecture="arm64"\n')
        with self.assertRaisesRegex(ValueError, "architecture"):
            self.export()
        self.assertEqual(self.run_editor.call_count, 1)
        self.assertEqual(self.entry.with_suffix(".pck").read_bytes(), b"first")

    def test_windows_first_export_checks_selected_pack_mode(self):
        def without_pack(cmd, **kwargs):
            entry = Path(cmd[-1])
            entry.write_bytes(b"player")
            if empty:
                entry.with_suffix(".pck").touch()
            return subprocess.CompletedProcess(cmd, 0, stdout=b"")

        self.run_editor.side_effect = without_pack
        with self.presets.open("a", encoding="utf-8") as stream:
            stream.write('[preset.1]\nname="Embedded"\nplatform="Windows Desktop"\n'
                         '[preset.1.options]\nbinary_format/embed_pck=true\n')
        for empty in (True, False):
            with self.assertRaisesRegex(ValueError, "PCK"):
                self.export()
            self.assertFalse(self.entry.parent.exists())
        managed.export(self.project, self.workspace, self.editor, "windows", "debug", "Embedded")
        self.assertTrue(self.entry.exists())
        self.assertFalse(self.entry.with_suffix(".pck").exists())

    def test_web_requires_complete_bundle_before_publication(self):
        def incomplete(cmd, **kwargs):
            result = self.build(cmd, **kwargs)
            file = Path(cmd[-1]).with_suffix(extension)
            if empty:
                file.write_bytes(b"")
            else:
                file.unlink()
            return result

        for mode in ("debug", "release"):
            target = self.workspace / "build" / ("web-" + mode)
            if mode == "release":
                self.export("web", mode)
                previous = managed.verified_build(target)
            self.run_editor.side_effect = incomplete
            for extension in (".html", ".js", ".wasm", ".pck"):
                for empty in (True, False):
                    with self.subTest(mode=mode, extension=extension, empty=empty):
                        with self.assertRaisesRegex(ValueError, "Missing or empty"):
                            self.export("web", mode)
                        if mode == "release":
                            self.assertEqual(managed.verified_build(target), previous)
                        else:
                            self.assertFalse(target.exists())
            self.run_editor.side_effect = self.build

    def test_receipt_omits_project_path_and_rejects_other_project(self):
        target = Path(self.export("web")["entry"]).parent
        receipt = managed.verified_build(target)
        self.assertNotIn(json.dumps(str(self.root))[1:-1], json.dumps(receipt))
        other = self.root / "other" / self.project.name
        other.mkdir(parents=True)
        (other / "project.godot").touch()
        with self.assertRaisesRegex(ValueError, "different project"):
            managed.export(other, self.workspace, self.editor, "web", "debug")
        self.assertEqual(managed.verified_build(target), receipt)

    def test_cleanup_failure_preserves_new_build_and_warns(self):
        self.export()
        self.payload = b"second"
        with patch.object(managed, "_remove_scratch", side_effect=PermissionError("busy")):
            result = self.export()
        self.assertIn(".windows-debug.previous", result["cleanup_warning"])
        self.assertEqual(self.entry.with_suffix(".pck").read_bytes(), b"second")
        with self.assertRaisesRegex(ValueError, "interrupted"):
            self.export()

    def test_modified_pack_or_extra_directory_prevents_replacement(self):
        self.export()
        folder = self.entry.parent / "manual"
        folder.mkdir()
        with self.assertRaisesRegex(ValueError, "changed build"):
            self.export()
        folder.rmdir()
        self.entry.with_suffix(".pck").write_bytes(b"manual")
        with self.assertRaisesRegex(ValueError, "changed build"):
            self.export()

    def test_editor_in_workspace_runtime(self):
        runtime = self.workspace / "runtime"
        runtime.mkdir(parents=True)
        self.editor = self.editor.rename(runtime / "editor.exe")
        self.export()
        self.assertTrue(self.editor.is_file())

    def test_publish_rollback(self):
        self.export()
        publish = managed.publish_directory

        def fail_stage(source, dest, **kwargs):
            if source.name == "work":
                raise OSError("locked")
            publish(source, dest)

        self.payload = b"second"
        with patch.object(managed, "publish_directory", fail_stage), self.assertRaises(OSError):
            self.export()
        self.assertEqual(self.entry.with_suffix(".pck").read_bytes(), b"first")

    def test_reject_extra_files_and_overlapping_inputs(self):
        with self.assertRaises(ValueError):
            managed.export(self.project, self.project / "work", self.editor, "windows", "debug")
        self.export()
        note = self.entry.parent / "mine.txt"
        note.write_bytes(b"manual")
        with self.assertRaises(ValueError):
            self.export()
        self.assertEqual(note.read_bytes(), b"manual")

    def test_duplicate_file_cleanup_preserves_evidence_and_detects_changes(self):
        self.export()
        old = self.workspace / "evidence"
        old.mkdir()
        copy = old / "Game.exe"
        copy.write_bytes(self.entry.read_bytes())
        (old / "report.json").write_bytes(b"{}")
        plan = create_plan(old, ["Game.exe"])
        copy.write_bytes(b"edited")
        with self.assertRaises(ValueError):
            apply_plan(plan, self.root / "receipt.json")
        copy.write_bytes(self.entry.read_bytes())
        self.assertEqual(apply_plan(plan, self.root / "receipt.json")["deleted_bytes"], 6)
        self.assertEqual(list(old.iterdir()), [old / "report.json"])
        self.assertTrue(self.entry.exists())
