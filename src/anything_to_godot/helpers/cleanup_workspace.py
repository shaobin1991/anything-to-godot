"""Review explicit disposable files or directories before deleting unchanged contents."""

import argparse
import hashlib
import json
import os
from pathlib import Path
import shutil
import stat
import tempfile


def _plain(path):
    info = path.lstat()
    if stat.S_ISLNK(info.st_mode) or getattr(info, "st_file_attributes", 0) & 0x400:
        raise ValueError(f"Redirected path is not a cleanup target: {path}")


def _inside(root, relative):
    relative = Path(relative)
    if relative.is_absolute() or not relative.parts or any(p in {"..", "."} for p in relative.parts):
        raise ValueError(f"Expected a relative child directory: {relative}")
    path = root
    for part in relative.parts:
        path = path / part
        _plain(path)
    if path.resolve() == root or not path.resolve().is_relative_to(root):
        raise ValueError("Cleanup target escapes its root")
    return path


def _inventory(path):
    _plain(path)
    if path.is_file():
        with path.open("rb") as stream:
            digest = hashlib.file_digest(stream, "sha256").hexdigest()
        return {"bytes": path.stat().st_size, "sha256": digest}
    if not path.is_dir():
        raise ValueError(f"Expected a regular file or directory: {path}")
    files, directories, size = {}, [], 0
    def unreadable(error):
        raise error

    for current, dirs, names in os.walk(path, followlinks=False, onerror=unreadable):
        current = Path(current)
        _plain(current)
        for name in sorted(dirs):
            child = current / name
            _plain(child)
            directories.append(child.relative_to(path).as_posix())
        for name in sorted(names):
            child = current / name
            _plain(child)
            if not child.is_file():
                raise ValueError(f"Not a regular file: {child}")
            digest = hashlib.sha256()
            with child.open("rb") as stream:
                for block in iter(lambda: stream.read(1024 * 1024), b""):
                    digest.update(block)
            length = child.stat().st_size
            files[child.relative_to(path).as_posix()] = {"bytes": length, "sha256": digest.hexdigest()}
            size += length
    return {"bytes": size, "directories": sorted(directories), "files": files}


def _check_protected(target, protected):
    for path in protected:
        path = Path(path).resolve()
        if target.is_relative_to(path) or path.is_relative_to(target):
            raise ValueError(f"Cleanup target overlaps protected path: {path}")


def create_plan(root, candidates, protected=()):
    root = Path(root)
    _plain(root)
    root = root.resolve()
    protected = [str(Path(p).resolve()) for p in protected]
    targets = []
    for relative in candidates:
        target = _inside(root, relative)
        _check_protected(target, protected)
        if any(target.is_relative_to(previous) or previous.is_relative_to(target) for previous in targets):
            raise ValueError("Duplicate or overlapping cleanup targets")
        targets.append(target)
    if not targets:
        raise ValueError("Declare at least one disposable file or directory")
    return {"schema_version": 1, "status": "planned", "root": str(root),
            "protected": protected,
            "targets": [{"path": p.relative_to(root).as_posix(), **_inventory(p)} for p in targets]}


def apply_plan(plan, receipt):
    if plan.get("schema_version") != 1 or plan.get("status") != "planned":
        raise ValueError("Expected a schema-v1 cleanup plan")
    root = Path(plan["root"])
    _plain(root)
    if root.resolve() != root:
        raise ValueError("Cleanup root has changed")
    paths = [item["path"] for item in plan["targets"]]
    # Validate the entire set before removing the first target.
    current = create_plan(root, paths, plan["protected"])
    if current != plan:
        raise ValueError("Cleanup contents changed; create and review a new plan")
    receipt = _output_path(receipt)
    targets = [_inside(root, p) for p in paths]
    _check_protected(receipt, targets)
    _check_protected(receipt, plan["protected"])
    result = {"schema_version": 1, "status": "in_progress", "deleted": [], "planned_bytes": sum(t["bytes"] for t in plan["targets"])}
    receipt_hash = _write(receipt, result)
    try:
        for target in targets:
            # Recheck immediately before deletion; run only with writers stopped.
            item = next(t for t in plan["targets"] if t["path"] == target.relative_to(root).as_posix())
            _inside(root, item["path"])
            if _inventory(target) != {k: v for k, v in item.items() if k != "path"}:
                raise ValueError(f"Cleanup target changed: {target}")
            if "sha256" in item:
                target.unlink()
            else:
                shutil.rmtree(target)
            if os.path.lexists(target):
                raise OSError(f"Cleanup target still present: {target}")
            result["deleted_bytes"] = result.get("deleted_bytes", 0) + item["bytes"]
            result["deleted"].append(item["path"])
            receipt_hash = _write(receipt, result, receipt_hash)
        result["status"] = "completed"
    except Exception as error:
        result.update(status="failed", error=str(error))
        raise
    finally:
        _write(receipt, result, receipt_hash)
    return result


def _output_path(path):
    path = Path(os.path.abspath(path))
    for parent in reversed([path, *path.parents]):
        if os.path.lexists(parent):
            _plain(parent)
    return path


def _write(path, value, expected_hash=None):
    path = _output_path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    data = (json.dumps(value, indent=2) + "\n").encode("utf-8")
    if expected_hash is None:
        # Claim a new report before any deletion; never replace existing user data.
        with path.open("xb") as stream:
            stream.write(data)
    else:
        if hashlib.sha256(path.read_bytes()).hexdigest() != expected_hash:
            raise ValueError("Cleanup receipt changed; refusing to overwrite it")
        temporary = None
        try:
            with tempfile.NamedTemporaryFile(dir=path.parent, prefix=path.name + ".", suffix=".tmp", delete=False) as stream:
                temporary = Path(stream.name)
                stream.write(data)
            _output_path(path)
            if hashlib.sha256(path.read_bytes()).hexdigest() != expected_hash:
                raise ValueError("Cleanup receipt changed; refusing to overwrite it")
            temporary.replace(path)
        finally:
            if temporary is not None and temporary.exists():
                temporary.unlink()
    return hashlib.sha256(data).hexdigest()


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    modes = parser.add_subparsers(dest="mode", required=True)
    audit = modes.add_parser("plan", help="Inventory only; does not remove files")
    audit.add_argument("--root", required=True)
    audit.add_argument("--disposable", action="append", required=True, help="Explicit relative file or directory; repeat for each target")
    audit.add_argument("--protect", action="append", default=[])
    audit.add_argument("--report", required=True)
    apply = modes.add_parser("apply", help="Delete the unchanged targets in a reviewed plan")
    apply.add_argument("--plan", required=True)
    apply.add_argument("--receipt", required=True)
    args = parser.parse_args(argv)
    try:
        if args.mode == "plan":
            # Always protect this installed implementation/product directory.
            output = _output_path(args.report)
            protected_inputs = [*args.protect, Path(__file__).resolve().parents[3]]
            _check_protected(output, protected_inputs)
            protected = [*protected_inputs, output]
            result = create_plan(args.root, args.disposable, protected)
            _write(output, result)
            print(json.dumps({"status": "planned", "targets": len(result["targets"]), "bytes": sum(t["bytes"] for t in result["targets"])}))
        else:
            plan = json.loads(Path(args.plan).read_text(encoding="utf-8"))
            for item in plan["targets"]:
                _check_protected(Path(plan["root"]) / item["path"], [args.plan, Path(__file__).resolve().parents[3]])
            print(json.dumps(apply_plan(plan, args.receipt)))
    except (OSError, ValueError, KeyError, TypeError) as error:
        parser.exit(1, f"Cleanup failed: {error}\n")


if __name__ == "__main__":
    main()
