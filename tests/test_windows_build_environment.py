"""Child-only normalization for native Windows build tools."""
import importlib.util
from pathlib import Path
import unittest
from unittest.mock import patch


spec = importlib.util.spec_from_file_location(
    "run_windows_build", Path(__file__).resolve().parents[1] / "scripts/run_windows_build.py"
)
helper = importlib.util.module_from_spec(spec)
spec.loader.exec_module(helper)


class WindowsBuildEnvironmentTests(unittest.TestCase):
    def test_case_duplicates_are_collapsed_without_mutating_parent(self):
        environment = {"HTTPS_PROXY": "first", "https_proxy": "second", "Path": "tools"}
        original = environment.copy()
        with patch.object(helper.subprocess, "run") as child:
            child.return_value.returncode = 7
            self.assertEqual(helper.run(["tool.exe", "argument with spaces"], environment), 7)
            child.assert_called_once_with(
                ["tool.exe", "argument with spaces"],
                env={"HTTPS_PROXY": "second", "PATH": "tools"}, shell=False,
            )
        self.assertEqual(environment, original)
