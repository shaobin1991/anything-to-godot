"""Compare float32 rectangle bounds with actual Unity 2021.3 Collider2D.bounds."""
import argparse
import hashlib
import json
import os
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
    for name in ("unity", "godot", "workspace"):
        parser.add_argument("--" + name, type=Path, required=True)
    args = parser.parse_args()
    require_godot_options(args.godot, ["--headless", "--script"])
    with validation_workspace(args.workspace, protected=(ROOT, args.unity, args.godot)) as work:
        final = work.parent / "result.json"
        final.unlink(missing_ok=True)
        source = work / "source"
        (source / "Assets/Editor").mkdir(parents=True)
        fixture = ROOT / "tests/fixtures/unity-bounds/BoundsProbe.cs"
        shutil.copyfile(fixture, source / "Assets/Editor/BoundsProbe.cs")
        (source / "ProjectSettings").mkdir()
        (source / "ProjectSettings/ProjectVersion.txt").write_text("m_EditorVersion: 2021.3.45f2\n", encoding="utf-8")
        (source / "Packages").mkdir()
        (source / "Packages/manifest.json").write_text(json.dumps({"dependencies":{"com.unity.modules.physics2d":"1.0.0"}}), encoding="utf-8")
        native = work.parent / "native.json"
        native.unlink(missing_ok=True)
        result = subprocess.run([str(args.unity.resolve(strict=True)), "-batchmode", "-nographics", "-quit", "-projectPath", str(source),
                                 "-executeMethod", "BoundsProbe.Run", "-logFile", str(work.parent / "unity.log")],
                                env=dict(os.environ, X2G_BOUNDS_OUTPUT=str(native)), timeout=300)
        if result.returncode or not native.is_file():
            raise RuntimeError("Native bounds fixture failed; see workspace unity.log")
        data = json.loads(native.read_text(encoding="utf-8-sig"))
        if not data.get("engine", "").startswith("2021.3.") or len(data.get("samples", [])) != 12:
            raise RuntimeError("Native bounds fixture metadata is incomplete")
        target = work / "target"
        target.mkdir()
        (target / "project.godot").write_text("config_version=5\n", encoding="utf-8")
        helper = ROOT / "src/anything_to_godot/runtime/float32_geometry.gd"
        check = ROOT / "tests/engine/check_float32_bounds.gd"
        shutil.copyfile(helper, target / helper.name)
        shutil.copyfile(check, target / check.name)
        controls = {}
        for negative in (False, True):
            label = "negative" if negative else "reference"
            observed = work.parent / (label + ".json")
            observed.unlink(missing_ok=True)
            command = [str(args.godot.resolve(strict=True)), "--headless", "--path", str(target), "--script", "res://check_float32_bounds.gd", "--", str(native), str(observed)]
            if negative:
                command.append("--negative-size")
            result = subprocess.run(command, capture_output=True, timeout=15)
            log = result.stdout + result.stderr
            (work.parent / (label + ".log")).write_bytes(log)
            if result.returncode != int(negative) or b"ERROR:" in log or not observed.is_file():
                raise RuntimeError(f"{label}: bounds check failed outside expected outcome")
            receipt = json.loads(observed.read_text(encoding="utf-8"))
            if receipt.get("native_cases") != 12 or not receipt.get("invalid_inputs") or not receipt.get("zero"):
                raise RuntimeError("Bounds checks incomplete")
            if receipt.get("passed") == negative or bool(receipt.get("mismatches")) != negative:
                raise RuntimeError("Bounds comparison or geometry-size negative failed")
            controls[label] = receipt
        final.write_text(json.dumps({"passed":True,"source_engine":data["engine"],"controls":controls,
                                    "sha256":{p.name:hashlib.sha256(p.read_bytes()).hexdigest() for p in (fixture, helper, check, native)}}, indent=2), encoding="utf-8")
    print(json.dumps({"passed":True,"native_cases":12,"geometry_size_negative_detected":True}))


if __name__ == "__main__":
    main()
