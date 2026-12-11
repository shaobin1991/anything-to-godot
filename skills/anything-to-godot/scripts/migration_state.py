"""Read-only migration ledger checks and portable file fingerprints."""

import argparse
import hashlib
import json
from pathlib import Path
import sys


REQUIRED = {
    "prepare": {"environment"}, "inspect": {"inspection"},
    "source": {"source-run"}, "port": {"target-run"},
    "compare": {"source-run", "target-run", "comparison"},
    "export": {"exported-run"},
}
STATUSES = {"todo", "doing", "blocked", "done", "stale"}
RUNS = {"source-run", "target-run", "exported-run"}


def fingerprint(path):
    path = Path(path).resolve()
    with path.open("rb") as stream:
        digest = hashlib.file_digest(stream, "sha256").hexdigest()
    return {"path": str(path), "sha256": digest}


def inspect_state(filename):
    filename = Path(filename).resolve()
    state = json.loads(filename.read_text(encoding="utf-8"))
    if not isinstance(state, dict) or type(state.get("schema_version")) is not int or state["schema_version"] != 1:
        raise ValueError("Expected a schema-1 migration state object")
    for key in ["request", "source_root", "target_root", "source_engine", "godot_version"]:
        if not isinstance(state.get(key), str) or not state[key].strip():
            raise ValueError(f"Missing context: {key}")
    roots = [Path(state[key]) for key in ["source_root", "target_root"]]
    if not all(path.is_absolute() for path in roots):
        raise ValueError("Source and target roots must be absolute")
    source, target = [path.resolve() for path in roots]
    if source == target or target.is_relative_to(source) or source.is_relative_to(target):
        raise ValueError("Source and target projects must not overlap")
    if any(filename.is_relative_to(root) for root in [source, target]):
        raise ValueError("Keep migration state outside both projects")
    if state.get("scope") not in {"game", "unit"}:
        raise ValueError("Scope must be game or unit")
    tasks = state.get("tasks")
    if not isinstance(tasks, list) or not tasks:
        raise ValueError("Plan actual migration tasks before proceeding")
    by_id = {}
    for task in tasks:
        if not isinstance(task, dict) or not isinstance(task.get("id"), str) or not task["id"].strip():
            raise ValueError("Each task needs a nonempty id")
        if task["id"] in by_id:
            raise ValueError("Duplicate task id: " + task["id"])
        if task.get("kind") not in REQUIRED or task.get("status") not in STATUSES:
            raise ValueError("Invalid task kind/status: " + task["id"])
        if task.get("coverage", state["scope"]) not in {"game", "unit"}:
            raise ValueError("Task coverage must be game or unit: " + task["id"])
        if not all(isinstance(task.get(key), str) and task[key].strip() for key in ["goal", "next_action"]):
            raise ValueError("Task needs a goal and next action: " + task["id"])
        for key in ["depends_on", "inputs", "evidence"]:
            if not isinstance(task.get(key), list):
                raise ValueError(f"Task {task['id']} needs a {key} list")
        if not all(isinstance(item, str) for item in task["depends_on"]):
            raise ValueError("Task dependency ids must be strings")
        by_id[task["id"]] = task
    for task in tasks:
        if any(item not in by_id for item in task["depends_on"]):
            raise ValueError("Unknown dependency: " + task["id"])
    ordered = []
    pending = list(by_id)
    while pending:
        ready = [key for key in pending if all(dep in ordered for dep in by_id[key]["depends_on"])]
        if not ready:
            raise ValueError("Task dependency cycle")
        ordered.extend(ready)
        pending = [key for key in pending if key not in ready]

    def current(reference):
        if (not isinstance(reference, dict) or not isinstance(reference.get("path"), str)
                or not isinstance(reference.get("sha256"), str) or len(reference["sha256"]) != 64):
            return False
        try:
            path = filename.parent / reference["path"]
            return fingerprint(path)["sha256"] == reference["sha256"]
        except OSError:
            return False

    effective = {}
    issues = []
    for key in ordered:
        task = by_id[key]
        status = task["status"]
        if status == "done":
            if not task["inputs"] or not all(current(item) for item in task["inputs"]):
                status = "stale"
                issues.append({"task": key, "reason": "Missing or changed task inputs"})
            evidence = task["evidence"]
            kinds = {item.get("kind") for item in evidence if isinstance(item, dict) and isinstance(item.get("kind"), str)}
            valid = REQUIRED[task["kind"]] <= kinds and bool(evidence)
            if task["kind"] == "compare":
                source_paths = {str((filename.parent / item["path"]).resolve()) for item in evidence
                                if isinstance(item, dict) and item.get("kind") == "source-run" and isinstance(item.get("path"), str)}
                target_paths = {str((filename.parent / item["path"]).resolve()) for item in evidence
                                if isinstance(item, dict) and item.get("kind") == "target-run" and isinstance(item.get("path"), str)}
                valid &= not bool(source_paths & target_paths)
            for item in evidence:
                if not current(item):
                    valid = False
                    continue
                if item.get("kind") in RUNS:
                    valid &= (isinstance(item.get("command"), str) and bool(item["command"].strip())
                              and type(item.get("exit_code")) is int and item["exit_code"] == 0
                              and item.get("coverage") in {"game", "unit"})
                    if task.get("coverage", state["scope"]) == "game":
                        valid &= item.get("coverage") == "game"
                if item.get("kind") == "comparison":
                    try:
                        raw = (filename.parent / item["path"]).read_bytes()
                        valid &= hashlib.sha256(raw).hexdigest() == item["sha256"]
                        report = json.loads(raw)
                        valid &= isinstance(report, dict) and report.get("passed") is True
                        if isinstance(report, dict) and "checks" in report:
                            valid &= type(report["checks"]) is int and report["checks"] > 0
                    except (OSError, ValueError):
                        valid = False
            if not valid:
                status = "unverified" if status != "stale" else status
                issues.append({"task": key, "reason": "Required current evidence or successful scoped run is missing"})
            if any(effective[dep] != "done" for dep in task["depends_on"]):
                status = "stale"
                issues.append({"task": key, "reason": "A dependency is not currently done"})
        effective[key] = status
    required_kinds = {"source", "port", "compare"} | ({"inspect", "export"} if state["scope"] == "game" else set())
    missing = sorted(required_kinds - {task["kind"] for task in tasks
                     if state["scope"] == "unit" or task.get("coverage", "game") == "game"})
    ready = [key for key in ordered if effective[key] in {"todo", "doing", "stale", "unverified"}
             and all(effective[dep] == "done" for dep in by_id[key]["depends_on"])]
    ready.sort(key=lambda key: effective[key] != "doing")
    complete = not missing and all(status == "done" for status in effective.values())
    return {"schema_version": 1, "status": "complete" if complete else "incomplete",
            "request": state["request"], "scope": state["scope"],
            "completed": sum(status == "done" for status in effective.values()), "total": len(tasks),
            "tasks": [{"id": key, "status": effective[key], "coverage": by_id[key].get("coverage", state["scope"])} for key in ordered],
            "next": [{"id": key, "goal": by_id[key]["goal"], "next_action": by_id[key]["next_action"]} for key in ready],
            "blocked": [{"id": key, "next_action": by_id[key]["next_action"]} for key in ordered if effective[key] == "blocked"],
            "missing_task_kinds": missing, "issues": issues,
            "verification": "Declared task ledger and artifact integrity only; no engine or model execution"}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("state", nargs="?", help="External migration-state.json")
    parser.add_argument("--stamp", nargs="+", metavar="FILE", help="Print SHA-256 file references without writing")
    parser.add_argument("--require-complete", action="store_true", help="Exit 1 unless the declared plan is complete")
    args = parser.parse_args()
    if bool(args.state) == bool(args.stamp) or (args.stamp and args.require_complete):
        parser.error("Choose a state file or --stamp files")
    try:
        result = ({"schema_version": 1, "files": [fingerprint(path) for path in args.stamp]}
                  if args.stamp else inspect_state(args.state))
        code = int(bool(args.require_complete and result["status"] != "complete"))
    except (OSError, ValueError, TypeError) as error:
        result, code = {"schema_version": 1, "status": "invalid", "error": str(error)}, 1
    print(json.dumps(result, indent=2))
    return code


if __name__ == "__main__":
    sys.exit(main())
