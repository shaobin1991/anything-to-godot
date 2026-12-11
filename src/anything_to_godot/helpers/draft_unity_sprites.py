"""Draft a static Godot Sprite2D snapshot from native Unity scene context."""

import argparse
import hashlib
import json
import math
from pathlib import Path
import shutil
import struct

from .validation_workspace import publish_directory, validation_workspace
from .inspect_unity_context import inventory
from .draft_unity_ui import dimensions as ui_dimensions, write_scene as write_ui

from . import PRODUCT_ROOT

ROOT = PRODUCT_ROOT


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def source_file(root, asset):
    path = root / asset
    if not asset.startswith("Assets/") or ".." in Path(asset).parts or path.resolve() != path.absolute() or not path.is_file():
        raise ValueError(f"Missing or redirected Assets file: {asset}")
    return path


def number(value):
    if isinstance(value, bool) or not isinstance(value, (int, float)) or not math.isfinite(value):
        raise ValueError("Expected a finite numeric value")
    return format(value, ".12g")


def material_gap(sprite):
    if any(k not in sprite for k in ("shader_asset", "material_keywords", "material_tint", "material_queue")):
        return "material metadata absent; re-export native context"
    if sprite.get("material_shader") != "Sprites/Default" or sprite.get("shader_asset") != "Resources/unity_builtin_extra":
        return "only the built-in Sprites/Default shader is covered"
    if sprite.get("material_pixel_snap") is not False or sprite.get("material_texture_override") is not False or sprite.get("material_queue") != 3000:
        return "pixel snapping, material texture overrides or custom render queue"
    if not isinstance(sprite.get("material_keywords"), list) or any(k != "ETC1_EXTERNAL_ALPHA" for k in sprite["material_keywords"]):
        return "uncovered material keywords"
    if sprite.get("material_external_alpha") != 0:
        return "external alpha sampling"
    for field in ("material_uv_scale", "material_uv_offset", "material_tint", "material_renderer_color", "material_flip"):
        if not isinstance(sprite.get(field), dict):
            return "material metadata absent; re-export native context"
        for value in sprite[field].values():
            number(value)
    if any(abs(sprite["material_uv_scale"][k] - 1) > 1e-6 or abs(sprite["material_uv_offset"][k]) > 1e-6 for k in ("x", "y")):
        return "material UV transforms"
    if any(abs(v - 1) > 1e-6 for field in ("material_renderer_color", "material_flip") for v in sprite[field].values()):
        return "material hidden renderer color or flip overrides"
    return None


def camera_settings(scene):
    active = [c for c in scene.get("cameras", []) if c["active"]]
    if len(active) != 1:
        raise ValueError("Camera drafting requires exactly one active native camera; re-export if camera records are absent")
    camera = active[0]
    if not all(camera.get(k) is True for k in ("orthographic", "standard_projection", "standard_view", "standard_aspect")) or camera["target_texture"]:
        raise ValueError("Perspective, custom camera matrices/aspect or render targets are uncovered")
    for key in ("position", "right", "up", "forward", "scale"):
        for value in camera[key].values():
            number(value)
    for key in ("size", "near", "far", "aspect"):
        number(camera[key])
    for key in ("x", "y", "width", "height"):
        number(camera["rect"][key])
    width, height = camera["width"], camera["height"]
    if any(type(v) is not int or not 1 <= v <= 8192 for v in (width, height)) or abs(camera["aspect"] - width / height) > 1e-5:
        raise ValueError("Camera reference resolution/aspect is invalid")
    if camera["size"] <= 0 or camera["near"] < 0 or camera["far"] <= camera["near"]:
        raise ValueError("Invalid camera size or clipping planes")
    if any(abs(camera["rect"][k] - v) > 1e-6 for k, v in (("x", 0), ("y", 0), ("width", 1), ("height", 1))):
        raise ValueError("Partial camera viewports are uncovered")
    if any(abs(camera["forward"][k] - v) > 1e-6 for k, v in (("x", 0), ("y", 0), ("z", 1))) or any(abs(camera["scale"][k] - 1) > 1e-6 for k in ("x", "y", "z")):
        raise ValueError("Camera must face +Z with unit world scale")
    for basis in ("right", "up"):
        if abs(camera[basis]["z"]) > 1e-6 or abs(sum(camera[basis][k] ** 2 for k in ("x", "y")) - 1) > 1e-5:
            raise ValueError("Nonplanar camera basis")
    if abs(camera["right"]["x"] - camera["up"]["y"]) > 1e-6 or abs(camera["right"]["y"] + camera["up"]["x"]) > 1e-6:
        raise ValueError("Invalid camera basis")
    return camera


def draft(source, context, scene, output, workspace, units=100.0, notices=(), camera=False, ui=False):
    source, context, output, workspace = [Path(p).absolute() for p in (source, context, output, workspace)]
    if any(p.resolve() != p for p in (source, context, output, workspace)):
        raise ValueError("Redirected paths are not accepted")
    for protected in (source, context.parent, ROOT, workspace):
        if output.is_relative_to(protected) or protected.is_relative_to(output):
            raise ValueError("Output overlaps an input, product or workspace")
    if output.exists():
        raise FileExistsError(output)
    if float(number(units)) <= 0:
        raise ValueError("Units must be positive")
    report = json.loads(context.read_text(encoding="utf-8-sig"))
    inventory_path = context.with_name("source-inventory.json")
    source_inventory = inventory(source)
    if source_inventory != json.loads(inventory_path.read_text(encoding="utf-8")):
        raise ValueError("Source inventory differs from native context; re-export before drafting")
    if report.get("schema_version") != 1 or not report.get("engine", "").startswith("2021.3."):
        raise ValueError("Expected native Unity 2021.3 schema-v1 context")
    selected = [s for s in report["scenes"] if s["asset"] == scene]
    if len(selected) != 1 or not (selected[0].get("sprites") or ui):
        raise ValueError("Select one scene with native Sprite records; re-export older context")
    selected = selected[0]
    view = camera_settings(selected) if camera else None
    overlay = ui_dimensions(selected) if ui else None
    if overlay and view and (overlay["width"], overlay["height"]) != (view["width"], view["height"]):
        raise ValueError("Camera and UI reference dimensions differ")
    if digest(source_file(source, scene)) != selected["sha256"]:
        raise ValueError("Scene differs from native context")
    dependencies = {d["asset"]: d for d in selected["dependencies"]}
    textures, sprites, omitted = {}, [], []
    for sprite in selected.get("sprites", []):
        reason = None
        if sprite.get("packed") or not sprite.get("planar"):
            reason = "packed or nonplanar sprite"
        elif sprite.get("draw_mode") != "Simple" or sprite.get("mask_interaction") != "None":
            reason = "draw mode or mask"
        elif sprite.get("sorting_group") is not False:
            reason = "SortingGroup"
        else:
            reason = material_gap(sprite)
        asset = sprite["asset"]
        suffix = Path(asset).suffix.lower()
        if suffix not in (".png", ".jpg", ".jpeg"):
            reason = "only original PNG/JPEG textures are covered"
        if reason:
            omitted.append({"object_id": sprite["object_id"], "hierarchy": sprite["hierarchy"], "asset": asset, "reason": reason})
            continue
        path = source_file(source, asset)
        dependency = dependencies.get(asset, {})
        if digest(path) != dependency.get("sha256"):
            raise ValueError(f"Texture differs from native context: {asset}")
        if not isinstance(sprite["local_id"], str) or not any(o["local_id"] == sprite["local_id"] and o["type"] == "UnityEngine.Sprite" for o in dependency["objects"]):
            raise ValueError("Sprite sub-asset identity is absent from dependency context")
        if "source_width" not in sprite or "source_height" not in sprite:
            raise ValueError("Native source dimensions absent; re-export context")
        width, height = sprite["source_width"], sprite["source_height"]
        imported_width, imported_height = sprite["texture_width"], sprite["texture_height"]
        if any(type(v) is not int or v <= 0 for v in (width, height, imported_width, imported_height)):
            raise ValueError("Invalid native source/imported texture dimensions")
        with path.open("rb") as stream:
            header = stream.read(24)
        if suffix == ".png":
            if len(header) != 24 or header[:8] != b"\x89PNG\r\n\x1a\n" or header[12:16] != b"IHDR" or struct.unpack(">II", header[16:24]) != (width, height):
                raise ValueError("PNG header differs from native source dimensions")
        elif not header.startswith(b"\xff\xd8"):
            raise ValueError("Expected native-imported JPEG source")
        material_asset = sprite.get("material_asset", "")
        if material_asset.startswith("Assets/") and digest(source_file(source, material_asset)) != dependencies.get(material_asset, {}).get("sha256"):
            raise ValueError("Material differs from native dependency context")
        rect, pivot = sprite["rect"], sprite["pivot"]
        for v in [*[rect[k] for k in ("x", "y", "width", "height")], *pivot.values(), *sprite["color"].values(), *sprite["world_position"].values(), *sprite["basis_x"].values(), *sprite["basis_y"].values(), sprite["pixels_per_unit"]]:
            number(v)
        if rect["width"] <= 0 or rect["height"] <= 0 or rect["x"] < 0 or rect["y"] < 0 or rect["x"] + rect["width"] > imported_width or rect["y"] + rect["height"] > imported_height or sprite["pixels_per_unit"] <= 0:
            raise ValueError("Invalid Sprite rect or pixels-per-unit")
        if abs(sprite["basis_x"]["z"]) > 1e-6 or abs(sprite["basis_y"]["z"]) > 1e-6:
            raise ValueError("Sprite basis is nonplanar")
        textures[asset] = path
        sprites.append(sprite)
    if not sprites and not overlay:
        raise ValueError("No covered Sprite records; no draft published. " + "; ".join(sorted({s["reason"] for s in omitted})))
    # This is a flattened snapshot, not a replacement for gameplay hierarchy.
    sprites.sort(key=lambda s: (s["sorting_layer"], s["sorting_order"], s["hierarchy"]))
    result = {"status": "static_draft", "behavior_verified": False, "visual_verified": False,
              "source_scene": scene, "context_sha256": digest(context), "pixels_per_unit": units,
              "source_inventory_sha256": digest(inventory_path),
              "omitted_sprites": omitted, "mapping": [], "gaps": [
                  "Flattened world-space snapshot; original hierarchy and listed components are unconverted.",
                  "UI runtime, physics, animation, gameplay and editor/runtime execution order are unconverted.",
                  "Equal sorting layer/order uses hierarchy order; source camera distance sorting is unresolved.",
                  "Native Sprite mesh topology/custom outlines are not translated; rectangular image regions can have a different silhouette.",
                  "Texture importer color/compression/filter settings and shader appearance require visual acceptance."]}
    if view:
        result["camera"] = {"object_id": view["object_id"], "hierarchy": view["hierarchy"], "target": "SourceCamera",
                            "width": view["width"], "height": view["height"],
                            "zoom": view["height"] / (2 * view["size"] * units)}
        if view["clear_flags"] not in ("Color", "SolidColor"):
            result["gaps"].append("Camera clear mode/skybox background is unconverted; projection only is drafted.")
    else:
        result["gaps"].append("No source camera is converted; startup framing is not the source presentation.")
    result["unconverted_property_blocks"] = [s["object_id"] for s in sprites if s.get("property_block")]
    result["texture_resolution_differences"] = [{"asset": s["asset"], "source_size": [s["source_width"], s["source_height"]],
        "native_imported_size": [s["texture_width"], s["texture_height"]]} for s in sprites
        if (s["source_width"], s["source_height"]) != (s["texture_width"], s["texture_height"])]
    if result["texture_resolution_differences"]:
        result["gaps"].append("Original image pixels are retained with scaled region/pivot/drawing units; native texture resizing filters/compression are not reproduced.")
    if result["unconverted_property_blocks"]:
        result["gaps"].append("Native HasPropertyBlock is true for listed renderers; property-block values are not translated. This flag alone does not distinguish default Sprite rendering from user overrides.")
    result["unconverted_components"] = [{"hierarchy": node["hierarchy"], "types": [
        kind for kind in node["component_types"] if kind not in ("UnityEngine.Transform", "UnityEngine.SpriteRenderer") and not (view and kind == "UnityEngine.Camera" and node["hierarchy"] == view["hierarchy"])
    ]} for node in selected.get("nodes", [])]
    result["unconverted_components"] = [n for n in result["unconverted_components"] if n["types"]]
    with validation_workspace(workspace, protected=(source, context.parent, ROOT, output)) as work:
        project = work / "project"
        project.mkdir()
        config = 'config_version=5\n[application]\nrun/main_scene="res://Sprites.tscn"\n'
        reference = view or overlay
        if reference:
            config += f'[display]\nwindow/size/viewport_width={reference["width"]}\nwindow/size/viewport_height={reference["height"]}\nwindow/stretch/mode="canvas_items"\n'
        config += '[rendering]\nrenderer/rendering_method="gl_compatibility"\n'
        if view and view["clear_flags"] in ("Color", "SolidColor"):
            config += 'environment/defaults/default_clear_color=Color(' + ', '.join(number(view["background"][k]) for k in ("r", "g", "b", "a")) + ')\n'
        (project / "project.godot").write_text(config, encoding="utf-8")
        external, nodes = [], ['[node name="UnitySprites" type="Node2D"]']
        if view:
            nodes.extend(['[node name="SourceCamera" type="Camera2D" parent="."]',
                          f'position = Vector2({number(view["position"]["x"] * units)}, {number(-view["position"]["y"] * units)})',
                          f'rotation = {number(-math.atan2(view["right"]["y"], view["right"]["x"]))}',
                          'ignore_rotation = false', 'limit_enabled = false',
                          f'zoom = Vector2({number(result["camera"]["zoom"])}, {number(result["camera"]["zoom"])})'])
        ids = {}
        for i, (asset, path) in enumerate(sorted(textures.items())):
            ids[asset] = str(i + 1)
            target = project / "textures" / (str(i) + path.suffix.lower())
            target.parent.mkdir(exist_ok=True)
            shutil.copyfile(path, target)
            external.append(f'[ext_resource type="Texture2D" path="res://textures/{target.name}" id="{i + 1}"]')
        for i, sprite in enumerate(sprites):
            rect, pivot, pos = sprite["rect"], sprite["pivot"], sprite["world_position"]
            x, y = sprite["basis_x"], sprite["basis_y"]
            ratio_x = sprite["source_width"] / sprite["texture_width"]
            ratio_y = sprite["source_height"] / sprite["texture_height"]
            values = [x["x"], -x["y"], -y["x"], y["y"], pos["x"] * units, -pos["y"] * units]
            transform = ', '.join(number(v) for v in values)
            sx = units / (sprite["pixels_per_unit"] * ratio_x) * (-1 if sprite["flip_x"] else 1)
            sy = units / (sprite["pixels_per_unit"] * ratio_y) * (-1 if sprite["flip_y"] else 1)
            region = [rect["x"] * ratio_x, (sprite["texture_height"] - rect["y"] - rect["height"]) * ratio_y, rect["width"] * ratio_x, rect["height"] * ratio_y]
            color = ', '.join(number(sprite["color"][v] * sprite["material_tint"][v]) for v in ("r", "g", "b", "a"))
            name = f"Sprite_{i}"
            visible = bool(sprite["visible"])
            if view:
                layer = sprite["layer"]
                if type(layer) is not int or not 0 <= layer <= 31 or type(view["culling_mask"]) is not int:
                    raise ValueError("Invalid camera culling mask or Sprite layer")
                depth = pos["z"] - view["position"]["z"]
                visible = visible and bool(view["culling_mask"] & (1 << layer)) and view["near"] <= depth <= view["far"]
            nodes.extend([f'[node name="{name}" type="Node2D" parent="."]', f'transform = Transform2D({transform})',
                          'visible = ' + str(visible).lower(),
                          f'[node name="Image" type="Sprite2D" parent="{name}"]',
                          f'scale = Vector2({number(sx)}, {number(sy)})', f'modulate = Color({color})',
                          f'texture = ExtResource("{ids[sprite["asset"]]}")', 'centered = false',
                          f'offset = Vector2({number(-pivot["x"] * ratio_x)}, {number((pivot["y"] - rect["height"]) * ratio_y)})',
                          'region_enabled = true', 'region_filter_clip_enabled = true',
                          'region_rect = Rect2(' + ', '.join(number(v) for v in region) + ')'])
            result["mapping"].append({"object_id": sprite["object_id"], "hierarchy": sprite["hierarchy"],
                                      "target": name + "/Image", "asset": sprite["asset"], "local_id": sprite["local_id"], "material_asset": sprite["material_asset"]})
        if overlay:
            result["ui"] = write_ui(project, selected, source)
            if not sprites and not (result["ui"]["text_count"] or result["ui"]["image_count"]):
                raise ValueError("No covered Sprite, text or image content; no draft published")
            external.append('[ext_resource type="PackedScene" path="res://UI.tscn" id="ui"]')
            nodes.append('[node name="UI" parent="." instance=ExtResource("ui")]')
        (project / "Sprites.tscn").write_text('\n\n'.join(['[gd_scene load_steps=' + str(len(external) + 1) + ' format=3]', *external, *nodes]) + '\n', encoding="utf-8")
        for i, notice in enumerate(notices):
            path = source / notice
            if path.resolve() != path.absolute() or not path.is_file() or not path.is_relative_to(source) or ".." in Path(notice).parts:
                raise ValueError("Notice must be an original project file")
            folder = project / "source-notices"
            folder.mkdir(exist_ok=True)
            shutil.copyfile(path, folder / (str(i) + "-" + path.name))
        shutil.copyfile(Path(__file__).with_name("ANYTHING_TO_GODOT_LICENSE.txt"), project / "ANYTHING_TO_GODOT_LICENSE.txt")
        result["source_notices"] = list(notices)
        result["texture_hashes"] = {a: digest(p) for a, p in textures.items()}
        if digest(context) != result["context_sha256"] or digest(inventory_path) != result["source_inventory_sha256"] or inventory(source) != source_inventory:
            raise RuntimeError("Input changed; draft not published")
        (project / "sprite-draft-report.json").write_text(json.dumps(result, indent=2), encoding="utf-8")
        output.parent.mkdir(parents=True, exist_ok=True)
        publish_directory(project, output)
    return result


def main(argv=None):
    parser = argparse.ArgumentParser(prog="anything-to-godot draft-unity-scene", description=__doc__)
    for name in ("source", "context", "scene", "output", "workspace"):
        parser.add_argument("--" + name, required=True)
    parser.add_argument("--units", type=float, default=100, help="Godot pixels per Unity world unit")
    parser.add_argument("--notice", action="append", default=[], help="Original project-relative notice to preserve; repeat as needed")
    parser.add_argument("--camera", action="store_true", help="Draft the sole active covered native orthographic camera")
    parser.add_argument("--ui", action="store_true", help="Draft conditioned overlay frames/plain text from native --ui inspection")
    args = parser.parse_args(argv)
    try:
        result = draft(args.source, args.context, args.scene, args.output, args.workspace, args.units, args.notice, args.camera, args.ui)
    except (OSError, ValueError, KeyError, RuntimeError) as error:
        parser.exit(1, str(error) + "\n")
    print(json.dumps(result))


if __name__ == "__main__":
    main()
