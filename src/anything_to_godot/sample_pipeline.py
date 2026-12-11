"""Run a prepared sample and independent checks; no general source translation."""
import hashlib
import json
import os
from pathlib import Path
import shutil
import subprocess

from .samples import migrate_sample
from .validation_inputs import validation_path
from .helpers.cocos2048_reference import write_reference
from .helpers.cocos2048_cases import write_cases
from .helpers.validation_workspace import validation_workspace, publish_directory


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def check_bundle():
    bundled = Path(__file__).with_name("check_bundle")
    return bundled if bundled.is_dir() else Path(__file__).resolve().parents[2] / "tests/engine"


def read_checks(path, count):
    result = json.loads(path.read_text(encoding="utf-8"))
    if (not isinstance(result, dict) or result.get("parity_cases") != count
            or type(result.get("checks")) is not int or result["checks"] != count + 21
            or not isinstance(result.get("failures"), list)):
        raise ValueError("Missing or malformed target validation receipt")
    return result


def run_sample(source, output, workspace, godot, cxx, export_web=False):
    source = Path(source).resolve(strict=True)
    original_output = Path(output)
    if os.path.lexists(original_output):
        raise ValueError("Output already exists; choose a fresh directory")
    output = original_output.resolve()
    workspace = Path(workspace).resolve()
    godot, cxx = Path(godot).resolve(strict=True), Path(cxx).resolve(strict=True)
    if not godot.is_file() or not cxx.is_file():
        raise ValueError("Compiler and Godot must be executable files")
    profile = validation_path("profiles/cocos2dx_2048")
    configured_inputs = Path(os.environ["ANYTHING_TO_GODOT_VALIDATION_ROOT"]).resolve()
    product = Path(__file__).resolve().parents[2]
    protected = (source, configured_inputs, product, godot, cxx)
    for path in protected:
        if output.is_relative_to(path) or path.is_relative_to(output):
            raise ValueError("Output overlaps protected input")
    if output.is_relative_to(workspace) or workspace.is_relative_to(output):
        raise ValueError("Output and workspace must not overlap")
    report = {"schema_version": 1, "status": "running", "sample": "cocos2dx-2048",
              "method": "prepared agent-authored adaptation with automated validation; no C++ translation",
              "stages": [], "web": "not_requested", "visual_equivalence": "not_verified",
              "native_cocos_execution": "not_run", "source": str(source),
              "compiler": {"path": str(cxx), "sha256": digest(cxx)},
              "godot": {"path": str(godot), "sha256": digest(godot)}}
    report["tool_sha256"] = {"sample_pipeline.py": digest(Path(__file__)),
                            **{name: digest(check_bundle() / name) for name in
                               ("validate_2048.gd", "cocos2dx_2048_checks.gd")}}
    report["tool_sha256"].update({name: digest(Path(__file__).parent / "helpers" / name)
                                  for name in ("cocos2048_reference.py", "cocos2048_cases.py")})
    with validation_workspace(workspace, protected=(*protected, output)) as work:
        # All result receipts are fresh scratch files; older logs never count as evidence.
        report_path = workspace / "run-report.json"
        if report_path.is_symlink() or report_path.resolve() != report_path:
            raise ValueError("Run report redirects outside the workspace")
        logs = workspace / "logs"
        if logs.exists():
            if logs.is_symlink() or logs.resolve() != workspace / "logs":
                raise ValueError("Log directory redirects outside the workspace")
            shutil.rmtree(logs)
        logs.mkdir()

        def save():
            report_path.write_text(json.dumps(report, indent=2), encoding="utf-8")

        def execute(name, arguments, *, allow_failure=False):
            stage = {"name": name, "status": "running"}
            report["stages"].append(stage)
            save()
            try:
                result = subprocess.run(list(map(str, arguments)), cwd=work,
                                        capture_output=True, timeout=180)
            except subprocess.TimeoutExpired as error:
                (logs / (name + ".log")).write_bytes((error.stdout or b"") + (error.stderr or b""))
                raise
            raw = result.stdout + result.stderr
            (logs / (name + ".log")).write_bytes(raw)
            stage["exit_code"] = result.returncode
            errors = any(marker in raw for marker in (b"SCRIPT ERROR:", b"ERROR:", b"Parse Error:"))
            if errors or (result.returncode and not allow_failure):
                stage["status"] = "failed"
                raise RuntimeError(f"Stage {name} failed; see {logs / (name + '.log')}")
            stage["status"] = "completed"
            return result

        save()
        try:
            bundle = work / "bundle"
            bundle.mkdir()
            report["stages"].append({"name": "prepare", "status": "running"})
            migration = migrate_sample(source, bundle / "project")
            report["migration"] = migration
            report["profile_sha256"] = {name: digest(profile / name) for name in
                                        ("source.json", "project.godot", "Main.tscn", "game.gd", "board.gd")}
            report["stages"][-1]["status"] = "completed"
            tool_license = Path(__file__).resolve().parents[2] / "LICENSE"
            if not tool_license.is_file():
                from .skill_installation import bundle_directory
                tool_license = bundle_directory() / "LICENSE.txt"
            shutil.copyfile(tool_license, bundle / "project/ANYTHING_TO_GODOT_LICENSE.txt")
            if export_web:
                font_inputs = {"web-font.ttf": 32 * 1024 * 1024, "WEB_FONT_LICENSE.txt": 1024 * 1024}
                font_directory = bundle / "project/migration_font"
                font_directory.mkdir()
                for name, limit in font_inputs.items():
                    path = profile / name
                    if not path.is_file() or path.is_symlink() or not path.resolve().is_relative_to(profile):
                        raise ValueError(f"Web export requires an external profile {name}; see docs/sample-pipeline.md")
                    with path.open("rb") as stream:
                        data = stream.read(limit + 1)
                    if not data or len(data) > limit:
                        raise ValueError(f"Invalid or oversized Web font input: {name}")
                    (font_directory / name).write_bytes(data)
                    report["profile_sha256"][name] = hashlib.sha256(data).hexdigest()
                report["font"] = "Licensed Web font; native project keeps its original fallback; glyph coverage/source typography need separate checks"
            checks = bundle / "checks"
            checks.mkdir()
            shutil.copyfile(tool_license, checks / "ANYTHING_TO_GODOT_LICENSE.txt")
            reference = write_reference(source, checks / "reference.cpp")
            native = work / ("reference.exe" if os.name == "nt" else "reference")
            compiler = ([cxx, "/EHsc", "/std:c++17", reference, "/Fe:" + str(native), "/Fo:" + str(work / "reference.obj")]
                        if cxx.name.lower() in {"cl", "cl.exe"}
                        else [cxx, "-std=c++17", str(reference), "-o", native])
            execute("compile-original-logic", compiler)
            report["stages"].append({"name": "original-cases", "status": "running"})
            cases = write_cases([str(native)], checks / "cases.json")
            report["reference"] = {"cases": len(cases), "sha256": digest(checks / "cases.json"),
                                   "scope": "Original movement/predicate bodies with a non-rendering Card shim"}
            report["stages"][-1]["status"] = "completed"
            version = execute("godot-version", [godot, "--version"]).stdout.decode("utf-8", errors="replace").strip()
            if not version.startswith("4.6.3."):
                raise ValueError("This sample pipeline requires the validated Godot 4.6.3 baseline")
            report["godot"]["version"] = version
            target = work / "checked-project"
            shutil.copytree(bundle / "project", target)
            for name in ("validate_2048.gd", "cocos2dx_2048_checks.gd"):
                shutil.copyfile(check_bundle() / name, target / name)
            execute("import", [godot, "--headless", "--editor", "--path", target, "--import", "--quit"])
            command = [godot, "--headless", "--path", target, "--script", "res://validate_2048.gd", "--", "--cases"]
            execute("compare", [*command, checks / "cases.json"])
            result = read_checks(checks / "godot-validation.json", len(cases))
            if result["failures"]:
                raise ValueError("Target validation reported failures")
            report["validation"] = result
            negative = work / "negative"
            negative.mkdir()
            shutil.copyfile(checks / "cases.json", negative / "cases.json")
            board = target / "board.gd"
            code = board.read_text(encoding="utf-8")
            if code.count("score += value") != 1:
                raise ValueError("Score control no longer matches the prepared profile")
            board.write_text(code.replace("score += value", "score += value + 1"), encoding="utf-8")
            control = execute("negative-score", [*command, negative / "cases.json"], allow_failure=True)
            rejected = read_checks(negative / "godot-validation.json", len(cases))
            if control.returncode != 1 or not rejected["failures"]:
                raise ValueError("Incorrect score control was not rejected")
            shutil.copyfile(negative / "godot-validation.json", checks / "negative-score.json")
            report["negative_control"] = "wrong score rejected"
            if export_web:
                export_project = work / "export-project"
                shutil.copytree(bundle / "project", export_project)
                (export_project / "export_presets.cfg").write_text('''[preset.0]
name="Web"
platform="Web"
runnable=true
export_filter="all_resources"
include_filter=""
exclude_filter=""
[preset.0.options]
variant/extensions_support=false
variant/thread_support=false
vram_texture_compression/for_desktop=true
vram_texture_compression/for_mobile=false
html/canvas_resize_policy=2
''', encoding="utf-8")
                execute("export-import", [godot, "--headless", "--editor", "--path", export_project, "--import", "--quit"])
                # ThemeDB initializes before a cold import can load FontFile resources.
                cfg = export_project / "project.godot"
                text = cfg.read_text(encoding="utf-8")
                if "[gui]" in text:
                    raise ValueError("Prepared font override no longer matches the profile")
                cfg.write_text(text + '\n[gui]\ntheme/custom_font="res://migration_font/web-font.ttf"\n', encoding="utf-8")
                web = bundle / "web"
                web.mkdir()
                execute("export-web", [godot, "--headless", "--path", export_project, "--export-release", "Web", web / "index.html"])
                for name in ("index.html", "index.js", "index.wasm", "index.pck"):
                    if not (web / name).is_file() or not (web / name).stat().st_size:
                        raise ValueError(f"Web export is missing {name}")
                notices = web / "licenses"
                notices.mkdir()
                shutil.copyfile(bundle / "project/SOURCE_LICENSE.txt", notices / "SOURCE_LICENSE.txt")
                shutil.copyfile(tool_license, notices / "ANYTHING_TO_GODOT_LICENSE.txt")
                shutil.copyfile(bundle / "project/migration_font/WEB_FONT_LICENSE.txt", notices / "WEB_FONT_LICENSE.txt")
                shutil.copyfile(checks / "godot-notices.json", notices / "GODOT_NOTICES.json")
                report["web"] = "exported; browser input/rendering not checked by this command"
            # Recheck the pinned inputs after external processes, before publication.
            for relative, expected in migration["source"]["source_sha256"].items():
                if digest(source / relative) != expected:
                    raise ValueError(f"Source changed during validation: {relative}")
            for relative, expected in report["profile_sha256"].items():
                if digest(profile / relative) != expected:
                    raise ValueError(f"Profile changed during validation: {relative}")
            report["status"] = "passed"
            report["project_sha256"] = {p.relative_to(bundle / "project").as_posix(): digest(p)
                                        for p in (bundle / "project").rglob("*") if p.is_file()}
            shutil.copytree(logs, bundle / "checks/logs")
            save()
            (bundle / "run-report.json").write_text(json.dumps(report, indent=2), encoding="utf-8")
            output.parent.mkdir(parents=True, exist_ok=True)
            publish_directory(bundle, output)
        except Exception as error:
            report["status"] = "failed"
            report["error"] = str(error)
            for stage in report["stages"]:
                if stage["status"] == "running":
                    stage["status"] = "failed"
            save()
            raise
    return report
