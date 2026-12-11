"""Creator inventory must preserve overrides and reject misleading references."""

import json
from pathlib import Path
import tempfile
import unittest
import sys

from test_cli import ROOT, invoke

sys.path.insert(0, str(ROOT / "src"))
from anything_to_godot.creator_inspection import expand_uuid, inspect_project


class CreatorInspectionTests(unittest.TestCase):
    def test_legacy_project_indexes_fire_scenes_and_script_references_without_package(self):
        with tempfile.TemporaryDirectory() as directory:
            root = self.project(directory)
            (root / "package.json").unlink()
            (root / "project.json").write_text(json.dumps({"engine": "cocos-creator-js", "version": "2.4.11"}), encoding="utf-8")
            # A legacy project's npm manifest is not its Creator metadata.
            (root / "package.json").write_text('{"name":"legacy-game","dependencies":{}}', encoding="utf-8")
            (root / "assets/Player.ts").rename(root / "assets/Player.js")
            (root / "assets/Player.ts.meta").rename(root / "assets/Player.js.meta")
            scene = root / "assets/legacy.fire"
            scene.write_text(json.dumps([{"__type__": "cc.SceneAsset", "scene": {"__id__": 1}}, {"__type__": "cc.Scene"}, {"__type__": "fcmR3XADNLgJ1ByKhqcC5Z"}]), encoding="utf-8")
            before = {str(p): p.read_bytes() for p in root.rglob("*") if p.is_file()}
            output = Path(directory) / "inspection"
            report = inspect_project(root, output)
            self.assertEqual(report["source_version"], "2.4.11")
            self.assertEqual(report["script_types"]["fcmR3XADNLgJ1ByKhqcC5Z"], "assets/Player.js")
            self.assertIn("project.json", report["source_hashes"])
            self.assertFalse(report["conversion_available"])
            self.assertEqual(json.loads((output / "documents/assets/legacy.fire.json").read_text())[0]["scene"], {"__id__": 1})
            self.assertEqual(before, {str(p): p.read_bytes() for p in root.rglob("*") if p.is_file()})

    def test_legacy_metadata_version_and_local_reference_fail_without_publishing(self):
        with tempfile.TemporaryDirectory() as directory:
            root = self.project(directory)
            (root / "package.json").unlink()
            output = Path(directory) / "inspection"
            for metadata in [{"engine": "cocos-creator-js", "version": "2.3.4"}, {"version": "2.4.11"}, {"engine": "cocos-creator-js", "version": 2.4}]:
                (root / "project.json").write_text(json.dumps(metadata), encoding="utf-8")
                with self.assertRaisesRegex(ValueError, "Legacy inspection"):
                    inspect_project(root, output)
                self.assertFalse(output.exists())
            (root / "project.json").write_text('{"engine":"cocos-creator-js","version":"2.4.11"}', encoding="utf-8")
            (root / "assets/legacy.fire").write_text('[{"__type__":"cc.SceneAsset","scene":{"__id__":99}}]', encoding="utf-8")
            with self.assertRaisesRegex(ValueError, "Invalid local"):
                inspect_project(root, output)
            self.assertFalse(output.exists())

    def project(self, directory: str) -> Path:
        root = Path(directory) / "source"
        (root / "assets").mkdir(parents=True)
        (root / "package.json").write_text('{"creator":{"version":"3.3.2"}}', encoding="utf-8")
        (root / "assets/Player.ts").write_text("// preserved source\n", encoding="utf-8")
        (root / "assets/Player.ts.meta").write_text(json.dumps({"uuid": "fc991dd7-0033-4b80-9d41-c8a86a702e59", "importer": "typescript"}), encoding="utf-8")
        (root / "assets/model.FBX.meta").write_text(json.dumps({"uuid": "model", "subMetas": {"mesh": {"uuid": "model@mesh", "importer": "gltf-mesh"}}}), encoding="utf-8")
        (root / "assets/Game.scene").write_text(json.dumps([
            {"__type__": "cc.Scene", "_children": [{"__id__": 1}]},
            {"__type__": "cc.Node", "_components": [{"__id__": 2}], "_prefab": {"__id__": 3}},
            {"__type__": "fcmR3XADNLgJ1ByKhqcC5Z", "asset": {"__uuid__": "model@mesh"}},
            {"__type__": "cc.PrefabInstance", "propertyOverrides": [{"propertyPath": ["_active"], "value": False}], "asset": {"__uuid__": "builtin-missing"}},
        ]), encoding="utf-8")
        (root / "assets/paint.mtl").write_text('{"__type__":"cc.Material"}', encoding="utf-8")
        return root

    def test_real_cli_indexes_script_subassets_and_preserves_override_documents(self):
        self.assertEqual(expand_uuid("fcmR3XADNLgJ1ByKhqcC5Z"), "fc991dd7-0033-4b80-9d41-c8a86a702e59")
        with tempfile.TemporaryDirectory() as directory:
            root = self.project(directory)
            output = Path(directory) / "inspection"
            before = {str(p): p.read_bytes() for p in root.rglob("*") if p.is_file()}
            result = invoke("inspect-creator", "--source", str(root), "--output", str(output), cwd=directory)
            self.assertEqual(result.returncode, 0, result.stderr)
            report = json.loads(result.stdout)
            self.assertFalse(report["conversion_available"])
            self.assertEqual(report["script_types"]["fcmR3XADNLgJ1ByKhqcC5Z"], "assets/Player.ts")
            self.assertEqual(report["unresolved_asset_references"], ["builtin-missing"])
            self.assertEqual(json.loads((output / "documents/assets/Game.scene.json").read_text())[3]["propertyOverrides"][0]["value"], False)
            self.assertEqual(json.loads((output / "documents/assets/paint.mtl.json").read_text())["__type__"], "cc.Material")
            self.assertEqual(before, {str(p): p.read_bytes() for p in root.rglob("*") if p.is_file()})

    def test_invalid_local_reference_uuid_collision_and_existing_output_publish_nothing(self):
        with tempfile.TemporaryDirectory() as directory:
            root = self.project(directory)
            output = Path(directory) / "inspection"
            for destination in [root / "inside", Path(directory)]:
                with self.assertRaises(ValueError):
                    inspect_project(root, destination)
            (root / "assets/Game.scene").write_text('[{"__type__":"cc.Scene","node":{"__id__":12}}]', encoding="utf-8")
            with self.assertRaisesRegex(ValueError, "Invalid local"):
                inspect_project(root, output)
            self.assertFalse(output.exists())
            (root / "assets/other.meta").write_text('{"uuid":"model"}', encoding="utf-8")
            with self.assertRaisesRegex(ValueError, "Duplicate UUID"):
                inspect_project(root, output)
            self.assertFalse(output.exists())


if __name__ == "__main__":
    unittest.main()
