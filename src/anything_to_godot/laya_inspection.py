"""Offline LayaAir 3.x inventory; serialized evidence, not gameplay conversion."""
from collections import Counter
import hashlib
import json
import os
from pathlib import Path
import re
import tempfile

from .creator_inspection import read_json, JSON_LIMIT, FILE_LIMIT
from .project_paths import reject_link

DOCUMENTS = {".ls", ".lh", ".lprefab"}
UUID = re.compile(r"[0-9a-fA-F]{8}(?:-[0-9a-fA-F]{4}){3}-[0-9a-fA-F]{12}")


def inspect_project(source: Path, output: Path) -> dict:
    source = source.resolve(strict=True)
    if not source.is_dir():
        raise ValueError("Source must be a LayaAir project directory")
    if output.exists() or output.is_symlink():
        raise ValueError("Output already exists; choose a fresh directory")
    output = output.resolve()
    if source == output or source.is_relative_to(output) or output.is_relative_to(source):
        raise ValueError("Source and output must not contain each other")
    metadata = list(source.glob("*.laya"))
    if len(metadata) != 1:
        raise ValueError("Expected exactly one root *.laya metadata file")
    reject_link(metadata[0])
    data, digest = read_json(metadata[0])
    version = data.get("version") if isinstance(data, dict) else None
    if not isinstance(version, str) or not re.fullmatch(r"3\.\d+\.\d+(?:[-+].*)?", version):
        raise ValueError("Inspection requires a declared LayaAir 3.x version")
    if not (source / "assets").is_dir():
        raise ValueError("Project assets directory is missing")
    paths = []
    for folder in ("assets", "src", "settings"):
        root = source / folder
        if not root.exists():
            continue
        reject_link(root)
        for current, directories, files in os.walk(root, followlinks=False):
            directories.sort()
            for name in directories + sorted(files):
                path = Path(current) / name
                reject_link(path)
                if path.is_file():
                    paths.append(path)
                    if len(paths) > FILE_LIMIT:
                        raise ValueError(f"Inventory exceeds {FILE_LIMIT} files")
    hashes = {metadata[0].name: digest}
    assets, documents, scripts, settings = {}, {}, {}, {}
    references = set()
    scene_candidates = []
    types = Counter()

    def scan(value, depth=0):
        if depth > 64:
            raise ValueError("Serialized nesting exceeds 64")
        if isinstance(value, dict):
            kind = value.get("_$type")
            if isinstance(kind, str):
                types[kind] += 1
                if UUID.fullmatch(kind):
                    references.add(kind.lower())
            raw_uuid = value.get("_$uuid")
            if isinstance(raw_uuid, str) and UUID.fullmatch(raw_uuid):
                references.add(raw_uuid.lower())
            for child in value.values():
                scan(child, depth + 1)
        elif isinstance(value, list):
            for child in value:
                scan(child, depth + 1)
        elif isinstance(value, str) and value.startswith("res://"):
            identifier = value[6:]
            if UUID.fullmatch(identifier):
                references.add(identifier.lower())

    for path in sorted(paths):
        relative = path.relative_to(source).as_posix()
        if path.suffix == ".meta" or path.suffix in DOCUMENTS or path.parent == source / "settings":
            parsed, digest = read_json(path)
            scan(parsed)
            hashes[relative] = digest
            if path.suffix == ".meta":
                if not isinstance(parsed, dict):
                    raise ValueError(f"Expected metadata object: {relative}")
                identifier = parsed.get("uuid")
                if identifier is not None:
                    if not isinstance(identifier, str) or not UUID.fullmatch(identifier):
                        raise ValueError(f"Invalid metadata UUID: {relative}")
                    identifier = identifier.lower()
                    if identifier in assets:
                        raise ValueError(f"Duplicate UUID: {identifier}")
                    assets[identifier] = {"path": relative[:-5], "metadata": relative,
                                          "file_exists": path.with_suffix("").is_file()}
            elif path.suffix in DOCUMENTS:
                documents[relative] = parsed
            else:
                settings[relative] = parsed
        elif path.suffix in {".ts", ".js"}:
            with path.open("rb") as stream:
                raw = stream.read(JSON_LIMIT + 1)
            if len(raw) > JSON_LIMIT:
                raise ValueError(f"Script input exceeds {JSON_LIMIT} bytes: {relative}")
            text = raw.decode("utf-8-sig")
            scripts[relative] = {"lines": len(text.splitlines()),
                                 "textual_laya_symbols": sorted(set(re.findall(r"\bLaya\.([A-Za-z_$][\w$]*)", text)))}
            for match in re.finditer(r'''\bLaya\.Scene\.open\(\s*(["'])([^"']+\.ls)\1''', text):
                literal = match[2]
                asset_path = "assets/" + literal
                scene_candidates.append({"script": relative, "line": text[:match.start()].count("\n") + 1,
                                         "literal": literal, "asset_path": asset_path})
            hashes[relative] = hashlib.sha256(raw).hexdigest()
    build = settings.get("settings/BuildSettings.json", {})
    listed_paths = set()
    if isinstance(build, dict):
        scene_values = [build.get("startupScene")]
        if isinstance(build.get("includedScenes"), list):
            scene_values.extend(build["includedScenes"])
        for value in scene_values:
            if isinstance(value, str) and value.startswith("res://"):
                entry = assets.get(value[6:].lower())
                if entry:
                    listed_paths.add(entry["path"])
    report = {"schema_version": 1, "engine": "layaair", "source_version": version,
              "status": "inspected", "conversion_available": False,
              "metadata": metadata[0].name, "settings": settings, "documents": sorted(documents),
              "serialized_types": dict(sorted(types.items())), "scripts": scripts,
              "script_types": {key: value["path"] for key, value in assets.items()
                               if Path(value["path"]).suffix in {".ts", ".js"}},
              "resource_references": sorted(references),
              "unresolved_references": sorted(references - assets.keys()),
              "scene_open_candidates": scene_candidates,
              "unlisted_scene_candidates": sorted({c["asset_path"] for c in scene_candidates
                                                     if c["asset_path"] in documents and c["asset_path"] not in listed_paths}),
              "source_hashes": hashes,
              "limits": ["Raw serialized properties and overrides retained; no prefab expansion",
                         "Unresolved UUIDs may refer to engine built-ins or dependencies",
                         "Script symbols are textual hints, not a parsed call graph",
                         "Scene.open literal candidates are textual hints; dynamic expressions/aliases are not resolved",
                         "No scene generation, asset import or gameplay translation"]}
    output.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(prefix=".laya-inspection-", dir=output.parent) as temporary:
        staged = Path(temporary) / "inspection"
        staged.mkdir()
        for relative, document in documents.items():
            destination = staged / "documents" / (relative + ".json")
            destination.parent.mkdir(parents=True, exist_ok=True)
            destination.write_text(json.dumps(document, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
        for name, content in (("inspection-report.json", report), ("assets.json", assets)):
            (staged / name).write_text(json.dumps(content, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
        staged.rename(output)
    return report
