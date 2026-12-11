"""Exercise the real entry point without models, engine installs, or network access."""

import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import tomllib
import unittest


ROOT = Path(__file__).resolve().parents[1]


def invoke(*args: str, cwd: str | Path = ROOT) -> subprocess.CompletedProcess[str]:
    environment = os.environ.copy()
    environment["PYTHONPATH"] = str(ROOT / "src")
    environment["PYTHONIOENCODING"] = "utf-8"
    return subprocess.run(
        [sys.executable, "-m", "anything_to_godot", *args],
        cwd=cwd,
        env=environment,
        capture_output=True,
        encoding="utf-8",
        timeout=10,
    )


class CliTests(unittest.TestCase):
    def test_distribution_has_one_canonical_entrypoint(self):
        project = tomllib.loads((ROOT / "pyproject.toml").read_text(encoding="utf-8"))
        self.assertEqual(project["project"]["name"], "anything-to-godot")
        self.assertEqual(project["project"]["scripts"], {"anything-to-godot": "anything_to_godot.cli:main"})
        self.assertEqual(project["tool"]["setuptools"]["dynamic"]["version"]["attr"], "anything_to_godot.__version__")
        self.assertTrue((ROOT / "src/anything_to_godot/__main__.py").is_file())
        self.assertFalse((ROOT / "src/x_to_godot").exists())

    def test_removed_code_commands_fail_without_output(self):
        with tempfile.TemporaryDirectory() as directory:
            source = Path(directory) / "game.cpp"
            source.write_text("int answer() { return 42; }")
            for command in ("draft-function", "draft-cocos2dx"):
                target = Path(directory) / command
                result = invoke(command, "--source", str(source), "--output", str(target))
                self.assertEqual(result.returncode, 2, result.stderr)
                self.assertEqual(result.stdout, "")
                self.assertFalse(target.exists())
                self.assertEqual(source.read_text(), "int answer() { return 42; }")

    def test_skill_install_check_and_customization_guard(self):
        with tempfile.TemporaryDirectory() as directory:
            for agent in ("codex", "codebuddy"):
                target = Path(directory).resolve() / agent / "anything-to-godot"
                arguments = ("--agent", agent, "--destination", str(target))
                preview = invoke("skill", "install", *arguments, "--dry-run", cwd=directory)
                self.assertEqual(preview.returncode, 0, preview.stderr)
                self.assertEqual(json.loads(preview.stdout)["status"], "planned")
                self.assertFalse(target.parent.exists())
                result = invoke("skill", "check", *arguments, cwd=directory)
                self.assertEqual(result.returncode, 1)
                self.assertEqual(json.loads(result.stdout)["status"], "missing")
                result = invoke("skill", "install", *arguments, cwd=directory)
                self.assertEqual(result.returncode, 0, result.stderr)
                result = invoke("skill", "check", *arguments, cwd=directory)
                self.assertEqual(result.returncode, 0, result.stderr)
                report = json.loads(result.stdout)
                self.assertEqual(report["status"], "current")
                self.assertEqual(report["runtime_verification"], "not_run")
                (target / "SKILL.md").write_text("customized", encoding="utf-8")
                result = invoke("skill", "update", *arguments, cwd=directory)
                self.assertEqual(result.returncode, 1)
                self.assertIn("no files changed", result.stderr)
                self.assertEqual((target / "SKILL.md").read_text(), "customized")

    def test_json_is_parseable_and_does_not_claim_conversion(self):
        result = invoke("engines", "--json")
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(result.stderr, "")
        report = json.loads(result.stdout)
        self.assertEqual(report["schema_version"], 1)
        self.assertEqual(
            {engine["id"] for engine in report["engines"]},
            {"unity", "unreal", "cocos-creator", "cocos2d-x", "layaair", "egret"},
        )
        for engine in report["engines"]:
            available = engine['id'] in {'cocos2d-x', 'cocos-creator', 'unity', 'unreal', 'layaair', 'egret'}
            self.assertEqual(engine["status"], "partial" if available or engine['id'] == 'layaair' else "planned")
            self.assertIs(engine["conversion_available"], False)
            self.assertEqual(bool(engine['cli_workflows']), available)
        layaair = next(e for e in report['engines'] if e['id'] == 'layaair')
        egret = next(e for e in report['engines'] if e['id'] == 'egret')
        self.assertEqual(egret['cli_workflows'],['inspect-egret','convert-egret-assets','convert-egret-exml'])
        self.assertTrue(layaair['inspection_available'])
        self.assertEqual(layaair['cli_workflows'], ['inspect-laya', 'draft-laya2d', 'draft-laya-ui'])
        creator = next(e for e in report['engines'] if e['id'] == 'cocos-creator')
        self.assertEqual(creator['cli_workflows'], ['inspect-creator', 'draft-creator2d'])
        cocos = next(e for e in report['engines'] if e['id'] == 'cocos2d-x')
        self.assertTrue(cocos['inspection_available'])
        self.assertEqual(cocos['cli_workflows'], ['inspect-cocos2dx', 'migrate-sample', 'run-sample'])
        unity = next(e for e in report['engines'] if e['id'] == 'unity')
        self.assertEqual(unity['cli_workflows'], ['inspect-unity', 'draft-unity-scene'])

    def test_native_helper_help_and_errors_from_other_directory(self):
        with tempfile.TemporaryDirectory() as directory:
            for command, option in (("inspect-unity", "--unity"), ("inspect-unreal", "--unreal"), ("draft-unity-scene", "--context"), ("draft-unity2d", "--context")):
                with self.subTest(command=command):
                    result = invoke(command, "--help", cwd=directory)
                    self.assertEqual(result.returncode, 0, result.stderr)
                    self.assertIn(option, result.stdout)
                    result = invoke(command, cwd=directory)
                    self.assertEqual(result.returncode, 2)
                    self.assertEqual(result.stdout, "")
            result = invoke("inspect-unity", "--source", directory, "--unity", "missing", "--scene", "Assets/A.unity", "--output", str(Path(directory)/"out"), "--workspace", str(Path(directory)/"scratch"), cwd=directory)
            self.assertEqual(result.returncode, 1)
            self.assertEqual(result.stdout, "")
            self.assertIn("Migration failed", result.stderr)
            self.assertEqual(list(Path(directory).iterdir()), [])

    def test_unity_scene_legacy_alias_preserves_help_and_input_errors(self):
        current = invoke("draft-unity-scene", "--help")
        legacy = invoke("draft-unity2d", "--help")
        self.assertEqual((current.returncode, legacy.returncode), (0, 0))
        self.assertIn("anything-to-godot draft-unity-scene", current.stdout)
        self.assertEqual(current.stdout, legacy.stdout)
        with tempfile.TemporaryDirectory() as directory:
            arguments = ("--source", directory, "--context", str(Path(directory)/"missing.json"),
                         "--scene", "Assets/Main.unity", "--output", str(Path(directory)/"out"),
                         "--workspace", str(Path(directory)/"scratch"))
            current = invoke("draft-unity-scene", *arguments)
            legacy = invoke("draft-unity2d", *arguments)
            self.assertEqual((current.returncode, legacy.returncode), (1, 1))
            self.assertEqual(current.stdout, legacy.stdout)
            self.assertEqual(current.stderr, legacy.stderr)
            self.assertEqual(list(Path(directory).iterdir()), [])

    def test_unimplemented_conversion_is_rejected(self):
        result = invoke("convert")
        self.assertEqual(result.returncode, 2)
        self.assertEqual(result.stdout, "")
        self.assertIn("invalid choice", result.stderr)

    def test_sample_pipeline_help_and_usage_require_explicit_tools(self):
        with tempfile.TemporaryDirectory() as directory:
            result = invoke("run-sample", "--help", cwd=directory)
            self.assertEqual(result.returncode, 0, result.stderr)
            self.assertIn("--cxx", result.stdout)
            self.assertIn("--export-web", result.stdout)
            result = invoke("run-sample", "cocos2dx-2048", cwd=directory)
            self.assertEqual(result.returncode, 2)
            self.assertEqual(list(Path(directory).iterdir()), [])

    def test_empty_command_shows_usage_error(self):
        result = invoke()
        self.assertEqual(result.returncode, 2)
        self.assertIn("usage:", result.stderr)

    def test_help_and_version(self):
        for argument in ["--help", "--version"]:
            with self.subTest(argument=argument):
                result = invoke(argument)
                self.assertEqual(result.returncode, 0, result.stderr)
                self.assertIn("anything-to-godot", result.stdout)

    def test_status_is_read_only_and_independent_of_current_directory(self):
        with tempfile.TemporaryDirectory() as directory:
            marker = Path(directory) / "original.txt"
            marker.write_bytes(b"source stays intact\n")
            result = invoke("engines", "--json", cwd=directory)
            self.assertEqual(result.returncode, 0, result.stderr)
            self.assertEqual(marker.read_bytes(), b"source stays intact\n")
            self.assertEqual([p.name for p in Path(directory).iterdir()], [marker.name])


if __name__ == "__main__":
    unittest.main()
