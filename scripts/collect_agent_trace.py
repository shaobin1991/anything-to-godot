"""Collect fixed-step state and optional offscreen images using an external Agent engine."""

import argparse
from contextlib import contextmanager
import hashlib
import importlib
import json
import math
from pathlib import Path
import sys
import time
import zipfile

from validation_workspace import validation_workspace
from prepare_agent_snapshot import check_snapshot, MANIFEST as SNAPSHOT_MANIFEST

ROOT = Path(__file__).resolve().parents[1]


def digest(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def fields(value, allowed, required=()):
    if not isinstance(value, dict) or value.keys() - set(allowed) or set(required) - value.keys():
        raise ValueError(f"Expected fields {sorted(allowed)}, required {sorted(required)}")


def integer(value, low, high):
    if type(value) is not int or not low <= value <= high:
        raise ValueError(f"Expected integer {low}..{high}")


def scene_relative(value):
    if (not isinstance(value, str) or not 1 <= len(value) <= 256 or value.startswith("/")
            or any(c in value for c in ("\\", ":"))
            or (value != "." and any(part in {"", ".", ".."} for part in value.split("/")))):
        raise ValueError("Expected a canonical scene-relative node path")


def load_plan(path):
    def invalid(value):
        raise ValueError(f"Non-finite JSON number: {value}")

    plan = json.loads(Path(path).read_text(encoding="utf-8-sig"), parse_constant=invalid)
    json.dumps(plan, allow_nan=False)
    fields(plan, {"schema_version", "scene", "physics_hz", "width", "height", "observations", "samples", "initial"},
           {"schema_version", "scene", "observations", "samples"})
    if type(plan["schema_version"]) is not int or plan["schema_version"] != 1:
        raise ValueError("Expected schema_version 1")
    scene = plan["scene"]
    if (not isinstance(scene, str) or not scene.startswith("res://") or not scene.endswith(".tscn")
            or len(scene.encode("utf-8")) > 256 or any(c in scene[6:] for c in ("\\", ":"))
            or any(ord(c) < 32 for c in scene) or any(part in {"", ".", ".."} for part in scene[6:].split("/"))):
        raise ValueError("Expected a res:// scene path")
    for key, default, low, high in [("physics_hz", 60, 1, 240), ("width", 320, 64, 1920), ("height", 180, 64, 1080)]:
        plan.setdefault(key, default)
        integer(plan[key], low, high)
    observations = plan["observations"]
    if not isinstance(observations, dict) or not 1 <= len(observations) <= 32 or "tick" in observations:
        raise ValueError("Expected 1..32 observations; tick is reserved")
    for name, item in observations.items():
        fields(item, {"path", "property"}, {"path", "property"})
        if not 1 <= len(name) <= 128 or any(not isinstance(v, str) or not v or len(v) > 256 for v in item.values()):
            raise ValueError("Expected nonempty bounded observation strings")
        scene_relative(item["path"])
    def assignments(items):
        if not isinstance(items, list) or len(items) > 32:
            raise ValueError("Expected at most 32 declared property assignments")
        for item in items:
            fields(item, {"path", "property", "value"}, {"path", "property", "value"})
            if any(not isinstance(item[k], str) or not item[k] or len(item[k]) > 256 for k in ("path", "property")):
                raise ValueError("Invalid property assignment")
            scene_relative(item["path"])

    assignments(plan.get("initial", []))
    samples = plan["samples"]
    if not isinstance(samples, list) or not 1 <= len(samples) <= 256:
        raise ValueError("Expected 1..256 samples")
    for sample in samples:
        fields(sample, {"steps", "inputs", "capture", "assignments"}, {"steps"})
        assignments(sample.get("assignments", []))
        integer(sample["steps"], 0, 600)
        if type(sample.get("capture", False)) is not bool:
            raise ValueError("capture must be boolean")
        inputs = sample.get("inputs", [])
        if not isinstance(inputs, list) or len(inputs) > 64 or (inputs and not sample["steps"]):
            raise ValueError("Expected at most 64 inputs and a nonzero step count for input")
        for event in inputs:
            if isinstance(event, dict) and "action" not in event:
                fields(event, {"x", "y", "button", "pressed"}, {"x", "y"})
                if (("pressed" in event and type(event["pressed"]) is not bool)
                        or ("pressed" not in event and "button" in event) or type(event.get("button", 1)) is not int
                        or not 1 <= event.get("button", 1) <= 3
                        or any(type(event[k]) not in (float, int) or not math.isfinite(event[k])
                               or not 0 <= event[k] < plan[bound] for k, bound in (("x", "width"), ("y", "height")))):
                    raise ValueError("Invalid viewport pointer input")
                continue
            fields(event, {"action", "pressed", "strength"}, {"action", "pressed"})
            strength = event.get("strength", 1.0)
            if (not isinstance(event["action"], str) or not 1 <= len(event["action"]) <= 256
                    or type(event["pressed"]) is not bool or type(strength) not in (int, float)
                    or not math.isfinite(strength) or not 0 <= strength <= 1):
                raise ValueError("Invalid action input")
    return plan


def collect(session, plan, work, metrics=None):
    metrics = metrics if metrics is not None else {}
    metrics.update(api_calls=0, response_json_bytes=0, capture_bytes=0)

    def call(operation, **params):
        metrics["api_calls"] += 1
        result, png = session.call(operation, params)
        metrics["response_json_bytes"] += len(json.dumps(result).encode("utf-8"))
        metrics["capture_bytes"] += len(png or b"")
        return result, png

    def result(operation, **params):
        return call(operation, **params)[0]

    groups = {}
    for name, item in plan["observations"].items():
        groups.setdefault(item["path"], []).append((name, item["property"]))

    def observe(tick):
        frame = {"tick": tick}
        for path, items in groups.items():
            handle = result("find", path=path)["handle"]
            properties = list(dict.fromkeys(prop for _, prop in items))
            values = {}
            for offset in range(0, len(properties), 16):
                values.update(result("get", handle=handle, properties=properties[offset:offset + 16])["properties"])
            frame.update({name: values[prop] for name, prop in items})
        return frame

    for item in plan.get("initial", []):
        handle = result("find", path=item["path"])["handle"]
        result("set", handle=handle, property=item["property"], value=item["value"])
    frames, images, tick = [], [], 0
    for index, sample in enumerate(plan["samples"]):
        for item in sample.get("assignments", []):
            handle = result("find", path=item["path"])["handle"]
            result("set", handle=handle, property=item["property"], value=item["value"])
        for event in sample.get("inputs", []):
            result("input" if "action" in event else "pointer", **event)
        if sample["steps"]:
            stepped = result("step", steps=sample["steps"])
            if stepped.get("advanced") != sample["steps"]:
                raise RuntimeError("Engine did not advance the requested number of physics frames")
        tick += sample["steps"]
        frame = observe(tick)
        if sample.get("capture"):
            before = result("status")
            metadata, png = call("capture")
            if not png or not png.startswith(b"\x89PNG\r\n\x1a\n") or digest_bytes(png) != metadata["sha256"]:
                raise RuntimeError("Invalid capture bytes or hash")
            if result("status") != before or observe(tick) != frame:
                raise RuntimeError("Capture changed observed scene state or physics counters")
            name = f"frame-{index:04d}.png"
            (work / name).write_bytes(png)
            images.append({"file": name, "tick": tick, "sha256": metadata["sha256"]})
        frames.append(frame)
    return frames, images


def digest_bytes(value):
    return hashlib.sha256(value).hexdigest()


@contextmanager
def reported_workspace(directory, protected, report):
    path = Path(directory) / "report.json"

    def finalize(scratch, cleanup_error):
        retained = scratch.exists() or scratch.is_symlink()
        report["scratch_cleanup"] = "failed" if cleanup_error else ("retained" if retained else "completed")
        if retained or cleanup_error:
            report.update(collection_status=report.get("collection_status", report.get("status", "failed")), status="failed",
                          scratch_cleanup_error=str(cleanup_error) if cleanup_error else "Owned scratch remains after cleanup")
        if path.is_symlink(): raise ValueError("Report path was redirected")
        path.write_text(json.dumps(report, indent=2, allow_nan=False), encoding="utf-8")
        if retained and cleanup_error is None: raise RuntimeError(report["scratch_cleanup_error"])

    with validation_workspace(directory, protected, after_cleanup=finalize) as work:
        try:
            yield work
        except BaseException as error:
            report.update(status="failed", error=str(error), error_type=type(error).__name__)
            raise


def run(args):
    started = time.perf_counter()
    plan = load_plan(args.plan)
    engine, editor, project, plan_path = [p.resolve(strict=True) for p in (args.engine_root, args.editor, args.project, args.plan)]
    if sys.platform != "win32":
        raise ValueError("Agent scene collection currently requires Windows")
    tools = engine / "agent/tools"
    if not (tools / "scene_sessions.py").is_file() or not (project / "project.godot").is_file():
        raise ValueError("Provide a trusted Agent engine checkout and Godot project")
    report = {"schema_version": 1, "status": "failed", "behavior_verified": False,
              "scope": "Action-level fixed-step observations; independent comparison and OS/device acceptance required",
              "editor_sha256": digest(editor), "plan_sha256": digest(plan_path),
              "external_api_sha256": {p.relative_to(engine).as_posix(): digest(p)
                  for folder in (tools, engine / "agent/workers") for p in sorted(folder.rglob("*"))
                  if p.suffix in {".py", ".gd"}}, "rendering": any(s.get("capture") for s in plan["samples"])}
    if (engine / SNAPSHOT_MANIFEST).exists():
        frozen = check_snapshot(engine)
        if Path(frozen["editor"]) != editor:
            raise ValueError("Use the snapshot editor together with its frozen API")
        report["api_snapshot"] = frozen
    # External modules are loaded only by this dedicated source-checkout process.
    sys.path.insert(0, str(tools))
    with reported_workspace(args.workspace, (ROOT, engine, editor, project, plan_path), report) as work:
        directory = work.parent
        for name in ("trace.json", "captures.zip", "runtime.log", "report.json"):
            path = directory / name
            if path.is_symlink() or (path.exists() and not path.is_file()):
                raise ValueError("Managed result path is redirected or not a file")
            path.unlink(missing_ok=True)
        manager = api = project_files = source = previous_output = session = None
        try:
            api = importlib.import_module("scene_sessions")
            project_files = importlib.import_module("project_files")
            source = project_files.collect(project, False)
            previous_output = api.OUTPUT
            api.OUTPUT = work / "sessions"
            manager = api.SceneSessions()
            opening = time.perf_counter()
            report.update(phase="opening_session", session_cleanup="pending", scratch_cleanup="pending")
            (directory / "report.json").write_text(json.dumps(report, indent=2, allow_nan=False), encoding="utf-8")
            opened = manager.open(project, plan["scene"], physics_hz=plan["physics_hz"],
                                  rendering=report["rendering"], width=plan["width"], height=plan["height"], editor=editor)
            report["session"] = opened
            report["open_seconds"] = time.perf_counter() - opening
            session = manager.get(opened["session_id"])
            report["phase"] = "collecting"
            (directory / "report.json").write_text(json.dumps(report, indent=2, allow_nan=False), encoding="utf-8")
            report["collection_metrics"] = {}
            collecting = time.perf_counter()
            frames, images = collect(session, plan, work, report["collection_metrics"])
            report["collection_seconds"] = time.perf_counter() - collecting
            if session.info()["editor_sha256"] != report["editor_sha256"]:
                raise RuntimeError("Editor changed during collection")
            report["source_preserved"] = project_files.collect(project, False) == source
            if not report["source_preserved"]:
                raise RuntimeError("Source project changed during collection")
            log = session.rpc.log_path.read_text(encoding="utf-8", errors="replace")
            if "ERROR:" in log or "SCRIPT ERROR" in log:
                raise RuntimeError("Engine errors in runtime.log")
            (work / "trace.json").write_text(json.dumps({"schema_version": 1, "frames": frames}, indent=2, allow_nan=False), encoding="utf-8")
            if images:
                with zipfile.ZipFile(work / "captures.zip", "w", zipfile.ZIP_DEFLATED) as archive:
                    for item in images:
                        archive.write(work / item["file"], item["file"])
            report.update(status="collected", collection_status="collected", samples=len(frames), physics_steps=sum(s["steps"] for s in plan["samples"]), captures=images)
            # Publish observations before shutdown can fail or be interrupted.
            for name in ("trace.json", "captures.zip"):
                if (work / name).is_file():
                    (work / name).replace(directory / name)
            (directory / "runtime.log").write_text(log, encoding="utf-8")
            checkpoint = dict(report, status="cleanup_pending", session_cleanup="pending",
                              scratch_cleanup="pending", evidence_finalization="pending", phase="closing_session")
            (directory / "report.json").write_text(json.dumps(checkpoint, indent=2, allow_nan=False), encoding="utf-8")
        except BaseException as error:
            report["status"] = "failed"
            report["error"] = str(error)
            report["error_type"] = type(error).__name__
            if not isinstance(error, Exception):
                raise
        finally:
            report["phase"] = "closing_session"
            try:
                if manager is not None:
                    manager.close_all()
                    report["session_cleanup"] = "completed"
                    report["shutdown"] = getattr(session, "shutdown", None)
            except Exception as error:
                report.update(status="failed", session_cleanup="failed", cleanup_error=str(error))
            finally:
                if api is not None and previous_output is not None:
                    api.OUTPUT = previous_output
            report["phase"] = "finalizing_evidence"
            logs = []
            for path in sorted((work / "sessions").rglob("*.log")):
                logs.append(path.relative_to(work).as_posix() + "\n" + path.read_text(encoding="utf-8", errors="replace"))
            log = "\n".join(logs)
            (directory / "runtime.log").write_text(log, encoding="utf-8")
            if "ERROR:" in log or "SCRIPT ERROR" in log:
                report["status"] = "failed"
                report.setdefault("error", "Engine errors in runtime.log")
            if source is not None:
                try:
                    report["source_preserved"] = project_files.collect(project, False) == source
                    if not report["source_preserved"]:
                        raise RuntimeError("Source project changed during collection")
                except Exception as error:
                    report.update(status="failed", source_check_error=str(error))
            if any(not (engine / name).is_file() or digest(engine / name) != expected
                   for name, expected in report["external_api_sha256"].items()):
                report.update(status="failed", error="External engine API changed during collection")
            if "api_snapshot" in report:
                try:
                    if check_snapshot(engine) != report["api_snapshot"]:
                        raise RuntimeError("Agent snapshot identity changed")
                except (OSError, ValueError, RuntimeError) as error:
                    report.update(status="failed", snapshot_error=str(error))
            report["elapsed_seconds"] = time.perf_counter() - started
            report["model_tokens"] = None
            report["phase"] = "collected" if report["status"] == "collected" else "failed"
            (directory / "report.json").write_text(json.dumps(report, indent=2, allow_nan=False), encoding="utf-8")
    return report


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ("engine-root", "editor", "project", "plan", "workspace"):
        parser.add_argument("--" + name, type=Path, required=True)
    args = parser.parse_args()
    try:
        report = run(args)
    except (ValueError, OSError, RuntimeError, ImportError) as error:
        print(json.dumps({"status": "failed", "error": str(error)}), file=sys.stderr)
        return 1
    print(json.dumps({"status": report["status"], "report": str(args.workspace / "report.json")}))
    return 0 if report["status"] == "collected" else 1


if __name__ == "__main__":
    raise SystemExit(main())
