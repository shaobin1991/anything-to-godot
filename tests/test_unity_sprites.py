"""Bounded Sprite drafts must keep identity and reject stale or escaping inputs."""

import hashlib
import json
from pathlib import Path
import struct
import sys
import tempfile
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
from draft_unity_sprites import draft, camera_settings, material_gap
from inspect_unity_context import inventory


class UnitySpriteTests(unittest.TestCase):
    def fixture(self, root):
        source = root / "source"
        (source / "Assets").mkdir(parents=True)
        (source / "Assets/Main.unity").write_text("synthetic scene")
        texture = source / "Assets/Sprites.png"
        texture.write_bytes(b"\x89PNG\r\n\x1a\n\0\0\0\rIHDR" + struct.pack(">II", 16, 32))
        record = {"object_id": "sprite-id", "hierarchy": "0:Sprite", "asset": "Assets/Sprites.png", "local_id": "-8979658097689788454",
                  "packed": False, "planar": True, "draw_mode": "Simple", "mask_interaction": "None", "property_block": False,
                  "sorting_group": False, "material_shader": "Sprites/Default", "material_name": "Sprites-Default", "material_asset": "", "texture_width": 16,
                  "shader_asset": "Resources/unity_builtin_extra", "material_keywords": [], "material_queue": 3000,
                  "material_tint": {"r": 1, "g": 1, "b": 1, "a": 1}, "material_uv_scale": {"x": 1, "y": 1},
                  "material_renderer_color": {"r": 1, "g": 1, "b": 1, "a": 1}, "material_flip": {"x": 1, "y": 1, "z": 1, "w": 1},
                  "material_uv_offset": {"x": 0, "y": 0}, "material_external_alpha": 0, "material_pixel_snap": False,
                  "material_texture_override": False, "source_width": 16, "source_height": 32,
                  "texture_height": 32, "rect": {"serializedVersion": "2", "x": 2, "y": 3, "width": 4, "height": 5}, "pivot": {"x": 1, "y": 2},
                  "pixels_per_unit": 4, "world_position": {"x": 2, "y": 3, "z": 0}, "basis_x": {"x": 1, "y": 0, "z": 0},
                  "basis_y": {"x": 0, "y": 1, "z": 0}, "sorting_layer": 0, "sorting_order": 2, "visible": True,
                  "flip_x": True, "flip_y": False, "layer": 0, "color": {"r": 1, "g": .5, "b": .25, "a": 1}}
        scene = {"asset": "Assets/Main.unity", "sha256": hashlib.sha256((source / "Assets/Main.unity").read_bytes()).hexdigest(),
                 "sprites": [record], "dependencies": [{"asset": record["asset"], "sha256": hashlib.sha256(texture.read_bytes()).hexdigest(),
                 "objects": [{"local_id": record["local_id"], "type": "UnityEngine.Sprite"}]}]}
        folder = root / "context"
        folder.mkdir()
        context = folder / "unity-context.json"
        context.write_text(json.dumps({"schema_version": 1, "engine": "2021.3.45f2", "scenes": [scene]}))
        (folder / "source-inventory.json").write_text(json.dumps(inventory(source)))
        return source, context, record, scene

    def camera(self):
        return {"object_id": "camera-id", "hierarchy": "1:Camera", "active": True, "orthographic": True,
                "standard_projection": True, "standard_view": True, "standard_aspect": True, "target_texture": False,
                "position": {"x": 1, "y": 2, "z": -10}, "right": {"x": 1, "y": 0, "z": 0},
                "up": {"x": 0, "y": 1, "z": 0}, "forward": {"x": 0, "y": 0, "z": 1}, "scale": {"x": 1, "y": 1, "z": 1},
                "width": 1280, "height": 720, "aspect": 1280 / 720, "size": 5, "near": .3, "far": 100,
                "rect": {"x": 0, "y": 0, "width": 1, "height": 1}, "culling_mask": -1,
                "clear_flags": "SolidColor", "background": {"r": .1, "g": .2, "b": .3, "a": 1}}

    def test_camera_zoom_reference_resolution_and_static_culling(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp).resolve()
            source, context, record, scene = self.fixture(root)
            camera = self.camera()
            camera["culling_mask"] = 0
            data = json.loads(context.read_text())
            data["scenes"][0]["cameras"] = [camera]
            context.write_text(json.dumps(data))
            report = draft(source, context, scene["asset"], root / "target", root / "scratch", camera=True)
            self.assertEqual(report["camera"]["zoom"], .72)
            text = (root / "target/Sprites.tscn").read_text()
            self.assertIn('position = Vector2(100, -200)', text)
            self.assertIn('ignore_rotation = false', text)
            self.assertIn('zoom = Vector2(0.72, 0.72)', text)
            self.assertIn('visible = false', text)
            self.assertIn('window/size/viewport_width=1280', (root / "target/project.godot").read_text())
            self.assertFalse((root / "scratch/work").exists())
            data["scenes"][0]["cameras"][0]["culling_mask"] = -1
            data["scenes"][0]["sprites"][0]["world_position"]["z"] = 500
            context.write_text(json.dumps(data))
            draft(source, context, scene["asset"], root / "clipped", root / "scratch", camera=True)
            self.assertIn('visible = false', (root / "clipped/Sprites.tscn").read_text())

    def test_uncovered_camera_modes_are_rejected(self):
        for key, value in [("orthographic", False), ("standard_projection", False), ("standard_view", False),
                           ("standard_aspect", False), ("target_texture", True), ("size", 0), ("height", 0), ("aspect", 1)]:
            with self.subTest(key=key):
                camera = self.camera()
                camera[key] = value
                with self.assertRaises(ValueError):
                    camera_settings({"cameras": [camera]})
        camera = self.camera()
        camera["rect"]["width"] = .5
        with self.assertRaisesRegex(ValueError, "Partial"):
            camera_settings({"cameras": [camera]})
        with self.assertRaisesRegex(ValueError, "exactly one"):
            camera_settings({"cameras": [self.camera(), self.camera()]})

    def test_region_pivot_units_identity_and_new_output(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp).resolve()
            source, context, record, scene = self.fixture(root)
            report = draft(source, context, scene["asset"], root / "target", root / "scratch")
            text = (root / "target/Sprites.tscn").read_text()
            self.assertIn('region_rect = Rect2(2, 24, 4, 5)', text)
            self.assertIn('offset = Vector2(-1, -3)', text)
            self.assertIn('scale = Vector2(-25, 25)', text)
            self.assertIn('Transform2D(1, 0, 0, 1, 200, -300)', text)
            self.assertEqual(report["mapping"][0]["local_id"], record["local_id"])
            self.assertFalse(report["behavior_verified"])
            self.assertFalse((root / "scratch/work").exists())
            with self.assertRaises(FileExistsError):
                draft(source, context, scene["asset"], root / "target", root / "scratch")

    def test_stale_texture_does_not_publish(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp).resolve()
            source, context, _, scene = self.fixture(root)
            (source / "Assets/Sprites.png").write_bytes(b"changed")
            with self.assertRaisesRegex(ValueError, "differs"):
                draft(source, context, scene["asset"], root / "target", root / "scratch")
            self.assertFalse((root / "target").exists())

    def test_material_asset_tint_is_multiplied_and_source_changes_are_rejected(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp).resolve()
            source, context, record, scene = self.fixture(root)
            material = source / "Assets/Tint.mat"
            material.write_text("synthetic material")
            record["material_asset"] = "Assets/Tint.mat"
            record["material_name"] = "Tint"
            record["material_tint"] = {"r": .5, "g": .25, "b": 1, "a": .75}
            data = json.loads(context.read_text())
            data["scenes"][0]["sprites"] = [record]
            data["scenes"][0]["dependencies"].append({"asset": "Assets/Tint.mat", "sha256": hashlib.sha256(material.read_bytes()).hexdigest()})
            context.write_text(json.dumps(data))
            context.with_name("source-inventory.json").write_text(json.dumps(inventory(source)))
            result = draft(source, context, scene["asset"], root / "target", root / "scratch")
            self.assertIn('modulate = Color(0.5, 0.125, 0.25, 0.75)', (root / "target/Sprites.tscn").read_text())
            self.assertEqual(result["mapping"][0]["material_asset"], "Assets/Tint.mat")
            material.write_text("changed tint")
            with self.assertRaisesRegex(ValueError, "inventory differs"):
                draft(source, context, scene["asset"], root / "another", root / "scratch")

    def test_material_modes_do_not_become_supported_by_renaming(self):
        with tempfile.TemporaryDirectory() as temp:
            _, _, record, _ = self.fixture(Path(temp).resolve())
            for key, value in [("shader_asset", "Assets/Fake.shader"), ("material_pixel_snap", True),
                               ("material_queue", 2000), ("material_texture_override", True),
                               ("material_keywords", ["CUSTOM_ON"]), ("material_external_alpha", 1),
                               ("material_renderer_color", {"r": 0, "g": 1, "b": 1, "a": 1}),
                               ("material_uv_scale", {"x": 2, "y": 1})]:
                with self.subTest(key=key):
                    changed = {**record, key: value}
                    self.assertIsNotNone(material_gap(changed))
            self.assertIsNone(material_gap({**record, "material_keywords": ["ETC1_EXTERNAL_ALPHA"]}))

    def test_jpeg_preserves_original_resolution_with_native_import_units(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp).resolve()
            source, context, record, scene = self.fixture(root)
            jpeg = source / "Assets/Photo.jpeg"
            jpeg.write_bytes(b"\xff\xd8synthetic native-imported image\xff\xd9")
            record.update(asset="Assets/Photo.jpeg", source_width=32, source_height=96)
            data = json.loads(context.read_text())
            data["scenes"][0]["sprites"] = [record]
            data["scenes"][0]["dependencies"] = [{"asset": record["asset"], "sha256": hashlib.sha256(jpeg.read_bytes()).hexdigest(), "objects": [{"local_id": record["local_id"], "type": "UnityEngine.Sprite"}]}]
            context.write_text(json.dumps(data))
            context.with_name("source-inventory.json").write_text(json.dumps(inventory(source)))
            report = draft(source, context, scene["asset"], root / "target", root / "scratch")
            text = (root / "target/Sprites.tscn").read_text()
            self.assertIn('region_rect = Rect2(4, 72, 8, 15)', text)
            self.assertIn('offset = Vector2(-2, -9)', text)
            self.assertIn('scale = Vector2(-12.5, 8.33333333333)', text)
            self.assertEqual((root / "target/textures/0.jpeg").read_bytes(), jpeg.read_bytes())
            self.assertEqual(report["texture_resolution_differences"][0]["source_size"], [32, 96])

    def test_changed_meta_is_stale_and_property_blocks_remain_explicit(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp).resolve()
            source, context, record, scene = self.fixture(root)
            data = json.loads(context.read_text())
            data["scenes"][0]["sprites"][0]["property_block"] = True
            context.write_text(json.dumps(data))
            report = draft(source, context, scene["asset"], root / "target", root / "scratch")
            self.assertEqual(report["unconverted_property_blocks"], [record["object_id"]])
            (source / "Assets/Sprites.png.meta").write_text("changed importer")
            with self.assertRaisesRegex(ValueError, "inventory differs"):
                draft(source, context, scene["asset"], root / "another", root / "scratch")

    def test_uncovered_sprites_are_not_silently_accepted(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp).resolve()
            source, context, record, scene = self.fixture(root)
            record["packed"] = True
            data = json.loads(context.read_text())
            data["scenes"][0]["sprites"] = [record]
            context.write_text(json.dumps(data))
            with self.assertRaisesRegex(ValueError, "No covered"):
                draft(source, context, scene["asset"], root / "target", root / "scratch")
            self.assertFalse((root / "target").exists())

    def test_escaped_texture_path_and_overlapping_output_are_rejected(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp).resolve()
            source, context, record, scene = self.fixture(root)
            with self.assertRaisesRegex(ValueError, "overlap"):
                draft(source, context, scene["asset"], source / "port", root / "scratch")
            data = json.loads(context.read_text())
            data["scenes"][0]["sprites"][0]["asset"] = "Assets/../../private.png"
            context.write_text(json.dumps(data))
            with self.assertRaisesRegex(ValueError, "Assets"):
                draft(source, context, scene["asset"], root / "target", root / "scratch")


if __name__ == "__main__":
    unittest.main()
