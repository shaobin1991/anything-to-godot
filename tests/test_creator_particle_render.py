"""Image comparison guards; Pillow is an optional verification dependency."""

import sys
import hashlib
from pathlib import Path
import tempfile
import unittest
from test_cli import ROOT

sys.path.insert(0, str(ROOT / "scripts"))
from compare_creator_particle_render import metrics, texture_metrics

try:
    from PIL import Image, ImageDraw
except ImportError:
    Image = ImageDraw = None


@unittest.skipIf(Image is None, "Optional Pillow verification dependency is not installed")
class CreatorParticleRenderTests(unittest.TestCase):
    def test_runtime_pixel_guard_checks_transparent_rgb_and_rejects_missing_or_escaping_inventory(self):
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            (root / "assets").mkdir()
            original = Image.new("RGBA", (2, 2), (250, 120, 20, 1))
            original.putpixel((0, 0), (90, 40, 10, 0))
            original.save(root / "assets/particle.png")
            resource = "res://assets/particle.png"
            matching = hashlib.sha256(original.tobytes()).hexdigest()
            self.assertTrue(texture_metrics(root, {resource: matching})[0]["passed"])
            modified = original.copy()
            modified.putpixel((0, 0), (255, 255, 255, 0))
            changed = hashlib.sha256(modified.tobytes()).hexdigest()
            self.assertFalse(texture_metrics(root, {resource: changed})[0]["passed"])
            with self.assertRaisesRegex(ValueError, "empty"):
                texture_metrics(root, {})
            with self.assertRaisesRegex(ValueError, "Unexpected"):
                texture_metrics(root, {"res://other.png": matching})
            with self.assertRaisesRegex(ValueError, "escapes"):
                texture_metrics(root, {"res://assets/../../": matching})

    def test_foreground_comparison_rejects_rotation_color_and_missing_particle(self):
        source = Image.new("RGB", (720, 1280))
        ImageDraw.Draw(source).rectangle((340, 450, 380, 620), fill=(255, 180, 80))
        self.assertEqual(metrics(source, source), {"foreground_iou": 1, "foreground_rgb_mae": 0})
        rotated = source.transpose(Image.Transpose.FLIP_TOP_BOTTOM)
        self.assertLess(metrics(source, rotated)["foreground_iou"], 0.97)
        wrong_color = Image.new("RGB", source.size)
        ImageDraw.Draw(wrong_color).rectangle((340, 450, 380, 620), fill=(80, 10, 255))
        self.assertEqual(metrics(source, wrong_color), {"foreground_iou": 1, "foreground_rgb_mae": (175 + 170 + 175) / 3})
        self.assertEqual(metrics(source, Image.new("RGB", source.size))["foreground_iou"], 0)

    def test_empty_captures_and_resolution_mismatch_do_not_pass(self):
        empty = Image.new("RGB", (720, 1280))
        with self.assertRaisesRegex(ValueError, "empty"):
            metrics(empty, empty)
        with self.assertRaisesRegex(ValueError, "720x1280"):
            metrics(empty, Image.new("RGB", (360, 640)))
