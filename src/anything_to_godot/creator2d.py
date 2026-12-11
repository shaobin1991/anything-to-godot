"""Bounded static Creator 2.4 scene drafting. JavaScript is retained as metadata only."""

import hashlib
import json
import math
from pathlib import Path
import shutil
import tempfile

from .creator_inspection import inspect_project, read_json, expand_uuid


def quoted(value):
    return json.dumps(str(value), ensure_ascii=False)


def number(value):
    if type(value) not in (int, float) or not math.isfinite(value):
        raise ValueError("Scene transforms and sizes must contain finite numbers.")
    return format(value, ".12g")


def vec(x, y):
    return f"Vector2({number(x)}, {number(y)})"


class SceneDraft:
    def __init__(self, source, objects, assets, relative):
        self.source, self.objects, self.assets, self.relative = source, objects, assets, relative
        self.external, self.subresources, self.nodes, self.mapping, self.diagnostics = {}, [], [], {}, []
        self.frame_cache = {}

    def diagnostic(self, index, reason):
        self.diagnostics.append({"object": index, "reason": reason})

    def frame(self, reference, index):
        uuid = expand_uuid(reference.get("__uuid__", ""))
        if uuid in self.frame_cache:
            return self.frame_cache[uuid]
        asset = self.assets.get(uuid)
        if not asset:
            self.diagnostic(index, f"Unresolved sprite texture: {uuid}")
            return None
        metadata, _ = read_json(self.source / (asset["path"] + ".meta"))
        frame = metadata
        for key in asset["subasset"].strip("/").split("/"):
            if key:
                frame = frame["subMetas"][key]
        path = asset["path"]
        if path.lower().endswith(".plist"):
            texture = self.assets.get(frame.get("rawTextureUuid", metadata.get("rawTextureUuid", "")))
            path = texture["path"] if texture else ""
        if not path.lower().endswith((".png", ".jpg", ".jpeg")):
            self.diagnostic(index, f"Unresolved sprite texture: {uuid}")
            return None
        resource = self.external.setdefault(path, f"texture_{len(self.external)}")
        width, height = frame.get("width", metadata.get("width", 0)), frame.get("height", metadata.get("height", 0))
        if width <= 0 or height <= 0:
            self.diagnostic(index, f"Sprite frame has no positive dimensions: {uuid}")
            return None
        sid = f"frame_{len(self.frame_cache)}"
        region_w, region_h = (height, width) if frame.get("rotated") else (width, height)
        self.subresources.extend([f'[sub_resource type="AtlasTexture" id="{sid}"]',
                                  f'atlas = ExtResource("{resource}")',
                                  f'region = Rect2({number(frame.get("trimX", 0))}, {number(frame.get("trimY", 0))}, {number(region_w)}, {number(region_h)})',
                                  'filter_clip = true', ""])
        result = (sid, frame, width, height)
        self.frame_cache[uuid] = result
        return result

    def node_header(self, name, kind, parent):
        self.nodes.append(f'[node name={quoted(name)} type="{kind}" parent={quoted(parent)}]')

    def render_component(self, index, component, parent, node):
        kind = component.get("__type__", "")
        size, anchor = node.get("_contentSize", {}), node.get("_anchorPoint", {})
        w, h = size.get("width", 0), size.get("height", 0)
        ax, ay = anchor.get("x", 0.5), anchor.get("y", 0.5)
        left, top = -ax * w, -(1 - ay) * h
        enabled = component.get("_enabled", True)
        def control(name, cls):
            self.node_header(name, cls, parent)
            self.nodes.extend([f'offset_left = {number(left)}', f'offset_top = {number(top)}',
                               f'offset_right = {number(left + w)}', f'offset_bottom = {number(top + h)}',
                               f'visible = {str(bool(enabled)).lower()}'])
        if kind == "cc.Sprite" and not component.get("_spriteFrame"):
            self.diagnostic(index, "Sprite has no serialized frame; runtime assignment requires review")
        elif kind == "cc.Sprite" and component.get("_spriteFrame"):
            prepared = node.get("_draft_frames", {})
            result = prepared[index] if index in prepared else self.frame(component["_spriteFrame"], index)
            if not result:
                return
            sid, frame, fw, fh = result
            mode = component.get("_type", 0)
            if mode == 1:
                if frame.get("rotated"):
                    self.diagnostic(index, "Rotated sliced sprite requires adaptation")
                    return
                control(f"Sprite_{index}", "NinePatchRect")
                self.nodes.extend(["mouse_filter = 2", f'texture = SubResource("{sid}")'])
                for side in ["left", "top", "right", "bottom"]:
                    self.nodes.append(f'patch_margin_{side} = {int(frame.get("border" + side.title(), 0))}')
            else:
                if mode != 0:
                    self.diagnostic(index, f"Sprite fill/tile mode {mode} rendered as a static region")
                if component.get("_isTrimmedMode", True):
                    sx, sy = w / fw, h / fh
                    cx, cy = left + w / 2, top + h / 2
                else:
                    raw_w, raw_h = frame.get("rawWidth", fw), frame.get("rawHeight", fh)
                    sx, sy = w / raw_w if raw_w else 1, h / raw_h if raw_h else 1
                    cx = left + (raw_w / 2 + frame.get("offsetX", 0)) * sx
                    cy = top + (raw_h / 2 - frame.get("offsetY", 0)) * sy
                self.node_header(f"Sprite_{index}", "Sprite2D", parent)
                self.nodes.extend([f'visible = {str(bool(enabled)).lower()}', f'texture = SubResource("{sid}")',
                                   f'position = {vec(cx, cy)}'])
                if frame.get("rotated"):
                    self.nodes.extend([f'rotation = {number(-math.pi / 2)}', f'scale = {vec(sy, sx)}'])
                else:
                    self.nodes.append(f'scale = {vec(sx, sy)}')
        elif kind in {"cc.Label", "cc.RichText"}:
            control(f"Label_{index}", "Label")
            self.nodes.extend(["mouse_filter = 2", f'text = {quoted(component.get("_string", component.get("_N$string", "")))}',
                               f'theme_override_font_sizes/font_size = {int(component.get("_fontSize", 20))}',
                               f'horizontal_alignment = {int(component.get("_N$horizontalAlign", 0))}',
                               f'vertical_alignment = {int(component.get("_N$verticalAlign", 0))}'])
            overflow = int(component.get("_N$overflow", component.get("_overflow", 0)))
            if component.get("_enableWrapText", True) and overflow != 0:
                self.nodes.append("autowrap_mode = 3")
            if overflow == 2:
                self.diagnostic(index, "Shrink-to-fit text requires explicit font sizing adaptation")
            elif overflow == 0:
                self.diagnostic(index, "Content-sized text requires runtime sizing after text changes")
            elif overflow == 3:
                self.diagnostic(index, "Resize-height text requires runtime sizing and parent layout adaptation")
            if kind == "cc.RichText" or component.get("_N$file"):
                self.diagnostic(index, "Rich/custom-font text requires explicit layout and font adaptation")
        elif kind == "cc.Button":
            control(f"Button_{index}", "Button")
            self.nodes.extend(["flat = true", "focus_mode = 0", f'disabled = {str(not component.get("_N$interactable", True)).lower()}',
                               f'metadata/source_component = {index}'])
            self.diagnostic(index, "Button hit rectangle drafted; source callbacks retained, not executed")
        elif kind not in {"cc.Canvas", "cc.Sprite", "cc.PrefabInfo"}:
            self.diagnostic(index, f"Component not executed: {kind}")
            if kind and not kind.startswith("cc."):
                unassigned = sorted(key for key, value in component.items()
                                    if value is None and not key.startswith("_") and key != "node")
                if unassigned:
                    self.diagnostics.append({
                        "object": index,
                        "reason": "Unassigned custom-component properties; optionality and runtime use are unknown",
                        "properties": unassigned,
                    })
            return
        self.nodes.append("")

    def build(self):
        canvases = [o for o in self.objects if o.get("__type__") == "cc.Canvas"]
        resolution = canvases[0].get("_designResolution", {}) if canvases else {}
        width, height = resolution.get("width", 720), resolution.get("height", 1280)
        # Scene origin conversion belongs to the viewport, not reusable prefab instances.
        self.nodes = ['[node name="ImportedScene" type="Node2D"]', f'position = {vec(0, height if self.relative.endswith(".fire") else 0)}', ""]
        roots = [(i, o) for i, o in enumerate(self.objects) if o.get("__type__") == "cc.Node" and
                 (not o.get("_parent") or self.objects[o["_parent"]["__id__"]].get("__type__") != "cc.Node")]
        visited = set()

        def walk(index, parent):
            if index in visited:
                raise ValueError(f"Repeated or cyclic node hierarchy in {self.relative}: {index}")
            visited.add(index)
            item = self.objects[index]
            if item.get("__type__") != "cc.Node":
                raise ValueError("Hierarchy child must reference a cc.Node.")
            name = f"Node_{index}"
            path = name if parent == "." else parent + "/" + name
            self.mapping[str(index)] = {"path": path, "source_name": item.get("_name", ""), "source_id": item.get("_id")}
            trs = item.get("_trs", {}).get("array", [0, 0, 0, 0, 0, 0, 1, 1, 1, 1])
            if not isinstance(trs, list) or len(trs) != 10:
                raise ValueError("Expected a ten-element Creator 2.4 node transform.")
            for value in trs:
                number(value)
            if any(abs(trs[i]) > 0.000001 for i in [2, 3, 4]) or item.get("_skewX") or item.get("_skewY"):
                self.diagnostic(index, "Non-planar or skew transform requires adaptation")
            self.node_header(name, "Node2D", parent)
            color = item.get("_color", {})
            self.nodes.extend([f'position = {vec(trs[0], -trs[1])}', f'rotation = {number(-2 * math.atan2(trs[5], trs[6]))}',
                               f'scale = {vec(trs[7], trs[8])}', f'visible = {str(bool(item.get("_active", True))).lower()}',
                               'modulate = Color(' + ', '.join(number(color.get(c, 255) / 255) for c in ['r', 'g', 'b']) + f', {number(item.get("_opacity", 255) / 255)})',
                               f'metadata/source_index = {index}', f'metadata/source_name = {quoted(item.get("_name", ""))}', ""])
            rendered_item = dict(item)
            rendered_item["_draft_frames"] = {}
            for ref in item.get("_components", []):
                component = self.objects[ref["__id__"]]
                mode = component.get("_sizeMode", 1)
                if component.get("__type__") == "cc.Sprite" and component.get("_spriteFrame") and mode in (1, 2):
                    result = self.frame(component["_spriteFrame"], ref["__id__"])
                    rendered_item["_draft_frames"][ref["__id__"]] = result
                    if result:
                        _, frame, fw, fh = result
                        rendered_item["_contentSize"] = {"width": frame.get("rawWidth", fw) if mode == 2 else fw,
                                                         "height": frame.get("rawHeight", fh) if mode == 2 else fh}
            for ref in item.get("_components", []):
                self.render_component(ref["__id__"], self.objects[ref["__id__"]], path, rendered_item)
            for child in item.get("_children", []):
                walk(child["__id__"], path)

        for index, _ in roots:
            walk(index, ".")
        node_count = sum(o.get("__type__") == "cc.Node" for o in self.objects)
        if len(visited) != node_count:
            raise ValueError(f"Unreachable or cyclic nodes in {self.relative}")
        header = ['[gd_scene format=3]', ""]
        for path, resource in self.external.items():
            header.extend([f'[ext_resource type="Texture2D" path={quoted("res://" + path)} id="{resource}"]', ""])
        return "\n".join(header + self.subresources + self.nodes), (width, height)


def sprite_manifest(source, assets):
    """Index runtime-addressable frames without guessing which scripts use them."""
    draft = SceneDraft(source, [], assets, "")
    frames, aliases, unresolved = {}, {}, {}
    for uuid, asset in sorted(assets.items()):
        if asset.get("importer") != "sprite-frame":
            continue
        start = len(draft.diagnostics)
        result = draft.frame({"__uuid__": uuid}, -1)
        if result is None:
            unresolved[uuid] = [item["reason"] for item in draft.diagnostics[start:]]
            continue
        _, frame, _, _ = result
        metadata, _ = read_json(source / (asset["path"] + ".meta"))
        texture = asset["path"]
        if texture.lower().endswith(".plist"):
            texture = assets[frame.get("rawTextureUuid", metadata.get("rawTextureUuid", ""))]["path"]
        name = asset.get("subasset", "").rsplit("/", 1)[-1] or Path(asset["path"]).name
        geometry = {key: frame[key] for key in ["trimX", "trimY", "width", "height", "rotated", "rawWidth", "rawHeight", "offsetX", "offsetY", "borderLeft", "borderRight", "borderTop", "borderBottom"] if key in frame}
        frames[uuid] = {"source_asset": asset["path"], "subasset": asset.get("subasset", ""), "texture": texture, "frame": geometry}
        aliases.setdefault(name, []).append(uuid)
    return {"schema_version": 1, "verification": "not_run", "frames": frames, "aliases": aliases, "unresolved": unresolved}


def draft_project(source: Path, output: Path) -> dict:
    source, output = source.resolve(strict=True), output.resolve()
    if output.exists() or output == source or output.is_relative_to(source) or source.is_relative_to(output):
        raise ValueError("Output must be a fresh directory outside the source.")
    if output.is_relative_to(Path(__file__).resolve().parents[2]):
        raise ValueError("Generated projects must remain outside the tool checkout.")
    output.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(prefix=".creator2d-", dir=output.parent) as temporary:
        staging = Path(temporary) / "draft"
        staging.mkdir()
        inspection = inspect_project(source, staging / "inspection")
        if not inspection["source_version"].startswith("2.4."):
            raise ValueError("Static 2D drafting requires Creator 2.4.x.")
        assets = json.loads((staging / "inspection/assets.json").read_text(encoding="utf-8"))
        scenes, hashes = {}, dict(inspection["source_hashes"])
        manifest = sprite_manifest(source, assets)
        manifest["source_version"] = inspection["source_version"]
        for texture in sorted({frame["texture"] for frame in manifest["frames"].values()}):
            destination = staging / texture
            destination.parent.mkdir(parents=True, exist_ok=True)
            shutil.copy2(source / texture, destination)
            hashes[texture] = hashlib.sha256((source / texture).read_bytes()).hexdigest()
        (staging / "sprite-frames.json").write_text(json.dumps(manifest, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
        for relative in inspection["source_hashes"]:
            if not relative.endswith((".fire", ".prefab")):
                continue
            objects, _ = read_json(source / relative)
            draft = SceneDraft(source, objects, assets, relative)
            text, resolution = draft.build()
            target = "scenes/" + relative + ".tscn"
            path = staging / target
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_text(text + "\n", encoding="utf-8")
            scenes[relative] = {"target": target, "resolution": resolution, "nodes": draft.mapping, "diagnostics": draft.diagnostics}
            for texture in draft.external:
                target_texture = staging / texture
                target_texture.parent.mkdir(parents=True, exist_ok=True)
                shutil.copy2(source / texture, target_texture)
                hashes[texture] = hashlib.sha256((source / texture).read_bytes()).hexdigest()
        main = next((v for k, v in scenes.items() if k.endswith(".fire")), None)
        if main is None:
            raise ValueError("Source has no .fire scene to select as a draft entry point.")
        width, height = main["resolution"]
        (staging / "project.godot").write_text('config_version=5\n\n[application]\nconfig/name="Creator 2.4 static scene draft"\nrun/main_scene=' + quoted("res://" + main["target"]) + f'\n\n[display]\nwindow/size/viewport_width={width}\nwindow/size/viewport_height={height}\nwindow/stretch/mode="canvas_items"\n\n[rendering]\nrenderer/rendering_method="gl_compatibility"\n', encoding="utf-8")
        report = {"schema_version": 1, "method": "deterministic static scene draft; no gameplay conversion", "status": "draft",
                  "source_version": inspection["source_version"], "target": "Godot 4.7", "verification": "not_run", "scenes": scenes, "source_hashes": hashes, "sprite_frames": "sprite-frames.json"}
        (staging / "migration-report.json").write_text(json.dumps(report, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
        staging.rename(output)
    return report
