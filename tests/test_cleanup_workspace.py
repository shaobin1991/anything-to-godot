"""Check cleanup boundaries and preservation of changed contents."""
import sys
from pathlib import Path
import tempfile
import os
import subprocess
import unittest
from unittest import mock
import json

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
from anything_to_godot.helpers.cleanup_workspace import apply_plan, create_plan, main


class CleanupTests(unittest.TestCase):
    def test_cli_plan_cannot_write_inside_protected_input(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory).resolve()
            (root / "copy").mkdir()
            source = root / "source"
            source.mkdir()
            (source / "keep.txt").write_bytes(b"original")
            report = source / "new/nested/report.json"
            arguments = ["cleanup", "plan", "--root", str(root), "--disposable", "copy",
                         "--protect", str(source), "--report", str(report)]
            with mock.patch.object(sys, "argv", arguments):
                with self.assertRaises(SystemExit) as error:
                    main()
            self.assertNotEqual(error.exception.code, 0)
            self.assertEqual(list(source.iterdir()), [source / "keep.txt"])
            self.assertEqual((source / "keep.txt").read_bytes(), b"original")
            self.assertTrue((root / "copy").exists())

    def test_receipt_conflicts_preserve_files_before_deletion(self):
        for conflict in ("protected", "existing", "plan", "protected-new"):
            with self.subTest(conflict=conflict), tempfile.TemporaryDirectory() as directory:
                root = Path(directory).resolve()
                (root / "copy").mkdir()
                protected = root / "source"
                protected.mkdir()
                receipt = protected / "new.json" if conflict == "protected-new" else root / (conflict + ".json")
                if conflict != "protected-new":
                    receipt.write_bytes(b"must survive")
                protected_paths = [protected, receipt] if conflict == "protected" else [protected]
                plan = create_plan(root, ["copy"], protected_paths)
                with mock.patch("anything_to_godot.helpers.cleanup_workspace.shutil.rmtree") as delete:
                    with self.assertRaises((ValueError, OSError)):
                        apply_plan(plan, receipt)
                    delete.assert_not_called()
                if conflict != "protected-new":
                    self.assertEqual(receipt.read_bytes(), b"must survive")
                else:
                    self.assertFalse(receipt.exists())
                self.assertTrue((root / "copy").exists())

    def test_legacy_temporary_name_is_not_overwritten(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory).resolve()
            (root / "copy").mkdir()
            temporary = root / "receipt.json.tmp"
            temporary.write_bytes(b"user data")
            result = apply_plan(create_plan(root, ["copy"]), root / "receipt.json")
            self.assertEqual(result["status"], "completed")
            self.assertEqual(temporary.read_bytes(), b"user data")
            self.assertEqual(sorted(p.name for p in root.iterdir()), ["receipt.json", "receipt.json.tmp"])

    def test_changed_owned_receipt_is_not_overwritten(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory).resolve()
            (root / "copy").mkdir()
            receipt = root / "receipt.json"
            def interfere(target):
                receipt.write_bytes(b"changed by another writer")
                raise PermissionError("stop")
            with mock.patch("anything_to_godot.helpers.cleanup_workspace.shutil.rmtree", side_effect=interfere):
                with self.assertRaisesRegex(ValueError, "receipt changed"):
                    apply_plan(create_plan(root, ["copy"]), receipt)
            self.assertEqual(receipt.read_bytes(), b"changed by another writer")
            self.assertTrue((root / "copy").exists())

    def test_partial_failure_receipt(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory).resolve()
            (root / "copy").mkdir()
            plan = create_plan(root, ["copy"])
            with mock.patch("anything_to_godot.helpers.cleanup_workspace.shutil.rmtree", side_effect=PermissionError("locked")):
                with self.assertRaises(PermissionError):
                    apply_plan(plan, root / "receipt.json")
            result = json.loads((root / "receipt.json").read_text())
            self.assertEqual(result["status"], "failed")
            self.assertEqual(result["deleted"], [])
            self.assertTrue((root / "copy").exists())

    def test_plan_then_apply_keeps_evidence(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory).resolve()
            (root / "copy").mkdir()
            (root / "copy/data").write_bytes(b"abc")
            (root / "report.json").write_text("evidence")
            plan = create_plan(root, ["copy"], [root / "report.json"])
            self.assertEqual(plan["targets"][0]["bytes"], 3)
            self.assertTrue((root / "copy/data").exists())
            result = apply_plan(plan, root / "cleanup.json")
            self.assertEqual(result["status"], "completed")
            self.assertFalse((root / "copy").exists())
            self.assertEqual((root / "report.json").read_text(), "evidence")

    def test_entire_set_checked_before_deletion(self):
        for change in ("edit", "add", "empty_directory"):
            with self.subTest(change=change), tempfile.TemporaryDirectory() as directory:
                root = Path(directory).resolve()
                for name in ("first", "second"):
                    (root / name).mkdir()
                    (root / name / "data").write_text("original")
                plan = create_plan(root, ["first", "second"])
                if change == "empty_directory":
                    (root / "second/new").mkdir()
                else:
                    (root / "second" / ("data" if change == "edit" else "new")).write_text("changed")
                with self.assertRaises(ValueError):
                    apply_plan(plan, root / "receipt.json")
                self.assertTrue((root / "first/data").exists())

    def test_unsafe_and_protected_paths(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory).resolve()
            (root / "source").mkdir()
            cases = [(["."], []), ([".."], []), ([str(root)], []),
                     (["source"], [root / "source"]),
                     (["source"], [root / "source/data"]),
                     (["source", "source"], [])]
            for paths, protected in cases:
                with self.subTest(paths=paths), self.assertRaises(ValueError):
                    create_plan(root, paths, protected)

    def test_redirected_child(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory).resolve()
            (root / "copy").mkdir()
            (root / "source").mkdir()
            try:
                (root / "copy/link").symlink_to(root / "source", target_is_directory=True)
            except OSError:
                if os.name != "nt":
                    self.skipTest("Symlinks unavailable")
                result = subprocess.run(["cmd", "/c", "mklink", "/J", str(root / "copy/link"), str(root / "source")], capture_output=True)
                if result.returncode:
                    self.skipTest("Directory junctions unavailable")
            with self.assertRaises(ValueError):
                create_plan(root, ["copy"])

    def test_receipt_outside_target(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory).resolve()
            (root / "copy").mkdir()
            plan = create_plan(root, ["copy"])
            with self.assertRaises(ValueError):
                apply_plan(plan, root / "copy/receipt.json")
            self.assertTrue((root / "copy").exists())


if __name__ == "__main__":
    unittest.main()
