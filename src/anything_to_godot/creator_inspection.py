"""Read-only inventory of versioned Creator assets and serialized references."""

from collections import Counter
import hashlib
import json
import os
from pathlib import Path
import re
import tempfile

JSON_LIMIT = 8 * 1024 * 1024
FILE_LIMIT = 20000
DOCUMENT_SUFFIXES = {".scene", ".prefab", ".mtl", ".pmtl", ".anim"}
BASE64 = "ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789+/"


def reject_constant(value: str):
    raise ValueError(f"Non-JSON number: {value}")


def expand_uuid(value: str) -> str:
    base, separator, suffix = value.partition("@")
    prefix = 2 if len(base) == 22 else 5 if len(base) == 23 else 0
    if not prefix or not re.fullmatch(r"[0-9a-fA-F]+", base[:prefix]):
        return value
    encoded = base[prefix:]
    if len(encoded) % 2 or any(char not in BASE64 for char in encoded):
        return value
    hex_value = base[:prefix].lower()
    for index in range(0, len(encoded), 2):
        number = BASE64.index(encoded[index]) * 64 + BASE64.index(encoded[index + 1])
        hex_value += f"{number:03x}"
    if len(hex_value) != 32:
        return value
    return "-".join([hex_value[:8], hex_value[8:12], hex_value[12:16], hex_value[16:20], hex_value[20:]]) + separator + suffix


def read_json(path: Path):
    with path.open("rb") as file:
        raw = file.read(JSON_LIMIT + 1)
    if len(raw) > JSON_LIMIT:
        raise ValueError(f"JSON input exceeds {JSON_LIMIT} bytes: {path.name}")
    try:
        data = json.loads(raw.decode("utf-8-sig"), parse_constant=reject_constant)
    except RecursionError as error:
        raise ValueError(f"JSON nesting is too deep: {path.name}") from error
    return data, hashlib.sha256(raw).hexdigest()


def inspect_project(source: Path, output: Path) -> dict:
    source = source.resolve(strict=True)
    if not source.is_dir():
        raise ValueError("Source must be a Creator project directory.")
    if output.exists() or output.is_symlink():
        raise ValueError("Output already exists; choose a fresh directory.")
    output = output.resolve()
    if source == output or source.is_relative_to(output) or output.is_relative_to(source):
        raise ValueError("Source and output must not contain each other.")
    metadata_name = "package.json" if (source / "package.json").exists() else "project.json"
    package, package_hash = read_json(source / metadata_name)
    if metadata_name == "package.json" and isinstance(package, dict) and "creator" not in package and (source / "project.json").exists():
        metadata_name = "project.json"
        package, package_hash = read_json(source / metadata_name)
    if not isinstance(package, dict):
        raise ValueError("Expected Creator project metadata object.")
    if metadata_name == "package.json":
        creator = package.get("creator")
        version = creator.get("version", "") if isinstance(creator, dict) else ""
        if not isinstance(version, str) or not re.fullmatch(r"3\.\d+\.\d+(?:[-+].*)?", version):
            raise ValueError("Inspection requires a declared Creator 3.x package version.")
    else:
        version = package.get("version", "")
        if package.get("engine") != "cocos-creator-js" or not isinstance(version, str) or not re.fullmatch(r"2\.4\.\d+(?:[-+].*)?", version):
            raise ValueError("Legacy inspection requires Creator 2.4.x project.json metadata.")
    document_suffixes = DOCUMENT_SUFFIXES | ({".fire"} if metadata_name == "project.json" else set())
    assets_root = source / "assets"
    if not assets_root.is_dir() or not assets_root.resolve().is_relative_to(source):
        raise ValueError("Project assets directory is missing or escapes the project.")
    paths = []
    for current, directories, filenames in os.walk(assets_root, followlinks=False):
        for name in directories + filenames:
            path = Path(current) / name
            if path.is_symlink() or not path.resolve().is_relative_to(source):
                raise ValueError(f"Asset path escapes or links outside the project: {path.name}")
        directories.sort()
        for name in sorted(filenames):
            paths.append(Path(current) / name)
            if len(paths) > FILE_LIMIT:
                raise ValueError(f"Asset inventory exceeds {FILE_LIMIT} files.")
    assets = {}
    hashes = {metadata_name: package_hash}

    def index_meta(meta: dict, relative: str, trail: str = "", depth: int = 0) -> None:
        if depth > 64:
            raise ValueError(f"Metadata nesting is too deep: {relative}")
        if not isinstance(meta, dict) or not isinstance(meta.get("subMetas", {}), dict):
            raise ValueError(f"Invalid metadata object: {relative}")
        uuid = meta.get("uuid")
        if uuid:
            if not isinstance(uuid, str):
                raise ValueError(f"Invalid UUID: {relative}")
            uuid = expand_uuid(uuid)
            entry = {"path": relative[:-5], "importer": meta.get("importer"), "subasset": trail,
                     "name": meta.get("name", meta.get("displayName", "")), "user_data": meta.get("userData", {})}
            if uuid in assets:
                raise ValueError(f"Duplicate UUID: {uuid}")
            assets[uuid] = entry
        for key, child in meta.get("subMetas", {}).items():
            index_meta(child, relative, trail + "/" + key, depth + 1)

    for path in paths:
        if path.suffix == ".meta":
            data, digest = read_json(path)
            relative = path.relative_to(source).as_posix()
            hashes[relative] = digest
            index_meta(data, relative)
    documents = {}
    counts = Counter()
    references = set()
    scripts = {}

    def scan(value, size: int, relative: str, depth: int = 0) -> None:
        if depth > 64:
            raise ValueError(f"Serialized nesting is too deep: {relative}")
        if isinstance(value, dict):
            if "__id__" in value:
                index = value["__id__"]
                if type(index) is not int or not 0 <= index < size:
                    raise ValueError(f"Invalid local object reference in {relative}: {index}")
            if "__uuid__" in value:
                if not isinstance(value["__uuid__"], str):
                    raise ValueError(f"Invalid asset reference in {relative}")
                references.add(expand_uuid(value["__uuid__"]))
            for child in value.values():
                scan(child, size, relative, depth + 1)
        elif isinstance(value, list):
            for child in value:
                scan(child, size, relative, depth + 1)

    for path in paths:
        if path.suffix not in document_suffixes:
            continue
        relative = path.relative_to(source).as_posix()
        data, digest = read_json(path)
        objects = data if isinstance(data, list) else [data]
        if not all(isinstance(item, dict) for item in objects) or (path.suffix in {".scene", ".prefab", ".fire"} and not isinstance(data, list)):
            raise ValueError(f"Expected serialized objects: {relative}")
        scan(data, len(objects), relative)
        for item in objects:
            kind = item.get("__type__")
            if kind is not None and not isinstance(kind, str):
                raise ValueError(f"Invalid serialized type in {relative}")
            if kind:
                counts[kind] += 1
                resolved = expand_uuid(kind)
                if resolved in assets and assets[resolved]["path"].endswith((".ts", ".js")):
                    scripts[kind] = assets[resolved]["path"]
        documents[relative] = data
        hashes[relative] = digest
    report = {"schema_version": 1, "source_engine": "cocos-creator", "source_version": version,
              "method": "read-only JSON inventory; no script execution or conversion", "conversion_available": False,
              "verification": "not_run", "assets": len(assets), "documents": len(documents),
              "serialized_types": dict(sorted(counts.items())), "script_types": scripts,
              "unresolved_asset_references": sorted(references - assets.keys()),
              "source_hashes": hashes,
              "limits": ["Prefab instances and overrides retained, not flattened", "Built-in assets require engine-specific resolution", "Material, animation and particle behavior not converted"]}
    output.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(prefix=".creator-inspection-", dir=output.parent) as temporary:
        staging = Path(temporary) / "inspection"
        staging.mkdir()
        for relative, data in documents.items():
            destination = staging / "documents" / (relative + ".json")
            destination.parent.mkdir(parents=True, exist_ok=True)
            destination.write_text(json.dumps(data, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
        for filename, data in [("assets.json", assets), ("inspection-report.json", report)]:
            (staging / filename).write_text(json.dumps(data, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
        staging.rename(output)
    return report
