"""Publish repeatable Godot builds outside the editable project."""

import argparse
import hashlib
import json
import os
from pathlib import Path
import re
import subprocess
import sys
import zipfile

from .cleanup_workspace import _inventory, _output_path, _write
from .validation_workspace import publish_directory, _remove_scratch, validation_workspace


RECEIPT = ".atg-export.json"
PLATFORMS = {"windows": ("Windows Desktop", ".exe"), "web": ("Web", ".html"), "android": ("Android", ".apk")}


def _preset_value(fields, key, default=None):
    """Read a single scalar. Godot allows a semicolon comment after the value."""
    if key not in fields:
        return default
    raw = fields[key]
    try:
        value, end = json.JSONDecoder().raw_decode(raw)
    except ValueError as error:
        raise ValueError(f"Invalid preset field: {key}") from error
    trailing = raw[end:].lstrip()
    if trailing and not trailing.startswith(";"):
        raise ValueError(f"Invalid preset field: {key}")
    return value


def _preset_options(project, preset, platform):
    """Validate the selected preset without interpreting unrelated Godot options."""
    sections = {}
    fields = None
    for line in (project / "export_presets.cfg").read_text(encoding="utf-8-sig").splitlines():
        line = line.strip()
        if line.startswith("["):
            fields = None
            header = re.fullmatch(r"\[(preset\.\d+(?:\.options)?)\]\s*(?:;.*)?", line)
            if header:
                key = header.group(1)
                if key in sections:
                    raise ValueError(f"Duplicate preset section: {key}")
                fields = sections[key] = {}
            continue
        key, sep, value = line.partition("=")
        key = key.strip()
        if fields is not None and sep and key in {"name", "platform", "binary_format/embed_pck",
                                                   "binary_format/architecture"}:
            if key in fields:
                raise ValueError(f"Duplicate preset field: {key}")
            fields[key] = value.strip()
    matches = [key for key, data in sections.items()
               if not key.endswith(".options") and _preset_value(data, "name") == preset]
    if len(matches) != 1:
        raise ValueError(f"Expected exactly one export preset named {preset!r}")
    selected = matches[0]
    expected = PLATFORMS[platform][0]
    actual = _preset_value(sections[selected], "platform")
    if actual != expected:
        raise ValueError(f"Preset {preset!r} targets {actual!r}, expected {expected!r}")
    if platform != "windows":
        return {}
    options = sections.get(selected + ".options", {})
    embedded = _preset_value(options, "binary_format/embed_pck", False)
    architecture = _preset_value(options, "binary_format/architecture", "x86_64")
    if type(embedded) is not bool or not isinstance(architecture, str) or not architecture:
        raise ValueError("Invalid Windows packaging options")
    return {"embed_pck": embedded, "architecture": architecture}


def _check_apk(path):
    """Check the container and root manifest, leaving signing and device checks to the caller."""
    try:
        with zipfile.ZipFile(path) as apk:
            if not apk.getinfo("AndroidManifest.xml").file_size:
                raise ValueError("Empty AndroidManifest.xml in APK")
    except (zipfile.BadZipFile, KeyError) as error:
        raise ValueError("Expected an APK with a root AndroidManifest.xml") from error


def _check_output(slot, entry, files, options):
    required = [entry]
    if slot.startswith("windows-") and not options.get("embed_pck"):
        pack = Path(entry).with_suffix(".pck").name
        if not files.get(pack, {}).get("bytes"):
            raise ValueError(f"Missing or empty external PCK: {pack}")
    if slot.startswith("web-"):
        required.extend(["index.js", "index.wasm", "index.pck"])
    for name in required:
        if not files.get(name, {}).get("bytes"):
            raise ValueError(f"Missing or empty export file: {name}")


def verified_build(directory):
    """Validate ownership and every file, including unexpected additions."""
    _output_path(directory)
    if not (directory / RECEIPT).is_file():
        raise ValueError(f"Missing managed export receipt: {directory}")
    snapshot = _inventory(directory)
    record = json.loads((directory / RECEIPT).read_text(encoding="utf-8"))
    marker = snapshot["files"].pop(RECEIPT)
    snapshot["bytes"] -= marker["bytes"]
    if (not isinstance(record, dict) or record.get("format") != "atg-export-v1"
            or record.get("slot") != directory.name or record.get("inventory") != snapshot
            or not isinstance(record.get("entry"), str) or not isinstance(record.get("project_id"), str)
            or record["entry"] not in snapshot["files"]):
        raise ValueError(f"Unmanaged or changed build: {directory}")
    if not isinstance(record.get("options"), dict):
        raise ValueError("Missing export options in receipt")
    _check_output(directory.name, record["entry"], snapshot["files"], record["options"])
    return record


def export(project, workspace, editor, platform, configuration, preset=None, timeout=600):
    project = Path(project).resolve(strict=True)
    editor = Path(editor).resolve(strict=True)
    # The receipt travels with the build. Keep local paths out of distributable files.
    project_id = hashlib.sha256(os.path.normcase(str(project)).encode("utf-8")).hexdigest()
    workspace = _output_path(workspace).resolve()
    if not (project / "project.godot").is_file() or not editor.is_file():
        raise ValueError("Supply a Godot project and editor executable")
    if project.is_relative_to(workspace) or workspace.is_relative_to(project):
        raise ValueError("Use a dedicated workspace separate from the editable project")
    if configuration not in {"debug", "release"} or timeout <= 0:
        raise ValueError("Invalid configuration or timeout")
    default, suffix = PLATFORMS[platform]
    preset = preset or default
    slot = f"{platform}-{configuration}"
    entry = ("index" if platform == "web" else project.name) + suffix
    target = _output_path(workspace / "build" / slot)
    backup = _output_path(target.with_name("." + slot + ".previous"))
    scratch = _output_path(workspace / "scratch" / slot)
    if editor.is_relative_to(target.parent) or editor.is_relative_to(scratch.parent):
        raise ValueError("Keep the editor outside build and scratch")
    with validation_workspace(scratch, protected=[project, editor]) as stage:
        if backup.exists():
            raise ValueError(f"Review interrupted publication before continuing: {backup}")
        old = verified_build(target) if target.exists() else None
        if old and (old["project_id"] != project_id or old["entry"] != entry):
            raise ValueError("Build belongs to a different project")
        if old and old.get("preset") != preset:
            raise ValueError("Different export preset. Use a separate workspace.")
        options = _preset_options(project, preset, platform)
        if old and old["options"].get("architecture") != options.get("architecture"):
            raise ValueError("Different Windows architecture. Use a separate workspace.")
        command = [str(editor), "--headless", "--path", str(project),
                   "--export-" + configuration, preset, str(stage / entry)]
        run = subprocess.run(command, timeout=timeout, stdout=subprocess.PIPE, stderr=subprocess.STDOUT)
        log = run.stdout.decode("utf-8", errors="replace")
        error = re.search(r"ERROR:|Parse Error", log)
        if run.returncode or error:
            # Android packaging can emit thousands of progress lines after an error.
            detail = log[-3000:]
            if error and error.start() < len(log) - 3000:
                detail = log[error.start():error.start() + 2000] + "\n...\n" + log[-1000:]
            raise ValueError(f"Godot export failed ({run.returncode})\n{detail}")
        inventory = _inventory(stage)
        _check_output(slot, entry, inventory["files"], options)
        if platform == "android":
            _check_apk(stage / entry)
        record = {"format": "atg-export-v1", "slot": slot, "project_id": project_id,
                  "entry": entry, "preset": preset, "options": options, "inventory": inventory}
        _write(stage / RECEIPT, record)
        _output_path(target)
        target.parent.mkdir(parents=True, exist_ok=True)
        if old:
            if verified_build(target) != old:
                raise ValueError("Previous build changed during export")
            publish_directory(target, backup)
        try:
            # Large freshly exported players can be open briefly for Windows scanning.
            publish_directory(stage, target, attempts=24)
        except OSError:
            if old:
                publish_directory(backup, target)
            raise
        result = {"entry": str(target / entry), "bytes": inventory["bytes"],
                  "replaced_bytes": old["inventory"]["bytes"] if old else 0}
        if old:
            try:
                _remove_scratch(backup)
            except OSError as error:
                # Publication succeeded. A partially removed backup cannot safely be restored.
                result["cleanup_warning"] = f"Review remaining backup at {backup} before exporting again. {error}"
    return result


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ("project", "workspace", "editor"):
        parser.add_argument("--" + name, required=True, type=Path)
    parser.add_argument("--platform", choices=PLATFORMS, required=True)
    mode = parser.add_mutually_exclusive_group(required=True)
    for name in ("debug", "release"):
        mode.add_argument("--" + name, dest="configuration", action="store_const", const=name)
    parser.add_argument("--preset")
    parser.add_argument("--timeout", type=int, default=600)
    result = export(**vars(parser.parse_args(argv)))
    if "cleanup_warning" in result:
        print(f"Published {result['entry']}. {result['cleanup_warning']}", file=sys.stderr)
    print(json.dumps(result, indent=2))
