import io
import json
from pathlib import Path
import sys
import tempfile
import unittest
import zipfile

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
from check_offscreen_marker import inspect
try:
    from PIL import Image, ImageDraw
except ImportError:
    Image = None


@unittest.skipIf(Image is None, "Optional Pillow is not installed")
class MarkerChecks(unittest.TestCase):
    def test_valid_pixels_wrong_orientation_and_unrun_collection(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            report = {"status":"collected", "source_preserved":True, "session_cleanup":"completed", "scratch_cleanup":"completed"}
            (root / "report.json").write_text(json.dumps(report), encoding="utf-8")
            (root / "runtime.log").write_text("", encoding="utf-8")
            (root / "trace.json").write_text(json.dumps({"frames":[
                {"tick":tick, "position":{"$type":"Vector2", "values":[x,47]}}
                for tick,x in [(0,31),(30,61)]]}), encoding="utf-8")
            def images(flipped=False, patch="top"):
                with zipfile.ZipFile(root / "captures.zip", "w") as archive:
                    for i,x in enumerate([31,61]):
                        image = Image.new("RGB", (960,640))
                        y = 553 if flipped else 47
                        ImageDraw.Draw(image).rectangle([x,y,x+59,y+39], fill="red")
                        if patch != "absent":
                            top = y if patch == "top" else y + 32
                            ImageDraw.Draw(image).rectangle([x,top,x+11,top+7], fill="lime")
                        buffer=io.BytesIO();image.save(buffer,format="PNG")
                        archive.writestr(f"frame-{i:04d}.png",buffer.getvalue())
            images()
            self.assertTrue(inspect(root)["passed"])
            for patch in ("absent", "bottom"):
                images(patch=patch)
                with self.assertRaisesRegex(ValueError, "green orientation"):
                    inspect(root)
            images(flipped=True)
            with self.assertRaises(ValueError): inspect(root)
            images()
            report["status"]="failed"
            (root / "report.json").write_text(json.dumps(report),encoding="utf-8")
            with self.assertRaises(ValueError): inspect(root)
            (root / "report.json").write_text("[]", encoding="utf-8")
            with self.assertRaises(ValueError): inspect(root)


if __name__ == "__main__": unittest.main()
