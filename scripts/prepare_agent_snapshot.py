"""Freeze a trusted Agent editor and scene API for repeatable external validation."""
import argparse
import hashlib
import json
from pathlib import Path, PurePosixPath
import shutil
import tempfile

from validation_workspace import publish_directory

ROOT = Path(__file__).resolve().parents[1]
MANIFEST = "agent-snapshot.json"
FOLDERS = ("agent/tools", "agent/workers", "agent/api")
EXTENSIONS = {".py", ".gd", ".gdshader", ".json"}


def digest(path):
    with path.open("rb") as stream:
        return hashlib.file_digest(stream, "sha256").hexdigest()


def api_files(root):
    files = {}
    for folder in FOLDERS:
        directory = root / folder
        if (not directory.is_dir() or directory.is_symlink()
                or not directory.resolve().is_relative_to(root)):
            raise ValueError("Missing or redirected Agent API directory: " + folder)
        for path in sorted(directory.rglob("*")):
            if "__pycache__" in path.parts: continue
            if path.is_symlink() or not path.resolve().is_relative_to(root):
                raise ValueError("Agent API contains a redirected path")
            if path.is_file() and path.suffix in EXTENSIONS:
                files[path.relative_to(root).as_posix()] = path
    for name in ["LICENSE.txt", "COPYRIGHT.txt"]:
        path = root / name
        if not path.is_file() or path.is_symlink(): raise ValueError("Missing engine notice: " + name)
        files[name] = path
    return files


def check_snapshot(root):
    root = Path(root).resolve(strict=True)
    receipt = root / MANIFEST
    if receipt.is_symlink(): raise ValueError("Redirected snapshot manifest")
    report = json.loads(receipt.read_text(encoding="utf-8"))
    if not isinstance(report, dict) or type(report.get("schema_version")) is not int or report["schema_version"] != 1:
        raise ValueError("Invalid Agent snapshot manifest")
    relative = report.get("editor_relative")
    if (not isinstance(relative, str) or PurePosixPath(relative).is_absolute()
            or ".." in PurePosixPath(relative).parts or "\\" in relative or ":" in relative
            or not relative.startswith("bin/") or not relative.endswith(".exe")):
        raise ValueError("Invalid snapshot editor path")
    files = api_files(root)
    binary = root / relative
    if binary.is_symlink() or not binary.resolve().is_relative_to(root):
        raise ValueError("Redirected snapshot editor")
    files[relative] = binary
    actual = {name: digest(path) for name, path in files.items()}
    if actual != report.get("files"): raise ValueError("Agent snapshot code, API data or editor changed")
    return {"status": "verified", "engine_root": str(root), "editor": str(binary),
            "manifest_sha256": digest(receipt), "files": len(actual), "executed": False}


def prepare(engine_root, editor, output):
    engine, editor = Path(engine_root).resolve(strict=True), Path(editor).resolve(strict=True)
    target = Path(output)
    if target.exists() or target.is_symlink(): raise ValueError("Snapshot output must be new")
    target = target.resolve()
    for protected in (ROOT, engine, editor):
        if target.is_relative_to(protected) or protected.is_relative_to(target):
            raise ValueError("Snapshot overlaps tool, engine or editor input")
    if not editor.is_file() or not editor.name.endswith(".exe") or editor.name.endswith(".console.exe"):
        raise ValueError("Select the native full editor, not the console launcher")
    files = api_files(engine)
    if "agent/tools/scene_sessions.py" not in files or "agent/workers/runtime_session.gd" not in files:
        raise ValueError("Missing real-scene API")
    relative = "bin/" + editor.name
    files[relative] = editor
    before = {name: digest(path) for name, path in files.items()}
    target.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(prefix=".agent-freeze-", dir=target.parent) as directory:
        staged = Path(directory) / "runtime"
        staged.mkdir()
        for name, source in files.items():
            destination = staged / name
            destination.parent.mkdir(parents=True, exist_ok=True)
            shutil.copyfile(source, destination)
            if digest(destination) != before[name]: raise ValueError("Input changed while copying Agent snapshot")
        after_files = api_files(engine)
        after_files[relative] = editor
        if {name: digest(path) for name, path in after_files.items()} != before:
            raise ValueError("Agent input changed during snapshot preparation; nothing published")
        report = {"schema_version": 1, "source_engine_root": str(engine), "source_editor": str(editor),
                  "editor_relative": relative, "files": before,
                  "scope": "Frozen scene API and supplied editor; not an engine build or GPU/environment snapshot"}
        (staged / MANIFEST).write_text(json.dumps(report, indent=2), encoding="utf-8")
        check_snapshot(staged)
        publish_directory(staged, target)
    result = check_snapshot(target)
    result["status"] = "prepared"
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--engine-root", type=Path)
    parser.add_argument("--editor", type=Path)
    parser.add_argument("--output", type=Path)
    parser.add_argument("--check", type=Path)
    args = parser.parse_args()
    if args.check and any([args.engine_root, args.editor, args.output]):
        parser.error("Choose --check or the three preparation paths")
    if not args.check and not all([args.engine_root, args.editor, args.output]):
        parser.error("Preparation requires --engine-root, --editor and --output")
    try:
        result = check_snapshot(args.check) if args.check else prepare(args.engine_root, args.editor, args.output)
    except (OSError, ValueError) as error:
        print(json.dumps({"status": "failed", "error": str(error)}))
        return 1
    print(json.dumps(result, indent=2))
    return 0


if __name__ == "__main__": raise SystemExit(main())
