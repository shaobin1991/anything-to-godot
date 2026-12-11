"""Compare aligned source CSV and target JSON traces without hiding contact errors."""

import argparse
import csv
import json
import math
from pathlib import Path


def compare(source: list[dict], target: list[dict], position_tolerance: float, velocity_tolerance: float) -> dict:
    if not source or len(source) != len(target):
        raise ValueError("Traces must be nonempty with the same number of frames.")
    if not all(math.isfinite(t) and t >= 0 for t in [position_tolerance, velocity_tolerance]):
        raise ValueError("Tolerances must be finite and nonnegative.")
    errors = []
    for index, (left, right) in enumerate(zip(source, target)):
        if float(left["frame"]) != index or float(right["frame"]) != index:
            raise ValueError("Frames must be contiguous, aligned and start at zero.")
        values = [float(row[key]) for row in [left, right] for key in ["x", "y", "vx", "vy"]]
        if not all(math.isfinite(value) for value in values):
            raise ValueError("Trace contains non-finite state.")
        position = math.hypot(float(left["x"]) - float(right["x"]), float(left["y"]) - float(right["y"]))
        velocity = math.hypot(float(left["vx"]) - float(right["vx"]), float(left["vy"]) - float(right["vy"]))
        errors.append({"frame": index, "position": position, "velocity": velocity})
    return {"schema_version": 1, "frames": len(errors), "position_tolerance": position_tolerance,
            "velocity_tolerance": velocity_tolerance, "max_position_error": max(e["position"] for e in errors),
            "max_velocity_error": max(e["velocity"] for e in errors),
            "mismatches": [e for e in errors if e["position"] > position_tolerance or e["velocity"] > velocity_tolerance],
            "scope": "Aligned recorded states only; no visual or player-feel equivalence claim."}


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--source", type=Path, required=True)
    parser.add_argument("--target", type=Path, required=True)
    parser.add_argument("--position-tolerance", type=float, required=True)
    parser.add_argument("--velocity-tolerance", type=float, required=True)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    try:
        if args.output.exists():
            raise ValueError("Comparison output already exists.")
        with args.source.open(encoding="utf-8", newline="") as file:
            source = list(csv.DictReader(file))
        target = json.loads(args.target.read_text(encoding="utf-8"))["trace"]
        report = compare(source, target, args.position_tolerance, args.velocity_tolerance)
        with args.output.open("x", encoding="utf-8") as file:
            json.dump(report, file, indent=2)
            file.write("\n")
    except (OSError, ValueError, KeyError, TypeError) as error:
        parser.exit(2, f"{error}\n")
    print(json.dumps({key: value for key, value in report.items() if key != "mismatches"}))
    return 1 if report["mismatches"] else 0


if __name__ == "__main__":
    raise SystemExit(main())
