"""Materialize prepared sample ports; this is not a C++ translator."""

import hashlib
from .validation_inputs import validation_path
import json
from pathlib import Path
import shutil
import tempfile


SAMPLE = "cocos2dx-2048"


def migrate_sample(source: Path, output: Path) -> dict:
    source = source.resolve(strict=True)
    output = output.resolve()
    if not source.is_dir():
        raise ValueError("Source must be a directory.")
    if source == output or source in output.parents or output in source.parents:
        raise ValueError("Source and output must not contain each other.")
    if output.exists():
        raise ValueError("Output already exists; choose a new directory.")
    profile = validation_path("profiles/cocos2dx_2048")
    manifest = json.loads(profile.joinpath("source.json").read_text(encoding="utf-8"))
    for relative, expected in manifest["source_sha256"].items():
        path = (source / relative).resolve(strict=True)
        if not path.is_relative_to(source) or not path.is_file():
            raise ValueError(f"Invalid source file: {relative}")
        if hashlib.sha256(path.read_bytes()).hexdigest() != expected:
            raise ValueError(f"Source version mismatch: {relative}")
    report = {
        "schema_version": 1,
        "sample": SAMPLE,
        "method": "pre-authored agent-assisted sample port; no runtime C++ translation",
        "source": manifest,
        "output_mode": "code",
        "target": "Godot 4.6.3 / GDScript",
        "unsupported": ["source audio", "source fonts", "native platform packaging", "background lifecycle audio"],
        "differences": ["Godot default font", "arrow keys and R restart added", "random stream differs"],
        "mapping": {
            "Classes/GameScene.cpp:doUp/doDown/doLeft/doRight": "board.gd:move",
            "Classes/GameScene.cpp:onTouchBegan/onTouchEnded": "game.gd:_input",
            "Classes/GameScene.cpp:initCard/initBackGround": "game.gd:_build_board",
            "Classes/GameScene.cpp:checkGameOver/recordHighScore": "game.gd:_finish_round/_save_best",
            "Classes/Card.cpp:setNumber": "game.gd:_refresh",
            "Classes/MainMenu.cpp": "game.gd:_build_menu",
        },
        "verification": "Not run by this command; run the documented Godot checks.",
    }
    output.parent.mkdir(parents=True, exist_ok=True)
    # Publish only a complete project; never merge into an existing user directory.
    with tempfile.TemporaryDirectory(prefix=".anything-to-godot-", dir=output.parent) as temporary:
        staging = Path(temporary) / "project"
        staging.mkdir()
        for name in ["project.godot", "Main.tscn", "game.gd", "board.gd"]:
            (staging / name).write_bytes(profile.joinpath(name).read_bytes())
        shutil.copyfile(source / "LICENSE", staging / "SOURCE_LICENSE.txt")
        (staging / "migration-report.json").write_text(
            json.dumps(report, ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
        )
        staging.rename(output)
    return report
