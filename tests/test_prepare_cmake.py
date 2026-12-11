import hashlib
import io
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch
import zipfile
import sys
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
import prepare_cmake


def archive(extra=None):
    data = io.BytesIO()
    with zipfile.ZipFile(data, "w") as out:
        out.writestr(prepare_cmake.BINARY, b"synthetic binary; never executed")
        out.writestr("cmake/data/doc/Copyright.txt", b"synthetic license")
        if extra: out.writestr(extra, b"unsafe")
    return data.getvalue()


class PortableCmakeTests(unittest.TestCase):
    def test_pinned_acquisition_offline_reuse_and_modified_cache(self):
        with tempfile.TemporaryDirectory() as directory:
            data = archive()
            with patch.object(prepare_cmake, "SHA256", hashlib.sha256(data).hexdigest()), patch.object(prepare_cmake, "fetch", return_value=data) as download:
                result = prepare_cmake.prepare(directory)
                self.assertEqual(result["status"], "prepared")
                self.assertFalse(result["executed"])
                self.assertEqual(prepare_cmake.prepare(directory, offline=True)["status"], "ready")
                self.assertEqual(download.call_count, 1)
                Path(result["executable"]).write_bytes(b"modified")
                with self.assertRaises(ValueError): prepare_cmake.prepare(directory)
                self.assertEqual(download.call_count, 1)

    def test_missing_offline_bad_hash_and_path_traversal_never_publish(self):
        with tempfile.TemporaryDirectory() as directory:
            with self.assertRaises(ValueError): prepare_cmake.prepare(directory, offline=True)
            with patch.object(prepare_cmake,"fetch",return_value=archive()):
                with self.assertRaises(ValueError): prepare_cmake.prepare(directory)
            data=archive("../escape.exe")
            with patch.object(prepare_cmake,"fetch",return_value=data), patch.object(prepare_cmake,"SHA256",hashlib.sha256(data).hexdigest()):
                with self.assertRaises(ValueError): prepare_cmake.prepare(directory)
            self.assertEqual(list(Path(directory).iterdir()), [])


if __name__ == "__main__": unittest.main()
