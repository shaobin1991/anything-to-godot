"""Check damping initialization with an explicitly supplied Box2D GDExtension."""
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
    parser.add_argument("--box2d-addon", type=Path, required=True, help="Trusted addon directory containing godot-box2d.gdextension")
    parser.add_argument("--workspace", type=Path, required=True)
    args = parser.parse_args()
    addon = args.box2d_addon.resolve(strict=True)
    if not (addon / "godot-box2d.gdextension").is_file():
        parser.error("Expected godot-box2d.gdextension in the supplied addon")
    require_godot_options(args.godot, ["--headless", "--script"])
    hashes = {p.relative_to(addon).as_posix(): hashlib.sha256(p.read_bytes()).hexdigest()
              for p in sorted(addon.rglob("*")) if p.is_file()}
    check = ROOT / "tests/engine/check_damping_initialization.gd"
    with validation_workspace(args.workspace, protected=(ROOT, addon, args.godot)) as work:
        receipt = work.parent / "result.json"
        receipt.unlink(missing_ok=True)
        (work / "project.godot").write_text('config_version=5\n[physics]\n2d/default_gravity=0.0\ncommon/physics_ticks_per_second=50\n2d/default_linear_damp=0.0\n2d/default_angular_damp=0.0\n2d/physics_engine="Box2D"\n[rendering]\nrenderer/rendering_method="gl_compatibility"\n', encoding="utf-8")
        shutil.copytree(addon, work / "addons/godot-box2d")
        (work / ".godot").mkdir()
        (work / ".godot/extension_list.cfg").write_text("res://addons/godot-box2d/godot-box2d.gdextension\n", encoding="utf-8")
        raw = work / "observed.json"
        result = subprocess.run([str(args.godot.resolve(strict=True)), "--headless", "--fixed-fps", "50",
                                 "--path", str(work), "--script", str(check), "--", str(raw)],
                                capture_output=True, timeout=30)
        log = result.stdout + result.stderr
        (work.parent / "godot.log").write_bytes(log)
        if result.returncode or b"ERROR:" in log or not raw.is_file():
            raise RuntimeError("Damping-initialization check failed; see workspace godot.log")
        data = json.loads(raw.read_text(encoding="utf-8"))
        if not data.get("passed") or len(data.get("traces", {})) != 4:
            raise RuntimeError("Damping initialization or zero-damping negative control failed")
        data["addon_sha256"] = hashes
        data["check_sha256"] = hashlib.sha256(check.read_bytes()).hexdigest()
        receipt.write_text(json.dumps(data, indent=2), encoding="utf-8")
    print(json.dumps({"passed": True, "early_matches_late": data["early_matches_late"], "reapply_matches_late": True}))


if __name__ == "__main__":
    main()
