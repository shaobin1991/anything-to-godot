"""Original synthetic inputs for preparation contracts, not historical game ports."""
import hashlib
import json
import os
from pathlib import Path


def write(root, name, value):
    path = root / name
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(value, encoding="utf-8")
    return path


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def sample_inputs(root):
    source, inputs = root / "source", root / "inputs"
    write(source, "LICENSE", "Original synthetic source notice\n")
    write(source, "Classes/GameScene.cpp", "// Synthetic source identity; not a game implementation.\n")
    profile = inputs / "profiles/cocos2dx_2048"
    manifest = {"commit": "synthetic-contract-fixture", "source_sha256": {
        name: digest(source / name) for name in ("LICENSE", "Classes/GameScene.cpp")}}
    write(profile, "source.json", json.dumps(manifest))
    for name, text in {"project.godot": "config_version=5\n",
                       "Main.tscn": '[gd_scene format=3]\n[node name="Fixture" type="Control"]\n',
                       "game.gd": "extends Control\n", "board.gd": "extends RefCounted\n"}.items():
        write(profile, name, text)
    return source, inputs


def physics_inputs(root):
    inputs = root / "inputs"
    profile = inputs / "samples/official-physics"
    source = profile / "source"
    write(source, "LICENSE.txt", "Original synthetic code notice\n")
    write(source, "ARTWORK_LICENSE.txt", "Original synthetic artwork notice\n")
    write(source, "Images/fixture.txt", "Original synthetic resource bytes\n")
    write(source, "Fixture.cpp", "// Synthetic input; no engine execution.\n")
    manifest = {"commit": "synthetic-contract-fixture", "scope": "Preparation contracts only",
                "sha256": {path.relative_to(source).as_posix(): digest(path)
                           for path in sorted(source.rglob("*")) if path.is_file()}}
    write(profile, "source.json", json.dumps(manifest))
    write(profile, "godot/project.godot", "config_version=5\n")
    write(profile, "godot/Main.tscn", '[gd_scene format=3]\n[node name="Fixture" type="Node2D"]\n')
    return inputs, profile


def creator_inputs(root):
    inputs = root / "inputs"
    profile = inputs / "samples/creator-airplane"
    notice = "Original synthetic notice\n"
    manifest = {"commit": "synthetic-contract-fixture", "sha256": {
        "LICENSE": hashlib.sha256(notice.encode()).hexdigest(),
        "airplane/package.json": hashlib.sha256(b'{"name":"expected-fixture"}').hexdigest()}}
    write(profile, "source.json", json.dumps(manifest))
    source = root / "source"
    write(source, "SOURCE_LICENSE.txt", notice)
    write(source, "package.json", "{}")
    return source, inputs


def redirect_directory(link, target):
    """Create a real platform-native directory redirection without elevation."""
    link, target = Path(link), Path(target).resolve(strict=True)
    if os.name == "nt":
        # CPython's native Windows junction primitive needs no symlink privilege.
        import _winapi
        _winapi.CreateJunction(str(target), str(link))
    else:
        link.symlink_to(target, target_is_directory=True)
    if link.resolve(strict=True) != target:
        raise RuntimeError("Directory redirection did not reach its intended fixture")
