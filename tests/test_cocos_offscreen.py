"""Check fresh-output capture preparation without running untrusted binaries."""
import json
import importlib.util
from pathlib import Path
import sys
import tempfile
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
from prepare_cocos_offscreen import prepare
from fixture_inputs import redirect_directory


class CocosOffscreenTests(unittest.TestCase):
    @unittest.skipUnless(importlib.util.find_spec('PIL'), 'Pillow required for fixture pixels')
    def test_camera_clipping_and_scene_checker_rejects_each_regression(self):
        from PIL import Image, ImageDraw
        from check_cocos_capture_fixture import inspect
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            (root / 'preflight.json').write_text(json.dumps({'status': 'captured', 'visible': False, 'focused': False, 'extra_iterations': 3}))
            for name, color in [('initial.png', 'red'), ('final.png', 'yellow')]:
                image = Image.new('RGB', (320, 240))
                draw = ImageDraw.Draw(image)
                draw.rectangle((10, 210, 29, 229), fill=color)
                draw.rectangle((100, 210, 119, 229), fill='lime')
                image.save(root / name)
            self.assertTrue(inspect(root)['passed'])
            original = (root / 'final.png').read_bytes()
            for rectangle, color in [((60,210,79,229),'blue'), ((120,210,139,229),'lime'), ((10,210,29,229),'red')]:
                (root / 'final.png').write_bytes(original)
                with Image.open(root / 'final.png') as image:
                    bad = image.copy()
                ImageDraw.Draw(bad).rectangle(rectangle, fill=color)
                bad.save(root / 'final.png')
                with self.assertRaises(ValueError):
                    inspect(root)

    def setUp(self):
        self.temporary = tempfile.TemporaryDirectory()
        self.addCleanup(self.temporary.cleanup)
        self.root = Path(self.temporary.name).resolve()
        self.sdk = self.root / "sdk"
        for name in ["cocos/CMakeLists.txt", "cocos/cocos2d.h", "cmake/Modules/CocosBuildSet.cmake",
                     "external/glfw3/include/win32/glfw3.h"]:
            path = self.sdk / name
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_text("synthetic SDK marker", encoding="utf-8")
        self.output = self.root / "host"

    def test_smoke_has_no_visible_fallback_or_automatic_build(self):
        result = prepare(self.sdk, self.output)
        self.assertEqual(result["status"], "prepared")
        self.assertFalse(result["executed"])
        cpp = (self.output / "main.cpp").read_text(encoding="utf-8")
        self.assertIn("DrawNode::create", cpp)
        self.assertNotIn("@WIDTH@", cpp)
        self.assertTrue((self.output / "SCAFFOLD_LICENSE.txt").is_file())
        self.assertEqual(list((self.output / "results").iterdir()), [])
        self.assertFalse((self.output / "build").exists())
        with self.assertRaises(ValueError): prepare(self.sdk, self.output)

    def test_original_class_bytes_and_license_preserved_bootstrap_scoped(self):
        classes = self.root / "source/Classes"
        classes.mkdir(parents=True)
        (classes / "GameScene.h").write_bytes(b"// original header\r\n")
        (classes / "GameScene.cpp").write_bytes(b"// original source\r\n")
        (classes / "AppDelegate.cpp").write_bytes(b"// original application")
        license_file = self.root / "source/LICENSE"
        license_file.write_text("original license", encoding="utf-8")
        result = prepare(self.sdk, self.output, classes=classes, scene_header="GameScene.h",
                         scene_class="GameScene", license_file=license_file)
        self.assertTrue(result["original_app_delegate_excluded"])
        self.assertEqual((self.output / "Classes/GameScene.cpp").read_bytes(), (classes / "GameScene.cpp").read_bytes())
        self.assertFalse((self.output / "Classes/AppDelegate.cpp").exists())
        self.assertEqual((self.output / "SOURCE_LICENSE.txt").read_text(encoding="utf-8"), "original license")
        self.assertIn("GameScene::createScene()", (self.output / "main.cpp").read_text(encoding="utf-8"))
        self.assertEqual(len(json.loads((self.output / "preparation.json").read_text())["inputs"]), 2)

    def test_overlap_malformed_sdk_and_injected_symbols_fail_before_output(self):
        for output, options in [(self.sdk / "host", {}), (self.root, {}),
                                (self.output, {"width": True}), (self.output, {"frames": 601}),
                                (self.output, {"scene_class": "Injected"})]:
            with self.subTest(output=output, options=options), self.assertRaises(ValueError):
                prepare(self.sdk, output, **options)
        self.assertFalse(self.output.exists())
        with self.assertRaises(ValueError): prepare(self.root, self.output)

    def test_source_symbol_validation(self):
        classes = self.root / "Classes"
        classes.mkdir()
        (classes / "Scene.h").write_text("original", encoding="utf-8")
        license_file = self.root / "LICENSE"
        license_file.write_text("license", encoding="utf-8")
        for header, symbol in [("../Scene.h", "Scene"), ("Scene.h", "Scene;evil()")]:
            with self.assertRaises(ValueError):
                prepare(self.sdk, self.output, classes=classes, scene_header=header,
                        scene_class=symbol, license_file=license_file)
        self.assertFalse(self.output.exists())

    def test_legacy_316_uses_internal_target_without_weakening_dialog_gate(self):
        (self.sdk / "cmake/Modules/CocosBuildSet.cmake").unlink()
        (self.sdk / "cmake/Modules/CocosBuildHelpers.cmake").write_text("legacy helpers", encoding="utf-8")
        (self.sdk / "CMakeLists.txt").write_text("legacy root", encoding="utf-8")
        (self.sdk / "cocos/cocos2d.cpp").write_text('return "cocos2d-x-3.16";', encoding="utf-8")
        result = prepare(self.sdk, self.output)
        self.assertEqual(result["build_profile"], "legacy-3.16")
        cmake = (self.output / "CMakeLists.txt").read_text(encoding="utf-8")
        self.assertIn("set(CAPTURE_CORE_TARGET cocos2dInternal)", cmake)
        self.assertIn("external/win32-specific/gles/prebuilt/glew32.dll", cmake)
        self.assertIn("copy_if_different", cmake)
        self.assertIn("if(NOT MESSAGE_COUNT EQUAL 1)", cmake)
        self.assertNotIn("@BUILD_PROFILE@", cmake)
        self.assertFalse(result["executed"])

    def test_unknown_legacy_version_stays_rejected(self):
        (self.sdk / "cmake/Modules/CocosBuildSet.cmake").unlink()
        (self.sdk / "cmake/Modules/CocosBuildHelpers.cmake").write_text("legacy helpers", encoding="utf-8")
        (self.sdk / "CMakeLists.txt").write_text("legacy root", encoding="utf-8")
        (self.sdk / "cocos/cocos2d.cpp").write_text('return "cocos2d-x-3.15";', encoding="utf-8")
        with self.assertRaisesRegex(ValueError, "Unsupported SDK build layout"):
            prepare(self.sdk, self.output)
        self.assertFalse(self.output.exists())

    def test_source_redirection_is_rejected(self):
        classes = self.root / "Classes"
        classes.mkdir()
        (classes / "Scene.h").write_text("original", encoding="utf-8")
        license_file = self.root / "LICENSE"
        license_file.write_text("license", encoding="utf-8")
        outside = self.root / "outside"
        outside.mkdir()
        (outside / "private.h").write_text("private", encoding="utf-8")
        redirect_directory(classes / "redirect", outside)
        with self.assertRaises(ValueError):
            prepare(self.sdk, self.output, classes=classes, scene_header="Scene.h",
                    scene_class="Scene", license_file=license_file)
        self.assertFalse(self.output.exists())
        self.assertEqual((outside / "private.h").read_text(encoding="utf-8"), "private")


if __name__ == "__main__": unittest.main()
