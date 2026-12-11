"""Prepare a fresh, external Windows Cocos2d-x scene-capture host without executing it."""

import argparse
import hashlib
import json
from pathlib import Path
import re
import shutil
import tempfile

from validation_workspace import publish_directory

ROOT = Path(__file__).resolve().parents[1]
TEMPLATES = Path(__file__).resolve().parent / "native/cocos2dx_offscreen"


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def prepare(engine_root, output, *, classes=None, scene_header=None, scene_class=None,
            license_file=None, resources=None, width=960, height=640, frames=1):
    engine = Path(engine_root).resolve(strict=True)
    destination = Path(output)
    if destination.exists() or destination.is_symlink():
        raise ValueError("Output must be new; existing hosts and results are never overwritten")
    destination = destination.resolve()
    if not all((engine / name).is_file() for name in ["cocos/CMakeLists.txt", "cocos/cocos2d.h",
                  "external/glfw3/include/win32/glfw3.h"]):
        raise ValueError("Supply the Windows Cocos2d-x SDK, including CMake and GLFW dependencies")

    profile = "modern"
    if not (engine / "cmake/Modules/CocosBuildSet.cmake").is_file():
        version_file = engine / "cocos/cocos2d.cpp"
        if not ((engine / "cmake/Modules/CocosBuildHelpers.cmake").is_file()
                and (engine / "CMakeLists.txt").is_file() and version_file.is_file()
                and '"cocos2d-x-3.16"' in version_file.read_text(encoding="utf-8")):
            raise ValueError("Unsupported SDK build layout; expected modern modules or Cocos2d-x 3.16")
        profile = "legacy-3.16"
    if any(type(v) is not int or not low <= v <= high for v, low, high in
           [(width, 64, 4096), (height, 64, 4096), (frames, 0, 600)]):
        raise ValueError("Expected width/height 64..4096 and extra frames 0..600")
    if not classes and any([scene_header, scene_class, license_file, resources]):
        raise ValueError("Scene options require --classes; omit all for the marker smoke scene")
    inputs = [ROOT, engine]
    files, copied = [], []
    if classes:
        classes = Path(classes).resolve(strict=True)
        if (not classes.is_dir() or not scene_header or not re.fullmatch(r"[A-Za-z_][A-Za-z0-9_/]*[.]h", scene_header)
                or not scene_class or not re.fullmatch(r"[A-Za-z_][A-Za-z0-9_]*(?:::[A-Za-z_][A-Za-z0-9_]*)*", scene_class)
                or not (classes / scene_header).is_file() or not license_file):
            raise ValueError("Provide Classes, an existing relative .h, a C++ class and --license-file")
        license_file = Path(license_file).resolve(strict=True)
        inputs.extend([classes, license_file])
        for path in sorted(classes.rglob("*")):
            if path.is_symlink() or not path.resolve().is_relative_to(classes):
                raise ValueError("Source redirects are unsupported")
            if path.is_file() and path.suffix in {".cpp", ".cc", ".cxx", ".h", ".hpp", ".inl"}:
                if path.name != "AppDelegate.cpp":
                    files.append((path, Path("Classes") / path.relative_to(classes)))
    if resources:
        resources = Path(resources).resolve(strict=True)
        if not resources.is_dir(): raise ValueError("Resources must be a directory")
        inputs.append(resources)
        for path in sorted(resources.rglob("*")):
            if path.is_symlink() or not path.resolve().is_relative_to(resources):
                raise ValueError("Resource redirects are unsupported")
            if path.is_file(): files.append((path, Path("Resources") / path.relative_to(resources)))
    for protected in inputs:
        if destination.is_relative_to(protected) or protected.is_relative_to(destination):
            raise ValueError("Output overlaps protected source, SDK, license or tool checkout")
    if any(c in str(path) for path in [engine, destination] for c in [';', '$', '"', '\n', '\r']):
        raise ValueError("CMake paths cannot contain semicolons, dollar signs, quotes or newlines")
    values = {"ENGINE": engine.as_posix(), "WIDTH": str(width), "HEIGHT": str(height), "FRAMES": str(frames)}
    values["BUILD_PROFILE"] = profile
    if classes:
        values.update(SCENE_INCLUDE=f'#include "{scene_header}"', SCENE_BODY=f"    return {scene_class}::createScene();")
    else:
        values.update(SCENE_INCLUDE="", SCENE_BODY="""    auto* scene = cocos2d::Scene::create();
    auto* marker = cocos2d::DrawNode::create();
    marker->drawSolidRect({31, 47}, {91, 87}, cocos2d::Color4F::RED);
    marker->drawSolidRect({31, 47}, {43, 55}, cocos2d::Color4F::GREEN);
    scene->addChild(marker);
    return scene;""")
    destination.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(prefix=".cocos-capture-", dir=destination.parent) as temporary:
        staged = Path(temporary) / "host"
        staged.mkdir()
        for folder in ["Classes", "Resources", "results"]: (staged / folder).mkdir()
        for path, relative in files:
            before = digest(path)
            target = staged / relative
            target.parent.mkdir(parents=True, exist_ok=True)
            shutil.copyfile(path, target)
            if digest(target) != before or digest(path) != before:
                raise ValueError("Input changed during preparation")
            copied.append({"source": str(path), "path": relative.as_posix(), "sha256": before})
        if license_file:
            license_hash = digest(license_file)
            shutil.copyfile(license_file, staged / "SOURCE_LICENSE.txt")
            if digest(staged / "SOURCE_LICENSE.txt") != license_hash or digest(license_file) != license_hash:
                raise ValueError("License changed during preparation")
        shutil.copyfile(ROOT / "LICENSE", staged / "SCAFFOLD_LICENSE.txt")
        for name in ["capture.h", "no_dialogs.cpp", "main.cpp.in", "CMakeLists.txt.in"]:
            text = (TEMPLATES / name).read_text(encoding="utf-8")
            for key, value in values.items(): text = text.replace("@" + key + "@", value)
            (staged / name.removesuffix(".in")).write_text(text, encoding="utf-8")
        report = {"schema_version": 1, "status": "prepared", "executed": False,
                  "platform": "Windows / Cocos2d-x SDK", "build_profile": profile,
                  "scope": "Scene factory only; replacement application bootstrap; no fixed-clock or input parity",
                  "engine_root": str(engine), "width": width, "height": height, "extra_iterations": frames,
                  "inputs": copied, "source_license_sha256": license_hash if license_file else None,
                  "original_app_delegate_excluded": bool(classes),
                  "templates": {p.name: digest(p) for p in sorted(TEMPLATES.iterdir()) if p.is_file()}}
        (staged / "preparation.json").write_text(json.dumps(report, indent=2), encoding="utf-8")
        publish_directory(staged, destination)
    return report


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ["engine-root", "output"]: parser.add_argument("--" + name, type=Path, required=True)
    for name in ["classes", "license-file", "resources"]: parser.add_argument("--" + name, type=Path)
    for name in ["scene-header", "scene-class"]: parser.add_argument("--" + name)
    for name, default in [("width", 960), ("height", 640), ("frames", 1)]:
        parser.add_argument("--" + name, type=int, default=default)
    args = vars(parser.parse_args())
    try:
        report = prepare(**args)
    except (OSError, ValueError) as error:
        print(json.dumps({"status": "failed", "error": str(error)}))
        return 1
    print(json.dumps({"status": report["status"], "output": str(args["output"]), "executed": False}))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
