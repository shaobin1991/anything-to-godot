"""Native checks of the Cocos 3.16 strip's sentinel and prepared texture bytes."""
import json
import os
from pathlib import Path
import shutil
import subprocess
import tempfile
import unittest

EDITOR = os.environ.get('ANYTHING_TO_GODOT_TEST_GODOT')
SCRIPT = Path(__file__).resolve().parents[1] / 'src/anything_to_godot/runtime/cocos_particles/motion_streak.gd'


@unittest.skipUnless(EDITOR, 'Set ANYTHING_TO_GODOT_TEST_GODOT for native strip checks')
class MotionStreakTests(unittest.TestCase):
    def test_source_sentinel_and_png_premultiplication(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            shutil.copyfile(SCRIPT, root / 'motion_streak.gd')
            (root / 'project.godot').write_text('config_version=5\n')
            (root / 'probe.gd').write_text('''extends SceneTree
func _initialize():
    call_deferred("check")
func check():
    var strip = load("res://motion_streak.gd").new()
    strip.minimum_segment = -1.0
    strip.stroke = 20.0
    strip.step(0, Vector2.ZERO)
    strip.step(0, Vector2(2, 0))
    if strip.points.size() != 1:
        quit(1); return
    strip.step(0, Vector2(5, 0))
    if strip.points.size() != 2:
        quit(2); return
    var bytes := PackedByteArray()
    for alpha in 256:
        for channel in 256:
            bytes.append_array([channel, channel, channel, alpha])
    var image := Image.create_from_data(256, 256, false, Image.FORMAT_RGBA8, bytes)
    strip.texture = ImageTexture.create_from_image(image)
    var prepared = strip.prepare_texture().get_image().get_data()
    for alpha in 256:
        for channel in 256:
            var index := (alpha * 256 + channel) * 4
            var expected := (channel * (alpha + 1)) >> 8
            if prepared[index] != expected or prepared[index+1] != expected or prepared[index+2] != expected or prepared[index+3] != alpha:
                quit(3); return
    strip.source_png_premultiplied = false
    if strip.prepare_texture().get_image().get_data() != bytes:
        quit(4); return
    strip.free()
    print(JSON.stringify({"passed": true, "texels": 65536, "sentinel": true, "opt_out": true}))
    quit()
''')
            result = subprocess.run([EDITOR, '--headless', '--path', str(root), '--script', 'res://probe.gd'],
                                    capture_output=True, text=True, timeout=45)
            self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
            self.assertNotIn('SCRIPT ERROR', result.stderr)
            report = [json.loads(line) for line in result.stdout.splitlines() if line.startswith('{')][-1]
            self.assertEqual(report['texels'], 65536)
            self.assertTrue(report['sentinel'] and report['opt_out'])


if __name__ == '__main__':
    unittest.main()
