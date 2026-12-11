"""Synthetic Creator 2.4 documents exercise the exported scene contract."""
import json
from pathlib import Path
import sys
import tempfile
import unittest

from test_cli import ROOT, invoke
sys.path.insert(0, str(ROOT / "src"))
from anything_to_godot.creator2d import draft_project


class Creator2DDraftTests(unittest.TestCase):
    def test_unassigned_custom_properties_are_advisory_without_guessing_requiredness(self):
        with tempfile.TemporaryDirectory() as directory:
            source, objects = self.fixture(directory)
            objects[4]["_components"].append({"__id__": len(objects)})
            objects.append({"__type__": "custom-script-id", "node": {"__id__": 4},
                            "ticketPage": None, "optionalTarget": None, "_private": None,
                            "emptyList": [], "emptyObject": {}, "zero": 0, "disabled": False})
            (source / "assets/Test.fire").write_text(json.dumps(objects), encoding="utf-8")
            before = (source / "assets/Test.fire").read_bytes()
            report = draft_project(source, Path(directory) / "draft")
            diagnostics = report["scenes"]["assets/Test.fire"]["diagnostics"]
            unassigned = [entry for entry in diagnostics if "properties" in entry]
            self.assertEqual(len(unassigned), 1)
            self.assertEqual(unassigned[0]["object"], 8)
            self.assertEqual(unassigned[0]["properties"], ["optionalTarget", "ticketPage"])
            self.assertIn("unknown", unassigned[0]["reason"])
            self.assertTrue(any(entry["reason"] == "Component not executed: custom-script-id" for entry in diagnostics))
            self.assertEqual((source / "assets/Test.fire").read_bytes(), before)

    def test_multiline_label_preserves_wrap_and_reports_unsupported_shrink(self):
        with tempfile.TemporaryDirectory() as directory:
            source, objects = self.fixture(directory)
            for index, (enabled, overflow, wrapped) in enumerate([
                (True, 3, True), (False, 3, False), (True, 0, False),
                (True, 1, True), (True, 2, True),
            ]):
                with self.subTest(enabled=enabled, overflow=overflow):
                    objects[6].update({"_string": "A description wider than its authored label box.",
                                       "_enableWrapText": enabled, "_N$overflow": overflow})
                    (source / "assets/Test.fire").write_text(json.dumps(objects), encoding="utf-8")
                    output = Path(directory) / f"draft-{index}"
                    report = draft_project(source, output)
                    scene = report["scenes"]["assets/Test.fire"]
                    text = (output / scene["target"]).read_text(encoding="utf-8")
                    self.assertEqual("autowrap_mode = 3" in text, wrapped)
                    self.assertEqual(any("Shrink-to-fit" in str(item) for item in scene["diagnostics"]), overflow == 2)
                    self.assertEqual(any("Content-sized text" in str(item) for item in scene["diagnostics"]), overflow == 0)
                    self.assertEqual(any("Resize-height text" in str(item) for item in scene["diagnostics"]), overflow == 3)

    def fixture(self, directory):
        root = Path(directory) / "source"
        (root / "assets").mkdir(parents=True)
        (root / "project.json").write_text('{"engine":"cocos-creator-js","version":"2.4.11"}', encoding="utf-8")
        # The offline test never asks an engine to load this sentinel image.
        (root / "assets/image.png").write_bytes(b"source-image-sentinel")
        (root / "assets/image.png.meta").write_text(json.dumps({"uuid": "image", "width": 100, "height": 80, "subMetas": {"frame": {"uuid": "frame", "width": 40, "height": 20, "rawWidth": 100, "rawHeight": 80, "trimX": 10, "trimY": 20}}}), encoding="utf-8")
        objects = [
            {"__type__": "cc.SceneAsset", "scene": {"__id__": 1}},
            {"__type__": "cc.Scene", "_children": [{"__id__": 2}]},
            {"__type__": "cc.Node", "_name": "Canvas", "_parent": {"__id__": 1}, "_children": [{"__id__": 4}], "_components": [{"__id__": 3}]},
            {"__type__": "cc.Canvas", "_designResolution": {"width": 720, "height": 1280}},
            {"__type__": "cc.Node", "_name": 'text "node"', "_active": False, "_parent": {"__id__": 2}, "_children": [], "_components": [{"__id__": 5}, {"__id__": 6}, {"__id__": 7}], "_trs": {"array": [12, 34, 0, 0, 0, 0, 1, 2, 3, 1]}, "_contentSize": {"width": 200, "height": 160}, "_anchorPoint": {"x": 0, "y": 1}},
            {"__type__": "cc.Sprite", "_spriteFrame": {"__uuid__": "frame"}, "_sizeMode": 0},
            {"__type__": "cc.Label", "_string": 'line one\n"two"', "_fontSize": 24},
            {"__type__": "cc.Widget"},
        ]
        (root / "assets/Test.fire").write_text(json.dumps(objects), encoding="utf-8")
        return root, objects

    def test_cli_preserves_hierarchy_trim_anchor_text_and_declares_unexecuted_components(self):
        with tempfile.TemporaryDirectory() as directory:
            source, _ = self.fixture(directory)
            before = {p.relative_to(source).as_posix(): p.read_bytes() for p in source.rglob("*") if p.is_file()}
            output = Path(directory) / "draft"
            result = invoke("draft-creator2d", "--source", str(source), "--output", str(output))
            self.assertEqual(result.returncode, 0, result.stderr)
            report = json.loads(result.stdout)
            scene = report["scenes"]["assets/Test.fire"]
            text = (output / scene["target"]).read_text(encoding="utf-8")
            self.assertEqual(scene["nodes"]["4"]["path"], "Node_2/Node_4")
            self.assertIn("position = Vector2(12, -34)", text)
            self.assertIn("scale = Vector2(2, 3)", text)
            self.assertIn("position = Vector2(100, 80)", text)
            self.assertIn("scale = Vector2(5, 8)", text)
            self.assertIn('text = "line one\\n\\"two\\""', text)
            self.assertIn("visible = false", text)
            self.assertIn({"object": 7, "reason": "Component not executed: cc.Widget"}, scene["diagnostics"])
            self.assertEqual(report["verification"], "not_run")
            self.assertEqual((output / "assets/image.png").read_bytes(), b"source-image-sentinel")
            self.assertEqual(before, {p.relative_to(source).as_posix(): p.read_bytes() for p in source.rglob("*") if p.is_file()})

    def test_atlas_coordinates_do_not_move_sprite_and_rotation_swaps_region_axes(self):
        with tempfile.TemporaryDirectory() as directory:
            source, objects = self.fixture(directory)
            atlas = {"uuid": "atlas", "rawTextureUuid": "image", "subMetas": {
                "portrait": {"uuid": "portrait", "width": 40, "height": 20,
                             "rawWidth": 100, "rawHeight": 80, "trimX": 50, "trimY": 60,
                             "offsetX": 7, "offsetY": -3, "rotated": True}}}
            (source / "assets/atlas.plist").write_bytes(b"atlas-sentinel")
            (source / "assets/atlas.plist.meta").write_text(json.dumps(atlas), encoding="utf-8")
            objects[5]["_spriteFrame"]["__uuid__"] = "portrait"
            objects[5]["_isTrimmedMode"] = False
            (source / "assets/Test.fire").write_text(json.dumps(objects), encoding="utf-8")
            output = Path(directory) / "draft"
            report = draft_project(source, output)
            text = (output / report["scenes"]["assets/Test.fire"]["target"]).read_text(encoding="utf-8")
            self.assertIn('path="res://assets/image.png"', text)
            self.assertIn("region = Rect2(50, 60, 20, 40)", text)
            self.assertIn("position = Vector2(114, 86)", text)
            self.assertIn("rotation = -1.57079632679", text)
            self.assertEqual(report["scenes"]["assets/Test.fire"]["diagnostics"], [
                {"object": 6, "reason": "Content-sized text requires runtime sizing after text changes"},
                {"object": 7, "reason": "Component not executed: cc.Widget"},
            ])
            self.assertFalse((output / "assets/atlas.plist").exists())

    def test_rotated_sliced_sprite_is_explicitly_unconverted(self):
        with tempfile.TemporaryDirectory() as directory:
            source, objects = self.fixture(directory)
            meta_path = source / "assets/image.png.meta"
            metadata = json.loads(meta_path.read_text(encoding="utf-8"))
            metadata["subMetas"]["frame"]["rotated"] = True
            meta_path.write_text(json.dumps(metadata), encoding="utf-8")
            objects[5]["_type"] = 1
            (source / "assets/Test.fire").write_text(json.dumps(objects), encoding="utf-8")
            report = draft_project(source, Path(directory) / "draft")
            self.assertIn("Rotated sliced sprite requires adaptation", str(report["scenes"]["assets/Test.fire"]["diagnostics"]))

    def test_prefab_instances_keep_local_origin_instead_of_scene_height(self):
        with tempfile.TemporaryDirectory() as directory:
            source, _ = self.fixture(directory)
            objects = [
                {"__type__": "cc.Prefab", "data": {"__id__": 1}},
                {"__type__": "cc.Node", "_name": "reusable", "_parent": None,
                 "_children": [], "_components": [],
                 "_trs": {"array": [12, 34, 0, 0, 0, 0, 1, 1, 1, 1]}},
            ]
            (source / "assets/Reusable.prefab").write_text(json.dumps(objects), encoding="utf-8")
            output = Path(directory) / "draft"
            report = draft_project(source, output)
            text = (output / report["scenes"]["assets/Reusable.prefab"]["target"]).read_text(encoding="utf-8")
            self.assertIn('name="ImportedScene" type="Node2D"]\nposition = Vector2(0, 0)', text)
            self.assertIn("position = Vector2(12, -34)", text)

    def test_sprite_size_mode_updates_shared_node_geometry_independently_of_trim(self):
        for mode, width, height in [(0, 200, 160), (1, 40, 20), (2, 100, 80), (None, 40, 20)]:
            with self.subTest(mode=mode), tempfile.TemporaryDirectory() as directory:
                source, objects = self.fixture(directory)
                if mode is None: del objects[5]["_sizeMode"]
                else: objects[5]["_sizeMode"] = mode
                (source / "assets/Test.fire").write_text(json.dumps(objects), encoding="utf-8")
                output = Path(directory) / "draft"
                report = draft_project(source, output)
                text = (output / report["scenes"]["assets/Test.fire"]["target"]).read_text(encoding="utf-8")
                self.assertIn(f"position = Vector2({width // 2}, {height // 2})", text)
                # A label on the same node sees the effective node size too.
                self.assertIn(f"offset_right = {width}", text)
                self.assertIn(f"offset_bottom = {height}", text)

    def test_empty_sprite_frame_is_advisory_without_inventing_a_renderer(self):
        for missing in [False, True]:
            with self.subTest(missing=missing), tempfile.TemporaryDirectory() as directory:
                source, objects = self.fixture(directory)
                if missing:
                    objects[5].pop("_spriteFrame")
                else:
                    objects[5]["_spriteFrame"] = None
                scene = source / "assets/Test.fire"
                scene.write_text(json.dumps(objects), encoding="utf-8")
                before = scene.read_bytes()
                output = Path(directory) / "draft"
                report = draft_project(source, output)
                result = report["scenes"]["assets/Test.fire"]
                self.assertIn({"object": 5, "reason": "Sprite has no serialized frame; runtime assignment requires review"}, result["diagnostics"])
                text = (output / result["target"]).read_text(encoding="utf-8")
                self.assertNotIn('name="Sprite_5"', text)
                self.assertEqual(scene.read_bytes(), before)

    def test_runtime_frame_manifest_keeps_unreferenced_frames_and_ambiguous_aliases(self):
        with tempfile.TemporaryDirectory() as directory:
            source, _ = self.fixture(directory)
            meta = source / "assets/image.png.meta"
            data = json.loads(meta.read_text(encoding="utf-8"))
            data["subMetas"]["frame"]["importer"] = "sprite-frame"
            data["subMetas"]["runtime_only"] = {"uuid": "runtime", "importer": "sprite-frame", "width": 7, "height": 9, "trimX": 2, "trimY": 3}
            meta.write_text(json.dumps(data), encoding="utf-8")
            (source / "assets/other.png").write_bytes(b"another-source-image")
            (source / "assets/other.png.meta").write_text(json.dumps({"uuid": "other", "subMetas": {"frame": {"uuid": "other-frame", "importer": "sprite-frame", "width": 4, "height": 5}}}), encoding="utf-8")
            output = Path(directory) / "draft"
            report = draft_project(source, output)
            manifest = json.loads((output / report["sprite_frames"]).read_text(encoding="utf-8"))
            self.assertEqual(manifest["frames"]["runtime"]["frame"]["width"], 7)
            self.assertEqual(manifest["frames"]["runtime"]["texture"], "assets/image.png")
            self.assertEqual(set(manifest["aliases"]["frame"]), {"frame", "other-frame"})
            self.assertEqual((output / "assets/other.png").read_bytes(), b"another-source-image")
            self.assertEqual(manifest["verification"], "not_run")

    def test_unresolved_frame_is_diagnostic_and_cycles_publish_nothing(self):
        with tempfile.TemporaryDirectory() as directory:
            source, objects = self.fixture(directory)
            objects[5]["_spriteFrame"]["__uuid__"] = "missing"
            (source / "assets/Test.fire").write_text(json.dumps(objects), encoding="utf-8")
            output = Path(directory) / "draft"
            report = draft_project(source, output)
            self.assertIn("Unresolved sprite texture: missing", str(report["scenes"]["assets/Test.fire"]["diagnostics"]))
            with self.assertRaises(ValueError):
                draft_project(source, output)
            objects[4]["_children"] = [{"__id__": 2}]
            (source / "assets/Test.fire").write_text(json.dumps(objects), encoding="utf-8")
            failed = Path(directory) / "failed"
            with self.assertRaisesRegex(ValueError, "cyclic"):
                draft_project(source, failed)
            self.assertFalse(failed.exists())
