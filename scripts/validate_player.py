"""Prepare, run or inspect one bounded Windows exported-player capture task."""
import argparse
from contextlib import ExitStack
from datetime import datetime, timezone
import hashlib
import json
import os
from pathlib import Path
import re
import shutil
import subprocess
import sys
import zipfile

from prepare_player_capture import prepare as prepare_copy, manifest
from run_offscreen_windows import run as run_offscreen
from check_player_capture import inspect as inspect_capture
from compare_frame_sequences import compare_frames, frame_index

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))
from anything_to_godot.helpers.cleanup_workspace import _inventory, _output_path
from anything_to_godot.helpers.validation_workspace import validation_workspace

WINDOWS = os.name == "nt"
HELPERS = ["scripts/validate_player.py", "scripts/prepare_player_capture.py", "scripts/run_offscreen_windows.py",
           "scripts/check_player_capture.py", "scripts/compare_frame_sequences.py", "scripts/godot/player_capture.gd"]


def sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def write(path, value):
    path.write_text(json.dumps(value, indent=2) + "\n", encoding="utf-8")


def editor_identity(editor):
    """Include the main executable delegated to by official Windows wrappers."""
    editor = Path(editor)
    files = {str(editor): sha(editor)}
    for suffix in ("_console.exe", ".console.exe"):
        if editor.name.lower().endswith(suffix):
            main = editor.with_name(editor.name[:-len(suffix)] + ".exe")
            if not main.is_file():
                raise ValueError("Console wrapper requires its sibling main editor executable")
            files[str(main)] = sha(main)
            break
    return files


def export_preset(project, name, template):
    """Change only the selected scratch preset; fail on unsupported/ambiguous layouts."""
    path = project / "export_presets.cfg"
    text = path.read_text(encoding="utf-8-sig") if path.is_file() else (
        '[preset.0]\nname=' + json.dumps(name, ensure_ascii=False) + '\nplatform="Windows Desktop"\n'
        'runnable=true\nexport_filter="all_resources"\ninclude_filter=""\n'
        'exclude_filter="capture-preparation.json"\nexport_path=""\n[preset.0.options]\n'
        'binary_format/architecture="x86_64"\ncodesign/enable=false\n')
    sections = list(re.finditer(r"(?m)^\[(preset\.\d+)\]\s*$", text))
    selected = []
    for section in sections:
        end = re.search(r"(?m)^\[", text[section.end():])
        body = text[section.end():section.end() + end.start()] if end else text[section.end():]
        if re.search(r"(?m)^name=" + re.escape(json.dumps(name, ensure_ascii=False)) + r"\s*$", body):
            if not re.search(r'(?m)^platform="Windows Desktop"\s*$', body):
                raise ValueError("This task supports a Windows Desktop export preset only")
            selected.append(section.group(1))
    if len(selected) != 1:
        raise ValueError("Expected exactly one selected Windows export preset")
    if template:
        header = "[" + selected[0] + ".options]"
        matches = list(re.finditer(r"(?m)^" + re.escape(header) + r"\s*$", text))
        if len(matches) != 1:
            raise ValueError("Expected one options section for the selected preset")
        start = matches[0].end()
        following = re.search(r"(?m)^\[", text[start:])
        end = start + following.start() if following else len(text)
        body = re.sub(r"(?m)^custom_template/release=.*\n?", "", text[start:end])
        text = text[:start] + "\ncustom_template/release=" + json.dumps(Path(template).as_posix()) + "\n" + body + text[end:]
    path.write_text(text, encoding="utf-8")


def prepare(project, editor, workspace, *, preset="Windows Desktop", template=None,
            width=960, height=640, frames=1, warmup=3, timeout=120, source_frames=None):
    project, editor, workspace = Path(project).resolve(strict=True), Path(editor).resolve(strict=True), Path(workspace).resolve()
    if not editor.is_file() or (template and not Path(template).is_file()):
        raise ValueError("Supply existing editor and matching optional release template")
    if workspace.exists() or workspace.is_relative_to(ROOT) or any(
            a.is_relative_to(b) for a, b in [(project, workspace), (workspace, project)]):
        raise ValueError("Expected a new external task workspace separate from the input project")
    if editor.is_relative_to(workspace):
        raise ValueError("Editor overlaps task workspace")
    if not (1 <= width <= 8192 and 1 <= height <= 8192 and 1 <= frames <= 600
            and 0 <= warmup <= 600 and 1 <= timeout <= 3600):
        raise ValueError("Invalid dimensions, frame count, warmup or timeout")
    source_frames = Path(source_frames).resolve(strict=True) if source_frames else None
    if source_frames and (source_frames.is_relative_to(workspace) or workspace.is_relative_to(source_frames)):
        raise ValueError("Source frames overlap task workspace")
    source_frame_files = frame_manifest(source_frames) if source_frames else None
    editor_files = editor_identity(editor)
    copied = prepare_copy(project, workspace / "project")
    template = Path(template).resolve(strict=True) if template else None
    export_preset(workspace / "project", preset, template)
    (workspace / "player").mkdir()
    plan = {"schema_version": 1, "scope": "instrumented-windows-player-capture", "project": str(project),
            "editor": str(editor), "editor_sha256": sha(editor), "editor_files": editor_files, "preset": preset,
            "template": str(template) if template else None, "template_sha256": sha(template) if template else None,
            "width": width, "height": height, "frames": frames, "warmup": warmup, "timeout": timeout,
            "source_frames": str(source_frames) if source_frames else None,
            "source_frame_files": source_frame_files,
            "original_files": copied["source_files"], "scratch_files": manifest(workspace / "project"),
            "tool_files": {name: sha(ROOT / name) for name in HELPERS},
            "acceptance": "capture preflight and optional exact frame comparison; not whole-game parity"}
    plan["scratch_changes"] = [name for name, value in plan["scratch_files"].items()
                               if plan["original_files"].get(name) != value]
    write(workspace / "task.json", plan)
    write(workspace / "result.json", {"status": "ready", "task_sha256": sha(workspace / "task.json"), "stages": {}})
    quote = lambda value: "'" + str(value).replace("'", "''") + "'"
    command = "& " + " ".join(map(quote, [sys.executable, "-B", Path(__file__).resolve(), "run", "--workspace", workspace]))
    (workspace / "run.ps1").write_text(command + "\nexit $LASTEXITCODE\n", encoding="utf-8-sig")
    return {"status": "ready", "workspace": str(workspace), "manual_script": str(workspace / "run.ps1")}


def frame_manifest(path):
    path = Path(path)
    try:
        with ExitStack() as stack:
            entries, read = frame_index(path, stack)
            if path.is_dir():
                return {name: hashlib.sha256(read(name)).hexdigest() for name in sorted(entries)}
    except zipfile.BadZipFile as error:
        raise ValueError("Source frames must be a PNG directory or valid capture ZIP") from error
    if not path.is_dir():
        return {path.name: sha(path)}


def load(workspace):
    workspace = Path(workspace).resolve(strict=True)
    plan = json.loads((workspace / "task.json").read_text(encoding="utf-8"))
    result = json.loads((workspace / "result.json").read_text(encoding="utf-8"))
    if sha(workspace / "task.json") != result["task_sha256"]:
        raise ValueError("Task changed; do not execute this package")
    if plan.get("schema_version") != 1 or set(plan["tool_files"]) != set(HELPERS):
        raise ValueError("Unknown or incomplete task schema")
    for name, value in plan["tool_files"].items():
        if name not in HELPERS or sha(ROOT / name) != value:
            raise ValueError("Tool changed since task preparation; prepare a reviewed task again")
    if editor_identity(plan["editor"]) != plan.get("editor_files") or sha(plan["editor"]) != plan["editor_sha256"] or (
            plan["template"] and sha(plan["template"]) != plan["template_sha256"]):
        raise ValueError("Editor/template identity changed")
    if manifest(Path(plan["project"])) != plan["original_files"]:
        raise ValueError("Original project changed; previous task input is stale")
    if plan["source_frames"] and frame_manifest(plan["source_frames"]) != plan["source_frame_files"]:
        raise ValueError("Source frame evidence changed")
    return workspace, plan, result


def execute(workspace, *, managed=False):
    workspace, plan, result = load(workspace)
    if result["status"] != "ready":
        raise ValueError("Task is not ready; inspect existing results, never automatically retry a failed command")
    if not WINDOWS:
        raise ValueError("Native Windows task requires Windows; no visible fallback")
    if manifest(workspace / "project") != plan["scratch_files"]:
        raise ValueError("Prepared scratch changed before execution")
    import PIL  # Fail before any engine work if optional pixel verification dependency is absent.
    result.update(status="running", started_utc=datetime.now(timezone.utc).isoformat())
    write(workspace / "result.json", result)
    stage = "import"
    try:
        environment = {key: value for key, value in os.environ.items()
                       if key.upper() not in {"APPDATA", "LOCALAPPDATA"}}
        for key, folder in [("APPDATA", "roaming"), ("LOCALAPPDATA", "local")]:
            directory = workspace / "editor-user-data" / folder
            directory.mkdir(parents=True)
            environment[key] = str(directory)
        result["editor_user_data_isolation"] = "task-local APPDATA/LOCALAPPDATA; not a security sandbox"
        for stage, arguments in [("import", ["--editor", "--import", "--quit"]),
                                 ("export", ["--export-release", plan["preset"], str(workspace / "player/Game.exe")])]:
            result["active_stage"] = stage
            write(workspace / "result.json", result)
            command = [plan["editor"], "--headless", "--path", str(workspace / "project"), *arguments]
            with (workspace / (stage + ".log")).open("xb") as log:
                completed = subprocess.run(command, env=environment, stdout=log, stderr=subprocess.STDOUT,
                                           timeout=plan["timeout"], check=False)
            text = (workspace / (stage + ".log")).read_text(encoding="utf-8", errors="replace")
            result["stages"][stage] = {"command": command, "returncode": completed.returncode,
                                      "log_sha256": sha(workspace / (stage + ".log"))}
            if completed.returncode or any(word in text for word in ["ERROR:", "SCRIPT ERROR:", "Parse Error"]):
                raise ValueError(stage + " failed; read its retained log, do not switch wrappers")
            write(workspace / "result.json", result)
        stage = "capture"
        result["active_stage"] = stage
        write(workspace / "result.json", result)
        run = run_offscreen(workspace / "player/Game.exe", ["--audio-driver", "Dummy", "--",
            "--atg-capture-dir", str(workspace / "frames"), "--atg-capture-frames", str(plan["frames"]),
            "--atg-capture-warmup", str(plan["warmup"])], workspace / "player", workspace / "launch", plan["timeout"])
        result["stages"][stage] = {"status": run["status"], "launch_sha256": sha(workspace / "launch/launch.json")}
        if run["status"] != "exited":
            raise ValueError("Capture launch failed; inspect launch.json and process.log")
        stage = "preflight"
        preflight = inspect_capture(workspace / "frames", workspace / "launch/launch.json",
                                    plan["width"], plan["height"], plan["frames"])
        write(workspace / "preflight.json", preflight)
        result["stages"][stage] = {"passed": True, "sha256": sha(workspace / "preflight.json")}
        if plan["source_frames"]:
            stage = "comparison"
            comparison = compare_frames(plan["source_frames"], workspace / "frames")
            write(workspace / "comparison.json", comparison)
            result["stages"][stage] = {"passed": comparison["passed"], "sha256": sha(workspace / "comparison.json")}
            if not comparison["passed"]:
                raise ValueError("Exact frame comparison differs; retain failure and assess residuals separately")
            if frame_manifest(plan["source_frames"]) != plan["source_frame_files"]:
                raise ValueError("Source frame evidence changed during execution")
        if editor_identity(plan["editor"]) != plan["editor_files"]:
            raise ValueError("Editor identity changed during execution")
        result["status"] = "passed"
    except (OSError, ValueError, subprocess.TimeoutExpired, zipfile.BadZipFile) as error:
        result.update(status="failed", failed_stage=stage, error=str(error))
    finally:
        try:
            result["source_preserved"] = manifest(Path(plan["project"])) == plan["original_files"]
        except (OSError, ValueError) as error:
            result["source_preserved"] = None
            result["source_verification_error"] = str(error)
        if result["source_preserved"] is not True:
            result["status"] = "failed"
            result.setdefault("failed_stage", "source_verification")
        result.update(finished_utc=datetime.now(timezone.utc).isoformat(), behavior_verified=False,
                      scope="instrumented-player-capture-preflight",
                      scratch_retention="pending-cleanup" if managed else "retained-for-review")
        write(workspace / "result.json", result)
    return result


def inspect_task(workspace):
    workspace, plan, result = load(workspace)
    if result["status"] == "passed":
        for stage in ["import", "export"]:
            if sha(workspace / (stage + ".log")) != result["stages"][stage]["log_sha256"]:
                raise ValueError("Completed build log changed")
        current = inspect_capture(workspace / "frames", workspace / "launch/launch.json", plan["width"], plan["height"], plan["frames"])
        if current != json.loads((workspace / "preflight.json").read_text(encoding="utf-8")):
            raise ValueError("Completed capture pixels/log/metadata changed")
        launch = json.loads((workspace / "launch/launch.json").read_text(encoding="utf-8"))
        if any(sha(path) != value for path, value in launch["input_files"].items()):
            raise ValueError("Completed player executable/package changed")
        for stage, filename in [("preflight", "preflight.json"), ("comparison", "comparison.json")]:
            if stage in result["stages"] and sha(workspace / filename) != result["stages"][stage]["sha256"]:
                raise ValueError("Completed evidence changed")
        if plan["source_frames"] and not compare_frames(plan["source_frames"], workspace / "frames")["passed"]:
            raise ValueError("Completed frame evidence no longer matches")
    return result


def check(workspace, evidence, **options):
    """Run a disposable instrumented task and retain only compact evidence."""
    workspace, evidence = _output_path(workspace), _output_path(evidence)
    inputs = [ROOT, *(Path(options[key]).resolve(strict=True)
                      for key in ("project", "editor", "template", "source_frames") if options.get(key))]
    if evidence.exists() or any(evidence.is_relative_to(path) or path.is_relative_to(evidence)
                                for path in inputs):
        raise ValueError("Choose a new evidence directory outside inputs")
    with validation_workspace(workspace, protected=[*inputs, evidence]) as work:
        task = work / "task"
        evidence.mkdir(parents=True)
        try:
            prepare(workspace=task, **options)
            result = execute(task, managed=True)
            if result["status"] == "passed":
                result = inspect_task(task)
        finally:
            # Keep failure diagnostics too. Never archive the project, editor caches or player.
            for name in ("task.json", "result.json", "import.log", "export.log", "frames",
                         "preflight.json", "comparison.json", "launch/launch.json", "launch/process.log"):
                source = _output_path(task / name)
                if source.exists():
                    _inventory(source)
                    dest = evidence / name
                    dest.parent.mkdir(parents=True, exist_ok=True)
                    if source.is_dir():
                        shutil.copytree(source, dest)
                    else:
                        shutil.copyfile(source, dest)
    summary = {"status": result["status"], "evidence": str(evidence), "scratch_retention": "removed",
               "scope": "Instrumented capture receipt only. Rebuild to repeat live inspection."}
    write(evidence / "summary.json", summary)
    return summary


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    actions = parser.add_subparsers(dest="action", required=True)
    create = argparse.ArgumentParser(add_help=False)
    for name in ["project", "editor", "workspace"]:
        create.add_argument("--" + name, required=True, type=Path)
    create.add_argument("--preset", default="Windows Desktop")
    create.add_argument("--template", type=Path)
    create.add_argument("--source-frames", type=Path)
    for name, default in [("width", 960), ("height", 640), ("frames", 1), ("warmup", 3), ("timeout", 120)]:
        create.add_argument("--" + name, type=int, default=default)
    actions.add_parser("prepare", parents=[create])
    managed = actions.add_parser("check", parents=[create], help="Run once and discard the instrumented build")
    managed.add_argument("--evidence", required=True, type=Path)
    for name in ["run", "inspect"]:
        actions.add_parser(name).add_argument("--workspace", required=True, type=Path)
    args = vars(parser.parse_args())
    action = args.pop("action")
    try:
        if action in {"prepare", "check"}:
            result = (prepare if action == "prepare" else check)(**args)
        else:
            result = (execute if action == "run" else inspect_task)(args["workspace"])
        print(json.dumps(result))
        return 0 if result["status"] in {"ready", "passed"} else 1
    except (ValueError, OSError, ImportError) as error:
        parser.exit(2, str(error) + "\n")


if __name__ == "__main__":
    raise SystemExit(main())
