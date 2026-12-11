"""Inspect selected Unreal maps in a disposable project using the native Python API."""

import argparse
import hashlib
import json
import os
from pathlib import Path
import shutil
import subprocess

from .validation_workspace import publish_directory, validation_workspace

from . import PRODUCT_ROOT


COPIED = ("Content", "Config", "Plugins", "Source", "Binaries")


def inventory(project):
    root = project.parent
    files = [project]
    for name in COPIED:
        base = root / name
        if base.is_symlink() or base.resolve() != base.absolute():
            raise ValueError(f"Redirected project directory: {base}")
        for path in base.rglob("*"):
            if path.is_symlink() or path.resolve() != path.absolute():
                raise ValueError(f"Redirected project entry: {path}")
            if path.is_file():
                files.append(path)
    return {p.relative_to(root).as_posix(): hashlib.sha256(p.read_bytes()).hexdigest() for p in sorted(files)}


def inspect(project, unreal_editor, maps, output, workspace):
    project, unreal_editor, output, workspace = [Path(p).resolve() for p in (project, unreal_editor, output, workspace)]
    source, product = project.parent, PRODUCT_ROOT
    if project.suffix != ".uproject" or not project.is_file():
        raise ValueError("Supply a saved .uproject file.")
    if not unreal_editor.is_file():
        raise ValueError("Supply an installed UnrealEditor-Cmd executable.")
    for protected in (source, product, workspace):
        if output.is_relative_to(protected) or protected.is_relative_to(output):
            raise ValueError("Output overlaps source, product or workspace.")
    if output.exists():
        raise FileExistsError(output)
    if not maps:
        raise ValueError("Select at least one /Game map.")
    for asset in maps:
        parts = asset.split("/")
        if not asset.startswith("/Game/") or any(p in {"", ".", ".."} for p in parts[1:]) or any(c in asset for c in "\\:."):
            raise ValueError(f"Select a /Game/Map package without extension: {asset}")
        if not (source / "Content" / (asset[len("/Game/"):] + ".umap")).is_file():
            raise ValueError(f"Missing saved map: {asset}")
    before = inventory(project)
    with validation_workspace(workspace, protected=(source, product, output)) as work:
        copy = work / "project"
        copy.mkdir()
        for name in COPIED:
            if (source / name).is_dir():
                shutil.copytree(source / name, copy / name)
        settings = json.loads(project.read_text(encoding="utf-8-sig"))
        plugins = settings.setdefault("Plugins", [])
        for name in ("PythonScriptPlugin", "EditorScriptingUtilities"):
            plugin = next((p for p in plugins if p["Name"] == name), None)
            if plugin is None:
                plugins.append({"Name": name, "Enabled": True})
            else:
                plugin["Enabled"] = True
        target_project = copy / project.name
        target_project.write_text(json.dumps(settings, indent=2), encoding="utf-8")
        exporter = work / "export_unreal_context.py"
        shutil.copyfile(Path(__file__).with_name(exporter.name), exporter)
        staged = work / "result"
        staged.mkdir()
        request = work / "request.json"
        request.write_text(json.dumps({"maps": maps, "output": str(staged / "unreal-context.json")}), encoding="utf-8")
        env = dict(os.environ, X2G_CONTEXT_REQUEST=str(request), X2G_DISPOSABLE_PROJECT="1")
        process = subprocess.run([str(unreal_editor), str(target_project), "-run=pythonscript", f"-script={exporter}",
            "-unattended", "-nullrhi", "-nosound", "-nosplash", f"-abslog={workspace / 'unreal-context.log'}"],
            env=env, timeout=900, check=False, stdout=subprocess.DEVNULL, stderr=subprocess.STDOUT)
        if inventory(project) != before:
            raise RuntimeError("Source changed during inspection; result not published.")
        receipt = staged / "unreal-context.json"
        if process.returncode != 0 or not receipt.is_file():
            raise RuntimeError(f"Unreal context export failed ({process.returncode}); see workspace/unreal-context.log.")
        report = json.loads(receipt.read_text(encoding="utf-8"))
        if report.get("schema_version") != 1 or [m["asset"] for m in report["maps"]] != maps or report.get("behavior_verified") is not False:
            raise RuntimeError("Unexpected Unreal context receipt.")
        report["native_sources"] = [p for p in before if Path(p).suffix.lower() in {".cpp", ".h", ".hpp", ".c", ".cs"}]
        receipt.write_text(json.dumps(report, indent=2), encoding="utf-8")
        (staged / "source-inventory.json").write_text(json.dumps(before, indent=2), encoding="utf-8")
        output.parent.mkdir(parents=True, exist_ok=True)
        publish_directory(staged, output)
    return report


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--project", required=True)
    parser.add_argument("--unreal", required=True)
    parser.add_argument("--map", action="append", required=True, dest="maps")
    parser.add_argument("--output", required=True)
    parser.add_argument("--workspace", required=True)
    args = parser.parse_args(argv)
    report = inspect(args.project, args.unreal, args.maps, args.output, args.workspace)
    print(json.dumps({"output": args.output, "maps": len(report["maps"]), "behavior_verified": False}))


if __name__ == "__main__":
    main()
