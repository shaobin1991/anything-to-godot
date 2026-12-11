"""Exercise the shared viewport pointer replay helper and a press-timing negative control."""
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
from anything_to_godot.helpers.godot_cli import require_godot_options


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--godot", type=Path, required=True)
    parser.add_argument("--workspace", type=Path, required=True)
    args = parser.parse_args()
    require_godot_options(args.godot, ["--headless", "--script"])
    with validation_workspace(args.workspace, protected=(ROOT, args.godot)) as work:
        receipt = work.parent / "result.json"
        receipt.unlink(missing_ok=True)
        (work / "project.godot").write_text("config_version=5\n", encoding="utf-8")
        hashes = {}
        for name in ("pointer_input.gd", "check_pointer_input.gd"):
            source = ROOT / "tests/engine" / name
            shutil.copyfile(source, work / name)
            hashes[name] = hashlib.sha256(source.read_bytes()).hexdigest()
        controls = {}
        for negative in (False, True):
            label = "negative" if negative else "reference"
            observed = work.parent / (label + ".json")
            observed.unlink(missing_ok=True)
            command = [str(args.godot.resolve(strict=True)), "--headless", "--fixed-fps", "60", "--path", str(work),
                       "--script", "res://check_pointer_input.gd", "--", str(observed)]
            if negative:
                command.append("--negative-press")
            result = subprocess.run(command, capture_output=True, timeout=15)
            log = result.stdout + result.stderr
            (work.parent / (label + ".log")).write_bytes(log)
            if result.returncode != int(negative) or b"ERROR:" in log or not observed.is_file():
                raise RuntimeError(f"{label}: pointer check failed outside its expected outcome")
            data = json.loads(observed.read_text(encoding="utf-8"))
            if negative:
                if data.get("passed") or data.get("checks") != [{"name":"press-alone-no-click","passed":False}]:
                    raise RuntimeError("Press timing negative was not detected")
            elif not data.get("passed") or len(data.get("checks", [])) != 7:
                raise RuntimeError("Pointer behavior assertions failed")
            controls[label] = {"exit_code":result.returncode, "receipt":data}
        receipt.write_text(json.dumps({"passed":True,"controls":controls,"sha256":hashes,
                                      "scope":"viewport-local single left pointer; not OS/device or global Input polling"}, indent=2), encoding="utf-8")
    print(json.dumps({"passed":True,"checks":7,"negative_press_timing_detected":True}))


if __name__ == "__main__":
    main()
