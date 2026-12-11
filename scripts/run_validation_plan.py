"""Run trusted validation commands with content-checked checkpoints and fixed output paths."""

import argparse
import hashlib
import json
import os
from pathlib import Path
import re
import signal
import subprocess
import sys
import time

from validation_workspace import validation_workspace, _remove_scratch

ROOT = Path(__file__).resolve().parents[1]
CACHES = {".git", ".godot", "__pycache__", ".venv", ".pytest_cache", ".ruff_cache"}


def digest(path):
    with Path(path).open("rb") as stream:
        return hashlib.file_digest(stream, "sha256").hexdigest()


def fingerprint(value):
    return hashlib.sha256(json.dumps(value, sort_keys=True, allow_nan=False).encode()).hexdigest()


def program_identity(command):
    try:
        return snapshot(command)
    except OSError:
        if os.name != "nt" or command != sys.executable:
            raise
        # Store Python exposes an executable alias that runs but cannot be opened.
        return {**snapshot(Path(sys.base_prefix) / "python.exe"), "python_version": sys.version}


def snapshot(path):
    path = Path(path).resolve(strict=True)
    if path.is_file():
        return {"sha256": digest(path), "bytes": path.stat().st_size}
    files = {}
    for item in sorted(path.rglob("*")):
        relative = item.relative_to(path)
        if any(part in CACHES for part in relative.parts):
            continue
        if item.is_symlink() or item.resolve() != item:
            raise ValueError("Declared inputs cannot contain redirected files")
        if item.is_file():
            files[relative.as_posix()] = {"sha256": digest(item), "bytes": item.stat().st_size}
    return {"sha256": fingerprint(files), "bytes": sum(item["bytes"] for item in files.values()), "files": len(files)}


def relative_file(name):
    if not isinstance(name, str) or not name or "\\" in name or ":" in name or any(p in {"", ".", ".."} for p in name.split("/")):
        raise ValueError("Output names must be canonical relative file paths")
    return name


def load_plan(path):
    plan = json.loads(Path(path).read_text(encoding="utf-8-sig"))
    json.dumps(plan, allow_nan=False)
    if (not isinstance(plan, dict) or set(plan) != {"schema_version", "sources", "stages"}
            or type(plan["schema_version"]) is not int or plan["schema_version"] != 1):
        raise ValueError("Expected schema_version 1, sources and stages")
    if not isinstance(plan["sources"], list) or not plan["sources"] or any(not isinstance(p, str) or not p for p in plan["sources"]):
        raise ValueError("Declare the source inputs, tools and runtime binaries used by the plan")
    if not isinstance(plan["stages"], list) or not 1 <= len(plan["stages"]) <= 64:
        raise ValueError("Expected 1..64 stages")
    seen = set()
    for stage in plan["stages"]:
        if (not isinstance(stage, dict) or set(stage) - {"id", "command", "outputs", "checks", "timeout_seconds"}
                or {"id", "command", "outputs"} - set(stage)):
            raise ValueError("Invalid stage fields")
        name = stage["id"]
        if not isinstance(name, str) or not re.fullmatch(r"[a-z][a-z0-9-]{0,47}", name) or name in seen:
            raise ValueError("Stage IDs must be unique lowercase names")
        seen.add(name)
        if not isinstance(stage["command"], list) or not stage["command"] or any(not isinstance(s, str) or not s or "\0" in s for s in stage["command"]):
            raise ValueError("Expected a nonempty command argument array")
        if not isinstance(stage["outputs"], list) or not stage["outputs"]:
            raise ValueError("Each stage must declare result files")
        for name in stage["outputs"]:
            relative_file(name)
        timeout = stage.get("timeout_seconds", 180)
        if type(timeout) is not int or not 1 <= timeout <= 3600:
            raise ValueError("Expected timeout_seconds 1..3600")
        if not isinstance(stage.get("checks", []), list):
            raise ValueError("Expected a list of JSON result checks")
        for check in stage.get("checks", []):
            if (not isinstance(check, dict) or set(check) != {"file", "field", "equals"}
                    or check["file"] not in stage["outputs"] or not isinstance(check["field"], str) or not check["field"]):
                raise ValueError("A JSON check needs a declared output file, dotted field and expected value")
    return plan


def check_outputs(directory, stage):
    hashes = {}
    for name in stage["outputs"]:
        path = directory / name
        if not path.is_file() or path.resolve() != path:
            raise ValueError("Missing or redirected stage output: " + name)
        hashes[name] = digest(path)
    for check in stage.get("checks", []):
        value = json.loads((directory / check["file"]).read_text(encoding="utf-8-sig"))
        try:
            for key in check["field"].split("."):
                value = value[key]
        except (KeyError, TypeError):
            raise ValueError("Missing JSON acceptance field: " + check["field"]) from None
        if fingerprint(value) != fingerprint(check["equals"]):
            raise ValueError("Stage JSON acceptance check failed: " + check["field"])
    return hashes


def execute(command, cwd, directory, timeout):
    with (directory / "stdout.log").open("wb") as stdout, (directory / "stderr.log").open("wb") as stderr:
        process = subprocess.Popen(command, cwd=cwd, stdout=stdout, stderr=stderr, shell=False,
                                   start_new_session=os.name != "nt",
                                   creationflags=subprocess.CREATE_NO_WINDOW if os.name == "nt" else 0)
        try:
            return process.wait(timeout=timeout)
        except BaseException:
            if os.name == "nt":
                subprocess.run(["taskkill", "/PID", str(process.pid), "/T", "/F"], capture_output=True,
                               creationflags=subprocess.CREATE_NO_WINDOW, timeout=15)
            else:
                os.killpg(process.pid, signal.SIGKILL)
            process.wait(timeout=15)
            raise


def run(plan_path, workspace, resume=False):
    started = time.perf_counter()
    plan_path = Path(plan_path).resolve(strict=True)
    plan = load_plan(plan_path)
    sources = [Path(p).resolve(strict=True) for p in plan["sources"]]
    source_state = {str(p): snapshot(p) for p in sources}
    plan_hash, runner_hash = digest(plan_path), digest(__file__)
    identity = fingerprint({"plan": plan_hash, "runner": runner_hash, "sources": source_state,
                            "python": {"version": sys.version, "prefix": sys.prefix}})
    report = {"schema_version": 1, "status": "running", "stages": [], "sources": source_state,
              "plan_sha256": plan_hash, "runner_sha256": runner_hash,
              "model_api_calls": 0, "host_model_tokens": None,
              "token_scope": "This runner makes no model calls; host-agent usage is unavailable",
              "scope": "Declared command/result checks only; independent source/target evidence determines migration acceptance"}
    with validation_workspace(workspace, (ROOT, plan_path, *sources)) as work:
        directory = work.parent
        for name in ("checkpoints.json", "workflow-report.json", "results"):
            path = directory / name
            if path.is_symlink() or path.resolve() != path:
                raise ValueError("Workflow result path redirects outside its owned directory")
        checkpoints_path = directory / "checkpoints.json"
        checkpoints = json.loads(checkpoints_path.read_text(encoding="utf-8")) if checkpoints_path.exists() else {}
        if not isinstance(checkpoints, dict):
            raise ValueError("Invalid checkpoint file")
        results = directory / "results"
        results.mkdir(exist_ok=True)

        def save():
            report["elapsed_seconds"] = time.perf_counter() - started
            for path, value in [(checkpoints_path, checkpoints), (directory / "workflow-report.json", report)]:
                temporary = path.with_name(path.name + ".tmp")
                if temporary.is_symlink() or temporary.resolve() != temporary:
                    raise ValueError("Checkpoint staging path is redirected")
                temporary.write_text(json.dumps(value, indent=2), encoding="utf-8")
                temporary.replace(path)

        dependencies = []
        save()
        try:
            for stage in plan["stages"]:
                destination = results / stage["id"]
                if destination.is_symlink() or destination.resolve() != destination:
                    raise ValueError("Stage directory is redirected")
                replacements = {"{python}": sys.executable, "{artifacts}": str(destination)}
                replacements.update({"{stage:" + name + "}": str(results / name) for name in [s["id"] for s in report["stages"]]})
                command = stage["command"][:]
                for key, value in replacements.items():
                    command = [arg.replace(key, value) for arg in command]
                stage_id = fingerprint({"identity": identity, "stage": stage, "dependencies": dependencies,
                                        "program": program_identity(command[0])})
                previous = checkpoints.get(stage["id"], {})
                reusable = False
                if resume and previous.get("fingerprint") == stage_id and previous.get("status") == "passed":
                    try:
                        reusable = check_outputs(destination, stage) == previous["output_sha256"]
                    except (OSError, ValueError, KeyError, TypeError):
                        pass
                if reusable:
                    item = {"id": stage["id"], "status": "passed", "reused": True, "wall_seconds": 0.0,
                            "output_sha256": previous["output_sha256"]}
                    report["stages"].append(item)
                    dependencies.append(item["output_sha256"])
                    save()
                    continue
                if destination.exists():
                    _remove_scratch(destination)
                destination.mkdir()
                item = {"id": stage["id"], "status": "running", "reused": False, "command": command}
                report["stages"].append(item)
                checkpoints[stage["id"]] = {"status": "running", "fingerprint": stage_id}
                save()
                stage_started = time.perf_counter()
                try:
                    item["exit_code"] = execute(command, work, destination, stage.get("timeout_seconds", 180))
                    if item["exit_code"]:
                        raise RuntimeError("Stage returned nonzero; inspect stdout.log and stderr.log")
                    item["output_sha256"] = check_outputs(destination, stage)
                    item["status"] = "passed"
                except Exception as error:
                    item.update(status="failed", error=str(error))
                    raise
                finally:
                    item["wall_seconds"] = time.perf_counter() - stage_started
                    item["log_bytes"] = sum((destination / name).stat().st_size for name in ("stdout.log", "stderr.log") if (destination / name).exists())
                    checkpoints[stage["id"]] = {**item, "fingerprint": stage_id}
                    save()
                dependencies.append(item["output_sha256"])
            if {str(p): snapshot(p) for p in sources} != source_state:
                raise RuntimeError("Declared source inputs changed during the workflow")
            if digest(plan_path) != plan_hash or digest(__file__) != runner_hash:
                raise RuntimeError("Plan or runner changed during the workflow")
            report["status"] = "completed"
        except Exception as error:
            report.update(status="failed", error=str(error))
        finally:
            if report["status"] == "running":
                report.update(status="interrupted", error="Workflow interrupted before completion")
            report["commands_executed"] = sum(not s["reused"] for s in report["stages"])
            report["stages_reused"] = sum(s["reused"] for s in report["stages"])
            save()
    return report


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--plan", required=True, type=Path)
    parser.add_argument("--workspace", required=True, type=Path)
    parser.add_argument("--resume", action="store_true")
    args = parser.parse_args()
    try:
        report = run(args.plan, args.workspace, args.resume)
    except (OSError, ValueError) as error:
        parser.error(str(error))
    print(json.dumps({key: report[key] for key in ("status", "commands_executed", "stages_reused", "elapsed_seconds")}))
    return 0 if report["status"] == "completed" else 1


if __name__ == "__main__":
    raise SystemExit(main())
