"""Prepare explicit Creator 3.3 scene data for native Godot scene construction."""

import hashlib
import json
import math
from pathlib import Path
import shutil
import tempfile

from .creator_inspection import expand_uuid
from .creator_mesh import decode_mesh
from .creator_animation import bake_clip

PROJECT_SETTINGS = '''config_version=5
[application]
config/name="Creator scene migration draft"
[display]
window/size/viewport_width=720
window/size/viewport_height=1280
window/size/window_width_override=360
window/size/window_height_override=640
window/stretch/mode="canvas_items"
[rendering]
renderer/rendering_method="gl_compatibility"
environment/defaults/default_clear_color=Color(0.2,0.2,0.2,1)
'''


def prepare_scene(reader, scene_uuid: str, output: Path) -> dict:
    output = output.resolve()
    if output.exists() or output.is_relative_to(reader.project) or reader.project.is_relative_to(output):
        raise ValueError("Output must be a new directory separate from the source project.")
    scene_uuid = expand_uuid(scene_uuid)
    trees = {"scene": reader.expand(scene_uuid)}
    for uuid, asset in reader.assets.items():
        if asset["importer"] == "prefab" and Path(asset["path"]).suffix == ".prefab":
            trees[uuid] = reader.expand(uuid)
    meshes, materials, sprites, animations, textures, audio, hashes = {}, {}, {}, {}, {}, {}, {}
    particle_materials = {}
    particle_textures = set()
    missing = set()
    files = {}

    def asset_file(uuid):
        uuid = expand_uuid(uuid)
        entry = reader.assets.get(uuid)
        if not entry:
            missing.add(uuid)
            return None
        relative = Path(entry["path"])
        path = (reader.project / relative).resolve(strict=True)
        if not path.is_relative_to(reader.project) or not path.is_file():
            raise ValueError(f"Invalid source asset path: {relative}")
        target = "assets/" + relative.relative_to("assets").as_posix()
        files[target] = path
        hashes[relative.as_posix()] = hashlib.sha256(path.read_bytes()).hexdigest()
        return "res://" + target

    def texture(uuid):
        uuid = expand_uuid(uuid)
        if uuid not in textures:
            textures[uuid] = asset_file(uuid)

    def material(uuid, collection=None):
        if collection is None:
            collection = materials
        uuid = expand_uuid(uuid)
        if uuid in collection:
            return
        data = reader.document(uuid)
        if not isinstance(data, dict) or data.get("__type__") != "cc.Material":
            raise ValueError(f"Unsupported material representation: {uuid}")
        collection[uuid] = data
        for properties in data.get("_props", []):
            for value in properties.values():
                if isinstance(value, dict) and value.get("__expectedType__") == "cc.Texture2D":
                    texture(value["__uuid__"])
                    if collection is particle_materials:
                        particle_textures.add(expand_uuid(value["__uuid__"]))

    for tree in trees.values():
        for component in reader.nodes(tree):
            kind = component.get("type")
            properties = component.get("properties", {})
            if kind == "cc.MeshRenderer":
                uuid = expand_uuid(properties["_mesh"]["__uuid__"])
                if uuid not in meshes:
                    metadata = reader.document(uuid)
                    buffer = (reader.library / uuid[:2] / (uuid + ".bin")).resolve(strict=True)
                    if not buffer.is_relative_to(reader.library):
                        raise ValueError("Mesh buffer escapes the source library.")
                    meshes[uuid] = decode_mesh(metadata, buffer.read_bytes())
                    hashes["library/" + uuid + ".bin"] = hashlib.sha256(buffer.read_bytes()).hexdigest()
                for reference in properties.get("_materials", []):
                    if reference:
                        material(reference["__uuid__"])
            elif kind == "cc.Sprite" and properties.get("_spriteFrame"):
                uuid = expand_uuid(properties["_spriteFrame"]["__uuid__"])
                if uuid not in sprites:
                    sprites[uuid] = reader.document(uuid)["content"]
                    texture(sprites[uuid]["texture"])
            elif kind == "cc.Animation":
                for reference in properties.get("_clips", []):
                    if reference:
                        uuid = expand_uuid(reference["__uuid__"])
                        animations[uuid] = bake_clip(reader.document(uuid))
            elif kind == "cc.ParticleSystem":
                for reference in properties.get("_materials", []):
                    if reference:
                        material(reference["__uuid__"], particle_materials)
                renderer = properties.get("renderer", {})
                if renderer.get("_mainTexture"):
                    texture(renderer["_mainTexture"]["__uuid__"])
                    particle_textures.add(expand_uuid(renderer["_mainTexture"]["__uuid__"]))
    for uuid, asset in reader.assets.items():
        if asset["importer"] == "audio-clip":
            audio[uuid] = asset_file(uuid)
    physics_gravity = [0, -10, 0]
    source_version = None
    package_path = reader.project / "package.json"
    if package_path.is_file():
        if not package_path.resolve(strict=True).is_relative_to(reader.project):
            raise ValueError("Creator package metadata escapes the source project.")
        package_bytes = package_path.read_bytes()
        package = json.loads(package_bytes)
        if not isinstance(package, dict) or not isinstance(package.get("creator", {}), dict):
            raise ValueError("Invalid Creator package metadata.")
        source_version = package.get("creator", {}).get("version")
        if source_version is not None and not isinstance(source_version, str):
            raise ValueError("Invalid Creator package version.")
        hashes["package.json"] = hashlib.sha256(package_bytes).hexdigest()
    physics_path = reader.project / "settings/v2/packages/project.json"
    if physics_path.is_file():
        if not physics_path.resolve(strict=True).is_relative_to(reader.project):
            raise ValueError("Physics settings escape the source project.")
        physics_bytes = physics_path.read_bytes()
        physics = json.loads(physics_bytes).get("physics", {})
        gravity = physics.get("gravity", dict(zip("xyz", physics_gravity)))
        physics_gravity = [gravity[axis] for axis in "xyz"]
        if not all(type(value) in (int, float) and math.isfinite(value) for value in physics_gravity):
            raise ValueError("Invalid physics world gravity.")
        hashes["settings/v2/packages/project.json"] = hashlib.sha256(physics_bytes).hexdigest()
    # These hashes include the serialized dependencies actually read during expansion.
    for uuid, data in reader.cache.items():
        hashes["serialized/" + uuid] = hashlib.sha256(json.dumps(data, sort_keys=True, separators=(",", ":")).encode()).hexdigest()
    for name in ("LICENSE", "LICENSE.txt", "LICENSE.md", "SOURCE_LICENSE.txt", "NOTICE", "NOTICE.txt"):
        path = reader.project / name
        if path.is_file():
            resolved = path.resolve(strict=True)
            if not resolved.is_relative_to(reader.project):
                raise ValueError("Source notice escapes the source project.")
            files["source-notices/" + name] = resolved
    # File hashes alone miss import-time RGB changes near transparent borders.
    texture_imports = {textures[uuid]: {"compress/mode": 0, "detect_3d/compress_to": 0,
                                      "process/fix_alpha_border": False, "process/premult_alpha": False}
                       for uuid in sorted(particle_textures)
                       if textures.get(uuid) and Path(textures[uuid]).suffix.lower() == ".png"}
    payload = {"schema_version": 1, "trees": trees, "meshes": meshes, "materials": materials,
               "sprites": sprites, "textures": textures, "animations": animations, "audio": audio,
               "particle_materials": particle_materials, "particle_gravity": [0, -9.8, 0],
               "physics_gravity": physics_gravity, "texture_imports": texture_imports,
               "animation_clock": {"source_version": source_version, "first_update_zero": source_version == "3.3.2"},
               "source_creator_version": source_version}
    report = {"schema_version": 1, "method": "deterministic prefab expansion and imported static-mesh decoding",
              "verification": "not_run", "gameplay_conversion": "not_implemented", "source_hashes": hashes,
              "missing_assets": sorted(missing), "redistribution_review": "required for source assets",
              "counts": {key: len(value) for key, value in payload.items() if isinstance(value, dict)},
              "limits": ["Creator 3.3 serialized schema only", "Uncompressed static triangle meshes only",
                         "Particle fidelity, shader/color space, UI layout and full animation playback require runtime verification"]}
    output.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(prefix="creator-scene-", dir=output.parent) as temporary:
        staging = Path(temporary) / "project"
        staging.mkdir()
        for name, path in files.items():
            destination = staging / name
            destination.parent.mkdir(parents=True, exist_ok=True)
            shutil.copyfile(path, destination)
        for resource, parameters in texture_imports.items():
            sidecar = staging / (resource.removeprefix("res://") + ".import")
            settings = '\n'.join(f'{key}={str(value).lower()}' for key, value in parameters.items())
            sidecar.write_text('[remap]\nimporter="texture"\ntype="CompressedTexture2D"\n[params]\n' + settings + '\n', encoding="utf-8")
        (staging / "scene-data.json").write_text(json.dumps(payload, ensure_ascii=False, separators=(",", ":")), encoding="utf-8")
        (staging / "preparation-report.json").write_text(json.dumps(report, indent=2), encoding="utf-8")
        (staging / "project.godot").write_text(PROJECT_SETTINGS, encoding="utf-8")
        for name in ("creator_particles.gd", "creator_particle.gdshader", "creator_unlit.gdshader", "creator_animation_player.gd", "GODOT_LICENSE.txt"):
            shutil.copyfile(Path(__file__).parent / "runtime" / name, staging / name)
        staging.rename(output)
    return report
