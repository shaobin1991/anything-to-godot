"""Verify scratch cleanup cannot claim inputs, user data or a concurrent run."""

import importlib.util
import os
from pathlib import Path
import tempfile
import subprocess
import unittest
from unittest import mock

SPEC = importlib.util.spec_from_file_location("validation_workspace", Path(__file__).resolve().parents[1] / "scripts/validation_workspace.py")
MODULE = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(MODULE)
workspace = MODULE.validation_workspace


class ValidationWorkspaceTests(unittest.TestCase):
    def test_transient_windows_lock_is_retried(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory) / "run"
            original = MODULE.shutil.rmtree
            calls = []
            error = PermissionError("transient sharing violation")
            error.winerror = 32
            def remove(path):
                calls.append(path)
                if len(calls) == 1:
                    raise error
                original(path)
            with mock.patch.object(MODULE.shutil, 'rmtree', side_effect=remove), mock.patch.object(MODULE.time, 'sleep'):
                with workspace(root) as work:
                    (work / 'generated').write_text('scratch')
            self.assertEqual(len(calls), 2)
            self.assertFalse((root / 'work').exists())

    def test_persistent_lock_fails_and_releases_ownership_lock(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory) / 'run'
            error = PermissionError('persistent sharing violation')
            error.winerror = 32
            with mock.patch.object(MODULE.shutil, 'rmtree', side_effect=error) as remove, mock.patch.object(MODULE.time, 'sleep'):
                with self.assertRaises(PermissionError):
                    with workspace(root):
                        pass
                self.assertEqual(remove.call_count, 8)
            self.assertFalse((root / '.lock').exists())
            self.assertTrue((root / 'work').exists())

    def test_other_cleanup_errors_are_not_hidden(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory) / 'run'
            with mock.patch.object(MODULE.shutil, 'rmtree', side_effect=PermissionError('permissions')) as remove:
                with self.assertRaises(PermissionError):
                    with workspace(root):
                        pass
                self.assertEqual(remove.call_count, 1)

    def test_success_and_failure_clean_scratch_but_keep_evidence(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory) / "run"
            for fail in (False, True):
                try:
                    with workspace(root) as work:
                        (work / "generated.txt").write_text("temporary")
                        (root / "report.json").write_text("retained")
                        if fail:
                            raise RuntimeError("validation failed")
                except RuntimeError:
                    self.assertTrue(fail)
                self.assertFalse((root / "work").exists())
                self.assertFalse((root / ".lock").exists())
                self.assertEqual((root / "report.json").read_text(), "retained")

    def test_unowned_nonempty_directory_is_untouched(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            original = root / "project.godot"
            original.write_text("user project")
            with self.assertRaises(ValueError):
                with workspace(root):
                    self.fail("must not claim user content")
            self.assertEqual(original.read_text(), "user project")

    def test_protected_ancestors_and_descendants_are_rejected(self):
        with tempfile.TemporaryDirectory() as directory:
            source = Path(directory) / "source"
            source.mkdir()
            for root in (source, source / "nested", source.parent):
                with self.assertRaises(ValueError):
                    with workspace(root, (source,)):
                        self.fail("must not overlap source")
            self.assertTrue(source.is_dir())

    def test_concurrent_run_is_rejected_without_removing_first_lock(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory) / "run"
            with workspace(root) as work:
                (work / "active").write_text("first run")
                with self.assertRaises(FileExistsError):
                    with workspace(root):
                        self.fail("must not share scratch")
                self.assertTrue((root / ".lock").exists())
                self.assertTrue((work / "active").exists())

    def test_owned_stale_work_is_replaced(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory) / "run"
            with workspace(root):
                pass
            stale = root / "work"
            stale.mkdir()
            (stale / "incomplete").write_text("old run")
            with workspace(root) as work:
                self.assertFalse((work / "incomplete").exists())

    def test_redirected_scratch_is_not_deleted(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory) / "run"
            with workspace(root):
                pass
            outside = Path(directory) / "source"
            outside.mkdir()
            (outside / "original").write_text("source")
            try:
                (root / "work").symlink_to(outside, target_is_directory=True)
            except OSError:
                if os.name != "nt":
                    self.skipTest("Directory symlinks unavailable")
                result = subprocess.run(['cmd', '/c', 'mklink', '/J', str(root / 'work'), str(outside)], capture_output=True)
                if result.returncode:
                    self.skipTest("Directory junctions unavailable")
            with self.assertRaises(ValueError):
                with workspace(root):
                    self.fail("must not follow redirected scratch")
            self.assertEqual((outside / "original").read_text(), "source")


if __name__ == "__main__":
    unittest.main()
