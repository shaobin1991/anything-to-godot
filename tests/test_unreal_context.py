"""Unreal context inspection preserves inputs and publishes only fresh receipts."""

import json
from pathlib import Path
import sys
import tempfile
from types import SimpleNamespace
import unittest
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
from inspect_unreal_context import inspect


class UnrealContextTests(unittest.TestCase):
    def fixture(self, root):
        source = root / "source"
        (source / "Content").mkdir(parents=True)
        project = source / "Probe.uproject"
        project.write_text('{"FileVersion":3}')
        (source / "Content/Probe.umap").write_text("saved map")
        (source / "Source").mkdir()
        (source / "Source/Probe.cpp").write_text("// source")
        editor = root / "UnrealEditor-Cmd.exe"
        editor.touch()
        return project, editor, root / "output", root / "workspace"

    def test_existing_output_and_escaped_map_do_not_launch_editor(self):
        with tempfile.TemporaryDirectory() as temporary, patch("inspect_unreal_context.subprocess.run") as run:
            project, editor, output, workspace = self.fixture(Path(temporary).resolve())
            output.mkdir()
            with self.assertRaises(FileExistsError):
                inspect(project, editor, ["/Game/Probe"], output, workspace)
            output.rmdir()
            with self.assertRaises(ValueError):
                inspect(project, editor, ["/Game/../Probe"], output, workspace)
            run.assert_not_called()

    def test_missing_receipt_cleans_copy(self):
        with tempfile.TemporaryDirectory() as temporary:
            project, editor, output, workspace = self.fixture(Path(temporary).resolve())
            with patch("inspect_unreal_context.subprocess.run", return_value=SimpleNamespace(returncode=0)):
                with self.assertRaisesRegex(RuntimeError, "failed"):
                    inspect(project, editor, ["/Game/Probe"], output, workspace)
            self.assertFalse(output.exists())
            self.assertFalse((workspace / "work").exists())
            self.assertEqual(project.read_text(), '{"FileVersion":3}')

    def test_fresh_receipt_records_sources_without_changing_project_plugins(self):
        with tempfile.TemporaryDirectory() as temporary:
            project, editor, output, workspace = self.fixture(Path(temporary).resolve())
            def run(command, **kwargs):
                copied = json.loads(Path(command[1]).read_text())
                self.assertTrue(all(p["Enabled"] for p in copied["Plugins"]))
                request = json.loads(Path(kwargs["env"]["X2G_CONTEXT_REQUEST"]).read_text())
                Path(request["output"]).write_text(json.dumps({"schema_version":1,
                    "maps":[{"asset":"/Game/Probe"}], "behavior_verified":False}))
                return SimpleNamespace(returncode=0)
            with patch("inspect_unreal_context.subprocess.run", side_effect=run):
                report = inspect(project, editor, ["/Game/Probe"], output, workspace)
            self.assertEqual(report["native_sources"], ["Source/Probe.cpp"])
            self.assertEqual(project.read_text(), '{"FileVersion":3}')
            self.assertTrue((output / "source-inventory.json").exists())
            self.assertFalse((workspace / "work").exists())

    def test_concurrent_source_edit_prevents_publication(self):
        with tempfile.TemporaryDirectory() as temporary:
            project, editor, output, workspace = self.fixture(Path(temporary).resolve())
            def run(*args, **kwargs):
                (project.parent / "Content/Probe.umap").write_text("concurrent edit")
                return SimpleNamespace(returncode=0)
            with patch("inspect_unreal_context.subprocess.run", side_effect=run):
                with self.assertRaisesRegex(RuntimeError, "Source changed"):
                    inspect(project, editor, ["/Game/Probe"], output, workspace)
            self.assertFalse(output.exists())
            self.assertEqual((project.parent / "Content/Probe.umap").read_text(), "concurrent edit")


if __name__ == "__main__":
    unittest.main()
