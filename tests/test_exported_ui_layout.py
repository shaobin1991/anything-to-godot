"""Opt-in headless inherited-layout checks in project and exported PCK."""
import json
import os
from pathlib import Path
import subprocess
import tempfile
import unittest


EDITOR = os.environ.get("ANYTHING_TO_GODOT_TEST_GODOT")


@unittest.skipUnless(EDITOR, "Set ANYTHING_TO_GODOT_TEST_GODOT for exported UI checks")
class ExportedUILayoutTests(unittest.TestCase):
    def test_inherited_layout_in_project_and_fresh_pack_with_negative_control(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            (root / "project.godot").write_text('config_version=5\n[application]\nconfig/name="Layout probe"\nrun/main_scene="res://Derived.tscn"\n', encoding="utf-8")
            base = root / "Base.tscn"
            base.write_text('[gd_scene format=3]\n[node name="Panel" type="Control"]\nlayout_mode = 0\noffset_right = 320.0\noffset_bottom = 180.0\n[node name="Action" type="Button" parent="."]\nlayout_mode = 0\noffset_left = 24.0\noffset_top = 40.0\noffset_right = 144.0\noffset_bottom = 80.0\ntext = "Continue"\n', encoding="utf-8")
            (root / "Derived.tscn").write_text('[gd_scene load_steps=2 format=3]\n[ext_resource type="PackedScene" path="res://Base.tscn" id="1"]\n[node name="Derived" instance=ExtResource("1")]\n', encoding="utf-8")
            (root / "probe.gd").write_text('extends SceneTree\nfunc _initialize():\n\tcall_deferred("check_layout")\nfunc check_layout():\n\tvar panel = load("res://Derived.tscn").instantiate()\n\troot.add_child(panel)\n\tawait process_frame\n\tvar button = panel.get_node("Action")\n\tvar checks = [button.position == Vector2(24,40), button.size == Vector2(120,40), button.layout_mode == 0, button.anchor_left == 0, button.anchor_top == 0]\n\tvar passed = checks.all(func(value): return value)\n\tprint(JSON.stringify({"passed":passed,"checks":checks}))\n\tquit(0 if passed else 1)\n', encoding="utf-8")
            (root / "export_presets.cfg").write_text('[preset.0]\nname="Probe"\nplatform="Windows Desktop"\nrunnable=true\nexport_filter="all_resources"\ninclude_filter="*.gd"\nexport_path=""\n[preset.0.options]\n', encoding="utf-8")

            def run(arguments, expected=0):
                result = subprocess.run([EDITOR, "--headless", "--path", str(root), *arguments], capture_output=True, timeout=60,
                                        creationflags=subprocess.CREATE_NO_WINDOW if os.name == "nt" else 0)
                output = (result.stdout + result.stderr).decode("utf-8", errors="replace")
                self.assertEqual(result.returncode, expected, output)
                return output

            run(["--editor", "--import"])
            output = run(["--script", "res://probe.gd"])
            self.assertTrue(any(json.loads(line).get("passed") for line in output.splitlines() if line.startswith("{")))
            pack = root / "positive.pck"
            run(["--editor", "--export-pack", "Probe", str(pack)])
            run(["--main-pack", str(pack), "--script", "res://probe.gd"])
            base.write_text(base.read_text(encoding="utf-8").replace("offset_left = 24.0", "offset_left = 25.0"), encoding="utf-8")
            bad_pack = root / "negative.pck"
            run(["--editor", "--export-pack", "Probe", str(bad_pack)])
            run(["--main-pack", str(bad_pack), "--script", "res://probe.gd"], 1)
