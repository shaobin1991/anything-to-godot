"""Legacy LayaAir .ui schema adapter using the shared static scene writer."""

import json
import math
from pathlib import Path
import re
import tempfile

from .creator_inspection import read_json, FILE_LIMIT, JSON_LIMIT
from .project_paths import isolated_paths, local_file, fingerprint, reject_link
from .laya2d import write_static_scene


NUMBERS = {"x", "y", "width", "height", "pivotX", "pivotY", "anchorX", "anchorY",
           "scaleX", "scaleY", "rotation", "alpha", "stateNum", "clipX", "clipY",
           "clipWidth", "clipHeight", "index", "fontSize", "value"}


def draft_ui(source: Path, scene: str, output: Path, source_version: str) -> dict:
    source, output = isolated_paths(source, output)
    if source_version != "1.7.19.1beta":
        raise ValueError("Legacy UI adapter currently requires LayaAir 1.7.19.1beta")
    selected = local_file(source, scene)
    if selected.suffix != ".ui" or not selected.is_file():
        raise ValueError("Select an existing source-contained .ui file")
    data, digest = read_json(selected)
    if not isinstance(data, dict):
        raise ValueError("UI document must be an object")
    relative = selected.relative_to(source).as_posix()
    hashes = {relative: digest}
    evidence = "explicit source-version argument; bundled core absent"
    core = local_file(source, "bin/libs/laya.core.js")
    if core.is_file():
        if core.stat().st_size > JSON_LIMIT:
            raise ValueError("Bundled core exceeds input limit")
        text = core.read_text(encoding="utf-8-sig")
        match = re.search(r'''Laya\.version\s*=\s*["']([^"']+)["']''', text)
        if not match or match[1] != source_version:
            raise ValueError("Declared version conflicts with bundled Laya.version")
        hashes["bin/libs/laya.core.js"] = fingerprint(core)
        evidence = "explicit source-version argument matched bundled Laya.version"
    assets, warnings, used_ids = {}, [], set()

    def normalize(node, depth=0):
        if depth > 64 or len(used_ids) >= FILE_LIMIT:
            raise ValueError("UI tree exceeds depth/node limit")
        if not isinstance(node, dict) or not isinstance(node.get("props"), dict):
            raise ValueError("UI node needs a props object")
        kind = node.get("type")
        if not isinstance(kind, str) or not kind:
            raise ValueError("UI node needs a type")
        identifier = str(node.get("compId", "anonymous_" + str(len(used_ids))))
        if identifier in used_ids:
            raise ValueError("Duplicate UI component ID")
        used_ids.add(identifier)
        props = dict(node["props"])
        for key in NUMBERS & props.keys():
            value = props[key]
            if isinstance(value, str):
                try:
                    value = float(value)
                except ValueError as error:
                    raise ValueError("Invalid numeric UI property: " + key) from error
            if type(value) not in (int, float) or not math.isfinite(value):
                raise ValueError("Invalid numeric UI property: " + key)
            if key in {"stateNum", "clipX", "clipY", "index", "fontSize"} and value != int(value):
                raise ValueError("Integer UI property required: " + key)
            props[key] = value
        for key in ("visible", "autoPlay"):
            if key in props and not isinstance(props[key], bool):
                raise ValueError("Boolean UI property required: " + key)
        binding = props.pop("var", None)
        if binding is not None and (not isinstance(binding, str) or not binding):
            raise ValueError("Variable binding must be a nonempty string")
        if binding:
            props["name"] = binding
            props["_$var"] = True
        props["_$id"], props["_$type"] = identifier, kind
        skin = props.get("skin")
        if skin == "":
            props.pop("skin")
        elif skin is not None:
            path = local_file(source / "laya/assets", skin)
            key = skin.lower()
            asset_path = path.relative_to(source).as_posix()
            if key in assets and assets[key]["path"] != asset_path:
                raise ValueError("Case-ambiguous skin path")
            assets[key] = {"path": asset_path}
        for key in ("runtime", "renderType", "label", "autoPlay", "mouseEnabled", "disabled"):
            if key in props and not (key == "autoPlay" and props[key] is False):
                warnings.append({"source_id":identifier,"code":"legacy-property-needs-adaptation","detail":key})
        animations = node.get("animations", [])
        if not isinstance(animations, list):
            raise ValueError("Animations must be an array")
        if any(not isinstance(a, dict) or a.get("nodes") for a in animations):
            warnings.append({"source_id":identifier,"code":"animation-not-translated","detail":"Retained in source-ui.json"})
        children = node.get("child", [])
        if not isinstance(children, list):
            raise ValueError("UI child must be an array")
        props["_$child"] = [normalize(child, depth+1) for child in children]
        return props

    normalized = normalize(data)
    inventory = {"source_version":source_version,"target_version":"4.7.2",
                 "settings":{"settings/PlayerSettings.json":{"resolution":{
                     "designWidth":normalized.get("width",800),"designHeight":normalized.get("height",600)}}},
                 "source_hashes":hashes}
    # Resolve links before entering the shared writer, including ProgressBar's
    # optional secondary skin; its omission remains a diagnostic, not a substitute.
    for asset in assets.values():
        path = local_file(source, asset["path"])
        if path.is_file():
            reject_link(path)
            secondary = path.with_stem(path.stem + "$bar")
            if secondary.exists() or secondary.is_symlink():
                local_file(source, secondary.relative_to(source).as_posix())
    output.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(prefix=".laya-ui-", dir=output.parent) as temporary:
        staged = Path(temporary) / "draft"
        staged.mkdir()
        report = write_static_scene(source, staged, normalized, assets, inventory, relative)
        report["source_schema"] = "legacy-ui"
        report["source_version_basis"] = evidence
        report["diagnostics"].extend(warnings)
        report["limits"] = ["Static .ui layout only; button callbacks/states, animations and gameplay need adaptation",
                            "Skin files use laya/assets; atlas-only/remote skins are not resolved",
                            "Text/font, nine-slice, auto-layout and container auto-size remain unverified"]
        (staged / "source-ui.json").write_text(json.dumps(data,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
        (staged / "draft-report.json").write_text(json.dumps(report,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
        staged.rename(output)
    return report
