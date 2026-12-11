"""Check the maintained Godot marker fixture's real pixels and native-step observations."""
import argparse
import io
import json
from pathlib import Path
import zipfile


def red_bounds(image):
    from PIL import Image
    pixels = image.convert("RGB")
    mask = Image.new("L", pixels.size)
    mask.putdata([255 if r > 200 and g < 30 and b < 30 else 0 for r, g, b in pixels.getdata()])
    return mask.getbbox()


def green_bounds(image):
    from PIL import Image
    pixels = image.convert("RGB")
    mask = Image.new("L", pixels.size)
    mask.putdata([255 if g > 200 and r < 30 and b < 30 else 0 for r, g, b in pixels.getdata()])
    return mask.getbbox(), mask.histogram()[255]


def inspect(workspace):
    from PIL import Image
    workspace = Path(workspace)
    report = json.loads((workspace / "report.json").read_text(encoding="utf-8"))
    trace = json.loads((workspace / "trace.json").read_text(encoding="utf-8"))
    if not isinstance(report, dict) or not isinstance(trace, dict):
        raise ValueError("Expected collection and trace objects")
    if (report.get("status") != "collected" or report.get("source_preserved") is not True
            or report.get("session_cleanup") != "completed"
            or report.get("scratch_cleanup") != "completed"
            or (workspace / "work").exists() or (workspace / "work").is_symlink()):
        raise ValueError("Collection, source preservation and cleanup must succeed")
    log = (workspace / "runtime.log").read_text(encoding="utf-8")
    if "ERROR:" in log or "SCRIPT ERROR" in log: raise ValueError("Engine logged errors")
    expected = [(0, 31), (30, 61)]
    frames = trace.get("frames", [])
    if len(frames) != 2: raise ValueError("Expected the marker plan's two observations")
    for frame, (tick, x) in zip(frames, expected):
        if frame != {"tick": tick, "position": {"$type": "Vector2", "values": [x, 47]}}:
            raise ValueError("Unexpected marker observation")
    with zipfile.ZipFile(workspace / "captures.zip") as archive:
        names = ["frame-0000.png", "frame-0001.png"]
        if sorted(archive.namelist()) != names: raise ValueError("Expected exactly two marker captures")
        for name, (_, x) in zip(names, expected):
            if archive.getinfo(name).file_size > 16 * 1024 * 1024: raise ValueError("Capture too large")
            data = archive.read(name)
            if (data[:8] != b"\x89PNG\r\n\x1a\n" or data[12:16] != b"IHDR"
                    or int.from_bytes(data[16:20], "big") != 960
                    or int.from_bytes(data[20:24], "big") != 640):
                raise ValueError("Expected a 960x640 PNG before decoding")
            with Image.open(io.BytesIO(data)) as image:
                if image.size != (960, 640) or red_bounds(image) != (x, 47, x + 60, 87):
                    raise ValueError("Incorrect rendered marker size, orientation or position")
                if green_bounds(image) != ((x, 47, x + 12, 55), 12 * 8):
                    raise ValueError("Incorrect marker green orientation patch")
    if red_bounds(Image.new("RGB", (960, 640))) is not None:
        raise ValueError("Blank negative control was not rejected")
    return {"passed": True, "checks": 2, "size": [960, 640], "horizontal_shift": 30,
            "blank_negative_control_rejected": True, "editor_sha256": report.get("editor_sha256"),
            "scope": "Maintained synthetic marker only; not game, source-engine or export parity"}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--workspace", type=Path, required=True)
    args = parser.parse_args()
    try: result = inspect(args.workspace)
    except (OSError, ValueError, KeyError, TypeError, zipfile.BadZipFile, ImportError) as error:
        result = {"passed": False, "error": str(error), "dependency": "Pillow is required for pixel checks"}
    print(json.dumps(result, indent=2))
    return 0 if result["passed"] else 1


if __name__ == "__main__": raise SystemExit(main())
