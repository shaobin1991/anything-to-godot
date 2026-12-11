"""Copy a Godot project into new external scratch and add an opt-in screenshot autoload."""
import argparse
import hashlib
import json
from pathlib import Path
import re
import shutil

ROOT = Path(__file__).resolve().parents[1]
PROBE = ROOT / "scripts/godot/player_capture.gd"


def manifest(root):
    root = Path(root).resolve(strict=True)
    result = {}
    for path in sorted(root.rglob("*")):
        if any(p in {".git", ".godot"} for p in path.relative_to(root).parts):
            continue
        if path.is_symlink() or not path.resolve().is_relative_to(root):
            raise ValueError("Project redirects are unsupported")
        if path.is_file():
            result[path.relative_to(root).as_posix()] = hashlib.sha256(path.read_bytes()).hexdigest()
    return result


def prepare(project, output):
    source, output = Path(project).resolve(strict=True), Path(output).resolve()
    if not (source / "project.godot").is_file():
        raise ValueError("Expected a Godot project")
    if output.exists() or output.is_relative_to(ROOT) or any(
            a.is_relative_to(b) for a, b in [(source, output), (output, source)]):
        raise ValueError("Use a new external scratch directory separate from the input project")
    before = manifest(source)
    config = (source / "project.godot").read_text(encoding="utf-8-sig")
    if "AnythingToGodotCapture" in config or "atg_validation" in before:
        raise ValueError("Capture instrumentation already present")
    if any(p.startswith("atg_validation/") for p in before):
        raise ValueError("Reserved atg_validation directory already exists")
    entry = 'AnythingToGodotCapture="*res://atg_validation/player_capture.gd"\n'
    sections = list(re.finditer(r"(?m)^\[autoload\][ \t]*\r?$", config))
    if len(sections) > 1:
        raise ValueError("Duplicate autoload section")
    if sections:
        pos = sections[0].end()
        config = config[:pos] + "\n" + entry + config[pos:]
    else:
        config += "\n[autoload]\n" + entry
    output.mkdir(parents=True)
    for relative in before:
        destination = output / relative
        destination.parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(source / relative, destination)
    (output / "project.godot").write_text(config, encoding="utf-8")
    probe = output / "atg_validation/player_capture.gd"
    probe.parent.mkdir()
    shutil.copyfile(PROBE, probe)
    if manifest(source) != before:
        raise ValueError("Source changed during preparation; do not use this copy")
    after = manifest(output)
    receipt = {"scope": "instrumented-scratch-project", "source": str(source), "output": str(output),
               "source_preserved": True, "source_files": before,
               "changed_files": [p for p in before if after[p] != before[p]],
               "added_files": {p: value for p, value in after.items() if p not in before},
               "behavior_verified": False}
    (output / "capture-preparation.json").write_text(json.dumps(receipt, indent=2) + "\n", encoding="utf-8")
    return receipt


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--project", required=True, type=Path)
    parser.add_argument("--output", required=True, type=Path)
    args = parser.parse_args()
    try:
        print(json.dumps(prepare(args.project, args.output)))
    except (ValueError, OSError) as error:
        parser.exit(2, str(error) + "\n")


if __name__ == "__main__":
    main()
