"""Expand Creator 3.3 serialized prefab instances without guessing inherited values."""

import copy
from pathlib import Path
import re

from .creator_inspection import expand_uuid, read_json


class PrefabReader:
    def __init__(self, project: Path, library: Path, assets: dict, script_types: dict):
        self.project = project.resolve(strict=True)
        self.library = library.resolve(strict=True)
        self.assets = assets
        self.script_types = script_types
        self.cache = {}

    def document(self, uuid: str):
        uuid = expand_uuid(uuid)
        if uuid in self.cache:
            return self.cache[uuid]
        if not re.fullmatch(r"[0-9a-f-]{36}(?:@[0-9a-f]+)?", uuid):
            raise ValueError(f"Unsupported asset ID: {uuid}")
        path = self.library / uuid[:2] / (uuid + ".json")
        if path.exists() and not path.resolve(strict=True).is_relative_to(self.library):
            raise ValueError("Imported asset path escapes the source library.")
        if not path.exists():
            entry = self.assets.get(uuid)
            if not entry:
                raise ValueError(f"Missing serialized asset: {uuid}")
            path = (self.project / entry["path"]).resolve(strict=True)
            if not path.is_relative_to(self.project):
                raise ValueError("Asset path escapes the source project.")
        data, _digest = read_json(path)
        self.cache[uuid] = data
        return data

    def nodes(self, root):
        yield root
        for component in root.get("components", []):
            yield component
        for child in root.get("children", []):
            yield from self.nodes(child)

    def target(self, root, ids):
        scope = [root]
        for file_id in ids:
            candidates = [item for parent in scope for item in self.nodes(parent) if file_id in item["file_ids"]]
            if len(candidates) != 1:
                raise ValueError(f"Ambiguous or missing prefab target: {ids}")
            scope = candidates
        return scope[0]

    def source_target(self, root, source_id):
        matches = [item for item in self.nodes(root) if source_id in item["source_ids"]]
        if len(matches) != 1:
            raise ValueError(f"Ambiguous or missing source reference: {source_id}")
        return matches[0]

    def assign(self, target, path, value):
        container = target["properties"]
        if not path:
            raise ValueError("Empty prefab override path.")
        for key in path[:-1]:
            container = container[int(key)] if isinstance(container, list) else container[key]
        key = int(path[-1]) if isinstance(container, list) else path[-1]
        container[key] = copy.deepcopy(value)

    def expand(self, uuid: str, stack=()):
        uuid = expand_uuid(uuid)
        if uuid in stack or len(stack) > 64:
            raise ValueError("Cyclic or excessively nested prefab dependency.")
        data = self.document(uuid)
        if not isinstance(data, list) or not data or not isinstance(data[0], dict):
            raise ValueError(f"Expected a prefab/scene object array: {uuid}")
        root_ref = data[0].get("data", data[0].get("scene"))
        if not isinstance(root_ref, dict) or "__id__" not in root_ref:
            raise ValueError(f"Missing prefab/scene root: {uuid}")

        def item(ref):
            index = ref["__id__"]
            if type(index) is not int or not 0 <= index < len(data):
                raise ValueError("Invalid local prefab reference.")
            return data[index]

        def value(obj, visited=()):
            if isinstance(obj, list):
                return [value(child, visited) for child in obj]
            if not isinstance(obj, dict):
                return obj
            if "__id__" in obj:
                index = obj["__id__"]
                target = item(obj)
                if target.get("__type__") in {"cc.Node", "cc.Scene"}:
                    return {"node_ref": f"{uuid}#{index}"}
                if "node" in target:
                    return {"component_ref": f"{uuid}#{index}"}
                if index in visited:
                    return {"object_ref": f"{uuid}#{index}"}
                return value(target, visited + (index,))
            return {key: value(child, visited) for key, child in obj.items()}

        def file_ids(obj, key):
            ref = obj.get(key)
            return [item(ref)["fileId"]] if ref and item(ref).get("fileId") else []

        def build(index, ancestors=()):
            if index in ancestors or len(ancestors) > 64:
                raise ValueError("Cyclic or excessively nested node hierarchy.")
            obj = item({"__id__": index})
            info = item(obj["_prefab"]) if obj.get("_prefab") else {}
            if info.get("instance"):
                result = self.expand(info["asset"]["__uuid__"], stack + (uuid,))
                instance = item(info["instance"])
                result["source_ids"].append(f"{uuid}#{index}")
                if info.get("fileId") not in result["file_ids"]:
                    result["file_ids"].append(info.get("fileId"))
                for override_ref in instance.get("propertyOverrides", []):
                    override = item(override_ref)
                    ids = item(override["targetInfo"])["localID"]
                    self.assign(self.target(result, ids), override["propertyPath"], value(override["value"]))
                if instance.get("mountedChildren") or instance.get("mountedComponents") or instance.get("removedComponents"):
                    raise ValueError("Mounted/removed prefab members require an explicit migration rule.")
                return result
            result = {"source_ids": [f"{uuid}#{index}"], "file_ids": file_ids(obj, "_prefab"),
                      "properties": {key: value(child) for key, child in obj.items() if key not in {"_children", "_components", "_parent", "_prefab"}},
                      "components": [], "children": []}
            for ref in obj.get("_components", []):
                component = item(ref)
                kind = component["__type__"]
                result["components"].append({"source_ids": [f"{uuid}#{ref['__id__']}"], "file_ids": file_ids(component, "__prefab"),
                    "type": kind, "script": self.script_types.get(kind),
                    "properties": {key: value(child) for key, child in component.items() if key not in {"node", "__prefab"}}})
            for ref in obj.get("_children", []):
                result["children"].append(build(ref["__id__"], ancestors + (index,)))
            return result

        root = build(root_ref["__id__"])
        # Nested instances can be serialized outside _children, scoped by prefabRootNode.
        pending = []
        for index, obj in enumerate(data):
            if obj.get("__type__") != "cc.Node" or not obj.get("_prefab"):
                continue
            info = item(obj["_prefab"])
            instance = item(info["instance"]) if info.get("instance") else {}
            if instance.get("prefabRootNode") and not any(f"{uuid}#{index}" in n["source_ids"] for n in self.nodes(root)):
                pending.append((index, info, instance))
        while pending:
            remaining = []
            for index, info, instance in pending:
                source_id = f"{uuid}#{instance['prefabRootNode']['__id__']}"
                candidates = [n for n in self.nodes(root) if source_id in n["source_ids"]]
                if len(candidates) != 1:
                    remaining.append((index, info, instance))
                    continue
                old = self.target(candidates[0], [info["fileId"]])
                replacement = build(index)
                replacement["source_ids"] = list(dict.fromkeys(old["source_ids"] + replacement["source_ids"]))
                old.clear()
                old.update(replacement)
            if len(remaining) == len(pending):
                raise ValueError("Unresolved nested prefab instance roots.")
            pending = remaining
        root_info = item(data[root_ref["__id__"]]["_prefab"]) if data[root_ref["__id__"]].get("_prefab") else {}
        for ref in root_info.get("targetOverrides", []):
            override = item(ref)
            source = self.source_target(root, f"{uuid}#{override['source']['__id__']}")
            if override.get("sourceInfo"):
                source = self.target(source, item(override["sourceInfo"])["localID"])
            target = self.source_target(root, f"{uuid}#{override['target']['__id__']}")
            if override.get("targetInfo"):
                target = self.target(target, item(override["targetInfo"])["localID"])
            reference_type = "component_ref" if "type" in target else "node_ref"
            self.assign(source, override["propertyPath"], {reference_type: target["source_ids"][0]})
        return root
