"""Check a completed instrumented-player capture; this is not source/target parity."""
import argparse
import hashlib
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]

def inspect(capture, launch, width, height, frames):
    from PIL import Image
    capture = Path(capture)
    run = json.loads(Path(launch).read_text(encoding="utf-8"))
    receipt = json.loads((capture / "capture.json").read_text(encoding="utf-8"))
    if (run.get("status") != "exited" or run.get("returncode") != 0
            or run.get("foreground_violations") != 0 or not run.get("foreground_probe_count")
            or run.get("switch_desktop_called") is not False or run.get("cleanup") != "completed"
            or run.get("inputs_preserved") is not True):
        raise ValueError("Launch did not complete the non-displaying execution gate")
    arguments = run.get("arguments", [])
    try:
        index = arguments.index("--atg-capture-dir")
        if Path(arguments[index + 1]).resolve() != capture.resolve():
            raise ValueError("Capture directory does not match the launch")
    except (ValueError, IndexError):
        raise ValueError("Capture directory does not match the launch") from None
    if (receipt.get("status") != "captured" or receipt.get("instrumented") is not True
            or receipt.get("display_driver") in {None, "headless"}
            or not receipt.get("rendering_driver") or not receipt.get("rendering_method")):
        raise ValueError("Expected completed real-renderer capture metadata")
    expected = [f"frame-{index:04d}.png" for index in range(frames)]
    if [row.get("name") for row in receipt.get("frames", [])] != expected:
        raise ValueError("Frame metadata does not match requested count")
    if sorted(p.name for p in capture.glob("*.png")) != expected:
        raise ValueError("Missing or extra PNG frames")
    log = Path(launch).parent / "process.log"
    text = log.read_text(encoding="utf-8", errors="replace")
    if any(token in text for token in ["ERROR:", "SCRIPT ERROR:", "Parse Error"]):
        raise ValueError("Runtime log contains errors")
    files = []
    for name in expected:
        path = capture / name
        with Image.open(path) as image:
            if image.size != (width, height) or len(image.convert("RGBA").getcolors(1) or []) == 1:
                raise ValueError("Unexpected dimensions or uniform frame; inspect content before accepting")
        files.append({"name": name, "sha256": hashlib.sha256(path.read_bytes()).hexdigest()})
    return {"passed": True, "scope": "instrumented-player-capture-preflight", "frames": files,
            "behavior_verified": False, "source_parity_verified": False,
            "launch_sha256": hashlib.sha256(Path(launch).read_bytes()).hexdigest(),
            "process_log_sha256": hashlib.sha256(log.read_bytes()).hexdigest(),
            "capture_receipt_sha256": hashlib.sha256((capture / "capture.json").read_bytes()).hexdigest()}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for flag in ["capture", "launch", "output"]:
        parser.add_argument("--" + flag, required=True, type=Path)
    for flag in ["width", "height", "frames"]:
        parser.add_argument("--" + flag, required=True, type=int)
    args = parser.parse_args()
    try:
        destination = args.output.resolve()
        if destination.is_relative_to(ROOT) or destination.is_relative_to(args.capture.resolve()):
            raise ValueError("Write a new external report outside the capture input")
        if min(args.width, args.height, args.frames) < 1:
            raise ValueError("Dimensions and frame count must be positive")
        result = inspect(args.capture, args.launch, args.width, args.height, args.frames)
        with args.output.open("x", encoding="utf-8") as stream:
            stream.write(json.dumps(result, indent=2) + "\n")
        print(json.dumps(result))
    except (ValueError, OSError, ImportError) as error:
        parser.exit(2, str(error) + "\n")


if __name__ == "__main__":
    main()
