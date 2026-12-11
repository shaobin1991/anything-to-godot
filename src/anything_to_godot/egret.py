"""Offline Egret 5 resource inspection and editable image assets; no TS execution."""

import json
import os
from pathlib import Path
import re
import shutil
import struct
import tempfile

from .creator_inspection import FILE_LIMIT, JSON_LIMIT, read_json
from .project_paths import reject_link, isolated_paths, local_file, fingerprint


def collect(source: Path) -> dict:
    metadata = local_file(source, "egretProperties.json")
    props, digest = read_json(metadata)
    version = props.get("egret_version") if isinstance(props, dict) else None
    if not isinstance(version, str) or not re.fullmatch(r"5\.\d+\.\d+", version):
        raise ValueError("A declared Egret 5.x egret_version is required")
    manifest_path = local_file(source, "resource/default.res.json")
    manifest, manifest_digest = read_json(manifest_path)
    if not isinstance(manifest, dict):
        raise ValueError("Resource manifest must be an object")
    hashes = {"egretProperties.json": digest, "resource/default.res.json": manifest_digest}
    resources, groups, scripts, diagnostics = [], [], [], []
    entries = manifest.get("resources", [])
    if not isinstance(entries, list) or len(entries) > FILE_LIMIT:
        raise ValueError("Invalid or excessive resource list")
    keys = set()
    for entry in entries:
        if not isinstance(entry, dict) or not all(isinstance(entry.get(k), str) and entry[k] for k in ("name", "type", "url")):
            raise ValueError("Resource needs nonempty name, type and url strings")
        if entry["name"] in keys:
            raise ValueError("Duplicate resource name: " + entry["name"])
        keys.add(entry["name"])
        path = local_file(source / "resource", entry["url"])
        exists = path.is_file()
        record = dict(entry, path=path.relative_to(source).as_posix(), exists=exists)
        if exists:
            hashes[record["path"]] = fingerprint(path)
        else:
            diagnostics.append({"code": "missing_resource", "resource": entry["name"], "path": record["path"]})
        resources.append(record)
    aliases = {key for item in resources if isinstance(item.get("subkeys"), str)
               for key in item["subkeys"].split(",") if key}
    raw_groups = manifest.get("groups", [])
    if not isinstance(raw_groups, list):
        raise ValueError("Groups must be a list")
    group_names = set()
    for entry in raw_groups:
        if not isinstance(entry, dict) or not isinstance(entry.get("name"), str) or not isinstance(entry.get("keys"), str):
            raise ValueError("Group needs name and comma-separated keys")
        if entry["name"] in group_names:
            raise ValueError("Duplicate group name")
        group_names.add(entry["name"])
        members = [k.strip() for k in entry["keys"].split(",") if k.strip()]
        missing = sorted(set(members) - keys - aliases)
        groups.append({"name": entry["name"], "keys": members, "unresolved": missing})
        if missing:
            diagnostics.append({"code": "unresolved_group", "group": entry["name"], "keys": missing})
    src = source / "src"
    if src.exists():
        reject_link(src)
        count = 0
        for folder, dirs, files in os.walk(src, followlinks=False):
            dirs.sort()
            for name in dirs + sorted(files):
                reject_link(Path(folder) / name)
                count += 1
                if count > FILE_LIMIT:
                    raise ValueError("Source inventory exceeds file limit")
            for name in sorted(files):
                path = Path(folder) / name
                if path.suffix not in {".ts", ".js", ".exml"}:
                    continue
                if path.stat().st_size > JSON_LIMIT:
                    raise ValueError("Source document exceeds size limit")
                text = path.read_text(encoding="utf-8-sig")
                relative = path.relative_to(source).as_posix()
                hashes[relative] = fingerprint(path)
                hints = []
                pattern = r"\b(?:RES\.(?:getRes|loadGroup|loadConfig)|egret\.(?:startTick|setInterval|setTimeout)|addEventListener|Tween\.get)\s*\("
                for match in re.finditer(pattern, text):
                    hints.append({"line": text.count("\n", 0, match.start()) + 1, "symbol": match.group().split("(")[0].strip()})
                scripts.append({"path": relative, "classes": re.findall(r"\bclass\s+(\w+)(?:\s+extends\s+([\w.]+))?", text), "hints": hints})
    entry_attributes = {}
    index = source / "index.html"
    if index.is_file():
        reject_link(index)
        if index.stat().st_size > JSON_LIMIT:
            raise ValueError("index.html exceeds size limit")
        hashes["index.html"] = fingerprint(index)
        text = index.read_text(encoding="utf-8-sig")
        for key in ["entry-class", "frame-rate", "scale-mode", "content-width", "content-height", "orientation"]:
            values = re.findall(r"data-" + key + r'''\s*=\s*["']([^"']*)["']''', text)
            entry_attributes[key] = values
    return {"schema_version": 1, "engine": "egret", "source_version": version,
            "status": "inspected", "conversion_available": False,
            "entry_attributes": entry_attributes, "modules": props.get("modules", []),
            "resources": resources, "groups": groups, "scripts": scripts,
            "diagnostics": diagnostics, "source_hashes": hashes,
            "limits": ["Egret 5.x conventional resource/default.res.json layout only",
                       "Textual hints may include comments or inactive code; no AST or TypeScript execution",
                       "No EXML expansion, dynamic RES key resolution, gameplay or engine execution"]}


def save_json(path: Path, value) -> None:
    path.write_text(json.dumps(value, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")


def inspect_project(source: Path, output: Path) -> dict:
    source, output = isolated_paths(source, output)
    report = collect(source)
    output.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(prefix=".egret-", dir=output.parent) as temporary:
        staged = Path(temporary) / "inspection"
        staged.mkdir()
        save_json(staged / "inspection-report.json", report)
        staged.rename(output)
    return report


def png_size(path: Path):
    with path.open("rb") as stream:
        header = stream.read(24)
    if len(header) != 24 or header[:8] != b"\x89PNG\r\n\x1a\n" or header[12:16] != b"IHDR":
        raise ValueError("Sheet requires a PNG atlas with an IHDR header")
    size = struct.unpack(">II", header[16:24])
    if not all(0 < v <= 32768 for v in size):
        raise ValueError("Invalid atlas dimensions")
    return size


def image_size(path: Path):
    if path.suffix.lower() == ".png":
        return png_size(path)
    # Read JPEG frame dimensions without requiring an optional image decoder.
    with path.open("rb") as stream:
        if stream.read(2) != b"\xff\xd8":
            raise ValueError("Expected a PNG or JPEG image header")
        while stream.tell() < JSON_LIMIT:
            if stream.read(1) != b"\xff":
                break
            marker = stream.read(1)
            while marker == b"\xff":
                marker = stream.read(1)
            if not marker or marker[0] in {0, 0xD9, 0xDA}:
                break
            if marker[0] == 0x01 or 0xD0 <= marker[0] <= 0xD8:
                continue
            raw_length = stream.read(2)
            if len(raw_length) != 2:
                break
            length = int.from_bytes(raw_length, "big")
            if length < 2:
                break
            data = stream.read(length - 2)
            if len(data) != length - 2:
                break
            if marker[0] in {0xC0, 0xC1, 0xC2, 0xC3, 0xC5, 0xC6, 0xC7, 0xC9, 0xCA, 0xCB, 0xCD, 0xCE, 0xCF}:
                if len(data) < 6:
                    break
                height, width = struct.unpack(">HH", data[1:5])
                if 0 < width <= 32768 and 0 < height <= 32768:
                    return width, height
                break
    raise ValueError("Missing or invalid JPEG frame dimensions")


def convert_assets(source: Path, output: Path) -> dict:
    source, output = isolated_paths(source, output)
    inspection = collect(source)
    report = {"schema_version": 1, "engine": "egret", "source_version": inspection["source_version"],
              "status": "assets_converted", "behavior_verified": False, "visual_verified": False,
              "mapping": [], "unconverted": [], "source_hashes": inspection["source_hashes"],
              "limits": ["Static PNG/JPEG images and unrotated PNG-backed sheet frames only",
                         "No EXML, nine-slice layout, animation, bitmap fonts, sound or gameplay conversion",
                         "Image headers are not a full decoder check; Godot import and rendering need independent checks"]}
    output.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(prefix=".egret-assets-", dir=output.parent) as temporary:
        staged = Path(temporary) / "assets"
        staged.mkdir()
        (staged / "textures").mkdir()
        (staged / "sprites").mkdir()
        copied = {}

        def copy_image(path: Path) -> str:
            if path not in copied:
                if path.suffix.lower() not in {".png", ".jpg", ".jpeg"}:
                    raise ValueError("Only PNG/JPEG images are supported")
                relative = f"textures/{len(copied):05d}{path.suffix.lower()}"
                report["source_hashes"][path.relative_to(source).as_posix()] = fingerprint(path)
                shutil.copyfile(path, staged / relative)
                copied[path] = relative
            return copied[path]

        def sprite(key: str, image: str, frame=None):
            if len(report["mapping"]) >= FILE_LIMIT:
                raise ValueError("Too many image/frame assets")
            relative = f"sprites/{len(report['mapping']):05d}.tscn"
            scene = '[gd_scene load_steps=%d format=3]\n\n' % (3 if frame else 2)
            scene += f'[ext_resource type="Texture2D" path="res://{image}" id="1"]\n\n'
            if frame:
                x, y, w, h, ox, oy, sw, sh = frame
                scene += '[sub_resource type="AtlasTexture" id="Atlas"]\natlas = ExtResource("1")\nfilter_clip = true\n'
                scene += f'region = Rect2({x}, {y}, {w}, {h})\nmargin = Rect2({ox}, {oy}, {sw-w}, {sh-h})\n\n'
            scene += '[node name="Sprite" type="Sprite2D"]\ncentered = false\ntexture = '
            scene += 'SubResource("Atlas")\n' if frame else 'ExtResource("1")\n'
            (staged / relative).write_text(scene, encoding="utf-8")
            report["mapping"].append({"key": key, "scene": relative, "texture": image, "frame": frame})

        for resource in inspection["resources"]:
            name, kind = resource["name"], resource["type"]
            if not resource["exists"] or kind not in {"image", "sheet"}:
                report["unconverted"].append({"key": name, "reason": "missing_resource" if not resource["exists"] else "unsupported_type", "type": kind})
                continue
            path = source / resource["path"]
            if kind == "image":
                if path.suffix.lower() not in {".png", ".jpg", ".jpeg"}:
                    report["unconverted"].append({"key": name, "reason": "unsupported_image_format"})
                    continue
                sprite(name, copy_image(path))
                if "scale9grid" in resource or "scale9Grid" in resource:
                    report["unconverted"].append({"key": name, "reason": "nine_slice_not_converted"})
                continue
            sheet, _ = read_json(path)
            if not isinstance(sheet, dict) or not isinstance(sheet.get("frames"), dict):
                raise ValueError("Sheet needs file and frames")
            atlas = local_file(path.parent, sheet.get("file"))
            aw, ah = png_size(atlas)
            image = copy_image(atlas)
            if any(key in resource or key in sheet for key in ("scale9grid", "scale9Grid")):
                report["unconverted"].append({"key": name, "reason": "nine_slice_not_converted"})
            for key, frame in sheet["frames"].items():
                if len(report["mapping"]) >= FILE_LIMIT:
                    raise ValueError("Too many image/frame assets")
                if not isinstance(frame, dict):
                    raise ValueError("Sheet frame must be an object")
                if frame.get("rotated"):
                    report["unconverted"].append({"key": name + "." + key, "reason": "rotated_frame"})
                    continue
                values = [frame.get(k, 0) for k in ("x", "y", "w", "h", "offX", "offY")]
                if any(type(v) is not int for v in values):
                    raise ValueError("Sheet geometry must use integer pixels")
                x, y, w, h, ox, oy = values
                values += [frame.get("sourceW", ox + w), frame.get("sourceH", oy + h)]
                if any(type(v) is not int for v in values):
                    raise ValueError("Sheet geometry must use integer pixels")
                sw, sh = values[-2:]
                if min(x, y, ox, oy) < 0 or min(w, h) <= 0 or x+w > aw or y+h > ah or sw < ox+w or sh < oy+h:
                    raise ValueError("Invalid or out-of-atlas frame geometry")
                sprite(name + "." + key, image, values)
                if any(k in frame for k in ("scale9grid", "scale9Grid")):
                    report["unconverted"].append({"key": name + "." + key, "reason": "nine_slice_not_converted"})
        (staged / "project.godot").write_text('config_version=5\n[application]\nconfig/name="Egret image assets"\n[rendering]\nrenderer/rendering_method="gl_compatibility"\n', encoding="utf-8")
        save_json(staged / "asset-report.json", report)
        save_json(staged / "inspection-report.json", inspection)
        for name in ("LICENSE", "LICENSE.txt", "LICENSE.md"):
            notice = source / name
            if notice.is_file():
                reject_link(notice)
                if notice.stat().st_size > JSON_LIMIT:
                    raise ValueError("Source notice exceeds size limit")
                shutil.copyfile(notice, staged / ("SOURCE_" + name))
        tool_notice = Path(__file__).resolve().parents[2] / "LICENSE"
        if not tool_notice.is_file():
            from .skill_installation import bundle_directory
            tool_notice = bundle_directory() / "LICENSE.txt"
        shutil.copyfile(tool_notice, staged / "ANYTHING_TO_GODOT_LICENSE.txt")
        staged.rename(output)
    return report
