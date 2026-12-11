"""Native geometry regression; requires installed Unity 2021.3 and Godot 4.6."""

import argparse
import hashlib
import json
from pathlib import Path
import re
import shutil
import subprocess
import sys
import struct
import wave

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
from draft_unity_sprites import draft
from inspect_unity_context import inspect
from import_engine_assets import fatal_importer_errors
from validation_workspace import validation_workspace


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ("unity", "godot", "workspace"):
        parser.add_argument("--" + name, type=Path, required=True)
    parser.add_argument("--ui", action="store_true", help="Also run optional UGUI reference-layout checks")
    args = parser.parse_args()
    args.workspace = args.workspace.resolve()
    with validation_workspace(args.workspace, protected=(ROOT, args.unity, args.godot)) as work:
        source = work / "source"
        shutil.copytree(ROOT / "tests/fixtures/unity-sprites", source / "Assets")
        audio_samples = [0, 8192, -16384, 24576] * 256
        with wave.open(str(source / "Assets/AudioProbe.wav"), "wb") as wav:
            wav.setparams((1, 2, 22050, 0, "NONE", "not compressed"))
            wav.writeframes(struct.pack("<" + "h" * len(audio_samples), *audio_samples))
        (source / "Assets/AudioProbe.wav.meta").write_text(
            "fileFormatVersion: 2\nguid: f4e3036eb55f431187d7fb1b03af1234\nAudioImporter:\n  serializedVersion: 6\n"
            "  defaultSettings:\n    loadType: 0\n    sampleRateSetting: 0\n    sampleRateOverride: 22050\n"
            "    compressionFormat: 0\n    quality: 1\n    conversionMode: 0\n  platformSettingOverrides: {}\n"
            "  forceToMono: 0\n  normalize: 0\n  preloadAudioData: 1\n  loadInBackground: 0\n", encoding="utf-8")
        shutil.copyfile(source / "Assets/AudioProbe.wav", source / "Assets/AudioStreaming.wav")
        (source / "Assets/AudioStreaming.wav.meta").write_text(
            (source / "Assets/AudioProbe.wav.meta").read_text().replace("f4e3036eb55f431187d7fb1b03af1234", "f4e3036eb55f431187d7fb1b03af5678")
            .replace("loadType: 0", "loadType: 2"), encoding="utf-8")
        if args.ui:
            shutil.copytree(ROOT / "tests/fixtures/unity-ui", source / "Assets", dirs_exist_ok=True)
        (source / "ProjectSettings").mkdir()
        (source / "ProjectSettings/ProjectVersion.txt").write_text("m_EditorVersion: 2021.3.45f2\n", encoding="utf-8")
        (source / "Packages").mkdir()
        dependencies = {"com.unity.modules.imageconversion": "1.0.0", "com.unity.modules.physics2d": "1.0.0", "com.unity.modules.audio": "1.0.0"}
        if args.ui:
            dependencies.update({"com.unity.ugui": "1.0.0", "com.unity.modules.ui": "1.0.0"})
        (source / "Packages/manifest.json").write_text(json.dumps({"dependencies": dependencies}), encoding="utf-8")
        build = subprocess.run([str(args.unity), "-batchmode", "-nographics", "-quit", "-projectPath", str(source),
            "-executeMethod", "BuildUIProbe.Build" if args.ui else "BuildContextProbe.Build", "-logFile", str(args.workspace / "fixture.log")], timeout=300)
        if build.returncode:
            raise RuntimeError("Native fixture failed; see fixture.log")
        context = work / "context"
        native_workspace = args.workspace / "context-inspection"
        try:
            report = inspect(source, args.unity, ["Assets/Probe.unity"], context, native_workspace, ui=args.ui, audio_pcm=True)
        finally:
            if (native_workspace / "unity-context.log").is_file():
                shutil.copyfile(native_workspace / "unity-context.log", args.workspace / "unity-context.log")
        scene_nodes = report["scenes"][0]["nodes"]
        clip = next(c for c in report["audio_clips"] if c["asset"] == "Assets/AudioProbe.wav")
        if clip["status"] != "exported" or (clip["frames"], clip["channels"], clip["sample_rate"]) != (1024, 1, 22050):
            raise RuntimeError("Imported PCM clip dimensions/status differ")
        decoded = struct.unpack("<1024f", (context / clip["file"]).read_bytes())
        if any(abs(a - b / 32768) > 1 / 32768 for a, b in zip(decoded, audio_samples)):
            raise RuntimeError("Imported PCM samples differ")
        unavailable = next(c for c in report["audio_clips"] if c["asset"] == "Assets/AudioStreaming.wav")
        if unavailable["status"] != "unavailable" or unavailable["load_type"] != "Streaming" or unavailable.get("file"):
            raise RuntimeError("Streaming clip was silently decoded or lost its unavailable status")
        (args.workspace / "audio-pcm.json").write_text(json.dumps({
            "passed": True, "engine": report["engine"], "clip": clip, "streaming_unavailable": unavailable,
            "helper_sha256": hashlib.sha256((ROOT / "src/anything_to_godot/helpers/UnityMigrationAudio.cs").read_bytes()).hexdigest(),
            "scope": "Native synthetic PCM WAV dependency export; not arbitrary codecs or player/mixer output",
        }, indent=2), encoding="utf-8")
        audio_sources = report["scenes"][0]["audio_sources"]
        if len(audio_sources) != 1 or not audio_sources[0]["enabled"]:
            raise RuntimeError("Native AudioSource inventory was lost")
        audio = {f["path"]: f for f in audio_sources[0]["fields"]}
        if (float(audio["m_Volume"]["value"]), float(audio["m_Pitch"]["value"]), audio["Loop"]["value"]) != (.25, 1.5, "true"):
            raise RuntimeError("Native AudioSource parameters differ from the fixture")
        if any(audio[name]["value"] != "null" for name in ["m_audioClip", "OutputAudioMixerGroup"]):
            raise RuntimeError("Null AudioSource routes were not preserved")
        (args.workspace / "audio-context.json").write_text(json.dumps({
            "native_fields_passed": True, "engine": report["engine"], "audio_sources": audio_sources,
            "helper_sha256": hashlib.sha256((ROOT / "src/anything_to_godot/helpers/UnityMigrationContext.cs").read_bytes()).hexdigest(),
            "scope": "Saved AudioSource fields and null clip/mixer routes; not mixer DSP or audible output",
        }, indent=2), encoding="utf-8")
        node_ids = {n["object_id"] for n in scene_nodes}
        if any(n["parent_id"] and n["parent_id"] not in node_ids for n in scene_nodes):
            raise RuntimeError("Native parent identity escaped the saved scene")
        if not any(n["parent_id"] for n in scene_nodes):
            raise RuntimeError("Authored child parent identities were lost")
        enabled = [s for s in report["build_scenes"] if s["enabled"]]
        if [s["build_index"] for s in enabled] != list(range(len(enabled))):
            raise RuntimeError("Native enabled scene indices are not contiguous")
        component = next(c for c in report["scenes"][0]["components"] if c["script"] == "Assets/ContextProbe.cs")
        fields = {f["path"]: f for f in component["fields"]}
        if fields["score"]["value"] != "37" or fields["target"]["value"] != "resolved":
            raise RuntimeError("Native hidden field/reference inspection regressed")
        shutil.copyfile(context / "unity-context.json", args.workspace / "unity-context.json")
        shutil.copyfile(source / "Assets/SpriteProbeExpected.json", args.workspace / "source-pixels.json")
        if args.ui:
            title = next(r for r in report["scenes"][0]["ui"]["rects"] if r["hierarchy"].endswith("OverlayConstant/0:Title"))
            if abs(title["screen_corners"][1]["x"] - 30) > .002 or abs(title["screen_corners"][1]["y"] - 45) > .002:
                raise RuntimeError("Reference overlay normalization does not match the authored pixel layout")
            if abs(title["text"]["color"]["a"] - .4) > .000001:
                raise RuntimeError("Native inherited CanvasGroup alpha differs from authored UI state")
        drafted = draft(source, context / "unity-context.json", "Assets/Probe.unity", work / "target", work / "draft-workspace", camera=True, ui=args.ui)
        if args.ui and drafted["ui"]["text_count"] != 2:
            raise RuntimeError("Both native reference Text fixtures must be drafted")
        if args.ui and drafted["ui"]["image_count"] != 5:
            raise RuntimeError("All five authored Image mesh fixtures must be drafted")
        project = work / "target"
        for name in ("Sprites.tscn", "sprite-draft-report.json"):
            shutil.copyfile(project / name, args.workspace / name)
        if args.ui:
            shutil.copyfile(project / "UI.tscn", args.workspace / "UI.tscn")
        imported = subprocess.run([str(args.godot), "--headless", "--editor", "--path", str(project), "--import"], capture_output=True, timeout=90)
        (args.workspace / "import.log").write_bytes(imported.stdout + imported.stderr)
        if imported.returncode or fatal_importer_errors(imported.stdout, imported.stderr):
            raise RuntimeError("Godot import failed; see import.log")
        command = [str(args.godot), "--headless", "--path", str(project), "--script", str(ROOT / "tests/engine/check_unity_sprites.gd"), "--", str(context / "unity-context.json")]
        original = (project / "Sprites.tscn").read_text(encoding="utf-8")
        original_ui = (project / "UI.tscn").read_text(encoding="utf-8") if args.ui else None
        cases = ["observed", "negative", "camera-negative", "tint-negative"] + (["ui-negative", "image-negative"] if args.ui else [])
        for label in cases:
            negative = label != "observed"
            scene = project / "Sprites.tscn"
            if args.ui:
                (project / "UI.tscn").write_text(original_ui, encoding="utf-8")
            if negative:
                changed = re.sub(r"zoom = Vector2\([^)]*\)", "zoom = Vector2(1, 1)", original, count=1) if label == "camera-negative" else re.sub(r"offset = Vector2\([^)]*\)", "offset = Vector2(0, 0)", original, count=1)
                if label == "tint-negative":
                    changed = re.sub(r"modulate = Color\([^)]*\)", "modulate = Color(1, 1, 1, 1)", original, count=1)
                if label in ("ui-negative", "image-negative"):
                    scene.write_text(original, encoding="utf-8")
                    ui_scene = project / "UI.tscn"
                    if label == "ui-negative":
                        changed_ui = re.sub(r'^text = .*$', 'text = "Incorrect UI content"', original_ui, count=1, flags=re.MULTILINE)
                    else:
                        changed_ui = re.sub(r'points = PackedVector2Array\(([^,]+),', lambda m: 'points = PackedVector2Array(' + str(float(m.group(1)) + 5) + ',', original_ui, count=1)
                    if changed_ui == original_ui:
                        raise RuntimeError("UI negative control did not modify content")
                    ui_scene.write_text(changed_ui, encoding="utf-8")
                elif changed == original:
                    raise RuntimeError("Negative control did not modify the scene")
                else:
                    scene.write_text(changed, encoding="utf-8")
            receipt = args.workspace / (label + ".json")
            receipt.unlink(missing_ok=True)
            try:
                checked = subprocess.run([*command, str(receipt), str(args.workspace / "source-pixels.json")], capture_output=True, timeout=30)
            except subprocess.TimeoutExpired as error:
                (args.workspace / (label + ".log")).write_bytes((error.stdout or b"") + (error.stderr or b""))
                raise RuntimeError("Geometry control timed out: " + label) from error
            (args.workspace / (label + ".log")).write_bytes(checked.stdout + checked.stderr)
            if checked.returncode != int(negative) or fatal_importer_errors(checked.stdout, checked.stderr):
                raise RuntimeError("Unexpected geometry control result: " + label)
            result = json.loads(receipt.read_text(encoding="utf-8"))
            if result["passed"] == negative or len(result["sprites"]) != 3:
                raise RuntimeError("Invalid native geometry receipt")
        if report["behavior_verified"]:
            raise RuntimeError("Context cannot claim gameplay verification")
    print("Native Sprite checks and optional reference UI checks passed, including negative controls; scratch cleaned")


if __name__ == "__main__":
    main()
