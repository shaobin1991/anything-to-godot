"""Check the real pinned importer helper before/after the staging compatibility patch."""
import argparse
import json
from pathlib import Path
import shutil
import subprocess
import sys

ROOT = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(ROOT / "scripts"), str(ROOT / "src")]
from import_engine_assets import fatal_importer_errors, inventory, patch_unreal_scene_owners
from validation_workspace import validation_workspace


def check(tool, godot, workspace):
    tool, godot, workspace = (Path(value).resolve() for value in (tool, godot, workspace))
    addon = tool / "addons/unreal_importer"
    before = inventory(addon)
    if not (addon / "import_unreal_layout.gd").is_file():
        raise ValueError("Supply the pinned UnrealToGodot tool root")
    report = {"schema_version": 1, "scope": "scene-instance-property-serialization", "passed": False,
              "source_sha256": before, "observations": {}, "behavior_verified": False,
              "visual_verified": False, "clean_shutdown_verified": False}
    with validation_workspace(workspace, (tool, ROOT, godot)) as work:
        (workspace / "report.json").write_text(json.dumps(report, indent=2), encoding="utf-8")
        for label in ("original", "patched"):
            project = work / label
            staged = project / "addons/unreal_importer"
            staged.parent.mkdir(parents=True)
            shutil.copytree(addon, staged)
            (project / "project.godot").write_text('config_version=5\n[rendering]\nrenderer/rendering_method="gl_compatibility"\n', encoding="utf-8")
            if label == "patched":
                report["patch"] = patch_unreal_scene_owners(staged)
            report["observations"][label] = {}
            for mode in ("save", "load"):
                result = subprocess.run([str(godot), "--headless", "--editor", "--quit-after", "30",
                    "--path", str(project), "--script", str(ROOT / "tests/engine/unreal_scene_owner_probe.gd"),
                    "--", mode], capture_output=True, timeout=60)
                (workspace / f"{label}-{mode}.stdout.log").write_bytes(result.stdout)
                (workspace / f"{label}-{mode}.stderr.log").write_bytes(result.stderr)
                records = [json.loads(line) for line in result.stdout.decode("utf-8", errors="replace").splitlines()
                           if line.startswith("{")]
                if result.returncode or fatal_importer_errors(result.stdout, result.stderr) or len(records) != 1:
                    raise RuntimeError(f"Native {label}/{mode} failed; inspect workspace logs")
                report["observations"][label][mode] = records[0]
        original, patched = (report["observations"][key] for key in ("original", "patched"))
        expected = {"override": True, "color": "(1.0, 0.0, 0.0, 1.0)", "range": 12.0, "shadow": 0}
        checks = {
            "original_setup": original["save"]["before"] == expected,
            "patched_setup": patched["save"]["before"] == expected,
            "original_saved": original["save"]["pack_error"] == original["save"]["save_error"] == 0,
            "patched_saved": patched["save"]["pack_error"] == patched["save"]["save_error"] == 0,
            "original_negative_control": original["load"]["after"] == {"override": False, "color": "missing", "range": 0.0, "shadow": 1},
            "patched_preserves_properties": patched["load"]["after"] == expected,
            "patched_instance_editable": patched["save"]["editable"] is True,
            "source_preserved": inventory(addon) == before,
        }
        report.update(checks=checks, passed=all(checks.values()))
        (workspace / "report.json").write_text(json.dumps(report, indent=2), encoding="utf-8")
        if not report["passed"]:
            raise RuntimeError("Scene-instance persistence assertions failed")
    return report


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    for key in ("tool-root", "godot", "workspace"):
        parser.add_argument("--" + key, type=Path, required=True)
    args = parser.parse_args()
    result = check(args.tool_root, args.godot, args.workspace)
    print(json.dumps({"passed": result["passed"], "checks": len(result["checks"])}))
