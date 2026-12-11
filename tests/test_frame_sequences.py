"""Offline image evidence must align frames, include alpha and preserve inputs."""
from contextlib import redirect_stdout, redirect_stderr
import importlib.util
import io
from pathlib import Path
import sys
import tempfile
import unittest
from unittest.mock import patch
import zipfile

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
from compare_frame_sequences import compare_frames, main


@unittest.skipUnless(importlib.util.find_spec("PIL"), "Pillow is required for frame comparison checks")
class FrameSequenceTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name)
        self.source, self.target = self.root / "source", self.root / "target"
        self.source.mkdir()
        self.target.mkdir()

    def png(self, path, mode="RGBA", color=(10, 20, 30, 255), size=(4, 3)):
        from PIL import Image
        image = Image.new(mode, size, color)
        image.save(path)
        return image

    def test_rgb_rgba_and_zip_encoding_are_compared_as_pixels(self):
        self.png(self.source / "frame-0000.png", "RGB", (10, 20, 30))
        self.png(self.target / "frame-0000.png")
        archive = self.root / "captures.zip"
        with zipfile.ZipFile(archive, "w") as stream:
            stream.write(self.target / "frame-0000.png", "captures/frame-0000.png")
        result = compare_frames(self.source, archive)
        self.assertTrue(result["passed"])
        self.assertEqual(result["matched_frames"], 1)
        self.assertNotEqual(result["frames"][0]["source_sha256"], result["frames"][0]["target_sha256"])

    def test_single_pixel_and_alpha_only_negative_controls_are_detected(self):
        self.png(self.source / "frame-0000.png")
        for color in ((255, 255, 255, 255), (10, 20, 30, 0)):
            with self.subTest(color=color):
                image = self.png(self.target / "frame-0000.png")
                image.putpixel((2, 1), color)
                image.save(self.target / "frame-0000.png")
                result = compare_frames(self.source, self.target)
                self.assertFalse(result["passed"])
                frame = result["frames"][0]
                self.assertEqual(frame["mismatched_pixels"], 1)
                self.assertEqual(frame["bbox"], [2, 1, 3, 2])
                self.assertEqual(frame["examples"][0]["target"], list(color))

    def test_missing_extra_and_resized_frames_do_not_pass(self):
        self.png(self.source / "frame-0000.png")
        self.png(self.source / "frame-0001.png")
        self.png(self.target / "frame-0000.png", size=(2, 2))
        self.png(self.target / "frame-extra.png")
        result = compare_frames(self.source, self.target)
        self.assertFalse(result["passed"])
        self.assertEqual(result["missing_target_frames"], ["frame-0001.png"])
        self.assertEqual(result["extra_target_frames"], ["frame-extra.png"])
        self.assertIsNone(result["frames"][0]["mismatched_pixels"])

    def test_empty_and_ambiguous_archives_are_invalid(self):
        with self.assertRaisesRegex(ValueError, "PNG"):
            compare_frames(self.source, self.target)
        self.png(self.source / "frame.png")
        for names in (("../frame.png",), ("a/frame.png", "b/frame.png")):
            archive = self.root / "captures.zip"
            with zipfile.ZipFile(archive, "w") as stream:
                for name in names:
                    stream.write(self.source / "frame.png", name)
            with self.assertRaisesRegex(ValueError, "Unsafe or ambiguous"):
                compare_frames(self.source, archive)

    def test_cli_preserves_old_reports_and_refuses_input_directory_writes(self):
        self.png(self.source / "frame.png")
        self.png(self.target / "frame.png")
        output = self.root / "report.json"
        args = ["compare", "--source", str(self.source), "--target", str(self.target), "--output"]
        with redirect_stdout(io.StringIO()), redirect_stderr(io.StringIO()):
            with patch.object(sys, "argv", [*args, str(output)]):
                self.assertEqual(main(), 0)
                original = output.read_bytes()
                self.assertEqual(main(), 2)
                self.assertEqual(output.read_bytes(), original)
            with patch.object(sys, "argv", [*args, str(self.source / "report.json")]):
                self.assertEqual(main(), 2)
        self.assertFalse((self.source / "report.json").exists())


if __name__ == "__main__":
    unittest.main()
