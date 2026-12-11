import json
from pathlib import Path
import sys
import tempfile
import unittest
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
import prepare_agent_snapshot as snapshots


class SnapshotTests(unittest.TestCase):
    def setUp(self):
        self.temporary = tempfile.TemporaryDirectory()
        self.addCleanup(self.temporary.cleanup)
        self.root = Path(self.temporary.name).resolve()
        self.engine = self.root / "source"
        for name in ["agent/tools/scene_sessions.py", "agent/workers/runtime_session.gd",
                     "agent/api/project-requirements.json", "LICENSE.txt", "COPYRIGHT.txt"]:
            path = self.engine / name
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_text("synthetic input", encoding="utf-8")
        self.editor = self.engine / "bin/editor.exe"
        self.editor.parent.mkdir()
        self.editor.write_bytes(b"synthetic native binary; never executed")
        self.output = self.root / "snapshot"

    def test_freeze_survives_original_changes_but_rejects_snapshot_mutation(self):
        made = snapshots.prepare(self.engine, self.editor, self.output)
        self.assertFalse(made["executed"])
        (self.engine / "agent/workers/runtime_session.gd").write_text("new developer change",encoding="utf-8")
        self.editor.write_bytes(b"new developer build")
        verified = snapshots.check_snapshot(self.output)
        self.assertEqual(verified["status"], "verified")
        Path(verified["editor"]).write_bytes(b"tampered frozen editor")
        with self.assertRaises(ValueError): snapshots.check_snapshot(self.output)
        with self.assertRaises(ValueError): snapshots.prepare(self.engine, self.editor, self.output)

    def test_change_during_copy_does_not_publish_partial_snapshot(self):
        copy = snapshots.shutil.copyfile
        def racing(source, target):
            result = copy(source, target)
            if Path(source).name == "runtime_session.gd":
                Path(source).write_text("changed while copying",encoding="utf-8")
            return result
        with patch("prepare_agent_snapshot.shutil.copyfile", side_effect=racing):
            with self.assertRaises(ValueError): snapshots.prepare(self.engine, self.editor, self.output)
        self.assertFalse(self.output.exists())

    def test_collector_rejects_mixed_live_editor_before_launch(self):
        from types import SimpleNamespace
        from collect_agent_trace import run
        snapshots.prepare(self.engine, self.editor, self.output)
        project=self.root/"game";project.mkdir()
        (project/"project.godot").write_text("config_version=5",encoding="utf-8")
        plan=self.root/"plan.json"
        plan.write_text(json.dumps({"schema_version":1,"scene":"res://Main.tscn",
            "observations":{"p":{"path":".","property":"position"}},"samples":[{"steps":0}]}),encoding="utf-8")
        args=SimpleNamespace(engine_root=self.output,editor=self.editor,project=project,plan=plan,workspace=self.root/"run")
        with patch("collect_agent_trace.sys.platform","win32"), self.assertRaisesRegex(ValueError,"snapshot editor"):
            run(args)
        self.assertFalse(args.workspace.exists())

    def test_extra_api_files_and_redirected_manifest_paths_are_rejected(self):
        snapshots.prepare(self.engine, self.editor, self.output)
        extra = self.output / "agent/api/extra.json"
        extra.write_text("{}",encoding="utf-8")
        with self.assertRaises(ValueError): snapshots.check_snapshot(self.output)
        extra.unlink()
        path = self.output / snapshots.MANIFEST
        report = json.loads(path.read_text(encoding="utf-8"))
        report["editor_relative"] = "../outside.exe"
        path.write_text(json.dumps(report),encoding="utf-8")
        with self.assertRaises(ValueError): snapshots.check_snapshot(self.output)
        with self.assertRaises(ValueError): snapshots.prepare(self.engine, self.editor, self.engine / "snapshot")


if __name__ == "__main__": unittest.main()
