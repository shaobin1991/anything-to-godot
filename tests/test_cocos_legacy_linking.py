"""Exercise legacy CMake adaptations without compiling or downloading an SDK."""
import os
from pathlib import Path
import shutil
import subprocess
import tempfile
import unittest


CMAKE = os.environ.get("ANYTHING_TO_GODOT_TEST_CMAKE") or shutil.which("cmake")
TEMPLATE = Path(__file__).resolve().parents[1] / "scripts/native/cocos2dx_offscreen/CMakeLists.txt.in"


@unittest.skipUnless(CMAKE, "CMake is required for synthetic configure checks")
class LegacyLinkingTests(unittest.TestCase):
    def test_legacy_libraries_and_scoped_audio_options(self):
        template = TEMPLATE.read_text(encoding="utf-8")
        begin = template.index('if("@BUILD_PROFILE@" STREQUAL "legacy-3.16" AND MSVC)')
        end = template.index('file(GLOB_RECURSE GAME_CPP', begin)
        adaptation = template[begin:end].replace("@BUILD_PROFILE@", "legacy-3.16")
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            audio = root / "sdk/cocos/audio/win32/example.cpp"
            audio.parent.mkdir(parents=True)
            audio.write_text("// synthetic input\n", encoding="utf-8")
            for profile in ["legacy-3.16", "modern"]:
                code = adaptation.replace('if("legacy-3.16"', f'if("{profile}"', 1)
                (root / "CMakeLists.txt").write_text('cmake_minimum_required(VERSION 3.18)\nproject(Probe NONE)\nset(MSVC TRUE)\nset(CAPTURE_CORE_TARGET core)\nset(COCOS2DX_ROOT_PATH "${CMAKE_CURRENT_SOURCE_DIR}/sdk")\nadd_library(core INTERFACE)\nset(LIBS /sdk/libpng.lib /sdk/libpng-2015.lib /sdk/libjpeg.lib /sdk/libjpeg-2015.lib /sdk/other.lib)\nset_property(TARGET core PROPERTY LINK_LIBRARIES "${LIBS}")\nset_property(TARGET core PROPERTY INTERFACE_LINK_LIBRARIES "${LIBS}")\n' + code + '\nget_target_property(A core LINK_LIBRARIES)\nget_target_property(B core INTERFACE_LINK_LIBRARIES)\nget_source_file_property(C "${COCOS2DX_ROOT_PATH}/cocos/audio/win32/example.cpp" COMPILE_OPTIONS)\nfile(WRITE "${CMAKE_BINARY_DIR}/result.txt" "${A}\\n${B}\\n${C}")\n', encoding="utf-8")
                build = root / profile
                result = subprocess.run([CMAKE, "-S", str(root), "-B", str(build)], capture_output=True, timeout=30)
                self.assertEqual(result.returncode, 0, (result.stdout + result.stderr).decode(errors="replace"))
                links, interface, flags = (build / "result.txt").read_text().splitlines()
                for value in [links, interface]:
                    self.assertIn("/sdk/libpng-2015.lib", value)
                    self.assertIn("/sdk/libjpeg-2015.lib", value)
                    self.assertIn("/sdk/other.lib", value)
                    self.assertEqual("/sdk/libpng.lib" in value, profile == "modern")
                self.assertEqual("/FIfunctional" in flags, profile == "legacy-3.16")

    def test_missing_bullet_configuration_is_rejected(self):
        template = TEMPLATE.read_text(encoding="utf-8")
        begin = template.index('    set(LEGACY_BULLET ')
        end = template.index('    add_subdirectory(', begin)
        block = template[begin:end]
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            for config in ["debug", "release"]:
                lib = root / f"external/bullet/prebuilt/win32/{config}/libbullet-2015.lib"
                lib.parent.mkdir(parents=True, exist_ok=True)
                lib.write_bytes(b"synthetic library marker")
            script = root / "check.cmake"
            script.write_text(f'set(COCOS2DX_ROOT_PATH "{root.as_posix()}")\n' + block, encoding="utf-8")
            self.assertEqual(subprocess.run([CMAKE, "-P", str(script)], capture_output=True).returncode, 0)
            for config in ["debug", "release"]:
                lib = root / f"external/bullet/prebuilt/win32/{config}/libbullet-2015.lib"
                lib.unlink()
                result = subprocess.run([CMAKE, "-P", str(script)], capture_output=True)
                self.assertNotEqual(result.returncode, 0)
                self.assertIn(f"Missing bundled 3.16 Bullet {config}", result.stderr.decode())
                lib.write_bytes(b"synthetic library marker")
