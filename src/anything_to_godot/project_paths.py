"""Local source/output isolation and bounded resource paths shared by adapters."""

import hashlib
from pathlib import Path
import stat
from urllib.parse import urlsplit

def reject_link(path: Path) -> None:
    if path.is_symlink() or getattr(path.lstat(), "st_file_attributes", 0) & getattr(stat, "FILE_ATTRIBUTE_REPARSE_POINT", 0):
        raise ValueError(f"Linked/reparse input is not supported: {path.name}")


def isolated_paths(source: Path, output: Path):
    for path in (source.absolute(), output.absolute()):
        for ancestor in (path, *path.parents):
            if ancestor.exists() or ancestor.is_symlink():
                reject_link(ancestor)
    source = source.resolve(strict=True)
    output = output.resolve()
    if not source.is_dir():
        raise ValueError("Source must be a project directory")
    if output.exists():
        raise ValueError("Output exists; choose a fresh directory to preserve edits")
    if output.is_relative_to(source) or source.is_relative_to(output):
        raise ValueError("Source and output must not contain each other")
    return source, output


def local_file(root: Path, name: str) -> Path:
    if not isinstance(name, str) or not name or "\\" in name:
        raise ValueError("Expected a local forward-slash resource path")
    parsed = urlsplit(name)
    if parsed.scheme or parsed.netloc or parsed.query or parsed.fragment:
        raise ValueError("Remote or decorated resource URLs are unsupported")
    candidate = Path(name)
    if candidate.is_absolute() or ".." in candidate.parts or ":" in name:
        raise ValueError("Resource path escapes its root")
    path = root / candidate
    for ancestor in (path, *path.parents):
        if ancestor == root.parent:
            break
        if ancestor.exists() or ancestor.is_symlink():
            reject_link(ancestor)
    if not path.resolve().is_relative_to(root.resolve()):
        raise ValueError("Resource path escapes its root")
    return path


def fingerprint(path: Path) -> str:
    if path.stat().st_size > 64 * 1024 * 1024:
        raise ValueError("Resource exceeds 64 MiB")
    return hashlib.sha256(path.read_bytes()).hexdigest()
