"""Write reference overlay frames and plain UGUI text, without runtime UI behavior."""

import json
import hashlib
import math
from pathlib import Path
import shutil


def dimensions(scene):
    ui = scene.get("ui")
    if not isinstance(ui, dict) or not all(type(ui.get(k)) is int and 1 <= ui[k] <= 8192 for k in ("width", "height")):
        raise ValueError("Native UI reference metadata absent; inspect again with --ui")
    return ui


def activation_graph(scene):
    """Retain identity-based ancestry, including containers without layout records."""
    nodes = scene.get("nodes", [])
    if any("parent_id" not in n for n in nodes):
        return {"nodes": [], "gaps": ["Native parent IDs absent; inspect again before runtime activation adaptation."]}
    by_id = {}
    for node in nodes:
        key = node["object_id"]
        if not isinstance(key, str) or not key or key in by_id or type(node["active_self"]) is not bool:
            raise ValueError("Invalid activation node identity/state")
        if not isinstance(node["parent_id"], str):
            raise ValueError("Invalid activation parent identity")
        by_id[key] = node
    done = set()
    for key in by_id:
        path = set()
        current = key
        while current and current not in done:
            if current not in by_id:
                raise ValueError("Activation parent absent from scene")
            if current in path:
                raise ValueError("Activation parent cycle")
            path.add(current)
            current = by_id[current]["parent_id"]
        done.update(path)
    return {"nodes": [{k: n[k] for k in ("object_id", "parent_id", "hierarchy", "active_self")} for n in nodes],
            "gaps": []}


def button_bindings(scene):
    """Compact native serialized evidence; never execute or infer callback bodies."""
    targets = {n["object_id"]: {"hierarchy": n["hierarchy"], "kind": "GameObject"}
               for n in scene.get("nodes", [])}
    targets.update({c["object_id"]: {"hierarchy": c["hierarchy"], "kind": c["type"],
        "script": c.get("script", ""), "script_sha256": c.get("script_sha256", "")}
        for c in scene.get("components", [])})
    result = []
    prefix = "m_OnClick.m_PersistentCalls.m_Calls.Array"
    for component in scene.get("components", []):
        if component["type"].split(",", 1)[0] != "UnityEngine.UI.Button":
            continue
        fields = {f["path"]: f for f in component["fields"]}
        size = fields.get(prefix + ".size")
        item = {"object_id": component["object_id"], "hierarchy": component["hierarchy"],
                "calls": [], "gaps": [], "runtime_verified": False}
        result.append(item)
        if not size or not size.get("value_supported"):
            item["gaps"].append("Persistent call count unavailable")
            continue
        try:
            count = int(size["value"])
        except (ValueError, TypeError):
            raise ValueError("Invalid Button persistent call count") from None
        if not 0 <= count <= 10000:
            raise ValueError("Invalid Button persistent call count")
        for index in range(count):
            base = prefix + f".data[{index}]."
            call = {"index": index, "fields": {}}
            for key in ("m_Target", "m_TargetAssemblyTypeName", "m_MethodName", "m_Mode", "m_CallState",
                        "m_Arguments.m_ObjectArgument", "m_Arguments.m_ObjectArgumentAssemblyTypeName",
                        "m_Arguments.m_IntArgument", "m_Arguments.m_FloatArgument",
                        "m_Arguments.m_StringArgument", "m_Arguments.m_BoolArgument"):
                field = fields.get(base + key)
                if field is None or not field.get("value_supported"):
                    item["gaps"].append(f"Call {index}: {key} unavailable")
                else:
                    call["fields"][key] = {k: field[k] for k in ("type", "value", "reference_id", "reference_asset")}
            reference = call["fields"].get("m_Target", {}).get("reference_id", "")
            call["target"] = targets.get(reference)
            if call["target"] is None:
                item["gaps"].append(f"Call {index}: target absent from scene context")
            item["calls"].append(call)
    return result


def write_scene(project, scene, source=None):
    ui = dimensions(scene)
    def num(value):
        if isinstance(value, bool) or not isinstance(value, (float, int)) or not math.isfinite(value):
            raise ValueError("Invalid native UI geometry")
        return format(value, ".12g")
    def quoted(value):
        return json.dumps(value, ensure_ascii=False)
    sections, external, nodes = [], [], ['[node name="ReferenceUI" type="CanvasLayer"]', 'layer = 1']
    dependencies = {d["asset"]: d for d in scene.get("dependencies", [])}
    image_textures = {}
    report = {"width": ui["width"], "height": ui["height"], "measurement": ui["measurement"],
              "activation_graph": activation_graph(scene), "button_bindings": button_bindings(scene), "mapping": [], "omitted": [], "fonts": [], "gaps": list(ui["gaps"]), "text_count": 0,
              "image_count": 0, "texture_hashes": {}, "typography_verified": False, "runtime_verified": False}
    report["gaps"].extend(["Reference snapshot only: anchors/scalers/layout groups are not recreated for runtime resizing.",
        "Fonts use system family requests without copying font files; fallback, glyph metrics, wrapping, clipping and styles need visual acceptance.",
        "Button callbacks, interaction, animations and other UI behavior are unconverted.",
        "Image meshes preserve sampled geometry/UV/color only; native shaders, masks, texture filtering and full rendering remain unverified."])
    for index, rect in sorted(enumerate(ui["rects"]), key=lambda item: item[1]["sorting_order"]):
        if not rect["planar"]:
            report["omitted"].append({"object_id": rect["object_id"], "reason": "nonplanar UI frame"})
            continue
        x, y, size = rect["basis_x"], rect["basis_y"], rect["size"]
        top = rect["screen_corners"][1]
        if float(num(size["x"])) < 0 or float(num(size["y"])) < 0:
            raise ValueError("Negative UI frame size")
        transform = ', '.join(num(v) for v in (x["x"], -x["y"], -y["x"], y["y"], top["x"], top["y"]))
        name = f"UI_{index}"
        nodes.extend([f'[node name="{name}" type="Node2D" parent="."]', f'transform = Transform2D({transform})',
            'visible = ' + str(bool(rect["active"])).lower(),
            f'[node name="Frame" type="Control" parent="{name}"]', 'layout_mode = 0',
            f'offset_right = {num(size["x"])}', f'offset_bottom = {num(size["y"])}', 'mouse_filter = 2'])
        mapping = {"object_id": rect["object_id"], "hierarchy": rect["hierarchy"], "target": name + "/Frame"}
        report["mapping"].append(mapping)
        image = rect.get("image")
        if isinstance(image, dict) and image.get("object_id"):
            reasons = list(image["gaps"])
            if image["default_material"] is not True or image["packed"]:
                reasons.append("custom UI material or packed Sprite is uncovered")
            asset = image.get("asset", "")
            if image["has_sprite"] and (not asset.startswith("Assets/") or Path(asset).suffix.lower() not in (".png", ".jpg", ".jpeg")):
                reasons.append("project PNG/JPEG source required; built-in/package textures are not exported")
            if any(not 0 <= uv[k] <= 1 for uv in image.get("uvs", []) for k in ("x", "y")):
                reasons.append("repeating/out-of-range UI UVs are uncovered")
            if reasons:
                report["omitted"].append({"object_id": image["object_id"], "reason": "; ".join(reasons)})
            else:
                vertices, uvs, colors, indices = image["vertices"], image["uvs"], image["colors"], image["triangles"]
                if not vertices or len(vertices) != len(uvs) or len(vertices) != len(colors) or not indices or len(indices) % 3 or any(type(i) is not int or not 0 <= i < len(vertices) for i in indices):
                    raise ValueError("Invalid native UI mesh arrays")
                texture_id = None
                if image["has_sprite"]:
                    if source is None:
                        raise ValueError("Original source project required for UI textures")
                    path = Path(source) / asset
                    if ".." in Path(asset).parts or path.resolve() != path.absolute() or not path.is_file():
                        raise ValueError("Missing or redirected UI texture")
                    checksum = hashlib.sha256(path.read_bytes()).hexdigest()
                    dependency = dependencies.get(asset, {})
                    if checksum != dependency.get("sha256") or not isinstance(image["local_id"], str) or not any(o["local_id"] == image["local_id"] and o["type"] == "UnityEngine.Sprite" for o in dependency.get("objects", [])):
                        raise ValueError("UI texture/Sprite differs from native dependency context")
                    if asset not in image_textures:
                        folder = Path(project) / "ui-textures"
                        folder.mkdir(exist_ok=True)
                        destination = folder / (str(index) + path.suffix.lower())
                        shutil.copyfile(path, destination)
                        texture_id = "ui_texture_" + str(index)
                        external.append(f'[ext_resource type="Texture2D" path="res://ui-textures/{destination.name}" id="{texture_id}"]')
                        image_textures[asset] = texture_id
                    texture_id = image_textures[asset]
                    report["texture_hashes"][asset] = checksum
                if not any('id="ui_image_script"' in s for s in external):
                    runtime = Path(__file__).resolve().parents[1] / "runtime/unity_ui_image.gd"
                    shutil.copyfile(runtime, Path(project) / "unity_ui_image.gd")
                    external.append('[ext_resource type="Script" path="res://unity_ui_image.gd" id="ui_image_script"]')
                nodes.extend([f'[node name="Image" type="MeshInstance2D" parent="{name}/Frame"]',
                    'script = ExtResource("ui_image_script")', 'visible = ' + str(bool(image["active"])).lower(),
                    'modulate = Color(' + ', '.join(num(image["renderer_color"][k]) for k in ("r", "g", "b")) + ', ' + num(image["inherited_alpha"]) + ')',
                    'points = PackedVector2Array(' + ', '.join(num(v[k]) for v in vertices for k in ("x", "y")) + ')',
                    'texcoords = PackedVector2Array(' + ', '.join(num(t) for v in uvs for t in (v["x"], 1 - v["y"])) + ')',
                    'vertex_colors = PackedColorArray(' + ', '.join(num(v[k]) for v in colors for k in ("r", "g", "b", "a")) + ')',
                    'triangles = PackedInt32Array(' + ', '.join(str(i) for i in indices) + ')'])
                if texture_id:
                    nodes.append(f'texture = ExtResource("{texture_id}")')
                mapping.update(image_id=image["object_id"], image_target=name + "/Frame/Image")
                report["image_count"] += 1
        text = rect.get("text")
        if not isinstance(text, dict) or not text.get("object_id"):
            continue
        reasons = list(text["gaps"])
        if text["best_fit"] or (text["rich"] and "<" in text["content"]):
            reasons.append("best-fit or rich markup is uncovered")
        if not text["horizontal_wrap"] or not text["vertical_truncate"]:
            reasons.append("only wrapped/truncated text frames are covered")
        if size["x"] <= 0 or size["y"] <= 0 or type(text["font_size"]) is not int or text["font_size"] <= 0 or not 0 <= text["alignment"] <= 8:
            reasons.append("invalid or empty text frame")
        if reasons:
            report["omitted"].append({"object_id": text["object_id"], "reason": "; ".join(reasons)})
            continue
        font_id = "font_" + str(index)
        families = text["font_families"] or ["sans-serif"]
        sections.append(f'[sub_resource type="SystemFont" id="{font_id}"]\nfont_names = PackedStringArray(' + ', '.join(quoted(f) for f in families) + ')\nfont_weight = ' + ('700' if 'Bold' in text['style'] else '400') + '\nfont_italic = ' + str('Italic' in text['style']).lower())
        # Frame size is authoritative even when the fallback font has different minima.
        nodes.extend(['clip_contents = true', f'[node name="Text" type="Label" parent="{name}/Frame"]',
            'layout_mode = 0', f'offset_right = {num(size["x"])}', f'offset_bottom = {num(size["y"])}',
            'mouse_filter = 2', 'visible = ' + str(bool(text["active"])).lower(),
            f'theme_override_fonts/font = SubResource("{font_id}")', f'theme_override_font_sizes/font_size = {text["font_size"]}',
            'theme_override_colors/font_color = Color(' + ', '.join(num(text['color'][k]) for k in ('r','g','b','a')) + ')',
            'text = ' + quoted(text["content"]), f'horizontal_alignment = {text["alignment"] % 3}',
            f'vertical_alignment = {text["alignment"] // 3}', 'autowrap_mode = 3', 'clip_text = true'])
        mapping["text_id"] = text["object_id"]
        mapping["text_target"] = name + "/Frame/Text"
        report["text_count"] += 1
        report["fonts"].append({"asset": text["font_asset"], "families": families, "copied": False})
        if abs(text["line_spacing"] - 1) > 1e-6:
            report["gaps"].append(text["object_id"] + ": nondefault source line spacing is unconverted")
    (Path(project) / "UI.tscn").write_text('\n\n'.join(['[gd_scene load_steps=' + str(len(sections) + len(external) + 1) + ' format=3]', *external, *sections, *nodes]) + '\n', encoding="utf-8")
    return report
