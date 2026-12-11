"""Compare the interval adapter with JSON produced by the native C++ fixture."""
import argparse
import hashlib
import json
from pathlib import Path
import shutil
import subprocess
import sys

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
from validation_workspace import validation_workspace


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--reference", type=Path, required=True)
    parser.add_argument("--godot", type=Path, required=True)
    parser.add_argument("--workspace", type=Path, required=True)
    args = parser.parse_args()
    reference = args.reference.resolve(strict=True)
    data = json.loads(reference.read_text(encoding="utf-8"))
    if data.get("source_version") != "3.17.2" or len(data.get("cases", [])) != 4:
        parser.error("Supply the four-case Cocos2d-x 3.17.2 native fixture output")
    with validation_workspace(args.workspace, protected=(ROOT, reference, args.godot)) as work:
        (work.parent / "result.json").unlink(missing_ok=True)
        project = work / "project"
        project.mkdir()
        (project / "project.godot").write_text("config_version=5\n", encoding="utf-8")
        clock = project / "cocos_interval_clock.gd"
        shutil.copyfile(ROOT / "src/anything_to_godot/runtime/cocos_interval_clock.gd", clock)
        shutil.copyfile(ROOT / "src/anything_to_godot/runtime/COCOS_ACTION_NOTICE.txt", project / "COCOS_ACTION_NOTICE.txt")
        shutil.copyfile(reference, project / "reference.json")
        command = [str(args.godot.resolve(strict=True)), "--headless", "--path", str(project),
                   "--script", str(ROOT / "tests/engine/check_cocos_interval.gd"), "--", str(project / "reference.json")]
        results = {}
        for negative in (False, True):
            if negative:
                text = clock.read_text(encoding="utf-8")
                line = "elapsed = _f32(0.000001) if first_tick else _f32(elapsed + rounded)"
                if text.count(line) != 1:
                    raise RuntimeError("Negative control no longer matches the adapter")
                clock.write_text(text.replace(line, "elapsed = _f32(elapsed + rounded)"), encoding="utf-8")
            process = subprocess.run(command, capture_output=True, text=True, encoding="utf-8", errors="replace", timeout=15)
            log = process.stdout + process.stderr
            label = "negative" if negative else "reference"
            (work.parent / (label + ".log")).write_text(log, encoding="utf-8")
            failed = process.returncode != 0 or "ERROR:" in log
            if failed != negative:
                raise RuntimeError(f"{label} result unexpected; see workspace logs")
            if negative and "Assertion failed" not in log:
                raise RuntimeError("Negative run failed outside the intended assertion")
            if not negative:
                receipt = next((json.loads(line) for line in process.stdout.splitlines() if line.startswith("{")), {})
                if receipt.get("passed") is not True or receipt.get("native_steps") != 24:
                    raise RuntimeError("Native comparison receipt absent")
            results[label] = "detected" if negative else "passed"
        (work.parent / "result.json").write_text(json.dumps({"passed": True, "checks": results, "reference_sha256": hashlib.sha256(reference.read_bytes()).hexdigest(), "adapter_sha256": hashlib.sha256((ROOT / "src/anything_to_godot/runtime/cocos_interval_clock.gd").read_bytes()).hexdigest(), "check_sha256": hashlib.sha256((ROOT / "tests/engine/check_cocos_interval.gd").read_bytes()).hexdigest()}, indent=2), encoding="utf-8")
    print(json.dumps({"passed": True, "checks": results}))


if __name__ == "__main__":
    main()
