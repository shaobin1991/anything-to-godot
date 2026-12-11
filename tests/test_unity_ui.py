"""Reference UI frames/text must preserve data without claiming runtime fidelity."""

import hashlib
import json
from pathlib import Path
import sys
import tempfile
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
from draft_unity_sprites import draft
from draft_unity_ui import write_scene, dimensions, button_bindings, activation_graph
from inspect_unity_context import inventory


class UnityUITests(unittest.TestCase):
    def test_button_binding_evidence_preserves_order_and_unresolved_targets(self):
        prefix = "m_OnClick.m_PersistentCalls.m_Calls.Array"
        def field(path, value, reference=""):
            return {"path": path, "value": value, "reference_id": reference,
                    "reference_asset": "", "type": "String", "value_supported": True}
        component = {"object_id": "button", "hierarchy": "Menu/Play",
                     "type": "UnityEngine.UI.Button, UnityEngine.UI", "fields": [field(prefix + ".size", "2")]}
        for i, method in enumerate(("SetActive", "Load")):
            base = prefix + f".data[{i}]."
            component["fields"].extend([field(base + "m_Target", "resolved", "panel" if i == 0 else "missing"),
                field(base + "m_MethodName", method), field(base + "m_Arguments.m_IntArgument", "3")])
        scene = {"nodes": [{"object_id": "panel", "hierarchy": "Menu"}], "components": [component]}
        report = button_bindings(scene)[0]
        self.assertEqual([c["fields"]["m_MethodName"]["value"] for c in report["calls"]], ["SetActive", "Load"])
        self.assertEqual(report["calls"][0]["target"]["hierarchy"], "Menu")
        self.assertIsNone(report["calls"][1]["target"])
        self.assertTrue(report["gaps"])
        self.assertFalse(report["runtime_verified"])
        component["fields"][0]["value"] = "-1"
        with self.assertRaisesRegex(ValueError, "call count"):
            button_bindings(scene)

    def test_activation_graph_retains_plain_containers_without_parsing_names(self):
        scene = {"nodes": [
            {"object_id": "child", "parent_id": "root", "hierarchy": "name/with/slash", "active_self": True},
            {"object_id": "root", "parent_id": "", "hierarchy": "root", "active_self": False}]}
        self.assertEqual(len(activation_graph(scene)["nodes"]), 2)
        scene["nodes"][1]["parent_id"] = "child"
        with self.assertRaisesRegex(ValueError, "cycle"):
            activation_graph(scene)
        scene["nodes"][1]["parent_id"] = "missing"
        with self.assertRaisesRegex(ValueError, "absent"):
            activation_graph(scene)
        del scene["nodes"][1]["parent_id"]
        self.assertTrue(activation_graph(scene)["gaps"])

    def image_scene(self):
        scene = self.scene()
        rect = scene["ui"]["rects"][0]
        rect["text"] = None
        rect["image"] = {"object_id": "image-id", "mode": "Simple", "active": True, "has_sprite": False,
            "asset": "", "packed": False, "default_material": True, "inherited_alpha": .5, "gaps": [],
            "renderer_color": {"r": 1, "g": 1, "b": 1, "a": 1},
            "vertices": [{"x": 0, "y": 30}, {"x": 0, "y": 0}, {"x": 80, "y": 0}, {"x": 80, "y": 30}],
            "uvs": [{"x": 0, "y": 0}, {"x": 0, "y": 1}, {"x": 1, "y": 1}, {"x": 1, "y": 0}],
            "colors": [{"r": .25, "g": .5, "b": .75, "a": .8}] * 4, "triangles": [0,1,2,2,3,0]}
        return scene

    def test_solid_image_preserves_mesh_uv_alpha_without_copying_an_sdk_texture(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            report = write_scene(root, self.image_scene())
            text = (root / "UI.tscn").read_text()
            self.assertEqual(report["image_count"], 1)
            self.assertIn('texcoords = PackedVector2Array(0, 1, 0, 0, 1, 0, 1, 1)', text)
            self.assertIn('modulate = Color(1, 1, 1, 0.5)', text)
            self.assertTrue((root / "unity_ui_image.gd").exists())
            self.assertFalse((root / "ui-textures").exists())

    def test_invalid_image_indices_fail_and_uncovered_textures_remain_explicit(self):
        with tempfile.TemporaryDirectory() as temp:
            scene = self.image_scene()
            image = scene["ui"]["rects"][0]["image"]
            image["triangles"][0] = 999
            with self.assertRaisesRegex(ValueError, "mesh arrays"):
                write_scene(Path(temp), scene)
            image["has_sprite"] = True
            image["asset"] = "Resources/unity_builtin_extra"
            result = write_scene(Path(temp), scene)
            self.assertEqual(result["image_count"], 0)
            self.assertIn('built-in/package', result["omitted"][0]["reason"])

    def test_stale_ui_texture_is_not_copied(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp).resolve()
            source = root / "source"
            (source / "Assets").mkdir(parents=True)
            (source / "Assets/UI.png").write_bytes(b"changed source")
            project = root / "project"
            project.mkdir()
            scene = self.image_scene()
            image = scene["ui"]["rects"][0]["image"]
            image.update(has_sprite=True, asset="Assets/UI.png", local_id="21300000")
            scene["dependencies"] = [{"asset": "Assets/UI.png", "sha256": "stale", "objects": []}]
            with self.assertRaisesRegex(ValueError, "dependency context"):
                write_scene(project, scene, source)
            self.assertFalse((project / "ui-textures").exists())

    def scene(self):
        text = {"object_id": "text-id", "content": 'hello "UI"\nline2', "font_asset": "Assets/Fonts/Unknown.ttf",
                "font_families": ["Arial"], "style": "Bold", "font_size": 18, "alignment": 4, "active": True,
                "color": {"r": .25, "g": .5, "b": .75, "a": .4}, "rich": False, "best_fit": False,
                "horizontal_wrap": True, "vertical_truncate": True, "line_spacing": 1, "gaps": []}
        rect = {"object_id": "rect-id", "hierarchy": "0:Canvas/0:Title", "sorting_order": 0, "active": True,
                "planar": True, "size": {"x": 80, "y": 30}, "basis_x": {"x": 1, "y": 0, "z": 0},
                "basis_y": {"x": 0, "y": 1, "z": 0}, "screen_corners": [{"x": 10, "y": 50}, {"x": 10, "y": 20}, {"x": 90, "y": 20}, {"x": 90, "y": 50}], "text": text}
        return {"ui": {"width": 1280, "height": 720, "measurement": "conditioned reference layout", "rects": [rect], "gaps": []}}

    def test_frame_text_quotes_alignment_style_and_no_font_copy(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            report = write_scene(root, self.scene())
            text = (root / "UI.tscn").read_text(encoding="utf-8")
            self.assertIn('Transform2D(1, 0, 0, 1, 10, 20)', text)
            self.assertIn(r'text = "hello \"UI\"\nline2"', text)
            self.assertIn('horizontal_alignment = 1', text)
            self.assertIn('vertical_alignment = 1', text)
            self.assertIn('font_weight = 700', text)
            self.assertEqual(report["text_count"], 1)
            self.assertFalse(report["fonts"][0]["copied"])
            self.assertFalse(report["typography_verified"])
            self.assertFalse(list(root.rglob("*.ttf")))

    def test_masks_markup_and_nonplanar_frames_remain_explicit(self):
        for change in ("mask", "markup", "nonplanar"):
            with self.subTest(change=change), tempfile.TemporaryDirectory() as temp:
                scene = self.scene()
                rect = scene["ui"]["rects"][0]
                if change == "mask": rect["text"]["gaps"] = ["UI masks are uncovered"]
                if change == "markup": rect["text"].update(rich=True, content="<b>Rich</b>")
                if change == "nonplanar": rect["planar"] = False
                result = write_scene(Path(temp), scene)
                self.assertEqual(result["text_count"], 0)
                self.assertTrue(result["omitted"])

    def test_bad_geometry_and_absent_context_are_rejected(self):
        with self.assertRaisesRegex(ValueError, "metadata absent"):
            dimensions({})
        with tempfile.TemporaryDirectory() as temp:
            scene = self.scene()
            scene["ui"]["rects"][0]["basis_x"]["x"] = float("nan")
            with self.assertRaisesRegex(ValueError, "geometry"):
                write_scene(Path(temp), scene)

    def test_unity_inline_null_text_record_is_not_reported_as_a_missing_text(self):
        with tempfile.TemporaryDirectory() as temp:
            scene = self.scene()
            scene["ui"]["rects"][0]["text"] = {"object_id": ""}
            result = write_scene(Path(temp), scene)
            self.assertEqual(result["text_count"], 0)
            self.assertEqual(result["omitted"], [])

    def test_ui_only_scene_publishes_new_target_and_cleans_scratch(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp).resolve()
            source, context = root / "source", root / "context"
            (source / "Assets").mkdir(parents=True)
            context.mkdir()
            asset = source / "Assets/Menu.unity"
            asset.write_text("synthetic menu")
            scene = self.scene()
            scene.update(asset="Assets/Menu.unity", sha256=hashlib.sha256(asset.read_bytes()).hexdigest(), dependencies=[], sprites=[])
            path = context / "unity-context.json"
            path.write_text(json.dumps({"schema_version": 1, "engine": "2021.3.45f2", "scenes": [scene]}))
            (context / "source-inventory.json").write_text(json.dumps(inventory(source)))
            result = draft(source, path, scene["asset"], root / "target", root / "scratch", ui=True)
            self.assertEqual(result["ui"]["text_count"], 1)
            self.assertIn('UI.tscn', (root / "target/Sprites.tscn").read_text())
            self.assertIn('viewport_width=1280', (root / "target/project.godot").read_text())
            self.assertFalse((root / "scratch/work").exists())
            with self.assertRaises(FileExistsError):
                draft(source, path, scene["asset"], root / "target", root / "scratch", ui=True)


if __name__ == "__main__":
    unittest.main()
