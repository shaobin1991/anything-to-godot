"""Convert the supported Cocos2d-x plist effects without approximating parameters."""
import argparse
import base64
import hashlib
import json
from pathlib import Path
import plistlib
import sys
import zlib

ROOT = None
SOURCE = None
OUTPUT = None
ASSETS = None
TEXTURES = None
MAX_TEXTURE_BYTES = 64 * 1024 * 1024


class UncoveredParticleFeature(ValueError):
    def __init__(self, code, message):
        super().__init__(message)
        self.code = code


def embedded_png(value):
    compressed = base64.b64decode("".join(value.split()), validate=True)
    decoder = zlib.decompressobj(15 + 32)
    data = decoder.decompress(compressed, MAX_TEXTURE_BYTES + 1)
    if len(data) > MAX_TEXTURE_BYTES or not decoder.eof or decoder.unused_data:
        raise ValueError("Embedded texture is oversized, truncated or contains trailing data")
    if not data.startswith(b"\x89PNG\r\n\x1a\n"):
        raise UncoveredParticleFeature("embedded_texture_format", "The converter currently covers embedded PNG textures only")
    return data


def preset_text(definition, name):
    p = definition["properties"]
    fields = {"blend_mode": int(p["blendFuncDestination"] == 1),
              "max_particles": int(p["maxParticles"]), "lifetime": p["particleLifespan"],
              "lifetime_variance": p["particleLifespanVariance"], "duration": p["duration"],
              "direction_degrees": -p["angle"], "direction_variance": p["angleVariance"],
              "speed": p["speed"], "speed_variance": p["speedVariance"],
              "radial_acceleration": p["radialAcceleration"], "radial_acceleration_variance": p["radialAccelVariance"],
              "tangential_acceleration": -p["tangentialAcceleration"], "tangential_acceleration_variance": p["tangentialAccelVariance"],
              "start_size": p["startParticleSize"], "start_size_variance": p["startParticleSizeVariance"],
              "end_size": p["finishParticleSize"], "end_size_variance": p["finishParticleSizeVariance"],
              "start_rotation_degrees": p["rotationStart"], "start_rotation_variance": p["rotationStartVariance"],
              "end_rotation_degrees": p["rotationEnd"], "end_rotation_variance": p["rotationEndVariance"],
              "rotation_is_direction": bool(p.get("rotationIsDir", False))}
    if int(p["emitterType"]) == 1:
        fields.update(emitter_mode=1, start_radius=p["maxRadius"],
                      start_radius_variance=p["maxRadiusVariance"], end_radius=p["minRadius"],
                      end_radius_variance=p["minRadiusVariance"],
                      orbit_speed_degrees=-p["rotatePerSecond"],
                      orbit_speed_variance=p["rotatePerSecondVariance"])
    result = '[gd_resource type="Resource" script_class="CocosParticlePreset" load_steps=3 format=3]\n\n'
    result += '[ext_resource type="Script" path="res://cocos_particles/particle_preset.gd" id="1"]\n'
    result += f'[ext_resource type="Texture2D" path={json.dumps(definition["texture"])} id="2"]\n\n'
    result += f'[resource]\nresource_name = {json.dumps(name)}\nscript = ExtResource("1")\ntexture = ExtResource("2")\n'
    result += ''.join(f'{key} = {json.dumps(value)}\n' for key, value in fields.items())
    result += f'position_variance = Vector2({p["sourcePositionVariancex"]}, {p["sourcePositionVariancey"]})\n'
    result += f'gravity = Vector2({p["gravityx"]}, {-p["gravityy"]})\n'
    for field, prefix in (("start_color", "startColor"), ("start_color_variance", "startColorVariance"),
                          ("end_color", "finishColor"), ("end_color_variance", "finishColorVariance")):
        result += f'{field} = Color(' + ', '.join(str(p[prefix + channel]) for channel in ("Red", "Green", "Blue", "Alpha")) + ')\n'
    result += f'source_position = Vector2({p["sourcePositionx"]}, {-p["sourcePositiony"]})\n'
    result += f'source_sha256 = {json.dumps(definition["source_sha256"])}\n'
    result += f'y_coordinate_flipped = {int(p.get("yCoordFlipped", 1))}\n'
    return result


def scene_text(name, definition):
    p = definition["properties"]
    return ('[gd_scene load_steps=3 format=3]\n\n'
            '[ext_resource type="Script" path="res://cocos_particles/particles.gd" id="1"]\n'
            f'[ext_resource type="Resource" path="res://effects/{name}.tres" id="2"]\n\n'
            f'[node name="{name}" type="Node2D"]\nposition = Vector2({p["sourcePositionx"]}, {-p["sourcePositiony"]})\n'
            'script = ExtResource("1")\npreset = ExtResource("2")\n')


def converted():
    effects = {}
    embedded = {}
    for path in sorted(SOURCE.glob("*.plist")):
        values = plistlib.loads(path.read_bytes())
        # Older official plists omit spin fields; Cocos Value defaults them to zero.
        for key in ("rotationStart", "rotationStartVariance", "rotationEnd", "rotationEndVariance"):
            values.setdefault(key, 0.0)
        if values["emitterType"] not in (0, 1):
            raise ValueError(f"{path.name}: invalid emitterType")
        if values["emitterType"] == 1:
            if values.get("configName"):
                raise UncoveredParticleFeature("particle_designer_config", f"{path.name}: named Particle Designer schema is not covered")
            for key in ("maxRadius", "maxRadiusVariance", "minRadius", "minRadiusVariance",
                        "rotatePerSecond", "rotatePerSecondVariance", "gravityx", "gravityy",
                        "speed", "speedVariance", "radialAcceleration", "radialAccelVariance",
                        "tangentialAcceleration", "tangentialAccelVariance"):
                values.setdefault(key, 0.0)
        blend = [values["blendFuncSource"], values["blendFuncDestination"]]
        if blend not in ([1, 771], [770, 1]):
            raise UncoveredParticleFeature("blend_factors", f"{path.name}: GL blend factors {blend} are not yet covered by this converter")
        texture = TEXTURES / Path(values["textureFileName"]).name
        if not texture.is_file():
            if not values.get("textureImageData"):
                raise ValueError(f"{path.name}: missing external or embedded texture")
            texture = TEXTURES / "_embedded" / (path.stem + ".png")
            image = embedded_png(values["textureImageData"])
            if texture.exists() and texture.read_bytes() != image:
                raise ValueError(f"Refusing to overwrite modified embedded texture: {texture}")
            embedded[texture] = image
        if values["particleLifespan"] <= 0 or values["maxParticles"] <= 0:
            raise ValueError(f"{path.name}: invalid life/capacity")
        # Retain independent start/end variances, negative speeds and source units.
        properties = {k: v for k, v in values.items() if k != "textureImageData"}
        effects[path.stem] = {"properties": properties,
                              "texture": "res://" + texture.relative_to(ROOT).as_posix(),
                              "source_sha256": hashlib.sha256(path.read_bytes()).hexdigest()}
    return {"format": 1, "effects": effects}, embedded


def main():
    parser = argparse.ArgumentParser()
    global ROOT, SOURCE, OUTPUT, ASSETS, TEXTURES
    parser.add_argument('--source', required=True, type=Path, help='Directory containing gravity or radius emitter plists')
    parser.add_argument('--project', required=True, type=Path, help='Existing target Godot project')
    parser.add_argument('--textures', required=True, type=Path, help='Already prepared texture directory inside target')
    parser.add_argument("--check", action="store_true")
    args = parser.parse_args()
    ROOT = args.project.resolve()
    SOURCE = args.source.resolve()
    TEXTURES = args.textures.resolve()
    OUTPUT = ROOT / 'data/particles.json'
    ASSETS = ROOT / 'effects'
    if not (ROOT / 'project.godot').is_file() or not SOURCE.is_dir():
        parser.error('Provide an existing Godot project and source directory')
    if ROOT.is_relative_to(SOURCE) or SOURCE.is_relative_to(ROOT):
        parser.error('--source and --project must be independent directories')
    if not TEXTURES.is_relative_to(ROOT):
        parser.error('--textures must be inside --project')
    if not list(SOURCE.glob('*.plist')):
        parser.error('No particle plists found')
    data, embedded = converted()
    for texture, image in embedded.items():
        if args.check:
            if not texture.is_file() or texture.read_bytes() != image:
                raise SystemExit(f"Embedded texture differs: {texture}")
        else:
            texture.parent.mkdir(parents=True, exist_ok=True)
            texture.write_bytes(image)
    runtime = Path(__file__).resolve().parents[1] / 'src/anything_to_godot/runtime/cocos_particles'
    import shutil
    if not args.check:
        OUTPUT.parent.mkdir(parents=True, exist_ok=True)
        target = ROOT / 'cocos_particles'
        target.mkdir(exist_ok=True)
        for source in runtime.iterdir():
            destination = target / source.name
            if destination.exists() and destination.read_bytes() != source.read_bytes():
                raise RuntimeError(f'Refusing to overwrite modified runtime: {destination}')
            shutil.copyfile(source, destination)
    text = json.dumps(data, ensure_ascii=False, indent=2) + "\n"
    if args.check:
        if OUTPUT.read_text(encoding="utf-8") != text:
            raise SystemExit("Particle descriptors differ from source; run scripts/convert_cocos_particles.py")
    else:
        OUTPUT.write_text(text, encoding="utf-8")
    if not args.check:
        (ASSETS / "source").mkdir(parents=True, exist_ok=True)
    for effect, definition in data["effects"].items():
        name = effect
        baseline = ASSETS / "source" / (name + ".tres")
        content = preset_text(definition, name)
        if args.check:
            if not baseline.is_file() or baseline.read_text(encoding="utf-8") != content:
                raise SystemExit(f"Generated particle baseline differs: {baseline}")
        else:
            baseline.write_text(content, encoding="utf-8")
        # Editable assets are seeded once, and never overwritten by conversion.
        for path, initial in ((ASSETS / (name + ".tres"), content), (ASSETS / (name + ".tscn"), scene_text(name, definition))):
            if not path.exists():
                if args.check:
                    raise SystemExit(f"Editable particle asset is missing: {path}")
                path.write_text(initial, encoding="utf-8")
    print(f"Particle plist conversion: {len(data['effects'])} baselines checked/generated; editable assets preserved")


if __name__ == "__main__":
    try:
        main()
    except UncoveredParticleFeature as exc:
        print(json.dumps({"status": "uncovered", "reason_code": exc.code, "message": str(exc)}), file=sys.stderr)
        raise SystemExit(3)
    except (ValueError, KeyError, zlib.error, plistlib.InvalidFileException) as exc:
        print(json.dumps({"status": "invalid_input", "message": str(exc)}), file=sys.stderr)
        raise SystemExit(2)
