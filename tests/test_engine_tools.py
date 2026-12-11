"""Managed converters preserve pins/notices and fail without damaging existing code."""
import hashlib
import io
import json
from pathlib import Path
import stat
import sys
import tempfile
import unittest
from unittest.mock import patch
import zipfile

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
import engine_tools
from validation_workspace import publish_directory


def fixture():
    files = {"LICENSE": b"MIT test fixture notice\n", "adapter.gd": b"extends RefCounted\n"}
    buffer = io.BytesIO()
    with zipfile.ZipFile(buffer, "w") as archive:
        for name, data in files.items():
            archive.writestr("tool-fixed/" + name, data)
    payload = buffer.getvalue()
    hashes = {name: hashlib.sha256(data).hexdigest() for name, data in files.items()}
    pin = {"revision": "fixed", "license": "MIT", "license_file": "LICENSE", "archive_prefix": "tool-fixed",
           "archive_url": "https://codeload.github.com/example/tool/zip/fixed",
           "archive_sha256": hashlib.sha256(payload).hexdigest(), "license_sha256": hashes["LICENSE"],
           "tree_sha256": hashlib.sha256(json.dumps(hashes, sort_keys=True, separators=(",", ":")).encode()).hexdigest()}
    return payload, pin, files


class EngineToolTests(unittest.TestCase):
    def test_publication_retries_transient_lock_but_preserves_existing_targets(self):
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            source, target = root / "stage", root / "target"
            source.mkdir()
            (source / "notice.txt").write_text("retain")
            rename = Path.rename
            locked = PermissionError("sharing lock")
            locked.winerror = 32
            attempts = []
            def transient(path, destination):
                attempts.append(path)
                if len(attempts) == 1:
                    raise locked
                return rename(path, destination)
            with patch.object(Path, "rename", transient), patch("validation_workspace.time.sleep"):
                publish_directory(source, target)
            self.assertEqual(len(attempts), 2)
            source.mkdir()
            with self.assertRaises(FileExistsError):
                publish_directory(source, target)
            self.assertEqual((target / "notice.txt").read_text(), "retain")

    def test_persistent_publication_lock_is_not_reported_as_success(self):
        with tempfile.TemporaryDirectory() as temporary:
            source, target = Path(temporary) / "stage", Path(temporary) / "target"
            source.mkdir()
            locked = PermissionError("sharing lock")
            locked.winerror = 5
            with patch.object(Path, "rename", side_effect=locked) as rename, patch("validation_workspace.time.sleep"):
                with self.assertRaises(PermissionError):
                    publish_directory(source, target)
                self.assertEqual(rename.call_count, 8)
            self.assertTrue(source.exists())
            self.assertFalse(target.exists())

    def test_cold_download_offline_reuse_license_and_modified_cache(self):
        payload, pin, files = fixture()
        with tempfile.TemporaryDirectory() as temporary, patch.dict(engine_tools.PINS, {"test": pin}), patch("engine_tools.download", return_value=payload) as download:
            cache = Path(temporary) / "cache"
            self.assertEqual(engine_tools.doctor("test", cache)["status"], "missing")
            self.assertFalse(cache.exists())
            target = engine_tools.acquire("test", cache)
            self.assertEqual((target / "LICENSE").read_bytes(), files["LICENSE"])
            self.assertEqual(engine_tools.doctor("test", cache)["status"], "ready")
            self.assertEqual(engine_tools.acquire("test", cache, offline=True), target)
            self.assertEqual(download.call_count, 1)
            (target / "adapter.gd").write_text("user modification")
            self.assertEqual(engine_tools.doctor("test", cache)["status"], "modified")
            with self.assertRaisesRegex(ValueError, "changed"):
                engine_tools.acquire("test", cache)
            self.assertEqual((target / "adapter.gd").read_text(), "user modification")
            self.assertFalse((cache / "work").exists())

    def test_offline_missing_and_unowned_cache_do_not_download(self):
        with tempfile.TemporaryDirectory() as temporary, patch("engine_tools.download") as download:
            cache = Path(temporary) / "cache"
            with self.assertRaisesRegex(ValueError, "offline"):
                engine_tools.acquire("unity-unidot", cache, offline=True)
            self.assertFalse(cache.exists())
            cache.mkdir()
            (cache / "user.txt").write_text("retain")
            with self.assertRaisesRegex(ValueError, "nonempty"):
                engine_tools.acquire("unity-unidot", cache)
            download.assert_not_called()
            self.assertEqual((cache / "user.txt").read_text(), "retain")

    def test_corrupt_archive_or_license_never_publishes(self):
        payload, pin, _ = fixture()
        for field in ["archive_sha256", "license_sha256", "tree_sha256"]:
            bad = dict(pin, **{field: "0" * 64})
            with self.subTest(field=field), tempfile.TemporaryDirectory() as temporary, patch.dict(engine_tools.PINS, {"test": bad}), patch("engine_tools.download", return_value=payload):
                cache = Path(temporary) / "cache"
                expected = {"archive_sha256": "SHA-256", "license_sha256": "license", "tree_sha256": "tree"}[field]
                with self.assertRaisesRegex(ValueError, expected):
                    engine_tools.acquire("test", cache)
                self.assertFalse(engine_tools.tool_path("test", cache).exists())
                self.assertFalse((cache / "work").exists())
                self.assertFalse((cache / ".lock").exists())

    def test_zip_traversal_links_and_case_collisions_are_rejected(self):
        for names in [["tool/../escape"], ["tool/A", "tool/a"], ["tool/link"]]:
            buffer = io.BytesIO()
            with zipfile.ZipFile(buffer, "w") as archive:
                for name in names:
                    member = zipfile.ZipInfo(name)
                    if name.endswith("link"):
                        member.external_attr = (stat.S_IFLNK | 0o777) << 16
                    archive.writestr(member, b"target")
            with self.subTest(names=names), tempfile.TemporaryDirectory() as temporary:
                with self.assertRaises(ValueError):
                    engine_tools.extract(buffer.getvalue(), Path(temporary), "tool")


if __name__ == "__main__":
    unittest.main()
