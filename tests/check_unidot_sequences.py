"""Check the real supplied parser, including a failing unmodified control.

Run: python -B tests/check_unidot_sequences.py --tool-root /cache/unidot
     --godot /tools/godot --workspace /work/parser-check
No dependency is downloaded or modified.
"""
import argparse
import json
from pathlib import Path
import shutil
import subprocess
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
from import_engine_assets import patch_unidot_nested_sequences
from validation_workspace import validation_workspace


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ("tool-root", "godot", "workspace"):
        parser.add_argument("--" + name, type=Path, required=True)
    args = parser.parse_args()
    source = args.tool_root.resolve() / "yaml_parser.gd"
    original = source.read_bytes()
    fixture = Path(__file__).resolve().parent / "engine/unidot_nested_sequences.gd"
    with validation_workspace(args.workspace, protected=(source.parent, fixture.parent)) as work:
        for patched in (False, True):
            project = work / ("patched" if patched else "original")
            project.mkdir()
            (project / "project.godot").write_text("config_version=5\n", encoding="utf-8")
            shutil.copyfile(source, project / "yaml_parser.gd")
            if patched:
                patch_unidot_nested_sequences(project)
            receipt = project / "result.json"
            result = subprocess.run([str(args.godot), "--headless", "--quit-after", "5",
                "--path", str(project), "--script", str(fixture), "--", str(receipt)],
                capture_output=True, timeout=30)
            label = "patched" if patched else "original"
            (args.workspace / (label + ".log")).write_bytes(result.stdout + result.stderr)
            report = json.loads(receipt.read_text(encoding="utf-8"))
            (args.workspace / (label + ".json")).write_text(json.dumps(report), encoding="utf-8")
            if report["passed"] != patched or result.returncode != (0 if patched else 1):
                raise RuntimeError("Unexpected parser control result: " + label)
            if patched and result.stderr.strip():
                raise RuntimeError("Patched parser emitted diagnostics")
    if source.read_bytes() != original:
        raise RuntimeError("Supplied dependency changed")
    print("Nested sequence parser: positive and negative controls passed")


if __name__ == "__main__":
    main()
