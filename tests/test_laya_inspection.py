import hashlib
import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
from anything_to_godot.laya_inspection import inspect_project

SCRIPT = "11111111-1111-4111-8111-111111111111"
TEXTURE = "22222222-2222-4222-8222-222222222222"
MISSING = "33333333-3333-4333-8333-333333333333"


class LayaInspectionTests(unittest.TestCase):
    def fixture(self, directory):
        source = Path(directory).resolve() / "source"
        for folder in ("assets", "src", "settings"):
            (source / folder).mkdir(parents=True)
        files = {"Game.laya": {"version": "3.1.4"},
                 "src/Main.ts.meta": {"uuid": SCRIPT},
                 "assets/pixel.png.meta": {"uuid": TEXTURE},
                 "settings/BuildSettings.json": {"startupScene": "res://" + MISSING},
                 "assets/Game.ls": {"_$type": "Scene", "_$runtime": "res://" + SCRIPT,
                                    "_$child": [{"_$type": "Sprite", "x": 12,
                                                 "texture": {"_$uuid": TEXTURE, "_$type": "Texture"}}]}}
        for name, value in files.items():
            (source / name).write_text(json.dumps(value), encoding="utf-8")
        (source / "src/Main.ts").write_text("class Main extends Laya.Script {}", encoding="utf-8")
        (source / "assets/pixel.png").write_bytes(b"inventory does not decode images")
        return source

    def test_inventory_preserves_evidence_and_does_not_execute_or_mutate(self):
        with tempfile.TemporaryDirectory() as directory:
            source = self.fixture(directory)
            (source / "src/never.js").write_text("throw new Error('must not execute')")
            before = {p.relative_to(source).as_posix(): p.read_bytes() for p in source.rglob("*") if p.is_file()}
            output = Path(directory) / "output"
            report = inspect_project(source, output)
            self.assertEqual(report["source_version"], "3.1.4")
            self.assertEqual(report["script_types"], {SCRIPT: "src/Main.ts"})
            self.assertEqual(report["unresolved_references"], [MISSING])
            self.assertFalse(report["conversion_available"])
            self.assertEqual(report["scripts"]["src/Main.ts"]["textual_laya_symbols"], ["Script"])
            self.assertEqual(json.loads((output / "documents/assets/Game.ls.json").read_text())["_$child"][0]["x"], 12)
            self.assertEqual(report["source_hashes"]["src/Main.ts"], hashlib.sha256(before["src/Main.ts"]).hexdigest())
            self.assertEqual(before, {p.relative_to(source).as_posix(): p.read_bytes() for p in source.rglob("*") if p.is_file()})

    def test_versions_ambiguity_and_output_protection(self):
        with tempfile.TemporaryDirectory() as directory:
            source = self.fixture(directory)
            output = Path(directory) / "output"
            for version in ("2.13.3", 3.14, None):
                (source / "Game.laya").write_text(json.dumps({"version": version}))
                with self.assertRaisesRegex(ValueError, "3.x"):
                    inspect_project(source, output)
                self.assertFalse(output.exists())
            (source / "Game.laya").write_text('{"version":"3.4.1"}')
            (source / "Other.laya").write_text('{"version":"3.4.1"}')
            with self.assertRaisesRegex(ValueError, "exactly one"):
                inspect_project(source, output)
            (source / "Other.laya").unlink()
            with self.assertRaisesRegex(ValueError, "contain"):
                inspect_project(source, source / "output")
            output.mkdir()
            with self.assertRaisesRegex(ValueError, "exists"):
                inspect_project(source, output)

    def test_duplicate_uuid_and_bad_documents_do_not_publish(self):
        with tempfile.TemporaryDirectory() as directory:
            source = self.fixture(directory)
            output = Path(directory) / "output"
            (source / "assets/duplicate.meta").write_text(json.dumps({"uuid": SCRIPT}))
            with self.assertRaisesRegex(ValueError, "Duplicate UUID"):
                inspect_project(source, output)
            (source / "assets/duplicate.meta").unlink()
            for text in ('{"x":NaN}', '{bad', '[' * 70 + '0' + ']' * 70):
                (source / "assets/Game.ls").write_text(text)
                with self.assertRaises((ValueError, json.JSONDecodeError)):
                    inspect_project(source, output)
                self.assertFalse(output.exists())
                self.assertFalse(list(Path(directory).glob('.laya-inspection-*')))

    def test_redirected_inputs_are_rejected(self):
        with tempfile.TemporaryDirectory() as directory:
            source = self.fixture(directory)
            external = Path(directory).resolve() / "outside"
            external.mkdir()
            link = source / "assets/redirect"
            try:
                link.symlink_to(external, target_is_directory=True)
            except OSError:
                if os.name != "nt":
                    raise
                result = subprocess.run(["cmd", "/c", "mklink", "/J", str(link), str(external)], capture_output=True)
                self.assertEqual(result.returncode, 0, result.stderr)
            with self.assertRaisesRegex(ValueError, "Linked/reparse"):
                inspect_project(source, Path(directory) / "output")

    def test_large_json_fails_without_output(self):
        with tempfile.TemporaryDirectory() as directory:
            source = self.fixture(directory)
            (source / "assets/Game.ls").write_bytes(b'"' + b'x' * (8 * 1024 * 1024) + b'"')
            output = Path(directory) / "output"
            with self.assertRaisesRegex(ValueError, "exceeds"):
                inspect_project(source, output)
            self.assertFalse(output.exists())

    def test_cli_works_from_another_directory(self):
        with tempfile.TemporaryDirectory() as directory:
            source = self.fixture(directory)
            env = os.environ.copy()
            env["PYTHONPATH"] = str(Path(__file__).resolve().parents[1] / "src")
            output = Path(directory) / "output"
            result = subprocess.run([sys.executable, "-B", "-m", "anything_to_godot", "inspect-laya", "--source", str(source), "--output", str(output)],
                                    cwd=directory, env=env, capture_output=True, text=True, timeout=10)
            self.assertEqual(result.returncode, 0, result.stderr)
            self.assertEqual(json.loads(result.stdout)["status"], "inspected")

    def test_literal_scene_calls_are_checked_against_export_settings(self):
        with tempfile.TemporaryDirectory() as directory:
            source = self.fixture(directory)
            (source / 'src/Main.ts').write_text('Laya.Scene.open("Menu.ls");\nLaya.Scene.open(dynamicPath);')
            (source / 'assets/Menu.ls').write_text('{"_$type":"Scene"}')
            (source / 'assets/Menu.ls.meta').write_text(json.dumps({'uuid': MISSING}))
            report = inspect_project(source, Path(directory) / 'first')
            # The fixture already lists MISSING as its startup scene.
            self.assertEqual(report['unlisted_scene_candidates'], [])
            self.assertEqual(report['scene_open_candidates'][0]['asset_path'], 'assets/Menu.ls')
            (source / 'settings/BuildSettings.json').write_text('{}')
            report = inspect_project(source, Path(directory) / 'second')
            self.assertEqual(report['unlisted_scene_candidates'], ['assets/Menu.ls'])


if __name__ == "__main__":
    unittest.main()
