"""Inspect selected Unity scenes in a disposable project, never the source editor tree."""

import argparse
import hashlib
import json
import os
from pathlib import Path, PurePosixPath
import shutil
import subprocess

from .validation_workspace import publish_directory, validation_workspace

from . import PRODUCT_ROOT


def inventory(root):
    result = {}
    for folder in ("Assets", "Packages", "ProjectSettings"):
        base = root / folder
        if base.is_symlink() or base.resolve() != base.absolute():
            raise ValueError(f"Redirected source directory: {base}")
        for path in sorted(base.rglob("*")):
            if path.is_symlink() or path.resolve() != path.absolute():
                raise ValueError(f"Redirected source entry: {path}")
            if path.is_file():
                result[path.relative_to(root).as_posix()] = hashlib.sha256(path.read_bytes()).hexdigest()
    return result


def validate_audio_pcm(report, staged):
    """Reject invalid optional native artifacts before publishing them."""
    for clip in report.get("audio_clips", []):
        if not isinstance(clip, dict) or clip.get("status") not in ("exported", "unavailable"):
            raise RuntimeError("Invalid audio PCM receipt.")
        if clip.get("status") != "exported":
            continue
        name = clip.get("file", "")
        if not isinstance(name, str):
            raise RuntimeError("Invalid audio PCM receipt.")
        path = staged / name
        dimensions = [clip.get(key) for key in ("frames", "channels", "sample_rate")]
        if ("\\" in name or ":" in name or len(PurePosixPath(name).parts) != 2 or not name.startswith("audio/")
                or path.suffix != ".f32" or not path.resolve().is_relative_to(staged.resolve())
                or path.is_symlink() or not path.is_file()
                or any(type(v) is not int or v < 1 for v in dimensions)):
            raise RuntimeError("Invalid audio PCM receipt.")
        frames, channels, _ = dimensions
        if (frames * channels > 16000000 or path.stat().st_size != frames * channels * 4
                or hashlib.sha256(path.read_bytes()).hexdigest() != clip.get("sha256")):
            raise RuntimeError("Audio PCM size/hash mismatch.")


def inspect(source, unity, scenes, output, workspace, width=1280, height=720, ui=False, audio_pcm=False):
    if any(type(v) is not int or not 1 <= v <= 8192 for v in (width, height)):
        raise ValueError("Inspection dimensions must be integers from 1 to 8192")
    source, unity, output, workspace = [Path(p).resolve() for p in (source, unity, output, workspace)]
    product = PRODUCT_ROOT
    if not (source / "Assets").is_dir() or not (source / "ProjectSettings/ProjectVersion.txt").is_file():
        raise ValueError("Source must be a Unity project with Assets and ProjectSettings.")
    for protected in (source, product, workspace):
        if output.is_relative_to(protected) or protected.is_relative_to(output):
            raise ValueError("Output overlaps source, product or workspace.")
    if output.exists():
        raise FileExistsError(output)
    if not unity.is_file():
        raise ValueError("Supply an installed Unity editor executable.")
    for scene in scenes:
        path = source / scene
        if not scene.startswith("Assets/") or path.suffix != ".unity" or not path.is_file() or not path.resolve().is_relative_to(source / "Assets"):
            raise ValueError(f"Select a saved Assets/*.unity scene: {scene}")
    before = inventory(source)
    with validation_workspace(workspace, protected=(source, product, output)) as work:
        project = work / "project"
        for name in ("Assets", "Packages", "ProjectSettings"):
            if (source / name).is_dir():
                shutil.copytree(source / name, project / name)
        # Fixed injected path avoids silently replacing an existing source script.
        editor = project / "Assets/AnythingToGodotContext/Editor"
        if editor.parent.exists():
            raise ValueError("Reserved Assets/AnythingToGodotContext already exists.")
        editor.mkdir(parents=True)
        shutil.copyfile(Path(__file__).with_name("UnityMigrationContext.cs"), editor / "UnityMigrationContext.cs")
        if ui:
            shutil.copyfile(Path(__file__).with_name("UnityMigrationUI.cs"), editor / "UnityMigrationUI.cs")
        if audio_pcm:
            shutil.copyfile(Path(__file__).with_name("UnityMigrationAudio.cs"), editor / "UnityMigrationAudio.cs")
        staged = work / "result"
        staged.mkdir()
        request = work / "request.json"
        request.write_text(json.dumps({"scenes": scenes, "output": str(staged / "unity-context.json"), "width": width, "height": height, "ui": ui, "audio_pcm": audio_pcm, "build_settings_in_source": "ProjectSettings/EditorBuildSettings.asset" in before}), encoding="utf-8")
        env = dict(os.environ, X2G_CONTEXT_REQUEST=str(request), X2G_DISPOSABLE_PROJECT="1")
        # Unity callbacks/package imports can run code; inspect only trusted projects.
        process = subprocess.run([str(unity), "-batchmode", "-nographics", "-projectPath", str(project),
            "-executeMethod", "UnityMigrationContext.Export", "-logFile", str(workspace / "unity-context.log")],
            env=env, timeout=900, check=False, stdout=subprocess.DEVNULL, stderr=subprocess.STDOUT)
        if inventory(source) != before:
            raise RuntimeError("Source changed during inspection; result not published.")
        report_path = staged / "unity-context.json"
        if process.returncode != 0 or not report_path.is_file():
            raise RuntimeError(f"Unity context export failed ({process.returncode}); see workspace/unity-context.log.")
        report = json.loads(report_path.read_text(encoding="utf-8-sig"))
        if report.get("schema_version") != 1 or [s["asset"] for s in report["scenes"]] != scenes:
            raise RuntimeError("Unexpected Unity context receipt.")
        if audio_pcm:
            if not isinstance(report.get("audio_clips"), list):
                raise RuntimeError("Missing audio PCM receipt.")
            validate_audio_pcm(report, staged)
        (staged / "source-inventory.json").write_text(json.dumps(before, indent=2), encoding="utf-8")
        output.parent.mkdir(parents=True, exist_ok=True)
        publish_directory(staged, output)
    return report


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--source", required=True)
    parser.add_argument("--unity", required=True)
    parser.add_argument("--scene", action="append", required=True, help="Repeat for selected Assets/*.unity paths")
    parser.add_argument("--output", required=True)
    parser.add_argument("--workspace", required=True)
    parser.add_argument("--width", type=int, default=1280, help="Native camera projection reference width")
    parser.add_argument("--height", type=int, default=720, help="Native camera projection reference height")
    parser.add_argument("--ui", action="store_true", help="Inspect reference overlay layout; requires the source UGUI package")
    parser.add_argument("--audio-pcm", action="store_true", help="Export readable imported AudioClips as float32 PCM; requires the source Audio module")
    args = parser.parse_args(argv)
    report = inspect(args.source, args.unity, args.scene, args.output, args.workspace, args.width, args.height, args.ui, args.audio_pcm)
    print(json.dumps({"output": args.output, "scenes": len(report["scenes"]), "behavior_verified": False}))


if __name__ == "__main__":
    main()
