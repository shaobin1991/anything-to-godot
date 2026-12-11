import json
from pathlib import Path
import tempfile
import unittest
from test_cli import ROOT
import sys

sys.path.insert(0, str(ROOT / "src"))
from anything_to_godot.creator_prefabs import PrefabReader
from anything_to_godot.creator_scene import prepare_scene


class CreatorSceneTests(unittest.TestCase):
    def test_particle_dependencies_are_collected_separately_from_mesh_materials(self):
        with tempfile.TemporaryDirectory() as temporary:
            base = Path(temporary)
            project = base / "source"
            library = project / "library"
            library.mkdir(parents=True)
            texture_uuid = "11111111-1111-1111-1111-111111111111"
            material_uuid = "22222222-2222-2222-2222-222222222222"
            scene_uuid = "33333333-3333-3333-3333-333333333333"
            image = project / "assets" / "particle.png"
            image.parent.mkdir()
            image.write_bytes(b"fixture texture bytes")
            material = {"__type__": "cc.Material", "_props": [{"mainTexture": {
                "__uuid__": texture_uuid, "__expectedType__": "cc.Texture2D"}}]}
            document = [{"__type__": "cc.SceneAsset", "scene": {"__id__": 1}},
                        {"__type__": "cc.Scene", "_name": "scene", "_children": [],
                         "_components": [{"__id__": 2}]},
                        {"__type__": "cc.ParticleSystem", "node": {"__id__": 1},
                         "_materials": [None, {"__uuid__": material_uuid}],
                         "renderer": {"_mainTexture": {"__uuid__": texture_uuid}}}]
            for uuid, data in [(scene_uuid, document), (material_uuid, material)]:
                path = library / uuid[:2] / (uuid + ".json")
                path.parent.mkdir(exist_ok=True)
                path.write_text(json.dumps(data), encoding="utf-8")
            reader = PrefabReader(project, library, {texture_uuid: {
                "path": "assets/particle.png", "importer": "image"}}, {})
            physics_path = project / "settings/v2/packages/project.json"
            physics_path.parent.mkdir(parents=True)
            physics_path.write_text(json.dumps({"physics": {"gravity": {"x": 1, "y": -20, "z": 3}}}), encoding="utf-8")
            report = prepare_scene(reader, scene_uuid, base / "output")
            result = json.loads((base / "output/scene-data.json").read_text(encoding="utf-8"))
            self.assertEqual(result["particle_materials"], {material_uuid: material})
            self.assertEqual(result["materials"], {})
            self.assertEqual(report["counts"]["textures"], 1)
            self.assertEqual(report["missing_assets"], [])
            self.assertEqual((base / "output/assets/particle.png").read_bytes(), image.read_bytes())
            self.assertEqual(result["texture_imports"], {"res://assets/particle.png": {
                "compress/mode": 0, "detect_3d/compress_to": 0,
                "process/fix_alpha_border": False, "process/premult_alpha": False}})
            sidecar = (base / "output/assets/particle.png.import").read_text(encoding="utf-8")
            self.assertIn('importer="texture"', sidecar)
            self.assertIn('process/fix_alpha_border=false', sidecar)
            self.assertIn('detect_3d/compress_to=0', sidecar)
            self.assertIn("serialized/" + material_uuid, report["source_hashes"])
            self.assertEqual(result["physics_gravity"], [1, -20, 3])
            self.assertEqual(result["particle_gravity"], [0, -9.8, 0])
            self.assertEqual(result["animation_clock"], {"source_version": None, "first_update_zero": False})
            self.assertIsNone(result["source_creator_version"])
            self.assertIn("settings/v2/packages/project.json", report["source_hashes"])
            self.assertTrue((base / "output/creator_particles.gd").is_file())
            self.assertTrue((base / "output/creator_particle.gdshader").is_file())
            self.assertTrue((base / "output/creator_animation_player.gd").is_file())
            self.assertEqual((base / "output/GODOT_LICENSE.txt").read_bytes(),
                             (ROOT / "src/anything_to_godot/runtime/GODOT_LICENSE.txt").read_bytes())
            for version, enabled in [("3.3.2", True), ("3.3.3", False)]:
                (project / "package.json").write_text(json.dumps({"creator": {"version": version}}), encoding="utf-8")
                port = base / ("clock-" + version)
                version_report = prepare_scene(reader, scene_uuid, port)
                clock = json.loads((port / "scene-data.json").read_text(encoding="utf-8"))["animation_clock"]
                self.assertEqual(clock, {"source_version": version, "first_update_zero": enabled})
                self.assertEqual(json.loads((port / "scene-data.json").read_text(encoding="utf-8"))["source_creator_version"],version)
                self.assertIn("package.json", version_report["source_hashes"])
            for i, package in enumerate([[], {"creator": None}, {"creator": {"version": 3}}]):
                (project / "package.json").write_text(json.dumps(package), encoding="utf-8")
                rejected = base / ("invalid-package-" + str(i))
                with self.assertRaisesRegex(ValueError, "Creator package"):
                    prepare_scene(reader, scene_uuid, rejected)
                self.assertFalse(rejected.exists())
            (project / "package.json").write_text(json.dumps({"creator": {"version": "3.3.2"}}), encoding="utf-8")
            physics_path.write_text(json.dumps({"physics": {"gravity": {"x": "invalid", "y": 0, "z": 0}}}), encoding="utf-8")
            with self.assertRaisesRegex(ValueError, "gravity"):
                prepare_scene(reader, scene_uuid, base / "invalid")
            self.assertFalse((base / "invalid").exists())

    def test_preparation_keeps_source_and_notices_and_refuses_overwrite(self):
        with tempfile.TemporaryDirectory() as temporary:
            base = Path(temporary)
            project = base / "source"
            library = project / "library"
            uuid = "44444444-4444-4444-4444-444444444444"
            path = library / "44" / (uuid + ".json")
            path.parent.mkdir(parents=True)
            source = json.dumps([{"__type__": "cc.SceneAsset", "scene": {"__id__": 1}},
                                 {"__type__": "cc.Scene", "_name": "scene", "_children": [], "_components": []}])
            path.write_text(source, encoding="utf-8")
            (project / "LICENSE").write_text("Fixture notice", encoding="utf-8")
            reader = PrefabReader(project, library, {}, {})
            output = base / "output"
            report = prepare_scene(reader, uuid, output)
            self.assertEqual(report["counts"]["trees"], 1)
            self.assertEqual(report["verification"], "not_run")
            self.assertEqual((output / "source-notices/LICENSE").read_text(encoding="utf-8"), "Fixture notice")
            self.assertEqual(path.read_text(encoding="utf-8"), source)
            self.assertEqual(json.loads((output / "scene-data.json").read_text(encoding="utf-8"))["trees"]["scene"]["properties"]["_name"], "scene")
            with self.assertRaisesRegex(ValueError, "new directory"):
                prepare_scene(reader, uuid, output)
            with self.assertRaisesRegex(ValueError, "separate"):
                prepare_scene(reader, uuid, project / "nested")
