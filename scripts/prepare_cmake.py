"""Acquire a hash-pinned portable Windows x64 CMake into an external cache."""
import argparse
import hashlib
import io
import json
from pathlib import Path, PurePosixPath
import stat
import tempfile
import urllib.request
from urllib.parse import urlsplit
import zipfile

from validation_workspace import publish_directory

ROOT = Path(__file__).resolve().parents[1]
VERSION = "4.2.1"
URL = "https://files.pythonhosted.org/packages/ff/cd/54fe2d1fc0674d2f05bfdc0cbd8e4602a6541a8bbe9e4bd5839ff8397a65/cmake-4.2.1-py3-none-win_amd64.whl"
SHA256 = "c186e7b826978f86bcbada91845e949e1f5ce5c670d6db49f7ecf5bac1b334e3"
BINARY = "cmake/data/bin/cmake.exe"
RECEIPT = "cmake-origin.json"


def tree(root):
    result = {}
    for file in sorted(root.rglob("*")):
        if file.is_symlink() or not file.resolve().is_relative_to(root):
            raise ValueError("Portable cache contains a redirected path")
        if file.is_file() and file.relative_to(root).as_posix() != RECEIPT:
            result[file.relative_to(root).as_posix()] = hashlib.sha256(file.read_bytes()).hexdigest()
    return result


def fetch():
    with urllib.request.urlopen(URL, timeout=60) as response:
        final = urlsplit(response.geturl())
        if final.scheme != "https" or final.netloc != "files.pythonhosted.org":
            raise ValueError("Unexpected portable CMake download origin")
        data = response.read(64 * 1024 * 1024 + 1)
    if len(data) > 64 * 1024 * 1024: raise ValueError("CMake archive is too large")
    return data


def prepare(cache, offline=False):
    raw = Path(cache)
    if raw.is_symlink(): raise ValueError("Cache root cannot be redirected")
    cache = raw.resolve()
    if cache.is_relative_to(ROOT) or ROOT.is_relative_to(cache):
        raise ValueError("Portable tools must stay outside the product")
    target = cache / ("cmake-" + VERSION + "-win_amd64")
    if target.is_symlink() or target.resolve() != target: raise ValueError("Redirected CMake destination")
    if target.exists():
        receipt = target / RECEIPT
        if receipt.is_symlink(): raise ValueError("Redirected CMake receipt")
        old = json.loads(receipt.read_text(encoding="utf-8"))
        if (not isinstance(old, dict) or old.get("archive_sha256") != SHA256
                or old.get("url") != URL or old.get("files") != tree(target)
                or not (target / BINARY).is_file()):
            raise ValueError("Existing portable CMake is modified or unmanaged; preserve it")
        return {"status": "ready", "version": VERSION, "executable": str(target / BINARY), "executed": False}
    if offline: raise ValueError("Pinned CMake is not cached; offline mode prohibits downloading")
    data = fetch()
    if hashlib.sha256(data).hexdigest() != SHA256: raise ValueError("CMake archive SHA-256 mismatch")
    cache.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(prefix=".cmake-download-", dir=cache) as temporary:
        staged = Path(temporary) / "tool"
        staged.mkdir()
        with zipfile.ZipFile(io.BytesIO(data)) as archive:
            members = archive.infolist()
            if len(members) > 32000 or sum(m.file_size for m in members) > 256 * 1024 * 1024:
                raise ValueError("CMake archive extraction limit exceeded")
            names = set()
            for item in members:
                name = PurePosixPath(item.filename)
                if (name.is_absolute() or not name.parts or ".." in name.parts
                        or "\\" in item.filename or ":" in item.filename
                        or stat.S_ISLNK(item.external_attr >> 16)):
                    raise ValueError("Unsafe CMake archive path")
                key = name.as_posix().casefold()
                if key in names: raise ValueError("Duplicate CMake archive path")
                names.add(key)
                if item.is_dir(): continue
                file = staged.joinpath(*name.parts)
                file.parent.mkdir(parents=True, exist_ok=True)
                file.write_bytes(archive.read(item))
        if not (staged / BINARY).is_file(): raise ValueError("Missing native CMake binary")
        if not list(staged.rglob("Copyright.txt")): raise ValueError("Missing CMake license texts")
        receipt = {"version": VERSION, "url": URL, "archive_sha256": SHA256,
                   "publisher": "scikit-build CMake Python distribution; upstream Kitware CMake",
                   "files": tree(staged)}
        (staged / RECEIPT).write_text(json.dumps(receipt, indent=2), encoding="utf-8")
        publish_directory(staged, target)
    return {"status": "prepared", "version": VERSION, "executable": str(target / BINARY), "executed": False}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--cache", type=Path, required=True)
    parser.add_argument("--offline", action="store_true")
    args = parser.parse_args()
    try: result = prepare(args.cache, args.offline)
    except (OSError, ValueError, zipfile.BadZipFile) as error:
        print(json.dumps({"status": "failed", "error": str(error)}))
        return 1
    print(json.dumps(result, indent=2))
    return 0


if __name__ == "__main__": raise SystemExit(main())
