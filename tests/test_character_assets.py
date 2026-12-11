"""Fresh-process serialized character checks with original synthetic resources."""
import json
import os
from pathlib import Path
import subprocess
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]
GODOT = os.environ.get('GODOT_BIN')

SCENE = '''[gd_scene load_steps=6 format=3]
[sub_resource type="Animation" id="Animation_a"]
resource_name = "move"
length = 1.0
tracks/0/type = "position_3d"
tracks/0/path = NodePath("Rig:bone")
tracks/0/keys = PackedFloat32Array(0, 1, 0, 0, 0, 1, 1, 1, 0, 0)
[sub_resource type="AnimationLibrary" id="Library_a"]
_data = {"move": SubResource("Animation_a")}
[sub_resource type="Animation" id="Animation_b"]
resource_name = "move"
length = 1.0
tracks/0/type = "position_3d"
tracks/0/path = NodePath("OtherRig:bone")
tracks/0/keys = PackedFloat32Array(0, 1, 0, 0, 0, 1, 1, 2, 0, 0)
[sub_resource type="AnimationLibrary" id="Library_b"]
_data = {"move": SubResource("Animation_b")}
[sub_resource type="Skin" id="Skin_a"]
bind_count = 1
bind/0/name = &"bone"
bind/0/bone = 0
bind/0/pose = Transform3D(1, 0, 0, 0, 1, 0, 0, 0, 1, 0, 0, 0)
[node name="Character" type="Node3D"]
[node name="Rig" type="Skeleton3D" parent="."]
bones/0/name = "bone"
bones/0/parent = -1
bones/0/rest = Transform3D(1, 0, 0, 0, 1, 0, 0, 0, 1, 0, 0, 0)
[node name="OtherRig" type="Skeleton3D" parent="."]
bones/0/name = "bone"
bones/0/parent = -1
bones/0/rest = Transform3D(1, 0, 0, 0, 1, 0, 0, 0, 1, 0, 0, 0)
[node name="Player" type="AnimationPlayer" parent="."]
libraries = {&"": SubResource("Library_a")}
[node name="OtherPlayer" type="AnimationPlayer" parent="."]
libraries = {&"": SubResource("Library_b")}
[node name="Surface" type="MeshInstance3D" parent="."]
skeleton = NodePath("../Rig")
skin = SubResource("Skin_a")
'''


@unittest.skipUnless(GODOT, 'Set GODOT_BIN for native character checks')
class CharacterAssetTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.project = Path(self.temp.name)
        (self.project / 'project.godot').write_text('config_version=5\n')
        self.scene = self.project / 'character.tscn'
        self.scene.write_text(SCENE)
        self.expected = self.project / 'expected.json'
        self.expected.write_text(json.dumps({'players': {'Player': ['move'], 'OtherPlayer': ['move']}}))

    def run_godot(self, script, *args):
        godot = str(GODOT).replace('_console.exe', '.exe')
        return subprocess.run([godot, '--headless', '--quit-after', '8', '--path', str(self.project), '--script', str(script), '--', *args],
                              capture_output=True, text=True, timeout=40)

    def check(self):
        before = self.scene.read_bytes()
        result = self.run_godot(ROOT / 'scripts/check_character_assets.gd', 'res://character.tscn', str(self.expected))
        reports = [json.loads(line) for line in result.stdout.splitlines() if line.startswith('{')]
        self.assertTrue(reports, result.stdout + result.stderr)
        self.assertNotIn('SCRIPT ERROR', result.stderr)
        self.assertEqual(self.scene.read_bytes(), before)
        return result, reports[-1]

    def test_subname_only_track_uses_animation_root_and_checks_bone(self):
        text = SCENE.replace('NodePath("Rig:bone")', 'NodePath(":bone")')
        text = text.replace('[node name="Player" type="AnimationPlayer" parent="."]',
                            '[node name="Player" type="AnimationPlayer" parent="."]\nroot_node = NodePath("../Rig")')
        self.scene.write_text(text)
        run, report = self.check()
        self.assertEqual(run.returncode, 0, run.stdout + run.stderr)
        self.assertTrue(report['passed'])
        self.scene.write_text(text.replace('NodePath(":bone")', 'NodePath(":missing")'))
        run, report = self.check()
        self.assertNotEqual(run.returncode, 0)
        self.assertFalse(report['passed'])

    def test_save_then_reload_and_independent_pose(self):
        script = self.project / 'save.gd'
        script.write_text('''extends SceneTree
func _initialize():
    call_deferred("run_check")
func run_check():
    var scene = load("res://character.tscn").instantiate()
    root.add_child(scene)
    scene.get_node("Player").play("move")
    scene.get_node("Player").seek(0.5, true)
    scene.get_node("OtherPlayer").play("move")
    scene.get_node("OtherPlayer").seek(0.5, true)
    assert(is_equal_approx(scene.get_node("Rig").get_bone_pose_position(0).x, 0.5))
    assert(is_equal_approx(scene.get_node("OtherRig").get_bone_pose_position(0).x, 1.0))
    var packed = PackedScene.new()
    assert(packed.pack(scene) == OK)
    assert(ResourceSaver.save(packed, "res://character.tscn") == OK)
    scene.free()
    print("POSE_AND_SAVE_OK")
    quit()
''')
        result = self.run_godot(script)
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn('POSE_AND_SAVE_OK', result.stdout, result.stdout + result.stderr)
        self.assertNotIn('SCRIPT ERROR', result.stderr)
        reloaded = self.run_godot(script)
        self.assertEqual(reloaded.returncode, 0, reloaded.stderr)
        self.assertIn('POSE_AND_SAVE_OK', reloaded.stdout, reloaded.stderr)
        self.assertNotIn('SCRIPT ERROR', reloaded.stderr)
        result, report = self.check()
        self.assertEqual(result.returncode, 0, report)
        self.assertTrue(report['passed'])
        self.assertGreater(report['checks'], 0)
        self.assertEqual(len(report['players']), 2)
        self.assertEqual(report['gaps'], [])
        self.assertFalse(report['deformation_verified'])

    def test_invalid_expectations_fail_without_scene_edits(self):
        self.expected.write_text('{"players": {}}')
        before = self.scene.read_bytes()
        result = self.run_godot(ROOT / 'scripts/check_character_assets.gd', 'res://character.tscn', str(self.expected))
        self.assertEqual(result.returncode, 2)
        self.assertEqual(self.scene.read_bytes(), before)

    def test_broken_track_binding_and_missing_clip_are_rejected(self):
        for old, new, error in [
            ('tracks/0/keys = PackedFloat32Array(0, 1, 0, 0, 0, 1, 1, 1, 0, 0)', 'tracks/0/keys = PackedFloat32Array()', 'empty track'),
            ('NodePath("OtherRig:bone")', 'NodePath("Absent:bone")', 'unresolved node'),
            ('NodePath("Rig:bone")', 'NodePath("Rig:absent")', 'unresolved bone'),
            ('NodePath("../Rig")', 'NodePath("")', 'no valid Skeleton3D'),
            ('bind/0/name = &"bone"', 'bind/0/name = &"absent"', 'unresolved skin bind'),
            ('&"": SubResource("Library_b")', '&"lost": SubResource("Library_b")', 'missing clip'),
        ]:
            with self.subTest(error=error):
                self.scene.write_text(SCENE.replace(old, new))
                result, report = self.check()
                self.assertEqual(result.returncode, 1)
                self.assertTrue(any(error in item for item in report['errors']), report)


if __name__ == '__main__':
    unittest.main()
