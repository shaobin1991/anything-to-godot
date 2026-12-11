"""External asset imports must not publish misleading or unsafe output."""

import json
from pathlib import Path
import sys
import tempfile
import unittest
from unittest.mock import patch
from types import SimpleNamespace

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
from import_engine_assets import fatal_importer_errors, inventory, patch_unidot_camera, patch_unidot_nested_sequences, patch_unreal_scene_owners, prepare, validate_source

# Minimal prefix from the pinned MIT helper; full notice is in licenses/unreal-to-godot-MIT.txt.
UNREAL_IMPORTER = '''extends EditorScript
func _set_owner_recursive(node: Node, owner: Node) -> void:
	"""Recursively sets the owner on all descendants so they persist in the saved scene."""
	# If this node is a scene instance, we do not traverse into its children!
	# Godot will serialize it as an instance of the sub-scene.
	if node != owner and node.scene_file_path != "":
		return
'''


class EngineAssetTests(unittest.TestCase):
    def test_engine_errors_are_not_hidden_by_a_successful_upstream_receipt(self):
        for message in [b"SCRIPT ERROR: Invalid assignment of outline", b"ERROR: Asset depends on missing GUID"]:
            with self.subTest(message=message), tempfile.TemporaryDirectory() as temporary:
                root = Path(temporary).resolve()
                source = root / "source"
                source.mkdir()
                (source / "layout.json").write_text('{"format_version":2}')
                tool = root / "tool"
                addon = tool / "addons/unreal_importer"
                addon.mkdir(parents=True)
                (addon / "import_unreal_layout.gd").write_text(UNREAL_IMPORTER)
                (tool / "LICENSE").write_text("test license")
                def run(command, **kwargs):
                    project = Path(command[command.index("--path") + 1])
                    (project / "asset-import-result.json").write_text('{"completed":true,"engine":{}}')
                    return SimpleNamespace(returncode=0, stdout=message, stderr=b"")
                with patch("import_engine_assets.require_godot_options"), patch("import_engine_assets.subprocess.run", side_effect=run):
                    with self.assertRaisesRegex(RuntimeError, "engine/script errors"):
                        prepare("unreal-layout", source, tool, sys.executable, root / "target", root / "workspace")
                self.assertFalse((root / "target").exists())
                self.assertFalse((root / "workspace/work").exists())

    def test_only_recognized_editor_shutdown_errors_are_nonfatal(self):
        known = b"ERROR: 2 RID allocations of type 'Mesh' were leaked at exit.\nERROR: 3 resources still in use at exit (run with --verbose for details).\nERROR: Pages in use exist at exit in PagedAllocator: Mesh"
        self.assertEqual(fatal_importer_errors(known, b""), [])
        self.assertEqual(fatal_importer_errors(known, b"ERROR: No loader found for resource"), ["ERROR: No loader found for resource"])

    def test_unreal_uncovered_sections_fail_before_native_execution(self):
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary).resolve()
            source, tool = root / "source", root / "tool"
            source.mkdir()
            addon = tool / "addons/unreal_importer"
            addon.mkdir(parents=True)
            (addon / "import_unreal_layout.gd").write_text(UNREAL_IMPORTER)
            (tool / "LICENSE").write_text("test license")
            for section in ("cameras", "audio", "reflection_probes", "cables", "landscapes", "future_feature"):
                with self.subTest(section=section):
                    (source / "layout.json").write_text(json.dumps({"format_version": 2,
                        "actors": [{"name": "MeshActor", "components": [{"mesh_key": "Triangle"}]}],
                        "meshes": {"Triangle": {}}, section: [{"name": "Uncovered"}]}))
                    before = inventory(source)
                    with patch("import_engine_assets.subprocess.run") as run, patch("import_engine_assets.require_godot_options") as options:
                        with self.assertRaisesRegex(ValueError, section):
                            prepare("unreal-layout", source, tool, sys.executable, root / "target", root / "work")
                        run.assert_not_called()
                        options.assert_not_called()
                    self.assertFalse((root / "target").exists())
                    self.assertFalse((root / "work").exists())
                    self.assertEqual(inventory(source), before)
            for empty in (None, [], {}, False):
                (source / "layout.json").write_text(json.dumps({"format_version": 2, "cameras": empty}))
                validate_source("unreal-layout", source)
            for invalid in (0, "", "camera"):
                (source / "layout.json").write_text(json.dumps({"format_version": 2, "cameras": invalid}))
                with self.assertRaisesRegex(ValueError, "cameras"):
                    validate_source("unreal-layout", source)

    def test_unreal_owner_patch_records_provenance_and_rejects_drift(self):
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            path = root / "import_unreal_layout.gd"
            path.write_text(UNREAL_IMPORTER)
            result = patch_unreal_scene_owners(root)
            self.assertEqual(result["rule"], "unreal.layout.scene-instance-overrides")
            self.assertNotEqual(result["source_sha256"], result["patched_sha256"])
            self.assertIn('owner.set_editable_instance(node, true)', path.read_text())
            for text in (path.read_text(), UNREAL_IMPORTER.replace('node.scene_file_path != ""', 'node.scene_file_path.is_empty()')):
                path.write_text(text)
                before = path.read_bytes()
                with self.assertRaisesRegex(ValueError, "revision"):
                    patch_unreal_scene_owners(root)
                self.assertEqual(path.read_bytes(), before)

    def test_export_rejects_schema_gaps_and_escaping_gltf_dependency(self):
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary).resolve()
            layout = root / "layout.json"
            layout.write_text('{"format_version":1}')
            with self.assertRaisesRegex(ValueError, "format_version"):
                validate_source("unreal-layout", root)
            layout.write_text('{"format_version":2,"landscapes":[{}]}')
            with self.assertRaisesRegex(ValueError, "Uncovered"):
                validate_source("unreal-layout", root)
            layout.write_text('{"format_version":2}')
            (root / "mesh.gltf").write_text('{"buffers":[{"uri":"../private.bin"}]}')
            with self.assertRaisesRegex(ValueError, "dependency"):
                validate_source("unreal-layout", root)

    def test_camera_patch_is_scoped_and_does_not_silently_patch_another_revision(self):
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            path = root / "object_adapter.gd"
            path.write_text('outdict["size"] = min(0.000011, uprops.get("orthographic size"))')
            result = patch_unidot_camera(root)
            self.assertEqual(result["rule"], "unity.unidot.camera-size")
            self.assertIn('2.0 * float(', path.read_text())
            before = path.read_bytes()
            with self.assertRaisesRegex(ValueError, "revision"):
                patch_unidot_camera(root)
            self.assertEqual(path.read_bytes(), before)

    def test_nested_sequence_patch_rejects_drift_and_reapplication(self):
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            path = root / "yaml_parser.gd"
            path.write_text("unrecognized parser")
            with self.assertRaisesRegex(ValueError, "revision"):
                patch_unidot_nested_sequences(root)
            self.assertEqual(path.read_text(), "unrecognized parser")
            path.write_text('\n\t\tif line_plain.begins_with("- ") and obj_key_match != null:\n')
            result = patch_unidot_nested_sequences(root)
            self.assertEqual(result["rule"], "unity.unidot.nested-sequence")
            self.assertIn('while line_plain.begins_with("- - "):', path.read_text())
            before = path.read_bytes()
            with self.assertRaisesRegex(ValueError, "revision"):
                patch_unidot_nested_sequences(root)
            self.assertEqual(path.read_bytes(), before)

    def test_missing_fresh_receipt_does_not_publish_and_scratch_is_cleaned(self):
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            source, tool = root / "source", root / "tool"
            source.mkdir()
            (source / "layout.json").write_text('{"format_version":2}')
            addon = tool / "addons/unreal_importer"
            addon.mkdir(parents=True)
            (addon / "import_unreal_layout.gd").write_text(UNREAL_IMPORTER)
            (tool / "LICENSE").write_text("test license")
            before = inventory(source.resolve())
            output, workspace = root / "target", root / "scratch"
            with patch("import_engine_assets.require_godot_options"), patch("import_engine_assets.subprocess.run") as run:
                run.return_value.returncode = 0
                run.return_value.stdout = b""
                run.return_value.stderr = b""
                with self.assertRaises(FileNotFoundError):
                    prepare("unreal-layout", source, tool, sys.executable, output, workspace)
                self.assertEqual(run.call_count, 2)
            self.assertFalse(output.exists())
            self.assertFalse((workspace / "work").exists())
            self.assertEqual(inventory(source.resolve()), before)
            self.assertEqual(json.loads((workspace / "report.json").read_text())["status"], "failed")

    def test_existing_target_and_overlapping_paths_are_preserved(self):
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            source = root / "source"
            source.mkdir()
            target = root / "target"
            target.mkdir()
            (target / "user.txt").write_text("authored")
            with self.assertRaisesRegex(ValueError, "already exists"):
                prepare("unreal-layout", source, root / "tool", sys.executable, target, root / "scratch")
            with self.assertRaisesRegex(ValueError, "overlaps"):
                prepare("unreal-layout", source, root / "tool", sys.executable, source / "target", root / "scratch")
            self.assertEqual((target / "user.txt").read_text(), "authored")


if __name__ == "__main__":
    unittest.main()
