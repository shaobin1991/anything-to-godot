"""Validate converted plist assets in Godot using fixed, automatically cleaned scratch."""

import argparse
import hashlib
import json
from pathlib import Path
import plistlib
import shutil
import subprocess
import sys

from validation_workspace import validation_workspace

ROOT = Path(__file__).resolve().parents[1]


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--source", required=True, type=Path)
    parser.add_argument("--textures", required=True, type=Path)
    parser.add_argument("--godot", required=True, type=Path)
    parser.add_argument("--workspace", required=True, type=Path)
    args = parser.parse_args()
    source, textures, godot = (p.resolve() for p in (args.source, args.textures, args.godot))
    # The Windows console launcher spawns another process; run the engine itself.
    if godot.name.endswith("_console.exe"):
        engine = godot.with_name(godot.name.replace("_console.exe", ".exe"))
        if engine.is_file():
            godot = engine
    if not source.is_dir() or not textures.is_dir() or not godot.is_file():
        parser.error("Provide existing source/texture directories and a Godot executable")
    plists = sorted(source.glob("*.plist"))
    if not plists:
        parser.error("No plists found")
    report = {"scope": "asset-load-and-configuration", "source": str(source), "converted": [], "uncovered": [], "invalid_inputs": [], "passed": False, "coverage_complete": False}
    implementation = [ROOT / "scripts" / name for name in ["convert_cocos_particles.py", "validate_cocos_particle_assets.py", "validation_workspace.py"]]
    implementation += [ROOT / "tests/engine/validate_cocos_particle_assets.gd"]
    implementation += sorted((ROOT / "src/anything_to_godot/runtime/cocos_particles").glob("*.gd"))
    report["implementation_sha256"] = {p.relative_to(ROOT).as_posix(): hashlib.sha256(p.read_bytes()).hexdigest() for p in implementation}
    # Logs/reports survive even though the generated project and import cache do not.
    with validation_workspace(args.workspace, (ROOT, source, textures)) as work:
        directory = work.parent
        (directory / "engine.json").unlink(missing_ok=True)
        with (directory / "stdout.log").open("w", encoding="utf-8") as stdout, (directory / "stderr.log").open("w", encoding="utf-8") as stderr:
            def run(command):
                try:
                    result = subprocess.run(command, capture_output=True, text=True, encoding="utf-8", errors="replace", timeout=120)
                except subprocess.TimeoutExpired as exc:
                    stdout.write((exc.stdout or b"").decode("utf-8", errors="replace"))
                    stderr.write((exc.stderr or b"").decode("utf-8", errors="replace"))
                    raise
                stdout.write(result.stdout)
                stderr.write(result.stderr)
                stdout.flush()
                stderr.flush()
                return result

            try:
                project = work / "project"
                inputs = work / "input"
                images = project / "textures"
                images.mkdir(parents=True)
                inputs.mkdir()
                (project / "project.godot").write_text('config_version=5\n[rendering]\nrenderer/rendering_method="gl_compatibility"\n', encoding="utf-8")
                expected = {}
                for path in plists:
                    values = plistlib.loads(path.read_bytes())
                    if "emitterType" not in values:
                        continue
                    image = textures / Path(values["textureFileName"]).name
                    if image.is_file():
                        shutil.copyfile(image, images / image.name)
                    current = inputs / path.name
                    shutil.copyfile(path, current)
                    result = run([sys.executable, "-B", str(ROOT / "scripts/convert_cocos_particles.py"), "--source", str(inputs), "--project", str(project), "--textures", str(images)])
                    current.unlink()
                    identity = {"name": path.stem, "sha256": hashlib.sha256(path.read_bytes()).hexdigest()}
                    if result.returncode:
                        if result.returncode == 3:
                            diagnostic = json.loads(result.stderr)
                            if diagnostic.get("status") != "uncovered":
                                raise RuntimeError(f"Invalid coverage diagnostic for {path.name}")
                            report["uncovered"].append({**identity, **diagnostic})
                        elif result.returncode == 2:
                            report["invalid_inputs"].append({**identity, "diagnostic": result.stderr.strip()})
                        else:
                            raise RuntimeError(f"Conversion execution failed for {path.name}; see stderr.log")
                        continue
                    expected[path.stem] = {k: v for k, v in values.items() if k != "textureImageData"}
                    report["converted"].append(identity)
                if not expected:
                    raise RuntimeError("No supported effects were converted")
                (project / "expected.json").write_text(json.dumps(expected), encoding="utf-8")
                shutil.copyfile(ROOT / "tests/engine/validate_cocos_particle_assets.gd", project / "validate.gd")
                imported = run([str(godot), "--headless", "--editor", "--path", str(project), "--import"])
                if imported.returncode or "SCRIPT ERROR" in imported.stderr or "ERROR:" in imported.stderr:
                    raise RuntimeError("Godot import failed; see stderr.log")
                checked = run([str(godot), "--headless", "--path", str(project), "--quit-after", "60", "--script", "res://validate.gd", "--", "--output", str(directory / "engine.json")])
                report["engine_stderr"] = checked.stderr
                if (directory / "engine.json").is_file():
                    report["engine"] = json.loads((directory / "engine.json").read_text(encoding="utf-8"))
                if checked.returncode or checked.stderr.strip():
                    raise RuntimeError("Godot asset checks failed; see stderr.log")
                report["passed"] = report["engine"]["passed"] and not report["invalid_inputs"]
                report["coverage_complete"] = report["passed"] and not report["uncovered"]
            except Exception as exc:
                report["error"] = str(exc)
            finally:
                report["scratch_cleanup"] = "automatic-on-exit"
                (directory / "report.json").write_text(json.dumps(report, indent=2), encoding="utf-8")
    print(json.dumps({"passed": report["passed"], "coverage_complete": report["coverage_complete"], "converted": len(report["converted"]), "uncovered": len(report["uncovered"]), "invalid_inputs": len(report["invalid_inputs"]), "report": str(args.workspace / "report.json")}))
    return 0 if report["passed"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
