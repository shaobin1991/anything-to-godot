"""Failure boundaries for the disposable native-context exporter."""

import json
import hashlib
import struct
from pathlib import Path
import sys
import tempfile
from types import SimpleNamespace
import unittest
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
from inspect_unity_context import inspect, validate_audio_pcm


class UnityContextTests(unittest.TestCase):
    def test_invalid_projection_dimensions_never_launch_editor(self):
        with patch("inspect_unity_context.subprocess.run") as run:
            for width, height in ((0, 720), (1280, 8193), (True, 720)):
                with self.assertRaisesRegex(ValueError, "dimensions"):
                    inspect("missing", "missing", [], "output", "workspace", width, height)
            run.assert_not_called()

    def fixture(self, root):
        source = root / "source"
        (source / "Assets").mkdir(parents=True)
        (source / "ProjectSettings").mkdir()
        (source / "ProjectSettings/ProjectVersion.txt").write_text("m_EditorVersion: 2021.3.45f2")
        (source / "Assets/Probe.unity").write_text("source scene")
        unity = root / "Unity.exe"
        unity.touch()
        return source, unity, root / "output", root / "workspace"

    def test_existing_output_and_escaped_scene_never_launch_editor(self):
        with tempfile.TemporaryDirectory() as temporary, patch("inspect_unity_context.subprocess.run") as run:
            source, unity, output, workspace = self.fixture(Path(temporary).resolve())
            output.mkdir()
            with self.assertRaises(FileExistsError):
                inspect(source, unity, ["Assets/Probe.unity"], output, workspace)
            output.rmdir()
            with self.assertRaises(ValueError):
                inspect(source, unity, ["../source/Assets/Probe.unity"], output, workspace)
            run.assert_not_called()

    def test_no_receipt_cleans_copy_and_preserves_source(self):
        with tempfile.TemporaryDirectory() as temporary:
            source, unity, output, workspace = self.fixture(Path(temporary).resolve())
            with patch("inspect_unity_context.subprocess.run", return_value=SimpleNamespace(returncode=0)):
                with self.assertRaisesRegex(RuntimeError, "failed"):
                    inspect(source, unity, ["Assets/Probe.unity"], output, workspace)
            self.assertFalse(output.exists())
            self.assertFalse((workspace / "work").exists())
            self.assertEqual((source / "Assets/Probe.unity").read_text(), "source scene")
            self.assertFalse((source / "Assets/AnythingToGodotContext").exists())

    def test_reference_dimensions_are_sent_to_native_export(self):
        with tempfile.TemporaryDirectory() as temporary:
            source, unity, output, workspace = self.fixture(Path(temporary).resolve())
            def run(*args, **kwargs):
                request = json.loads(Path(kwargs["env"]["X2G_CONTEXT_REQUEST"]).read_text())
                self.assertEqual((request["width"], request["height"]), (1024, 768))
                self.assertTrue(request["ui"])
                self.assertFalse(request["build_settings_in_source"])
                self.assertFalse(request["audio_pcm"])
                injected = Path(kwargs["env"]["X2G_CONTEXT_REQUEST"]).parent / "project/Assets/AnythingToGodotContext/Editor/UnityMigrationUI.cs"
                self.assertTrue(injected.is_file())
                self.assertFalse(injected.with_name("UnityMigrationAudio.cs").exists())
                Path(request["output"]).write_text(json.dumps({"schema_version": 1, "scenes": [{"asset": "Assets/Probe.unity"}]}))
                return SimpleNamespace(returncode=0)
            with patch("inspect_unity_context.subprocess.run", side_effect=run):
                inspect(source, unity, ["Assets/Probe.unity"], output, workspace, 1024, 768, ui=True)
            self.assertTrue((output / "unity-context.json").exists())
            self.assertFalse((workspace / "work").exists())

    def test_audio_pcm_invalid_receipt_is_not_published(self):
        with tempfile.TemporaryDirectory() as temporary:
            source, unity, output, workspace = self.fixture(Path(temporary).resolve())
            def run(*args, **kwargs):
                request_path = Path(kwargs["env"]["X2G_CONTEXT_REQUEST"])
                request = json.loads(request_path.read_text())
                self.assertTrue(request["audio_pcm"])
                self.assertTrue((request_path.parent / "project/Assets/AnythingToGodotContext/Editor/UnityMigrationAudio.cs").is_file())
                staged = Path(request["output"]).parent
                (staged / "audio").mkdir()
                (staged / "audio/test.f32").write_bytes(struct.pack("<2f", .25, -.5))
                Path(request["output"]).write_text(json.dumps({"schema_version": 1,
                    "scenes": [{"asset": "Assets/Probe.unity"}], "audio_clips": [{"status": "exported",
                    "file": "audio/test.f32", "frames": 2, "channels": 1, "sample_rate": 44100, "sha256": "wrong"}]}))
                return SimpleNamespace(returncode=0)
            with patch("inspect_unity_context.subprocess.run", side_effect=run):
                with self.assertRaisesRegex(RuntimeError, "size/hash"):
                    inspect(source, unity, ["Assets/Probe.unity"], output, workspace, audio_pcm=True)
            self.assertFalse(output.exists())
            self.assertFalse((workspace / "work").exists())

    def test_audio_pcm_path_dimensions_size_and_hash_boundaries(self):
        with tempfile.TemporaryDirectory() as temporary:
            staged = Path(temporary).resolve()
            (staged / "audio").mkdir()
            data = struct.pack("<2f", .25, -.5)
            (staged / "audio/test.f32").write_bytes(data)
            clip = {"status": "exported", "file": "audio/test.f32", "frames": 2,
                "channels": 1, "sample_rate": 44100, "sha256": hashlib.sha256(data).hexdigest()}
            validate_audio_pcm({"audio_clips": [clip]}, staged)
            for changed in [{"file": "audio/../../escape.f32"}, {"file": "audio\\test.f32"},
                    {"file": "audio/C:stream.f32"}, {"frames": True}, {"frames": 1},
                    {"channels": 16000001}, {"sha256": "wrong"}, {"status": "unknown"}]:
                with self.subTest(changed=changed), self.assertRaises(RuntimeError):
                    validate_audio_pcm({"audio_clips": [dict(clip, **changed)]}, staged)

    def test_changed_source_receipt_is_not_published(self):
        with tempfile.TemporaryDirectory() as temporary:
            source, unity, output, workspace = self.fixture(Path(temporary).resolve())
            def run(*args, **kwargs):
                request = json.loads(Path(kwargs["env"]["X2G_CONTEXT_REQUEST"]).read_text())
                Path(request["output"]).write_text(json.dumps({"schema_version": 1, "scenes": [{"asset": "Assets/Probe.unity"}]}))
                (source / "Assets/Probe.unity").write_text("concurrent edit")
                return SimpleNamespace(returncode=0)
            with patch("inspect_unity_context.subprocess.run", side_effect=run):
                with self.assertRaisesRegex(RuntimeError, "Source changed"):
                    inspect(source, unity, ["Assets/Probe.unity"], output, workspace)
            self.assertFalse(output.exists())
            self.assertEqual((source / "Assets/Probe.unity").read_text(), "concurrent edit")
            self.assertFalse((workspace / "work").exists())


if __name__ == "__main__":
    unittest.main()
