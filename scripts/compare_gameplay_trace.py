"""Compare ordered native/target gameplay observations with explicit numeric tolerances."""

import argparse
import hashlib
import json
import math
from pathlib import Path


def read_trace(path):
    def invalid(value):
        raise ValueError(f"Non-finite JSON number: {value}")
    data = json.loads(path.read_text(encoding="utf-8-sig"), parse_constant=invalid)
    if not isinstance(data, dict) or not isinstance(data.get("frames"), list) or not data["frames"]:
        raise ValueError("Trace requires a nonempty frames array.")
    if any(not isinstance(frame, dict) for frame in data["frames"]):
        raise ValueError("Each observation must be an object.")
    return data


def compare(source, target, approximate=(), tolerance=0.0):
    if not math.isfinite(tolerance) or tolerance < 0:
        raise ValueError("Tolerance must be finite and nonnegative.")
    a, b = read_trace(Path(source)), read_trace(Path(target))
    approximate = set(approximate)
    unknown = approximate - {key for frame in a["frames"] for key in frame}
    if unknown:
        raise ValueError(f"Unknown approximate fields: {sorted(unknown)}")
    failures, count, worst = [], 0, 0.0

    def fail(path, expected, actual):
        nonlocal count
        count += 1
        if len(failures) < 20:
            failures.append({"path": path, "expected": expected, "actual": actual})

    def visit(expected, actual, path, allow_error=False):
        nonlocal worst
        if isinstance(expected, bool) or isinstance(actual, bool):
            if type(expected) is not type(actual) or expected != actual:
                fail(path, expected, actual)
        elif isinstance(expected, (int, float)) and isinstance(actual, (int, float)):
            if not math.isfinite(expected) or not math.isfinite(actual):
                raise ValueError("Non-finite trace value.")
            error = abs(expected - actual)
            if allow_error:
                worst = max(worst, error)
            if error > (tolerance if allow_error else 0):
                fail(path, expected, actual)
        elif isinstance(expected, dict) and isinstance(actual, dict):
            if expected.keys() != actual.keys():
                fail(path + ".keys", sorted(expected), sorted(actual))
            for key in sorted(expected.keys() & actual.keys()):
                visit(expected[key], actual[key], path + "." + key, allow_error)
        elif isinstance(expected, list) and isinstance(actual, list):
            if len(expected) != len(actual):
                fail(path + ".length", len(expected), len(actual))
            for index, (left, right) in enumerate(zip(expected, actual)):
                visit(left, right, f"{path}[{index}]", allow_error)
        elif type(expected) is not type(actual) or expected != actual:
            fail(path, expected, actual)

    if len(a["frames"]) != len(b["frames"]):
        fail("frames.length", len(a["frames"]), len(b["frames"]))
    for index, (left, right) in enumerate(zip(a["frames"], b["frames"])):
        if left.keys() != right.keys():
            fail(f"frames[{index}].keys", sorted(left), sorted(right))
        for key in sorted(left.keys() & right.keys()):
            visit(left[key], right[key], f"frames[{index}].{key}", key in approximate)
    return {"schema_version": 1, "passed": count == 0, "source_frames": len(a["frames"]),
        "target_frames": len(b["frames"]), "differences": count, "first_differences": failures,
        "approximate_fields": sorted(approximate), "absolute_tolerance": tolerance,
        "worst_approximate_error": worst, "source_sha256": hashlib.sha256(Path(source).read_bytes()).hexdigest(),
        "target_sha256": hashlib.sha256(Path(target).read_bytes()).hexdigest(),
        "scope": "Observation equivalence only; input authenticity and unobserved behavior require independent checks."}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--source", type=Path, required=True)
    parser.add_argument("--target", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--approximate", action="append", default=[], help="Top-level observation field with an explicit absolute tolerance")
    parser.add_argument("--tolerance", type=float, default=0.0)
    args = parser.parse_args()
    if args.source.resolve() == args.target.resolve():
        parser.error("Source and target must be independent files.")
    if args.output.exists() or args.output.is_symlink():
        parser.error("Output already exists.")
    report = compare(args.source, args.target, args.approximate, args.tolerance)
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(json.dumps(report, indent=2, allow_nan=False), encoding="utf-8")
    print(json.dumps({"passed": report["passed"], "differences": report["differences"]}))
    return 0 if report["passed"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
