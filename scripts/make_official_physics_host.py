"""Extract original scene methods unchanged into a standalone Cocos validation host."""

from validation_inputs import validation_path

import argparse
import hashlib
import json
from pathlib import Path
import shutil

ROOT = Path(__file__).resolve().parents[1]
def sample_root() -> Path:
    return validation_path("samples/official-physics")
METHODS = ["Sprite* PhysicsDemo::makeBall", "Sprite* PhysicsDemo::makeBox",
           "bool PhysicsDemo::onTouchBegan", "void PhysicsDemo::onTouchMoved", "void PhysicsDemo::onTouchEnded",
           "void PhysicsDemoOneWayPlatform::onEnter", "bool PhysicsDemoOneWayPlatform::onContactBegin",
           "std::string PhysicsDemoOneWayPlatform::title"]


def extract(source: str, signature: str) -> str:
    start = source.index(signature)
    brace = source.index("{", start)
    # This pinned subset has no brace-containing string literals or comments in its bodies.
    depth = 1
    end = brace + 1
    while depth:
        depth += (source[end] == "{") - (source[end] == "}")
        end += 1
    return source[start:end]


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    if args.output.exists():
        parser.error("Output must not exist.")
    manifest = json.loads((sample_root() / "source.json").read_text())
    raw = (sample_root() / "source/PhysicsTest.cpp").read_bytes()
    if hashlib.sha256(raw).hexdigest() != manifest["sha256"]["PhysicsTest.cpp"]:
        parser.error("Pinned PhysicsTest.cpp mismatch.")
    source = raw.decode("utf-8")
    chunks = [extract(source, signature) for signature in METHODS]
    args.output.mkdir(parents=True)
    shutil.copytree(sample_root() / "source", args.output / "source")
    shutil.copyfile(ROOT / "tests/engine/official_physics_host.cpp", args.output / "main.cpp")
    (args.output / "official_methods.inc").write_text("\n\n".join(chunks) + "\n", encoding="utf-8")
    (args.output / "host-report.json").write_text(json.dumps({
        "schema_version": 1, "source": manifest,
        "methods": {signature: hashlib.sha256(chunk.encode()).hexdigest() for signature, chunk in zip(METHODS, chunks)},
        "harness_changes": ["960x640 standalone host replaces cpp-tests navigation and font host", "Unused Grossini texture preload omitted", "Fixed-step trace and screenshot instrumentation", "Source platform color RNG seeded with 1"],
        "verification": "not_run",
    }, indent=2) + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()
