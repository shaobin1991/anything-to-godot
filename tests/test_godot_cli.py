"""Godot templates can silently ignore editor-only flags."""
from pathlib import Path
import sys
import tempfile
from types import SimpleNamespace
import unittest
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
from anything_to_godot.helpers.godot_cli import advertised_options, require_godot_options


class GodotCliTests(unittest.TestCase):
    def test_descriptions_do_not_advertise_unsupported_options(self):
        text = "  --headless  R  Works with --script.\n  --version  R  Version.\n"
        self.assertEqual(advertised_options(text), {"--headless", "--version"})

    def test_aliases_and_terminal_colors_are_supported(self):
        text = "  \x1b[92m-s, --script <script>  E\x1b[0m Run.\n  -e, --editor  E Editor.\n"
        self.assertEqual(advertised_options(text), {"--script", "--editor"})

    def test_template_fails_before_editor_workflow(self):
        result = SimpleNamespace(returncode=0, stdout=b"  --headless  R Headless, with --script.\n")
        with tempfile.TemporaryDirectory() as directory, patch("anything_to_godot.helpers.godot_cli.subprocess.run", return_value=result) as run:
            executable = Path(directory) / "godot.exe"
            executable.touch()
            with self.assertRaisesRegex(ValueError, "--editor, --import"):
                require_godot_options(executable, ["--headless", "--editor", "--import"])
            self.assertEqual(run.call_args.args[0][1:], ["--headless", "--help"])

    def test_failed_help_does_not_establish_capabilities(self):
        with tempfile.TemporaryDirectory() as directory, patch("anything_to_godot.helpers.godot_cli.subprocess.run", return_value=SimpleNamespace(returncode=1)):
            executable = Path(directory) / "godot.exe"
            executable.touch()
            with self.assertRaisesRegex(RuntimeError, "capability query failed"):
                require_godot_options(executable, ["--editor"])
