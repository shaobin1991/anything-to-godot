"""Discover or acquire pinned external converters without vendoring them."""

import argparse
import hashlib
import io
import json
import os
from pathlib import Path, PurePosixPath
import stat
import sys
import urllib.error
import urllib.request
from urllib.parse import urlsplit
import zipfile

from validation_workspace import validation_workspace, publish_directory

ROOT = Path(__file__).resolve().parents[1]
PINS = json.loads(Path(__file__).with_suffix(".json").read_text(encoding="utf-8"))
MAX_DOWNLOAD = 16 * 1024 * 1024
MAX_EXTRACTED = 64 * 1024 * 1024
METADATA = ".x2g-origin.json"


def default_cache():
    base = os.environ.get("LOCALAPPDATA") if os.name == "nt" else os.environ.get("XDG_CACHE_HOME")
    return (Path(base) if base else Path.home() / ".cache") / "anything-to-godot/engine-tools"


def digest(data):
    return hashlib.sha256(data).hexdigest()


def tree_digest(root):
    hashes = {}
    total = 0
    for path in sorted(root.rglob("*")):
        if path.is_symlink() or not path.resolve().is_relative_to(root):
            raise ValueError("Dependency cache contains a redirected path")
        if path.is_file() and path.relative_to(root).as_posix() != METADATA:
            total += path.stat().st_size
            if total > MAX_EXTRACTED or len(hashes) >= 2000:
                raise ValueError("Dependency cache exceeds verification limits")
            hashes[path.relative_to(root).as_posix()] = digest(path.read_bytes())
    return digest(json.dumps(hashes, sort_keys=True, separators=(",", ":")).encode())


def tool_path(backend, cache):
    root = Path(cache).resolve()
    target = root / backend / PINS[backend]["revision"]
    if target.resolve() != target:
        raise ValueError("Managed dependency path redirects outside its cache location")
    return target


def doctor(backend, cache):
    pin = PINS[backend]
    path = tool_path(backend, cache)
    result = {"backend": backend, "path": str(path), "revision": pin["revision"], "license": pin["license"], "status": "missing"}
    if not path.exists():
        return result
    try:
        if path.resolve() != path or path.is_symlink() or not path.is_dir():
            raise ValueError("Dependency directory is redirected or not a directory")
        metadata = path / METADATA
        if metadata.is_symlink() or json.loads(metadata.read_text(encoding="utf-8")) != pin:
            raise ValueError("Dependency provenance does not match the pin")
        if tree_digest(path) != pin["tree_sha256"]:
            raise ValueError("Dependency content differs from the pinned archive")
        if digest((path / pin["license_file"]).read_bytes()) != pin["license_sha256"]:
            raise ValueError("Dependency license differs from the pin")
        result["status"] = "ready"
    except (OSError, ValueError) as error:
        result.update(status="modified", error=str(error))
    return result


def download(url):
    parsed = urlsplit(url)
    if parsed.scheme != "https" or parsed.netloc != "codeload.github.com":
        raise ValueError("Dependency download must use the pinned HTTPS origin")
    request = urllib.request.Request(url, headers={"User-Agent": "anything-to-godot-engine-tools"})
    with urllib.request.urlopen(request, timeout=60) as response:
        final = urlsplit(response.geturl())
        if final.scheme != "https" or final.netloc != "codeload.github.com":
            raise ValueError("Dependency download redirected outside the pinned origin")
        data = response.read(MAX_DOWNLOAD + 1)
        if len(data) > MAX_DOWNLOAD:
            raise ValueError("Dependency archive exceeds the download limit")
        return data


def extract(data, destination, prefix):
    with zipfile.ZipFile(io.BytesIO(data)) as archive:
        members = archive.infolist()
        if len(members) > 2000 or sum(m.file_size for m in members) > MAX_EXTRACTED:
            raise ValueError("Dependency archive exceeds extraction limits")
        names = set()
        for member in members:
            path = PurePosixPath(member.filename)
            if (path.is_absolute() or not path.parts or path.parts[0] != prefix or ".." in path.parts
                    or "\\" in member.filename or ":" in member.filename
                    or stat.S_ISLNK(member.external_attr >> 16)):
                raise ValueError("Unsafe dependency archive member")
            relative = Path(*path.parts[1:])
            if not relative.parts or member.is_dir():
                continue
            key = relative.as_posix().casefold()
            if key in names:
                raise ValueError("Duplicate dependency archive member")
            names.add(key)
            output = destination / relative
            output.parent.mkdir(parents=True, exist_ok=True)
            output.write_bytes(archive.read(member))


def acquire(backend, cache=None, offline=False):
    cache = Path(cache or default_cache()).resolve()
    if cache.is_relative_to(ROOT) or ROOT.is_relative_to(cache):
        raise ValueError("Managed dependencies must be outside the product")
    state = doctor(backend, cache)
    if state["status"] == "ready":
        return Path(state["path"])
    if state["status"] != "missing":
        raise ValueError("Managed dependency was changed; preserve it and use --tool-root for intentional custom code or choose an empty cache")
    if offline:
        raise ValueError("Dependency is missing in offline mode; run engine_tools.py setup with network access or supply --tool-root")
    pin = PINS[backend]
    with validation_workspace(cache, (ROOT,)) as work:
        state = doctor(backend, cache)
        if state["status"] == "ready":
            return Path(state["path"])
        if state["status"] != "missing":
            raise ValueError("Dependency changed while setup was starting")
        payload = download(pin["archive_url"])
        if digest(payload) != pin["archive_sha256"]:
            raise ValueError("Dependency archive SHA-256 mismatch")
        staged = work / "tool"
        staged.mkdir()
        extract(payload, staged, pin["archive_prefix"])
        if tree_digest(staged) != pin["tree_sha256"]:
            raise ValueError("Extracted dependency tree differs from the pin")
        if digest((staged / pin["license_file"]).read_bytes()) != pin["license_sha256"]:
            raise ValueError("Downloaded license differs from the pin")
        (staged / METADATA).write_text(json.dumps(pin, indent=2), encoding="utf-8")
        target = tool_path(backend, cache)
        target.parent.mkdir(exist_ok=True)
        if target.exists() or target.is_symlink():
            raise ValueError("Dependency destination appeared during setup")
        publish_directory(staged, target)
    checked = doctor(backend, cache)
    if checked["status"] != "ready":
        raise RuntimeError("Installed dependency failed verification; inspect the managed cache")
    return target


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("command", choices=["doctor", "setup"])
    parser.add_argument("--backend", required=True, choices=PINS)
    parser.add_argument("--cache", type=Path, default=default_cache())
    parser.add_argument("--offline", action="store_true")
    args = parser.parse_args()
    try:
        if args.command == "setup":
            acquire(args.backend, args.cache, args.offline)
        result = doctor(args.backend, args.cache)
    except (OSError, ValueError, RuntimeError, zipfile.BadZipFile) as error:
        print(json.dumps({"status": "failed", "error": str(error)}), file=sys.stderr)
        return 1
    print(json.dumps(result))
    return 0 if result["status"] == "ready" else 1


if __name__ == "__main__":
    raise SystemExit(main())
