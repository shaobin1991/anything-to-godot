"""Prepare Creator 3.3 data; this command does not translate gameplay scripts."""

import argparse
import json
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
from anything_to_godot.creator_prefabs import PrefabReader
from anything_to_godot.creator_scene import prepare_scene


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--project", required=True, type=Path)
    parser.add_argument("--inspection", required=True, type=Path)
    parser.add_argument("--scene-uuid", required=True)
    parser.add_argument("--output", required=True, type=Path)
    args = parser.parse_args()
    try:
        package = json.loads((args.project / "package.json").read_text(encoding="utf-8"))
        if not package.get("creator", {}).get("version", "").startswith("3.3."):
            raise ValueError("This helper supports imported Creator 3.3 projects only.")
        assets = json.loads((args.inspection / "assets.json").read_text(encoding="utf-8"))
        inspection = json.loads((args.inspection / "inspection-report.json").read_text(encoding="utf-8"))
        reader = PrefabReader(args.project, args.project / "library", assets, inspection["script_types"])
        report = prepare_scene(reader, args.scene_uuid, args.output)
        print(json.dumps({key: report[key] for key in ["method", "verification", "counts", "missing_assets"]}, indent=2))
        return 0
    except (ValueError, OSError, KeyError, TypeError) as error:
        print(str(error), file=sys.stderr)
        return 2


if __name__ == "__main__":
    raise SystemExit(main())
