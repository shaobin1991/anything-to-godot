"""Deterministic static LayaAir 3.x draft; interactions remain agent work."""
import hashlib
import json
import math
from pathlib import Path
import re
import shutil
import struct
import tempfile

from .laya_inspection import inspect_project, reject_link, JSON_LIMIT
from .project_paths import isolated_paths, local_file

CONTAINERS = {"Scene", "View", "Box", "Sprite"}
VISUALS = {"Image", "Clip", "Button", "ProgressBar", "Label", "Text"}


def draft_project(source: Path, scene: str, output: Path) -> dict:
    source, output = isolated_paths(source, output)
    try:
        selected = local_file(source, scene).resolve(strict=True)
    except ValueError as error:
        raise ValueError("Scene must be a source-contained .ls file") from error
    if not selected.is_relative_to(source) or selected.suffix != ".ls":
        raise ValueError("Scene must be a source-contained .ls file")
    relative = selected.relative_to(source).as_posix()
    output.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(prefix=".laya-draft-", dir=output.parent) as temporary:
        staged = Path(temporary) / "draft"
        staged.mkdir()
        inventory = inspect_project(source, staged / "inspection")
        if relative not in inventory["documents"]:
            raise ValueError("Scene is outside the inspected assets")
        data = json.loads((staged / "inspection/documents" / (relative + ".json")).read_text(encoding="utf-8"))
        if not isinstance(data, dict):
            raise ValueError("Scene must be a serialized object")
        assets = json.loads((staged / "inspection/assets.json").read_text(encoding="utf-8"))
        report = write_static_scene(source, staged, data, assets, inventory, relative)
        staged.rename(output)
    return report


def write_static_scene(source, staged, data, assets, inventory, relative):
    """Emit the shared static scene model; callers retain their real source version."""
    resources, subresources, lines, mapping, diagnostics = [], [], [], {}, []
    textures = {}
    copied_hashes = {}

    def number(node, key, default=0.0):
        value = node.get(key, default)
        if type(value) not in (int, float) or not math.isfinite(value):
            raise ValueError(f"Invalid numeric property {key}")
        return float(value)

    def warn(identifier, code, detail):
        diagnostics.append({"source_id": identifier, "code": code, "detail": detail})

    def texture(reference, identifier):
        if isinstance(reference, dict):
            reference = reference.get("_$uuid")
        if not isinstance(reference, str):
            return None
        uuid = reference.removeprefix("res://").lower()
        asset = assets.get(uuid)
        if not asset:
            warn(identifier, "unresolved-texture", reference)
            return None
        path = source / asset["path"]
        return texture_file(path, identifier)

    def texture_file(path, identifier):
        if not path.is_file() or not path.resolve().is_relative_to(source) or path.suffix.lower() != ".png":
            warn(identifier, "uncovered-texture", path.name)
            return None
        key = path.relative_to(source).as_posix()
        if key in textures:
            return textures[key]
        with path.open("rb") as stream:
            raw = stream.read(JSON_LIMIT + 1)
        if len(raw) > JSON_LIMIT:
            raise ValueError("PNG exceeds input limit")
        if len(raw) < 33 or raw[:8] != b'\x89PNG\r\n\x1a\n' or raw[12:16] != b'IHDR':
            raise ValueError("Invalid PNG header")
        width, height = struct.unpack(">II", raw[16:24])
        if not 0 < width <= 32768 or not 0 < height <= 32768:
            raise ValueError("Invalid PNG dimensions")
        destination = staged / key
        destination.parent.mkdir(parents=True, exist_ok=True)
        destination.write_bytes(raw)
        resource_id = f"texture_{len(resources)}"
        resources.append(f'[ext_resource type="Texture2D" path={json.dumps("res://" + key)} id="{resource_id}"]')
        copied_hashes[key] = hashlib.sha256(raw).hexdigest()
        result = (f'ExtResource("{resource_id}")', width, height, path)
        textures[key] = result
        return result

    def crop(tex, x, y, width, height, atlas_width, atlas_height):
        identifier = f"frame_{len(subresources)}"
        visible_width, visible_height = min(width, atlas_width - x), min(height, atlas_height - y)
        if visible_width <= 0 or visible_height <= 0:
            raise ValueError("Texture frame is outside the atlas")
        padding = f'\nmargin = Rect2(0, 0, {width - visible_width}, {height - visible_height})' if visible_width != width or visible_height != height else ''
        subresources.append(f'[sub_resource type="AtlasTexture" id="{identifier}"]\natlas = {tex}\nregion = Rect2({x}, {y}, {visible_width}, {visible_height})' + padding)
        return f'SubResource("{identifier}")'

    def emit(name, kind, parent, properties):
        header = f'[node name={json.dumps(name)} type="{kind}"'
        if parent is not None:
            header += f' parent={json.dumps(parent or ".")}'
        lines.append(header + "]\n" + "\n".join(properties))

    def walk(node, parent=None, index=0):
        if not isinstance(node, dict):
            raise ValueError("Child node must be an object")
        identifier = str(node.get("_$id", f"anonymous_{len(mapping)}"))
        if identifier in mapping:
            raise ValueError("Duplicate scene node ID")
        kind = node.get("_$type", "Sprite")
        name = re.sub(r'[^\w-]', '_', str(node.get("name", kind))) + f"_{index}"
        path = "" if parent is None else (parent + "/" if parent else "") + name
        width, height = number(node, "width"), number(node, "height")
        if width < 0 or height < 0:
            raise ValueError("Negative node dimensions")
        x, y = number(node, "x"), number(node, "y")
        properties = [f"position = Vector2({x}, {y})", f'rotation = {math.radians(number(node, "rotation"))}',
                      f'scale = Vector2({number(node, "scaleX", 1)}, {number(node, "scaleY", 1)})',
                      f'visible = {str(bool(node.get("visible", True))).lower()}',
                      f'modulate = Color(1, 1, 1, {number(node, "alpha", 1)})']
        emit(name, "Node2D", parent, properties)
        content = (path + "/" if path else "") + "Content"
        content_line = len(lines)
        emit("Content", "Node2D", path, [])
        mapping[identifier] = {"name": node.get("name"), "type": kind, "node_path": path,
                               "content_path": content, "properties": {key: value for key, value in node.items() if key != "_$child"}}
        if kind not in CONTAINERS | VISUALS:
            warn(identifier, "uncovered-node", str(kind))
        if node.get("_$runtime") or node.get("_$comp"):
            warn(identifier, "runtime-not-translated", "Scripts/components/animations retained in source properties")
        if node.get("_$prefab"):
            warn(identifier, "prefab-not-expanded", "Prefab source and overrides require adaptation")
        for key in ("left", "right", "top", "bottom", "centerX", "centerY", "sizeGrid", "scrollRect", "skewX", "skewY", "zOrder", "mask"):
            if key in node:
                warn(identifier, "property-needs-adaptation", key)
        if kind in {"Label", "Text"}:
            emit("Visual", "Label", content, [f'text = {json.dumps(str(node.get("text", "")), ensure_ascii=False)}',
                                                f'theme_override_font_sizes/font_size = {int(number(node, "fontSize", 12))}',
                                                "mouse_filter = 2"])
            warn(identifier, "text-needs-validation", "Font, baseline, color and layout need separate adaptation")
        else:
            resolved = texture(node.get("skin", node.get("texture")), identifier)
            if resolved:
                tex, tw, th, source_texture = resolved
                columns, rows = 1, 1
                frame = 0
                if kind == "Button":
                    rows = int(number(node, "stateNum", 3))
                    warn(identifier, "interaction-not-translated", "Only initial normal button skin drafted")
                elif kind == "Clip":
                    columns, rows = int(number(node, "clipX", 1)), int(number(node, "clipY", 1))
                    frame = int(number(node, "index"))
                if columns < 1 or rows < 1:
                    raise ValueError("Invalid texture frame grid or index")
                fw, fh = tw / columns, th / rows
                if kind == "Clip":
                    if inventory["source_version"] in {"3.1.4", "1.7.19.1beta"}:
                        fw = number(node, "clipWidth") or math.ceil(fw)
                        fh = number(node, "clipHeight") or math.ceil(fh)
                    elif inventory["source_version"] == "3.4.1":
                        if node.get("clipBySize", False):
                            fw = number(node, "clipWidth") or math.floor(fw)
                            fh = number(node, "clipHeight") or math.floor(fh)
                            if fw > 0 and node.get("clipWidth"):
                                columns = max(1, math.floor(tw / fw))
                            if fh > 0 and node.get("clipHeight"):
                                rows = max(1, math.floor(th / fh))
                        else:
                            fw, fh = math.floor(fw), math.floor(fh)
                    elif tw % columns or th % rows or node.get("clipWidth") or node.get("clipHeight") or node.get("clipBySize"):
                        raise ValueError("Clip rounding requires a verified source version (3.1.4 or 3.4.1)")
                if fw <= 0 or fh <= 0 or not 0 <= frame < columns * rows:
                    raise ValueError("Invalid texture frame dimensions or index")
                if columns * rows > 1 or kind == "Clip":
                    tex = crop(tex, frame % columns * fw, frame // columns * fh, fw, fh, tw, th)
                width, height = width or fw, height or fh
                emit("Visual", "Sprite2D", content, ["centered = false", f"texture = {tex}",
                                                      f'scale = Vector2({width / fw}, {height / fh})'])
                if kind == "ProgressBar":
                    bar = texture_file(source_texture.with_stem(source_texture.stem + "$bar"), identifier)
                    warn(identifier, "progress-needs-adaptation", "Only static fill drafted; nine-slice layout not reproduced")
                    if bar:
                        fill = max(0.0, min(1.0, number(node, "value")))
                        emit("Fill", "Sprite2D", content, ["centered = false", f'texture = {bar[0]}',
                                                           f'scale = Vector2({width * fill / bar[1]}, {height / bar[2]})'])
        # Auto-sized skins determine anchor offsets too. Resolving anchors before
        # texture/Clip dimensions would incorrectly use a zero-size canvas.
        px = number(node, "pivotX") if "anchorX" not in node else number(node, "anchorX") * width
        py = number(node, "pivotY") if "anchorY" not in node else number(node, "anchorY") * height
        lines[content_line] += f'position = Vector2({-px}, {-py})'
        mapping[identifier]["resolved_size"] = [width, height]
        mapping[identifier]["resolved_pivot"] = [px, py]
        children = node.get("_$child", [])
        if not isinstance(children, list):
            raise ValueError("Node children must be an array")
        for child_index, child in enumerate(children):
            walk(child, content, child_index)

    walk(data)
    variable_bindings = {}
    for identifier, item in mapping.items():
        if item["properties"].get("_$var") and isinstance(item.get("name"), str):
            variable_bindings.setdefault(item["name"], []).append(identifier)
    for name, identifiers in variable_bindings.items():
        if len(identifiers) > 1:
            warn(identifiers[-1], "duplicate-variable-binding", f"{name}: {identifiers}; verify parser binding order")
    scene_text = f'[gd_scene load_steps={len(resources) + len(subresources) + 1} format=3]\n\n'
    scene_text += "\n\n".join(resources + subresources + lines) + "\n"
    (staged / "Main.tscn").write_text(scene_text, encoding="utf-8")
    settings = inventory["settings"].get("settings/PlayerSettings.json", {}).get("resolution", {})
    width, height = number(settings, "designWidth", 800), number(settings, "designHeight", 600)
    if not 0 < width <= 16384 or not 0 < height <= 16384:
        raise ValueError("Invalid design resolution")
    (staged / "project.godot").write_text(f'''config_version=5
[application]
config/name="LayaAir static draft"
run/main_scene="res://Main.tscn"
[display]
window/size/viewport_width={int(width)}
window/size/viewport_height={int(height)}
window/stretch/mode="canvas_items"
[rendering]
renderer/rendering_method="gl_compatibility"
''', encoding="utf-8")
    report = {"schema_version": 1, "status": "drafted", "engine": "layaair",
              "source_version": inventory["source_version"], "scene": relative, "target_version": inventory.get("target_version", "4.6.3"),
              "method": "deterministic-static-draft", "gameplay_translated": False,
              "runtime_verification": "not_run", "mapping": mapping, "diagnostics": diagnostics,
              "variable_bindings": variable_bindings,
              "source_hashes": {**inventory["source_hashes"], **copied_hashes}}
    (staged / "draft-report.json").write_text(json.dumps(report, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    tool_license = Path(__file__).resolve().parents[2] / "LICENSE"
    if not tool_license.exists():
        from .skill_installation import bundle_directory
        tool_license = bundle_directory() / "LICENSE.txt"
    shutil.copyfile(tool_license, staged / "ANYTHING_TO_GODOT_LICENSE.txt")
    if (source / "LICENSE").is_file():
        reject_link(source / "LICENSE")
        if (source / "LICENSE").stat().st_size > JSON_LIMIT:
            raise ValueError("Unsafe source license")
        shutil.copyfile(source / "LICENSE", staged / "SOURCE_LICENSE.txt")
    return report
