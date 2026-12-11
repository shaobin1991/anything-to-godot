"""Import source assets with explicitly supplied external Godot tools."""

import argparse
import hashlib
import json
import os
import re
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
from urllib.parse import unquote, urlsplit

from validation_workspace import validation_workspace, publish_directory
from engine_tools import acquire, default_cache
from anything_to_godot.helpers.godot_cli import require_godot_options

ROOT = Path(__file__).resolve().parents[1]
BACKENDS = {
    "unity-unidot": (".", "unidot_importer", "package_import_dialog.gd", "LICENSE.txt"),
    "unreal-layout": ("addons/unreal_importer", "unreal_importer", "import_unreal_layout.gd", "LICENSE"),
}


def fatal_importer_errors(stdout, stderr):
    """Keep known editor shutdown leaks visible without accepting other engine errors."""
    shutdown = [r"ERROR: \d+ RID allocations of type '.+' were leaked at exit\.",
                r"ERROR: \d+ resources still in use at exit \(run with --verbose for details\)\.",
                r"ERROR: Pages in use exist at exit in PagedAllocator: .+"]
    errors = []
    for line in (stdout + b"\n" + stderr).decode("utf-8", errors="replace").splitlines():
        line = re.sub(r"\x1b\[[0-9;]*m", "", line).strip()
        if line.startswith(("ERROR:", "SCRIPT ERROR:")) or "Parse Error:" in line:
            if not any(re.fullmatch(pattern, line) for pattern in shutdown):
                errors.append(line)
    return errors


def patch_unidot_camera(addon):
    path = addon / "object_adapter.gd"
    text = path.read_text(encoding="utf-8")
    old = 'outdict["size"] = min(0.000011, uprops.get("orthographic size"))'
    new = 'outdict["size"] = max(0.000011, 2.0 * float(uprops.get("orthographic size")))'
    if text.count(old) != 1:
        raise ValueError("Unsupported Unidot camera adapter revision; inspect before updating the compatibility patch")
    path.write_text(text.replace(old, new), encoding="utf-8")
    return {"rule": "unity.unidot.camera-size", "file": "object_adapter.gd",
            "patched_sha256": hashlib.sha256(path.read_bytes()).hexdigest()}


def patch_unidot_nested_sequences(addon):
    path = addon / "yaml_parser.gd"
    text = path.read_text(encoding="utf-8")
    anchor = '\n\t\tif line_plain.begins_with("- ") and obj_key_match != null:\n'
    if text.count(anchor) != 1 or 'while line_plain.begins_with("- - "):' in text:
        raise ValueError("Unsupported Unidot nested-sequence parser revision")
    insertion = '''
		# Expand compact nested sequence entries before parsing their first value.
		while line_plain.begins_with("- - "):
			var nested: Array = []
			current_obj_tree.back().push_back(nested)
			current_indent_tree.push_back(indentation_level)
			current_obj_tree.push_back(nested)
			new_indentation_level += 2
			indentation_level = new_indentation_level
			line_plain = line_plain.substr(2)
			obj_key_match = arr_obj_key_regex.search(line_plain)
			if obj_key_match != null:
				this_key = obj_key_match.get_string(1)
				prev_key_simple = this_key
'''
    path.write_text(text.replace(anchor, insertion + anchor), encoding="utf-8")
    return {"rule": "unity.unidot.nested-sequence", "file": "yaml_parser.gd",
            "patched_sha256": hashlib.sha256(path.read_bytes()).hexdigest()}


def inventory(root):
    result = {}
    for path in sorted(root.rglob("*")):
        if path.is_symlink() or not path.resolve().is_relative_to(root):
            raise ValueError(f"Redirected input is not allowed: {path}")
        if path.is_file():
            result[path.relative_to(root).as_posix()] = hashlib.sha256(path.read_bytes()).hexdigest()
    return result


def patch_unreal_scene_owners(addon):
    path = addon / "import_unreal_layout.gd"
    original = path.read_bytes()
    text = original.decode("utf-8").replace("\r\n", "\n")
    old = ('func _set_owner_recursive(node: Node, owner: Node) -> void:\n'
           '\t"""Recursively sets the owner on all descendants so they persist in the saved scene."""\n'
           '\t# If this node is a scene instance, we do not traverse into its children!\n'
           '\t# Godot will serialize it as an instance of the sub-scene.\n'
           '\tif node != owner and node.scene_file_path != "":\n'
           '\t\treturn\n')
    if text.count(old) != 1:
        raise ValueError("Unsupported Unreal scene-owner helper revision; inspect before updating the compatibility patch")
    new = old.replace('\t\treturn\n', '\t\towner.set_editable_instance(node, true)\n\t\treturn\n')
    path.write_text(text.replace(old, new), encoding="utf-8", newline="\n")
    return {"rule": "unreal.layout.scene-instance-overrides", "file": path.name,
            "source_sha256": hashlib.sha256(original).hexdigest(),
            "patched_sha256": hashlib.sha256(path.read_bytes()).hexdigest()}


def validate_source(backend, source):
    if backend == "unity-unidot":
        if not list(source.rglob("*.unity")) and not list(source.rglob("*.prefab")):
            raise ValueError("Unity input must contain serialized .unity or .prefab assets")
        return
    data = json.loads((source / "layout.json").read_text(encoding="utf-8"))
    if not isinstance(data, dict) or data.get("format_version") != 2:
        raise ValueError("Unreal layout requires format_version 2")
    # This adapter is intentionally narrower than the upstream interactive importer.
    supported = {"format_version", "level_name", "unreal_project_dir", "total_actors",
                 "total_mesh_instances", "meshes", "actors", "lights"}
    for key, value in data.items():
        if key not in supported and not (value is None or value is False or value == [] or value == {}):
            raise ValueError(f"Uncovered Unreal layout section: {key}")
    for path in source.rglob("*.gltf"):
        gltf = json.loads(path.read_text(encoding="utf-8"))
        for resource in gltf.get("buffers", []) + gltf.get("images", []):
            uri = resource.get("uri", "")
            parsed = urlsplit(uri)
            if parsed.scheme == "data":
                continue
            target = (path.parent / unquote(uri)).resolve()
            if parsed.scheme or parsed.netloc or not target.is_relative_to(source) or not target.is_file():
                raise ValueError(f"External or missing glTF dependency: {uri}")


def prepare(backend, source, tool, godot, output, workspace, timeout=600):
    source, tool, godot, output, workspace = [Path(p).absolute() for p in (source, tool, godot, output, workspace)]
    if output.exists() or output.is_symlink():
        raise ValueError("Output already exists; editable targets are never overwritten")
    source, tool, godot, output, workspace = [p.resolve() for p in (source, tool, godot, output, workspace)]
    for protected in (source, tool, ROOT, workspace):
        if output.is_relative_to(protected) or protected.is_relative_to(output):
            raise ValueError("Output overlaps source, dependency, product or scratch")
    if not source.is_dir() or not tool.is_dir() or not godot.is_file():
        raise ValueError("Supply existing source/tool directories and Godot executable")
    if godot.name.endswith("_console.exe"):
        godot = godot.with_name(godot.name.replace("_console.exe", ".exe"))
        if not godot.is_file():
            raise ValueError("Supply the Godot engine executable, not a console launcher")
    subdir, addon, entry, license_name = BACKENDS[backend]
    dependency = tool / subdir
    if not (dependency / entry).is_file() or not (tool / license_name).is_file():
        raise ValueError("External tool entrypoint or license is missing")
    before = inventory(source)
    validate_source(backend, source)
    require_godot_options(godot, {"--headless", "--editor", "--import"})
    dependency_hashes = inventory(dependency)
    report = {"schema_version": 1, "backend": backend, "status": "not_run", "behavior_verified": False,
              "source_sha256": before, "dependency_sha256": dependency_hashes,
              "dependency_license_sha256": hashlib.sha256((tool / license_name).read_bytes()).hexdigest()}
    report["unconverted_scripts"] = [p for p in before if p.endswith(".cs")]
    report["implementation_sha256"] = {path.name: hashlib.sha256(path.read_bytes()).hexdigest()
                                       for path in [Path(__file__), Path(__file__).with_suffix(".gd"), ROOT / "scripts/validation_workspace.py",
                                                    ROOT / "scripts/engine_tools.py", ROOT / "scripts/engine_tools.json",
                                                    ROOT / "src/anything_to_godot/helpers/godot_cli.py"]}
    provenance = tool / ".x2g-origin.json"
    if provenance.is_file():
        report["recorded_dependency_origin"] = json.loads(provenance.read_text(encoding="utf-8"))
    with validation_workspace(workspace, (source, tool, ROOT, output)) as work:
        (workspace / "report.json").write_text(json.dumps(report, indent=2), encoding="utf-8")
        for name in ["asset-import-result.json", "ue2g_import_report.txt"]:
            (workspace / name).unlink(missing_ok=True)
        project = work / "project"
        addons = project / "addons"
        addons.mkdir(parents=True)
        shutil.copytree(dependency, addons / addon, ignore=shutil.ignore_patterns(".git", "test", "origin.json"))
        if backend == "unity-unidot":
            report["patches"] = [patch_unidot_camera(addons / addon), patch_unidot_nested_sequences(addons / addon)]
        else:
            report["patches"] = [patch_unreal_scene_owners(addons / addon)]
        shutil.copyfile(tool / license_name, project / "EXTERNAL_TOOL_LICENSE.txt")
        shutil.copyfile(ROOT / "LICENSE", project / "ANYTHING_TO_GODOT_LICENSE.txt")
        (project / "EXTERNAL_TOOL_NOTICE.txt").write_text(
            "External asset backend: " + backend + "\n"
            "Original tool license: EXTERNAL_TOOL_LICENSE.txt\n"
            "Dependency hashes, recorded origin and staging modifications: asset-import-report.json\n"
            "The anything-to-godot MIT license does not relicense source projects, assets or external editors.\n",
            encoding="utf-8")
        if backend == "unreal-layout":
            for path in source.rglob("*"):
                relative = path.relative_to(source)
                if path.is_file() and (relative.parts[0] in {"models", "textures"} or len(relative.parts) == 1):
                    if path.suffix.lower() not in {".json", ".gltf", ".glb", ".bin", ".png", ".jpg", ".jpeg", ".exr", ".tga"}:
                        continue
                    destination = project / "source" / relative
                    destination.parent.mkdir(parents=True, exist_ok=True)
                    shutil.copyfile(path, destination)
        probe = addons / "x2g_asset_import"
        probe.mkdir()
        shutil.copyfile(Path(__file__).with_suffix(".gd"), probe / "import.gd")
        (probe / "plugin.cfg").write_text('[plugin]\nname="External asset import"\ndescription=""\nauthor="anything-to-godot"\nversion="1"\nscript="import.gd"\n', encoding="utf-8")
        config = project / "project.godot"
        config.write_text('config_version=5\n[rendering]\nrenderer/rendering_method="gl_compatibility"\n', encoding="utf-8")
        env = os.environ.copy()
        env["X2G_ASSET_BACKEND"] = backend
        env["X2G_ASSET_SOURCE"] = str(source)
        commands = [[str(godot), "--headless", "--editor", "--path", str(project), "--import"],
                    [str(godot), "--headless", "--editor", "--path", str(project)]]
        try:
            for index, command in enumerate(commands):
                if index:
                    with config.open("a", encoding="utf-8") as stream:
                        stream.write('[editor_plugins]\nenabled=PackedStringArray("res://addons/x2g_asset_import/plugin.cfg")\n')
                result = subprocess.run(command, env=env, capture_output=True, timeout=timeout)
                (workspace / f"stage-{index}.stdout.log").write_bytes(result.stdout)
                (workspace / f"stage-{index}.stderr.log").write_bytes(result.stderr)
                for name in ["asset-import-result.json", "ue2g_import_report.txt"]:
                    if (project / name).is_file():
                        shutil.copyfile(project / name, workspace / name)
                if result.returncode:
                    raise RuntimeError(f"Godot stage {index} failed; see workspace logs")
                if fatal_importer_errors(result.stdout, result.stderr):
                    raise RuntimeError("External importer reported engine/script errors; see workspace logs")
            receipt = json.loads((project / "asset-import-result.json").read_text(encoding="utf-8"))
            if receipt.get("completed") is not True:
                raise RuntimeError("No successful fresh asset-import receipt")
            if inventory(source) != before:
                raise RuntimeError("Source changed during import")
            scenes = [p.relative_to(project).as_posix() for p in project.rglob("*.tscn") if "addons" not in p.relative_to(project).parts]
            if not scenes:
                raise RuntimeError("Import completed without a scene")
            report.update(status="asset_imported", scenes=scenes, engine=receipt["engine"],
                          importer_diagnostics=receipt.get("diagnostics", []),
                          diagnostics_present=any((workspace / f"stage-{i}.stderr.log").stat().st_size for i in range(2)))
            # The automation plugin is not part of the editable target or normal startup.
            config.write_text('config_version=5\n[rendering]\nrenderer/rendering_method="gl_compatibility"\n', encoding="utf-8")
            (project / "asset-import-report.json").write_text(json.dumps(report, indent=2), encoding="utf-8")
            output.parent.mkdir(parents=True, exist_ok=True)
            with tempfile.TemporaryDirectory(prefix=".x2g-publish-", dir=output.parent) as temporary:
                staged = Path(temporary) / "project"
                shutil.copytree(project, staged, ignore=shutil.ignore_patterns(".godot", "x2g_asset_import"))
                publish_directory(staged, output)
        except Exception as error:
            report.update(status="failed", error=str(error))
            raise
        finally:
            (workspace / "report.json").write_text(json.dumps(report, indent=2), encoding="utf-8")
    return report


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--backend", required=True, choices=BACKENDS)
    for key in ["source", "godot", "output", "workspace"]:
        parser.add_argument("--" + key, required=True, type=Path)
    parser.add_argument("--tool-root", type=Path, help="Use an existing external tool; never download when supplied")
    parser.add_argument("--cache", type=Path, default=default_cache(), help="Managed external dependency cache")
    parser.add_argument("--offline", action="store_true", help="Require an existing verified cache entry")
    args = parser.parse_args()
    try:
        if args.output.exists() or args.output.is_symlink():
            raise ValueError("Output already exists; editable targets are never overwritten")
        if not args.source.is_dir():
            raise ValueError("Source directory does not exist")
        validate_source(args.backend, args.source.resolve())
        tool = args.tool_root if args.tool_root is not None else acquire(args.backend, args.cache, args.offline)
        result = prepare(args.backend, args.source, tool, args.godot, args.output, args.workspace)
    except (OSError, ValueError, RuntimeError, subprocess.TimeoutExpired) as error:
        print(json.dumps({"status": "failed", "error": str(error)}), file=sys.stderr)
        return 1
    print(json.dumps(result))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
