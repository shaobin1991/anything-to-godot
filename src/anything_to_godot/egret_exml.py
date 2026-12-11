"""Static EUI/EXML assets using native Godot nodes and existing RES conversion."""

import json
import math
from pathlib import Path
import re
import shutil
import tempfile
import xml.etree.ElementTree as ET

from .creator_inspection import JSON_LIMIT, FILE_LIMIT
from .egret import convert_assets, image_size
from .project_paths import isolated_paths, local_file, fingerprint

EUI = "http://ns.egret.com/eui"
WING = "http://ns.egret.com/wing"
COMPONENTS = {"Skin", "Group", "Component", "Image", "Label", "Button", "ToggleButton", "CheckBox"}
KNOWN = {"id", "class", "states", "x", "y", "width", "height", "percentWidth", "percentHeight",
         "left", "right", "top", "bottom", "horizontalCenter", "verticalCenter", "anchorOffsetX", "anchorOffsetY",
         "rotation", "scaleX", "scaleY", "visible", "alpha", "includeIn", "excludeFrom", "includeInLayout",
         "source", "text", "size", "textColor", "textAlign", "verticalAlign", "fillMode", "scale9Grid"}


def tag(element):
    if element.tag.startswith("{"):
        namespace, name = element.tag[1:].split("}", 1)
        return namespace, name
    return "", element.tag


def number(value, key):
    try:
        parsed = float(value)
    except (TypeError, ValueError) as error:
        raise ValueError("Invalid EXML number: " + key) from error
    if not math.isfinite(parsed) or abs(parsed) > 1e7:
        raise ValueError("EXML number outside bounds: " + key)
    return parsed


def boolean(value, key):
    if value not in {"true", "false"}:
        raise ValueError("Invalid EXML boolean: " + key)
    return value == "true"


def convert_exml(source: Path, exml: str, output: Path, width=None, height=None) -> dict:
    source, output = isolated_paths(source, output)
    selected = local_file(source, exml)
    if selected.suffix.lower() != ".exml" or not selected.is_file():
        raise ValueError("Select a source-contained .exml file")
    if selected.stat().st_size > JSON_LIMIT:
        raise ValueError("EXML exceeds input limit")
    raw = selected.read_bytes()
    text = raw.decode("utf-8-sig")
    if re.search(r"<!\s*(?:DOCTYPE|ENTITY)\b", text, re.I):
        raise ValueError("EXML DTD/entities are unsupported")
    try:
        document = ET.fromstring(text)
    except ET.ParseError as error:
        raise ValueError("Malformed EXML: " + str(error)) from error
    if tag(document)[0] != EUI or tag(document)[1] not in {"Skin", "Group", "Component"}:
        raise ValueError("Root must be an EUI Skin, Group or Component")
    nodes, ids, diagnostics = [], set(), []

    def inspect(element, depth=0):
        if depth > 64 or len(nodes) >= FILE_LIMIT:
            raise ValueError("EXML exceeds depth/node limit")
        nodes.append(element)
        identifier = element.get("id")
        if identifier:
            if not re.fullmatch(r"[A-Za-z_$][\w$]*",identifier):
                raise ValueError("Invalid EXML id: " + identifier)
            if identifier in ids:
                raise ValueError("Duplicate EXML id: " + identifier)
            ids.add(identifier)
        for child in element:
            inspect(child, depth+1)
    inspect(document)
    states = [s.strip() for s in document.get("states", "").split(",") if s.strip()]
    for child in document:
        if tag(child) == (EUI, "states"):
            for state in child:
                if tag(state) == (EUI, "State"):
                    states.append(state.get("name", ""))
                    if len(state) or any(k not in {"name","stateGroups"} for k in state.attrib):
                        diagnostics.append({"code":"state-definition-not-translated","detail":ET.tostring(state,encoding="unicode")})
                    if state.get("stateGroups"):
                        diagnostics.append({"code":"state-groups-not-translated","detail":state.get("stateGroups")})
                else:
                    diagnostics.append({"code":"state-definition-not-translated","detail":state.tag})
    if len(states) > 32 or len(states) != len(set(states)) or any(not re.fullmatch(r"[A-Za-z_]\w*", s) for s in states):
        raise ValueError("Invalid, duplicate or excessive EXML states")

    def warn(element, code, detail):
        item = {"id":element.get("id"),"type":tag(element)[1],"code":code,"detail":detail}
        if item not in diagnostics:
            diagnostics.append(item)

    def attributes(element, state):
        values = {}
        for key, value in element.attrib.items():
            base, dot, suffix = key.partition(".")
            if "{" in value or "}" in value:
                warn(element,"binding-not-translated",key)
                continue
            if dot:
                if suffix not in states:
                    warn(element,"unknown-state",suffix)
                continue
            values[base] = value
        for key, value in element.attrib.items():
            base, dot, suffix = key.partition(".")
            if dot and suffix == state and "{" not in value and "}" not in value:
                if base in {"id", "class", "states"}:
                    warn(element,"identity-state-override-not-translated",key)
                else:
                    values[base] = value
        for key in values:
            if key not in KNOWN:
                warn(element,"property-not-translated",key)
        return values

    root_attrs = attributes(document, states[0] if states else None)
    def root_dimension(value, key, override):
        if override is not None:
            result = number(override,key)
        elif value is not None and not value.endswith("%"):
            result = number(value,key)
        else:
            raise ValueError("EXML root needs explicit " + key + " or --" + key)
        if not 0 < result <= 16384:
            raise ValueError("Invalid EXML root dimension: " + key)
        return result
    reference = (root_dimension(root_attrs.get("width"),"width",width), root_dimension(root_attrs.get("height"),"height",height))
    output.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(prefix=".egret-exml-",dir=output.parent) as temporary:
        temporary = Path(temporary)
        bundle = temporary / "bundle"
        assets = convert_assets(source,bundle)
        staged = temporary / "scene"
        shutil.copytree(bundle,staged)
        lookup = {item["key"]:item for item in assets["mapping"]}
        if len(lookup) != len(assets["mapping"]):
            raise ValueError("Ambiguous RES image/sheet keys")
        (staged/"states").mkdir()
        variants = []

        def write_scene(state, destination):
            selected_root = attributes(document, state)
            variant_size = (root_dimension(selected_root.get("width"), "width", width),
                            root_dimension(selected_root.get("height"), "height", height))
            resources, subresources, body, mapping = [], [], [], {}
            textures = {}
            sequence = 0
            def texture(key, element):
                item = lookup.get(key)
                if item is None:
                    warn(element,"unresolved-image-source",key)
                    return None,(0,0)
                if key not in textures:
                    rid = str(len(resources)+1)
                    resources.append(f'[ext_resource type="Texture2D" path={json.dumps("res://"+item["texture"])} id="{rid}"]')
                    result = f'ExtResource("{rid}")'
                    if item["frame"]:
                        x,y,w,h,ox,oy,sw,sh = item["frame"]
                        sid = "Atlas"+str(len(subresources))
                        subresources.append(f'[sub_resource type="AtlasTexture" id="{sid}"]\natlas = {result}\nfilter_clip = true\nregion = Rect2({x},{y},{w},{h})\nmargin = Rect2({ox},{oy},{sw-w},{sh-h})')
                        result = f'SubResource("{sid}")'
                        intrinsic = (sw,sh)
                    else:
                        path = staged/item["texture"]
                        intrinsic = image_size(path)
                    textures[key] = result,intrinsic
                return textures[key]

            def relative(value, base, key):
                return number(value[:-1],key)*base/100 if value.endswith("%") else number(value,key)

            def walk(element,parent=None,parent_size=reference):
                nonlocal sequence
                namespace,kind = tag(element)
                if namespace == WING:
                    return
                if namespace != EUI or kind not in COMPONENTS:
                    warn(element,"component-not-translated",element.tag)
                    return
                values = attributes(element,state)
                for key in ("includeIn","excludeFrom"):
                    if key in values:
                        members = {s.strip() for s in values[key].split(",") if s.strip()}
                        for missing in members-set(states):
                            warn(element,"unknown-inclusion-state",missing)
                        if (key == "includeIn" and state not in members) or (key == "excludeFrom" and state in members):
                            return
                identifier = element.get("id")
                index = sequence
                sequence += 1
                safe = re.sub(r"[^\w-]","_",identifier or kind)
                name = f'N{index}_{safe}'
                path = "" if parent is None else (parent+"/" if parent else "")+name
                props = ["mouse_filter = 2"]
                intrinsic = (0,0)
                native = "Label" if kind == "Label" else "Control"
                if kind == "Image":
                    if "source" in values:
                        tex,intrinsic = texture(values["source"],element)
                        if tex:
                            native="TextureRect"
                            props += ["texture = "+tex,"expand_mode = 1","stretch_mode = 0"]
                            if "scale9Grid" in values:
                                grid = values["scale9Grid"].split(",")
                                if len(grid) != 4:
                                    raise ValueError("scale9Grid requires x,y,width,height")
                                grid = [number(v,"scale9Grid") for v in grid]
                                if any(v != int(v) for v in grid):
                                    raise ValueError("scale9Grid requires integer pixels")
                                gx,gy,gw,gh = grid
                                item = lookup[values["source"]]
                                frame = item["frame"]
                                trimmed = frame and (frame[4] or frame[5] or frame[2] != frame[6] or frame[3] != frame[7])
                                if trimmed or not all(intrinsic):
                                    warn(element,"nine-slice-not-translated","Trimmed or unknown-size source")
                                else:
                                    if min(gx,gy) < 0 or min(gw,gh) <= 0 or gx+gw > intrinsic[0] or gy+gh > intrinsic[1]:
                                        raise ValueError("scale9Grid is outside image bounds")
                                    native = "NinePatchRect"
                                    props = props[:-2]
                                    props += [f'patch_margin_left = {int(gx)}',f'patch_margin_top = {int(gy)}',f'patch_margin_right = {int(intrinsic[0]-gx-gw)}',f'patch_margin_bottom = {int(intrinsic[1]-gy-gh)}']
                    else:
                        warn(element,"image-source-not-translated","Missing or bound source")
                    if values.get("fillMode","scale") != "scale":
                        warn(element,"fill-mode-not-translated",values["fillMode"])
                if kind in {"Button","ToggleButton","CheckBox","Component"}:
                    warn(element,"component-behavior-not-translated","Static wrapper; skins, theme defaults and input are separate")
                size = []
                in_layout = boolean(values.get("includeInLayout","true"),"includeInLayout")
                for axis,(dimension,percent,first,last) in enumerate([("width","percentWidth","left","right"),("height","percentHeight","top","bottom")]):
                    raw_size = values.get(dimension)
                    amount = intrinsic[axis]
                    if raw_size and not raw_size.endswith("%"):
                        amount = number(raw_size,dimension)
                    if parent is None:
                        amount = variant_size[axis]
                    elif in_layout:
                        if first in values and last in values:
                            amount = parent_size[axis]-relative(values[first],parent_size[axis],first)-relative(values[last],parent_size[axis],last)
                        elif percent in values or (raw_size and raw_size.endswith("%")):
                            p = values.get(percent,raw_size[:-1] if raw_size else "0").removesuffix("%")
                            amount = math.floor(parent_size[axis]*min(number(p,percent)/100,1)+.5)
                    if amount < 0 or amount > 1e7:
                        raise ValueError("Invalid resolved EXML size")
                    size.append(amount)
                    if amount == 0 and raw_size is None and kind not in {"Skin"}:
                        warn(element,"auto-measurement-not-translated",dimension)
                if native == "NinePatchRect" and "scale9Grid" in values:
                    if size[0] < intrinsic[0]-gw or size[1] < intrinsic[1]-gh:
                        warn(element,"nine-slice-small-target-not-verified","Target smaller than fixed borders")
                position = [number(values.get("x","0"),"x"),number(values.get("y","0"),"y")]
                if parent is not None and in_layout:
                    for axis,(center,first,last) in enumerate([("horizontalCenter","left","right"),("verticalCenter","top","bottom")]):
                        if center in values:
                            position[axis] = math.floor((parent_size[axis]-size[axis])/2+relative(values[center],parent_size[axis]*.5,center)+.5)
                        elif first in values:
                            position[axis] = relative(values[first],parent_size[axis],first)
                        elif last in values:
                            position[axis] = parent_size[axis]-size[axis]-relative(values[last],parent_size[axis],last)
                anchor = [number(values.get(k,"0"),k) for k in ("anchorOffsetX","anchorOffsetY")]
                layout_anchor = list(anchor)
                if parent is not None and in_layout:
                    for axis, constraints in enumerate([("horizontalCenter", "left", "right"), ("verticalCenter", "top", "bottom")]):
                        if any(key in values for key in constraints):
                            layout_anchor[axis] = 0
                rotation = number(values.get("rotation","0"),"rotation")
                scale = [number(values.get(k,"1"),k) for k in ("scaleX","scaleY")]
                constrained = any(k in values for k in ("left","right","top","bottom","horizontalCenter","verticalCenter","percentWidth","percentHeight")) or any(values.get(k,"").endswith("%") for k in ("width","height"))
                if constrained and (rotation or scale != [1,1]):
                    warn(element,"transformed-constraints-not-verified","Reference fallback only")
                visible = boolean(values.get("visible","true"),"visible")
                alpha = number(values.get("alpha","1"),"alpha")
                props += [f'offset_left = {position[0]-layout_anchor[0]}',f'offset_top = {position[1]-layout_anchor[1]}',f'offset_right = {position[0]-layout_anchor[0]+size[0]}',f'offset_bottom = {position[1]-layout_anchor[1]+size[1]}',f'pivot_offset = Vector2({anchor[0]},{anchor[1]})',f'rotation = {math.radians(rotation)}',f'scale = Vector2({scale[0]},{scale[1]})',f'visible = {str(visible).lower()}',f'modulate = Color(1,1,1,{alpha})',f'metadata/eui_type = {json.dumps(kind)}']
                if identifier:
                    props.append('metadata/source_id = '+json.dumps(identifier,ensure_ascii=False))
                if kind == "Label":
                    props.append('text = '+json.dumps(values.get("text",""),ensure_ascii=False))
                    font_size = number(values.get("size","30"),"size")
                    if font_size <= 0 or font_size != int(font_size):
                        raise ValueError("Label size must be a positive integer")
                    props.append(f'theme_override_font_sizes/font_size = {int(font_size)}')
                    if "textColor" in values:
                        color = values["textColor"]
                        try:
                            rgb = int(color[1:],16) if color.startswith("#") else int(color,0)
                        except ValueError as error:
                            raise ValueError("Invalid textColor") from error
                        if not 0 <= rgb <= 0xffffff:
                            raise ValueError("Invalid textColor")
                        props.append(f'theme_override_colors/font_color = Color({(rgb>>16)/255},{((rgb>>8)&255)/255},{(rgb&255)/255},1)')
                    for key,target,options in [("textAlign","horizontal_alignment",["left","center","right"]),("verticalAlign","vertical_alignment",["top","middle","bottom"])]:
                        if key in values:
                            if values[key] not in options:
                                raise ValueError("Unsupported label alignment")
                            props.append(target+' = '+str(options.index(values[key])))
                    warn(element,"typography-not-verified","Default Godot font; font metrics, wrapping and text measurement need adaptation")
                header = f'[node name={json.dumps(name)} type="{native}"'+(']' if parent is None else ' parent='+json.dumps(parent or ".")+']')
                body.append(header+'\n'+'\n'.join(props))
                key = identifier or f'@{index}'
                mapping[key] = {"node_path":path,"source_type":kind,"reference_position":position,"reference_size":size,"anchor_offset":anchor,"source_attributes":dict(element.attrib)}
                for child in element:
                    child_tag = tag(child)
                    if child_tag == (EUI,"states"):
                        continue
                    if child_tag == (EUI,"layout"):
                        if len(child) != 1 or tag(child[0]) != (EUI,"BasicLayout") or child[0].attrib:
                            warn(element,"layout-not-translated",ET.tostring(child,encoding="unicode"))
                        continue
                    walk(child,path,size)
            walk(document)
            scene = f'[gd_scene load_steps={1+len(resources)+len(subresources)} format=3]\n\n'+'\n\n'.join(resources+subresources+body)+'\n'
            (staged/destination).write_text(scene,encoding="utf-8")
            variants.append({"state":state,"scene":destination,"mapping":mapping})
        write_scene(states[0] if states else None,"Main.tscn")
        for index,state in enumerate(states):
            write_scene(state,f'states/state_{index:03d}.tscn')
        (staged/"project.godot").write_text(f'config_version=5\n[application]\nconfig/name="EUI static assets"\nrun/main_scene="res://Main.tscn"\n[display]\nwindow/size/viewport_width={math.ceil(reference[0])}\nwindow/size/viewport_height={math.ceil(reference[1])}\nwindow/stretch/mode="canvas_items"\n[rendering]\nrenderer/rendering_method="gl_compatibility"\n',encoding="utf-8")
        shutil.copyfile(selected,staged/"source.exml")
        report = {"schema_version":1,"engine":"egret","source_version":assets["source_version"],"source_exml":selected.relative_to(source).as_posix(),"status":"static_assets_converted","behavior_verified":False,"visual_verified":False,"reference_size":reference,"source_class":document.get("class"),"states":states,"variants":variants,"diagnostics":diagnostics,"source_hashes":{**assets["source_hashes"],selected.relative_to(source).as_posix():fingerprint(selected)},"limits":["Fixed reference layout; no responsive/font/pixel equivalence claim","Static state assets, not automatic transitions or data bindings","External skins/theme/custom components and non-Basic layouts require adaptation"]}
        (staged/"exml-report.json").write_text(json.dumps(report,ensure_ascii=False,indent=2)+'\n',encoding="utf-8")
        staged.rename(output)
    return report
