"""Canonical identities must stay unique while translations share them."""
import importlib.util
from pathlib import Path
import tempfile
import unittest


spec = importlib.util.spec_from_file_location(
    "check_documentation", Path(__file__).resolve().parents[1] / "scripts/check_documentation.py"
)
checker = importlib.util.module_from_spec(spec)
spec.loader.exec_module(checker)


class DocumentationIdentityTests(unittest.TestCase):
    def test_diagram_translation_preserves_code_example_checks(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            self.pair(root, "one", "custom-engine.node.position")
            source, target = root / "one.md", root / "one.zh-CN.md"
            for path, label in [(source, "Inspect"), (target, "检查")]:
                with path.open("a", encoding="utf-8") as stream:
                    stream.write(f"\n```mermaid\nflowchart TD\n A[{label}] --> B[Verify]\n```\n")
                    stream.write("\n```sh\npython scripts/dev.py --help\n```\n")
            self.assertEqual(checker.check(root)[1], [])
            target.write_text(target.read_text(encoding="utf-8").replace("--help", "--version"), encoding="utf-8")
            self.assertTrue(any("fenced examples differ" in e for e in checker.check(root)[1]))
            target.write_text(target.read_text(encoding="utf-8").replace("--version", "--help").replace("```mermaid", "```text"), encoding="utf-8")
            self.assertTrue(any("fenced examples differ" in e for e in checker.check(root)[1]))

    def pair(self, root, name, identity, translated=None):
        (root / f"{name}.md").write_text(
            f"[简体中文]({name}.zh-CN.md)\n\nID: `{identity}`.\n", encoding="utf-8"
        )
        (root / f"{name}.zh-CN.md").write_text(
            f"[English]({name}.md)\n\nID: `{translated or identity}`.\n", encoding="utf-8"
        )

    def test_same_translation_is_allowed_but_second_definition_is_rejected(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            self.pair(root, "one", "custom-engine.node.position")
            self.assertEqual(checker.check(root)[1], [])
            self.pair(root, "two", "custom-engine.node.position")
            errors = checker.check(root)[1]
            self.assertEqual(len(errors), 1, errors)
            self.assertIn("duplicate rule ID", errors[0])

    def test_invalid_and_mismatched_ids_are_reported(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            self.pair(root, "one", "C2D-001")
            self.assertTrue(any("invalid semantic rule ID" in e for e in checker.check(root)[1]))
            self.pair(root, "one", "custom-engine.node.position", "custom-engine.node.rotation")
            self.assertTrue(any("rule IDs differ" in e for e in checker.check(root)[1]))
