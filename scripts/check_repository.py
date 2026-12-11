"""Check the contribution file set, without deleting or changing files."""
import argparse
import json
from pathlib import Path, PurePosixPath
import subprocess
import sys

EXTERNAL_ROOTS = {"local-inputs", "local-outputs", "runs", "samples", "artifacts", "experiments", "validation", "build", "dist"}
CACHES = {".git", ".godot", "__pycache__", ".venv", ".pytest_cache", ".ruff_cache", ".idea"}

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", type=Path, default=Path(__file__).resolve().parents[1])
    parser.add_argument("--paths-file", type=Path, help="Explicit JSON list for archive/non-Git validation")
    args = parser.parse_args()
    root = args.root.resolve()
    if args.paths_file:
        paths = json.loads(args.paths_file.read_text(encoding="utf-8"))
        if not isinstance(paths, list) or any(not isinstance(p, str) for p in paths):
            parser.error("Path manifest must be a JSON list of strings")
        scope = "explicit-manifest"
    else:
        result = subprocess.run(["git", "-C", str(root), "ls-files", "-z", "--cached"], capture_output=True)
        if result.returncode:
            parser.error("Git file inventory unavailable; use --paths-file for an explicit archive check")
        paths = result.stdout.decode("utf-8").split("\0")
        paths = [p for p in paths if p]
        scope = "git-index"
    violations = []
    for name in sorted(set(paths)):
        path = PurePosixPath(name.replace("\\", "/"))
        reasons = []
        if path.is_absolute() or not path.parts or ".." in path.parts or ":" in name:
            reasons.append("invalid repository-relative path")
        else:
            if path.parts[0] in EXTERNAL_ROOTS:
                reasons.append("external input/output directory")
            if any(p in CACHES or p.endswith(".egg-info") for p in path.parts):
                reasons.append("cache or local environment")
            if path.suffix.lower() in {".log", ".pyc"}:
                reasons.append("runtime output")
            if (path.name == ".env" or path.name.startswith(".env.")) and path.name != ".env.example":
                reasons.append("local environment configuration")
            file = root.joinpath(*path.parts)
            if file.is_file() and file.stat().st_size > 5 * 1024 * 1024:
                reasons.append("file exceeds 5 MiB; keep large validation inputs external")
        if reasons:
            violations.append({"path": name, "reasons": reasons})
    print(json.dumps({"scope": scope, "files": len(set(paths)), "violations": violations}, indent=2))
    return bool(violations)

if __name__ == "__main__":
    sys.exit(main())
