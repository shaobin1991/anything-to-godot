"""Build the pinned tutorial's agent-authored playable port using native Godot tools."""

from validation_inputs import validation_path

import argparse
import hashlib
import json
import math
from pathlib import Path
import shutil
import subprocess
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
from anything_to_godot.creator_prefabs import PrefabReader
from anything_to_godot.creator_scene import prepare_scene


def load_label_fonts(folder, source_commit):
    folder = folder.resolve(strict=True)
    report = json.loads((folder / "fonts.json").read_text(encoding="utf8"))
    if report.get("schema_version") != 1 or report.get("engine") != "3.3.2" or report.get("source_commit") != source_commit or len(report.get("fonts", {})) != 6:
        raise ValueError("Label-font bundle identity mismatch")
    required = set()
    for name, font in report["fonts"].items():
        if not name.startswith("airplane/Canvas/") or font["path"] != name:
            raise ValueError("Unexpected label-font path")
        filename = font["font_file"]
        if Path(filename).name != filename or not filename.endswith(".fnt"):
            raise ValueError("Unsafe label-font file")
        required.update([filename, str(Path(filename).with_suffix(".png"))])
        if font.get("static_texture"):
            if Path(font["static_texture"]).name != font["static_texture"] or not font["static_texture"].endswith(".png"):
                raise ValueError("Unsafe static label texture")
            required.add(font["static_texture"])
        for key in ["font_size", "baseline", "canvas_height", "content_height"]:
            if not math.isfinite(font[key]) or not 0 < font[key] <= (512 if key == "font_size" else 4096):
                raise ValueError("Invalid label-font metrics")
        if font["baseline"] > font["canvas_height"] or not font["glyphs"]:
            raise ValueError("Invalid label-font glyph scope")
        codes = [glyph["code"] for glyph in font["glyphs"]]
        if len(codes) != len(set(codes)) or any(type(code) is not int or code < 0 or code > 0x10FFFF for code in codes):
            raise ValueError("Invalid label-font character inventory")
        if not set(map(ord, font["original_text"] + "0123456789")).issubset(codes):
            raise ValueError("Missing label-font characters")
        for glyph in font["glyphs"]:
            for key in ["x", "y", "width", "height", "advance"]:
                if not math.isfinite(glyph[key]) or not 0 <= glyph[key] <= 4096:
                    raise ValueError("Invalid label-font glyph metrics")
    if required != set(report.get("files_sha256", {})):
        raise ValueError("Label-font file inventory mismatch")
    for name, digest in report["files_sha256"].items():
        path = (folder / name).resolve(strict=True)
        if not path.is_relative_to(folder) or hashlib.sha256(path.read_bytes()).hexdigest() != digest:
            raise ValueError("Label-font file mismatch: " + name)
        if name.endswith(".fnt"):
            pages = [line for line in path.read_text(encoding="utf8").splitlines() if line.startswith("page ")]
            if pages != [f'page id=0 file="{Path(name).stem}.png"']:
                raise ValueError("Unexpected label-font texture reference")
    return report


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--project", required=True, type=Path)
    parser.add_argument("--inspection", required=True, type=Path)
    parser.add_argument("--output", required=True, type=Path)
    parser.add_argument("--godot", required=True, type=Path)
    parser.add_argument("--label-fonts", type=Path, help="Optional pinned local glyph bundle; font rights remain caller-owned")
    args = parser.parse_args()
    repository = Path(__file__).resolve().parents[1]
    profile = validation_path('samples/creator-airplane')
    manifest = json.loads((profile / "source.json").read_text(encoding="utf-8"))
    try:
        for name, digest in manifest["sha256"].items():
            if name == "LICENSE":
                path = args.project / "SOURCE_LICENSE.txt"
                if not path.exists():
                    path = args.project / "LICENSE"
            else:
                path = args.project / Path(name).relative_to("airplane")
            if hashlib.sha256(path.read_bytes()).hexdigest() != digest:
                raise ValueError(f"Pinned tutorial source mismatch: {name}")
        if not args.godot.is_file():
            raise ValueError("Godot executable does not exist.")
        label_fonts = load_label_fonts(args.label_fonts, manifest["commit"]) if args.label_fonts else None
        if args.label_fonts and (args.output.resolve().is_relative_to(args.label_fonts.resolve()) or args.label_fonts.resolve().is_relative_to(args.output.resolve())):
            raise ValueError("Output must be independent of the label-font input")
        assets = json.loads((args.inspection / "assets.json").read_text(encoding="utf-8"))
        inspection = json.loads((args.inspection / "inspection-report.json").read_text(encoding="utf-8"))
        reader = PrefabReader(args.project, args.project / "library", assets, inspection["script_types"])
        prepare_scene(reader, "1078973b-67f7-4366-8a61-e2ddd39429c8", args.output)
        output = args.output.resolve()
        if label_fonts:
            folder = output / "label-fonts"
            folder.mkdir()
            for name in [*label_fonts["files_sha256"], "fonts.json"]:
                shutil.copyfile(args.label_fonts / name, folder / name)
            scene_path = output / "scene-data.json"
            scene = json.loads(scene_path.read_text(encoding="utf8"))
            scene["label_fonts"] = label_fonts["fonts"]
            scene_path.write_text(json.dumps(scene, ensure_ascii=False, separators=(",", ":")), encoding="utf8")
            for runtime in ["creator_baked_label.gd", "creator_clamped_label.gd"]:
                shutil.copyfile(repository / "src/anything_to_godot/runtime" / runtime, output / runtime)
        for path in (profile / "godot").iterdir():
            if path.suffix == ".gd" or path.name == "SOURCE_LICENSE.txt":
                shutil.copyfile(path, output / path.name)
        report = {"schema_version": 1, "source_commit": manifest["commit"],
                  "method": "deterministic imported assets plus agent-authored gameplay templates",
                  "phase": "building", "verification": "not_run", "steps": [],
                  "pending": ["Native particle adapter fidelity (stretch, birth generation, sheets/shapes/material, time/phase and full source visual comparison)", "Complete frame-loop and visual comparison", "Asset redistribution review"],
                  "target_script_sha256": {p.name: hashlib.sha256(p.read_bytes()).hexdigest() for p in output.glob("*.gd")}}
        report_path = output / "migration-report.json"
        if label_fonts:
            report["label_font_bundle_sha256"] = hashlib.sha256((args.label_fonts / "fonts.json").read_bytes()).hexdigest()
            report["label_mode"] = "captured glyphs and static rasters; local font rights review pending"
        try:
            steps = [("import", ["--import"]),
                     ("scene", ["--script", str(repository / "scripts/build_creator_scene.gd")]),
                     ("gameplay", ["--script", str(repository / "scripts/install_creator_airplane.gd")])]
            for name, arguments in steps:
                result = subprocess.run([str(args.godot.resolve()), "--headless", "--path", str(output), *arguments], capture_output=True, text=True, encoding="utf-8", errors="replace", timeout=180)
                (output / (name + "-stdout.log")).write_text(result.stdout, encoding="utf-8")
                (output / (name + "-stderr.log")).write_text(result.stderr, encoding="utf-8")
                report["steps"].append({"step": name, "exit_code": result.returncode})
                if result.returncode or "SCRIPT ERROR:" in result.stderr or "ERROR:" in result.stderr:
                    raise ValueError(f"Godot {name} failed; inspect the retained output logs.")
            report["phase"] = "playable_template_installed"
        except (ValueError, OSError, subprocess.TimeoutExpired):
            report["phase"] = "failed"
            raise
        finally:
            report_path.write_text(json.dumps(report, indent=2), encoding="utf-8")
        print(json.dumps({"output": str(output), "phase": report["phase"], "verification": report["verification"], "pending": report["pending"]}, indent=2))
        return 0
    except (ValueError, OSError, KeyError, subprocess.TimeoutExpired) as error:
        print(str(error), file=sys.stderr)
        return 2


if __name__ == "__main__":
    raise SystemExit(main())
