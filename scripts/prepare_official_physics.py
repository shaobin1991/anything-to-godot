"""Materialize the pinned, agent-authored official physics scene port offline."""

from validation_inputs import validation_path

import argparse
import hashlib
import json
from pathlib import Path
import shutil
import tempfile

ROOT = Path(__file__).resolve().parents[1]
def sample_root() -> Path:
    return validation_path("samples/official-physics")


def prepare(output: Path) -> dict:
    output = output.absolute()
    if output.exists() or output.is_symlink():
        raise ValueError("Output already exists; choose a fresh directory.")
    output = output.resolve()
    if output == ROOT or ROOT.is_relative_to(output) or output.is_relative_to(sample_root()):
        raise ValueError("Output must not contain the repository or overlap the sample.")
    manifest = json.loads((sample_root() / "source.json").read_text(encoding="utf-8"))
    source = sample_root() / "source"
    for relative, expected in manifest["sha256"].items():
        path = (source / relative).resolve(strict=True)
        if not path.is_relative_to(source.resolve()) or hashlib.sha256(path.read_bytes()).hexdigest() != expected:
            raise ValueError(f"Pinned source mismatch: {relative}")
    report = {
        "schema_version": 1,
        "source": manifest,
        "method": "agent-authored Godot port; deterministic assembly, not C++ translation",
        "target": {"engine": "Godot", "version": "4.6.3", "language": "GDScript"},
        "verification": "not_run",
        "scope": manifest["scope"],
        "differences": [
            "GodotPhysics2D replaces Chipmunk; source trajectory and contact parity require comparison.",
            "Native one-way shape replaces source contact-normal callback; not a general callback adapter.",
            "Standalone title/debug controls replace the cpp-tests navigation host.",
            "Platform uses cyan to match the pinned native validation RNG result; arbitrary color streams are not matched.",
            "Native pin-joint anchor demand is bounded using the effective mass matrix because this backend ignores pin force caps; multi-constraint equivalence is not established.",
        ],
        "unsupported": ["Complete cpp-tests suite", "unperformed hardware input and player-feel equivalence checks"],
    }
    output.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(prefix=".official-physics-", dir=output.parent) as temporary:
        staging = Path(temporary) / "project"
        shutil.copytree(sample_root() / "godot", staging)
        shutil.copytree(source / "Images", staging / "Images")
        shutil.copyfile(source / "LICENSE.txt", staging / "SOURCE_LICENSE.txt")
        shutil.copyfile(source / "ARTWORK_LICENSE.txt", staging / "ARTWORK_LICENSE.txt")
        report["target_files"] = {str(p.relative_to(staging)).replace("\\", "/"): hashlib.sha256(p.read_bytes()).hexdigest()
                                  for p in sorted(staging.rglob("*")) if p.is_file()}
        (staging / "migration-report.json").write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
        staging.rename(output)
    return report


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", required=True, type=Path)
    args = parser.parse_args()
    try:
        report = prepare(args.output)
    except (OSError, ValueError) as error:
        parser.exit(1, f"{error}\n")
    print(json.dumps(report, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
