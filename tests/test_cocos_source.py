import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))
from anything_to_godot.cocos_inspection import inspect_project, constant_value, file_context


class CocosSourceTests(unittest.TestCase):
    def fixture(self, root):
        source = root / "source"
        (source / "Classes").mkdir(parents=True)
        (source / "LICENSE").write_text("synthetic notice")
        (source / "Classes/Grid.h").write_text('''#include "cocos2d.h"
class Grid {
 const int SIZE = 30;
 const int WIDTH = SIZE / 6;
 public: int flatten(int x, int y); int column(int WIDTH);
};
''')
        (source / "Classes/Grid.cpp").write_text('''#include "Grid.h"
// int Ghost::fake() { return 3; }
const char* text = R"tag(int Ghost::fake() { })tag";
int Grid::flatten(int x, int y) { return y * WIDTH + x; }
int Grid::column(int WIDTH) { return WIDTH; }
int Grid::state() { return mutable_field; }
void Grid::tick() { external_call(); }
''')
        return source

    def test_inspection_preserves_source_and_method_context(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            source = self.fixture(root)
            before = {str(p): p.read_bytes() for p in source.rglob("*") if p.is_file()}
            output = root / "inspection"
            report = inspect_project(source, output)
            self.assertEqual({m["qualified_name"] for m in report["methods"]},
                             {"Grid::flatten", "Grid::column", "Grid::state", "Grid::tick"})
            context = json.loads((output / "documents/Classes/Grid.h.json").read_text())
            self.assertEqual(context["classes"][0]["constants"][1]["value"], 5)
            self.assertFalse(report["conversion_available"])
            self.assertEqual((output / "SOURCE_LICENSE.txt").read_text(), "synthetic notice")
            self.assertEqual(before, {str(p): p.read_bytes() for p in source.rglob("*") if p.is_file()})

    def test_constant_arithmetic_has_cpp_division_and_rejects_unsafe_expressions(self):
        self.assertEqual(constant_value("-7 / 3", {}), -2)
        self.assertEqual(constant_value("7 / -3", {}), -2)
        self.assertEqual(constant_value("WIDTH * 2 + 1", {"WIDTH": 5}), 11)
        for expression in ("2147483647 + 1", "1 / 0", "foo()", "2 ** 8", "3.5", "True + 1", "1_000", "0o10", "0x10", "5u"):
            with self.subTest(expression=expression), self.assertRaises((ValueError, KeyError)):
                constant_value(expression, {})

    def test_crlf_multiline_method_locations_are_preserved(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            source = self.fixture(root)
            cpp = source / "Classes/Grid.cpp"
            raw = b"int Grid::flatten(int x, int y) {\r\n    return y * WIDTH + x;\r\n}\r\n"
            cpp.write_bytes(raw)
            report = inspect_project(source, root / "out")
            self.assertEqual(report["methods"][0]["qualified_name"], "Grid::flatten")
            self.assertEqual(report["methods"][0]["line"], 1)
            self.assertEqual(cpp.read_bytes(), raw)

    def test_unsafe_constant_context_is_explicit(self):
        context = file_context('class Grid { const int WIDTH=5; Grid(): WIDTH{7} {} };')
        self.assertNotIn("value", context["classes"][0]["constants"][0])
        context = file_context('class Grid { volatile const int WIDTH=5; };')
        self.assertNotIn("value", context["classes"][0]["constants"][0])
        self.assertEqual(file_context('/*\n#include "cocos2d.h"\n*/')["includes"], [])

    def test_output_protection_and_failed_inspection_leave_no_staging(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            source = self.fixture(root)
            output = root / "output"
            output.mkdir()
            (output / "user.txt").write_text("keep")
            for target in (output, source / "out", root):
                with self.assertRaises(ValueError): inspect_project(source, target)
            self.assertEqual((output / "user.txt").read_text(), "keep")
            (source / "Classes/Grid.cpp").write_text("/* unterminated")
            with self.assertRaises(ValueError): inspect_project(source, root / "bad")
            self.assertFalse((root / "bad").exists())
            self.assertFalse(list(root.glob(".cocos-*")))
            (source / "Classes/Grid.cpp").write_text("")
            (source / "Classes/large.cpp").write_bytes(b"x" * (8 * 1024 * 1024 + 1))
            with self.assertRaisesRegex(ValueError, "8 MiB"):
                inspect_project(source, root / "oversized")
            self.assertFalse((root / "oversized").exists())

    def test_linked_source_is_rejected(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            source = self.fixture(root)
            external = root / "external.h"
            external.write_text("user content")
            link = source / "Classes/linked.h"
            try: link.symlink_to(external)
            except OSError:
                if os.name != "nt": self.skipTest("Symlinks unavailable")
                external_directory = root / "external-dir"
                external_directory.mkdir()
                link = source / "Classes/linked"
                result = subprocess.run(["cmd", "/c", "mklink", "/J", str(link), str(external_directory)], capture_output=True)
                if result.returncode: self.skipTest("Reparse points unavailable")
            with self.assertRaises(ValueError): inspect_project(source, root / "out")
            self.assertFalse((root / "out").exists())

    def test_cli_runs_offline_from_an_unrelated_directory(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            source = self.fixture(root)
            for command in ("inspect-cocos2dx",):
                result = subprocess.run([sys.executable, "-B", str(ROOT / "scripts/dev.py"), command,
                                         "--source", str(source), "--output", str(root / command), "--summary"],
                                        cwd=root, capture_output=True, text=True, timeout=20)
                self.assertEqual(result.returncode, 0, result.stderr)
                self.assertFalse(json.loads(result.stdout).get("whole_game_conversion", False))
                self.assertNotIn("methods", json.loads(result.stdout))
                self.assertTrue(Path(json.loads(result.stdout)["report"]).is_file())


if __name__ == "__main__":
    unittest.main()
