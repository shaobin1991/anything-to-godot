"""Compare same-named PNG frames from directories or capture ZIPs, without running engines."""
import argparse
from contextlib import ExitStack
import hashlib
import io
import json
from pathlib import Path, PurePosixPath
import sys
import zipfile

ROOT = Path(__file__).resolve().parents[1]


def frame_index(path, stack):
    path = Path(path)
    if path.is_symlink():
        raise ValueError("Redirected frame inputs are not supported")
    if path.is_dir():
        root = path.resolve()
        entries = {p.name: p for p in path.iterdir() if p.suffix.lower() == ".png"}
        if any(not p.is_file() or p.is_symlink() or not p.resolve().is_relative_to(root) for p in entries.values()):
            raise ValueError("Redirected or non-file PNG input")
        read = lambda name: entries[name].read_bytes()
    else:
        archive = stack.enter_context(zipfile.ZipFile(path))
        entries = {}
        for member in archive.infolist():
            name = PurePosixPath(member.filename.replace("\\", "/"))
            if member.is_dir() or name.suffix.lower() != ".png":
                continue
            if name.is_absolute() or ".." in name.parts or ":" in member.filename or name.name in entries:
                raise ValueError("Unsafe or ambiguous PNG archive entry")
            entries[name.name] = member
        read = lambda name: archive.read(entries[name])
    if not entries:
        raise ValueError("Each input must contain PNG frames")
    return entries, read


def compare_frames(source, target):
    try:
        from PIL import Image, ImageChops
    except ImportError:
        raise ValueError("Install Pillow for offline PNG comparison") from None
    with ExitStack() as stack:
        left, read_left = frame_index(source, stack)
        right, read_right = frame_index(target, stack)
        rows = []
        for name in sorted(left.keys() & right.keys()):
            a_bytes, b_bytes = read_left(name), read_right(name)
            with Image.open(io.BytesIO(a_bytes)) as opened:
                a = opened.convert("RGBA")
            with Image.open(io.BytesIO(b_bytes)) as opened:
                b = opened.convert("RGBA")
            row = {"name": name, "source_sha256": hashlib.sha256(a_bytes).hexdigest(),
                   "target_sha256": hashlib.sha256(b_bytes).hexdigest(),
                   "source_size": list(a.size), "target_size": list(b.size), "equal": False,
                   "mismatched_pixels": None, "bbox": None, "examples": []}
            if a.size == b.size:
                difference = ImageChops.difference(a, b)
                channels = difference.split()
                mask = channels[0]
                for channel in channels[1:]:
                    mask = ImageChops.lighter(mask, channel)
                row["mismatched_pixels"] = sum(mask.histogram()[1:])
                row["equal"] = row["mismatched_pixels"] == 0
                bounds = mask.getbbox()
                row["bbox"] = list(bounds) if bounds else None
                row["max_channel_difference"] = max(high for low, high in difference.getextrema())
                if bounds:
                    for y in range(bounds[1], bounds[3]):
                        for x in range(bounds[0], bounds[2]):
                            if mask.getpixel((x, y)):
                                row["examples"].append({"x": x, "y": y,
                                    "source": list(a.getpixel((x, y))), "target": list(b.getpixel((x, y)))})
                            if len(row["examples"]) == 8:
                                break
                        if len(row["examples"]) == 8:
                            break
            rows.append(row)
        missing, extra = sorted(left.keys() - right.keys()), sorted(right.keys() - left.keys())
        passed = not missing and not extra and all(row["equal"] for row in rows)
        return {"schema_version": 1, "scope": "same-named-decoded-rgba-frames", "passed": passed,
                "source_frames": len(left), "target_frames": len(right), "compared_frames": len(rows),
                "matched_frames": sum(row["equal"] for row in rows), "missing_target_frames": missing,
                "extra_target_frames": extra, "frames": rows, "behavior_verified": False,
                "cleanup_verified": False, "implementation_sha256": hashlib.sha256(Path(__file__).read_bytes()).hexdigest()}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for key in ("source", "target", "output"):
        parser.add_argument("--" + key, required=True, type=Path)
    args = parser.parse_args()
    try:
        output = args.output.resolve()
        if args.output.exists() or args.output.is_symlink():
            raise ValueError("Comparison output already exists; preserve the earlier report")
        if output.is_relative_to(ROOT) or any(output.is_relative_to(p.resolve()) for p in (args.source, args.target) if p.is_dir()):
            raise ValueError("Write comparison evidence outside product and input directories")
        report = compare_frames(args.source, args.target)
        output.parent.mkdir(parents=True, exist_ok=True)
        with output.open("x", encoding="utf-8") as stream:
            stream.write(json.dumps(report, indent=2) + "\n")
        print(json.dumps({"passed": report["passed"], "matched_frames": report["matched_frames"],
                          "compared_frames": report["compared_frames"], "output": str(output)}))
        return 0 if report["passed"] else 1
    except (ValueError, OSError, zipfile.BadZipFile) as error:
        print(json.dumps({"status": "invalid_input", "error": str(error)}), file=sys.stderr)
        return 2


if __name__ == "__main__":
    raise SystemExit(main())
