"""Build reviewable source/wheel artifacts outside the checkout, cleaning staging."""

import argparse
import hashlib
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
import tarfile
import venv
import zipfile

from validation_workspace import validation_workspace
from anything_to_godot.skill_installation import HOST_DIRECTORIES, REQUIRED as SKILL_FILES

ROOT = Path(__file__).resolve().parents[1]
DIRECTORIES = {"src", "scripts", "tests", "docs", "specs", "skills", "adapters", "frontends", ".github", "licenses"}
FILES = {"pyproject.toml", "MANIFEST.in", "setup.py", "LICENSE"}
FILES.update(name + suffix for name in ("README", "CONTRIBUTING", "ROADMAP", "CHANGELOG", "THIRD_PARTY_NOTICES") for suffix in (".md", ".zh-CN.md"))
IGNORED = {"__pycache__", ".godot", ".venv", ".git", "build", "dist"}


def source_files(root):
    for path in sorted(root.rglob("*")):
        relative = path.relative_to(root)
        if any(part in IGNORED or part.endswith(".egg-info") for part in relative.parts):
            continue
        if not path.is_file() or path.suffix in {".pyc", ".log"}:
            continue
        if relative.parts[0] in DIRECTORIES or (len(relative.parts) == 1 and path.name in FILES):
            if path.is_symlink() or not path.resolve().is_relative_to(root.resolve()):
                raise ValueError(f"Source archive cannot include redirected files: {relative}")
            yield path


def artifact_inventory(output, version):
    """Describe this build's wheel and source archive, excluding retained older files."""
    paths = [output / f"anything_to_godot-{version}-py3-none-any.whl",
             output / f"anything_to_godot-{version}.tar.gz"]
    return [{"name": p.name, "sha256": hashlib.sha256(p.read_bytes()).hexdigest(), "bytes": p.stat().st_size}
            for p in paths]


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--workspace", type=Path, required=True)
    args = parser.parse_args()
    with validation_workspace(args.workspace, (ROOT,)) as work:
        output = work.parent / "dist"
        output.mkdir(exist_ok=True)
        (work.parent / "artifacts.json").unlink(missing_ok=True)
        source = work / "source"
        source.mkdir()
        paths = []
        source_hashes = {}
        for path in source_files(ROOT):
            relative = path.relative_to(ROOT)
            destination = source / relative
            destination.parent.mkdir(parents=True, exist_ok=True)
            shutil.copyfile(path, destination)
            paths.append(relative.as_posix())
            source_hashes[relative.as_posix()] = hashlib.sha256(destination.read_bytes()).hexdigest()
        manifest = work / "paths.json"
        manifest.write_text(json.dumps(paths), encoding="utf-8")
        commands = [
            [sys.executable, str(source / "scripts/check_repository.py"), "--root", str(source), "--paths-file", str(manifest)],
            [sys.executable, str(source / "scripts/check_documentation.py")],
            [sys.executable, "-m", "build", "--no-isolation", "--outdir", str(output), str(source)],
        ]
        with (work.parent / "build.log").open("w", encoding="utf-8") as log:
            def run(command, environment=None):
                result = subprocess.run(command, cwd=work, env=environment, capture_output=True, text=True, encoding="utf-8", errors="replace", timeout=180)
                log.write(result.stdout + result.stderr)
                log.flush()
                if result.returncode:
                    raise RuntimeError("Preview build failed; see build.log")
                return result
            for command in commands:
                run(command)
            version = run([sys.executable, str(source / "scripts/dev.py"), "--version"]).stdout.strip().split()[-1]
            wheel = output / f"anything_to_godot-{version}-py3-none-any.whl"
            archive_path = output / f"anything_to_godot-{version}.tar.gz"
            with zipfile.ZipFile(wheel) as archive:
                names = archive.namelist()
                if any(name in names for name in ("anything_to_godot/function_draft.py", "anything_to_godot/cocos_draft.py")):
                    raise RuntimeError("Wheel contains retired code-drafting modules")
                for skill_file in sorted(SKILL_FILES):
                    entry = "anything_to_godot/skill_bundle/" + skill_file
                    if entry not in names or archive.read(entry) != (source / "skills/anything-to-godot" / skill_file).read_bytes():
                        raise RuntimeError(f"Wheel is missing or changed skill file: {skill_file}")
                if archive.read("anything_to_godot/skill_bundle/LICENSE.txt") != (source / "LICENSE").read_bytes():
                    raise RuntimeError("Bundled skill has an incorrect MIT notice")
                if not any(name.endswith("/licenses/LICENSE") for name in names):
                    raise RuntimeError("Wheel is missing its license")
                if "anything_to_godot/runtime/cocos_particles/particles.gd" not in names:
                    raise RuntimeError("Wheel is missing the particle runtime")
                if "anything_to_godot/runtime/unity_ui_image.gd" not in names:
                    raise RuntimeError("Wheel is missing the UI mesh snapshot runtime")
                for name in ("validate_2048.gd", "cocos2dx_2048_checks.gd"):
                    entry = "anything_to_godot/check_bundle/" + name
                    if entry not in names or archive.read(entry) != (source / "tests/engine" / name).read_bytes():
                        raise RuntimeError(f"Wheel is missing or changed sample check: {name}")
                for resource in ["cocos_interval_clock.gd", "COCOS_ACTION_NOTICE.txt", "float32_geometry.gd"]:
                    entry = "anything_to_godot/runtime/" + resource
                    if entry not in names or archive.read(entry) != (source / "src" / entry).read_bytes():
                        raise RuntimeError(f"Wheel is missing or changed interval adapter resource: {resource}")
                for helper in ["UnityMigrationContext.cs", "UnityMigrationUI.cs", "UnityMigrationAudio.cs", "export_unreal_context.py", "ANYTHING_TO_GODOT_LICENSE.txt"]:
                    entry = "anything_to_godot/helpers/" + helper
                    if entry not in names or archive.read(entry) != (source / "src" / entry).read_bytes():
                        raise RuntimeError(f"Wheel is missing or changed native helper: {helper}")
                for notice in ["THIRD_PARTY_NOTICES.md", "licenses/unidot-MIT.txt", "licenses/unreal-to-godot-MIT.txt"]:
                    entry = next((name for name in names if name.endswith("/licenses/" + notice)), None)
                    if entry is None or archive.read(entry) != (source / notice).read_bytes():
                        raise RuntimeError(f"Wheel is missing or changed third-party notice: {notice}")
            unpacked = work / "unpacked"
            with tarfile.open(archive_path) as archive:
                for member in archive.getmembers():
                    if member.issym() or member.islnk() or not (unpacked / member.name).resolve().is_relative_to(unpacked.resolve()):
                        raise RuntimeError("Unsafe source archive member")
                archive.extractall(unpacked, filter="data")
            extracted = next(unpacked.iterdir())
            for name in ["skills/anything-to-godot/SKILL.md", "scripts/convert_cocos_particles.py",
                         "scripts/inspect_unity_context.py", "src/anything_to_godot/helpers/UnityMigrationContext.cs",
                         "src/anything_to_godot/helpers/UnityMigrationAudio.cs", "specs/0035-unity-audio-pcm.md",
                         "scripts/draft_unity_sprites.py", "tests/engine/check_unity_sprites.gd",
                         "scripts/draft_unity_ui.py", "src/anything_to_godot/helpers/UnityMigrationUI.cs",
                         "tests/check_unity_sprites.py", "tests/fixtures/unity-sprites/Editor/BuildContextProbe.cs",
                         "scripts/inspect_unreal_context.py", "src/anything_to_godot/helpers/export_unreal_context.py",
                         "scripts/compare_gameplay_trace.py", "docs/gameplay-traces.md",
                         ".github/ISSUE_TEMPLATE/migration_problem.md"]:
                if not (extracted / name).is_file():
                    raise RuntimeError(f"Source distribution is missing {name}")
            run([sys.executable, str(extracted / "scripts/check_documentation.py")])
            # Prepare fixture inputs with source helpers; execute the draft in a separate installed-only process.
            fixture = work / "unity-fixture"
            fixture.mkdir()
            prepare = """import json, runpy, sys
from pathlib import Path
root, destination = map(Path, sys.argv[1:])
fixture = runpy.run_path(str(root / 'tests/test_unity_sprites.py'))['UnitySpriteTests']()
source, context, record, scene = fixture.fixture(destination)
scene['ui'] = runpy.run_path(str(root / 'tests/test_unity_ui.py'))['UnityUITests']().image_scene()['ui']
context.write_text(json.dumps({'schema_version': 1, 'engine': '2021.3.45f2', 'scenes': [scene]}), encoding='utf-8')
"""
            run([sys.executable, "-c", prepare, str(extracted), str(fixture)])
            laya_fixture = work / "laya-fixture"
            laya_prepare = """import runpy,sys
from pathlib import Path
root, destination = map(Path,sys.argv[1:])
runpy.run_path(str(root/'tests/test_laya2d.py'))['LayaDraftTests']().fixture(destination)
"""
            run([sys.executable,"-c",laya_prepare,str(extracted),str(laya_fixture)])
            cocos_fixture = work / "cocos-fixture"
            cocos_prepare = """import runpy,sys
from pathlib import Path
root, destination = map(Path,sys.argv[1:])
runpy.run_path(str(root/'tests/test_cocos_source.py'))['CocosSourceTests']().fixture(destination)
"""
            run([sys.executable,"-c",cocos_prepare,str(extracted),str(cocos_fixture)])
            clean = work / "environment"
            venv.EnvBuilder(with_pip=True).create(clean)
            python = clean / ("Scripts/python.exe" if os.name == "nt" else "bin/python")
            environment = os.environ.copy()
            for key in ["PYTHONPATH", "ANYTHING_TO_GODOT_VALIDATION_ROOT"]:
                environment.pop(key, None)
            run([str(python), "-m", "pip", "install", "--no-index", str(wheel)], environment)
            run([str(python), "-c", "from importlib import metadata, util; d = metadata.distribution('anything-to-godot'); assert {(e.name, e.value) for e in d.entry_points if e.group == 'console_scripts'} == {('anything-to-godot', 'anything_to_godot.cli:main')}; assert util.find_spec('x_to_godot') is None"], environment)
            for arguments in [["--version"], ["engines", "--json"], *[[command, "--help"] for command in ("inspect-unity", "inspect-unreal", "draft-unity-scene", "draft-unity2d", "inspect-laya", "draft-laya2d", "draft-laya-ui", "run-sample", "inspect-cocos2dx", "inspect-egret", "convert-egret-assets", "convert-egret-exml")]]:
                run([str(python), "-m", "anything_to_godot", *arguments], environment)
            run([str(python), "-c", "import sys, anything_to_godot; from pathlib import Path; assert Path(sys.prefix) in Path(anything_to_godot.__file__).parents"], environment)
            for agent in HOST_DIRECTORIES:
                skill_target = work / "installed-skills" / agent
                arguments = [str(python), "-m", "anything_to_godot", "skill"]
                scope = ["--agent", agent, "--destination", str(skill_target)]
                run([*arguments, "install", *scope, "--dry-run"], environment)
                if skill_target.exists():
                    raise RuntimeError("Installed skill dry-run wrote files")
                run([*arguments, "install", *scope], environment)
                run([*arguments, "check", *scope], environment)
            run([str(python), "-c", "from anything_to_godot.sample_pipeline import check_bundle; assert (check_bundle() / 'validate_2048.gd').is_file(); assert (check_bundle() / 'cocos2dx_2048_checks.gd').is_file()"], environment)
            for agent in ("codex", "codebuddy"):
                skill_arguments = ["--agent", agent, "--destination", str(work / (agent + "-skill"))]
                for action in ("install", "check", "update"):
                    run([str(python), "-m", "anything_to_godot", "skill", action, *skill_arguments], environment)
            if "--audio-pcm" not in run([str(python), "-m", "anything_to_godot", "inspect-unity", "--help"], environment).stdout:
                raise RuntimeError("Installed inspector is missing the audio PCM option")
            for command, destination in [("inspect-laya", "installed-laya-inspection"), ("draft-laya2d", "installed-laya-draft")]:
                arguments = [command,"--source",str(laya_fixture/"source"),"--output",str(work/destination)]
                if command == "draft-laya2d":
                    arguments += ["--scene","assets/Game.ls"]
                run([str(python),"-m","anything_to_godot",*arguments],environment)
            if (work/"installed-laya-draft/ANYTHING_TO_GODOT_LICENSE.txt").read_bytes() != (source/"LICENSE").read_bytes():
                raise RuntimeError("Installed Laya draft has an incorrect tool license")
            run([str(python),"-m","anything_to_godot","inspect-cocos2dx","--source",str(cocos_fixture/"source"),"--output",str(work/"installed-inspect-cocos2dx")],environment)
            egret_fixture = work / "egret-fixture"
            egret_fixture.mkdir()
            egret_prepare = """import runpy,sys
from pathlib import Path
root, destination = map(Path,sys.argv[1:])
runpy.run_path(str(root/'tests/test_egret.py'))['EgretTests']().fixture(destination)
"""
            run([sys.executable,"-c",egret_prepare,str(extracted),str(egret_fixture)])
            for command in ("inspect-egret", "convert-egret-assets"):
                destination = work / ("installed-" + command)
                run([str(python),"-m","anything_to_godot",command,"--source",str(egret_fixture/"source"),"--output",str(destination)],environment)
            egret_target = work / "installed-convert-egret-assets"
            exml_fixture = work / "exml-fixture"
            exml_fixture.mkdir()
            exml_prepare = """import runpy,sys
from pathlib import Path
root, destination = map(Path,sys.argv[1:])
sys.path.insert(0,str(root/'tests'))
runpy.run_path(str(root/'tests/test_egret_exml.py'))['ExmlTests']().fixture(destination)
"""
            run([sys.executable,"-c",exml_prepare,str(extracted),str(exml_fixture)])
            exml_target = work / "installed-exml"
            run([str(python),"-m","anything_to_godot","convert-egret-exml","--source",str(exml_fixture/"source"),"--exml","resource/skins/Demo.exml","--output",str(exml_target)],environment)
            exml_report = json.loads((exml_target/"exml-report.json").read_text(encoding="utf-8"))
            if exml_report["states"] != ["up", "down"] or len(exml_report["variants"]) != 3 or exml_report["behavior_verified"]:
                raise RuntimeError("Installed EXML converter lost state assets or verification boundaries")
            legacy_fixture = work / "legacy-ui-fixture"
            legacy_fixture.mkdir()
            legacy_prepare = """import runpy,sys
from pathlib import Path
root, destination = map(Path,sys.argv[1:])
sys.path.insert(0,str(root/'tests'))
runpy.run_path(str(root/'tests/test_laya_legacy_ui.py'))['LegacyUITests']().fixture(destination)
"""
            run([sys.executable,"-c",legacy_prepare,str(extracted),str(legacy_fixture)])
            legacy_target = work / "installed-legacy-ui"
            run([str(python),"-m","anything_to_godot","draft-laya-ui","--source",str(legacy_fixture/"source"),"--scene","laya/pages/Demo.ui","--source-version","1.7.19.1beta","--output",str(legacy_target)],environment)
            legacy_report = json.loads((legacy_target/"draft-report.json").read_text(encoding="utf-8"))
            if legacy_report["source_version"] != "1.7.19.1beta" or legacy_report["mapping"]["2"]["resolved_pivot"] != [9, 12]:
                raise RuntimeError("Installed legacy UI adapter lost its version or inferred-size pivot")
            egret_report = json.loads((egret_target / "asset-report.json").read_text(encoding="utf-8"))
            if len(egret_report["mapping"]) != 3 or egret_report["behavior_verified"]:
                raise RuntimeError("Installed Egret asset conversion has an incorrect contract")
            if (egret_target/"ANYTHING_TO_GODOT_LICENSE.txt").read_bytes() != (source/"LICENSE").read_bytes():
                raise RuntimeError("Installed Egret assets have an incorrect tool notice")
            if (work/"installed-inspect-cocos2dx/SOURCE_LICENSE.txt").read_bytes() != (cocos_fixture/"source/LICENSE").read_bytes():
                raise RuntimeError("Installed Cocos inspection is missing its source notice")
            target = work / "installed-unity-draft"
            run([str(python), "-m", "anything_to_godot", "draft-unity-scene", "--source", str(fixture / "source"), "--context", str(fixture / "context/unity-context.json"), "--scene", "Assets/Main.unity", "--ui", "--output", str(target), "--workspace", str(work / "unity-scratch")], environment)
            if (target / "unity_ui_image.gd").read_bytes() != (source / "src/anything_to_godot/runtime/unity_ui_image.gd").read_bytes():
                raise RuntimeError("Installed Unity draft is missing the UI runtime")
            if (target / "ANYTHING_TO_GODOT_LICENSE.txt").read_bytes() != (source / "LICENSE").read_bytes():
                raise RuntimeError("Installed Unity draft has an incorrect tool license")
        artifacts = artifact_inventory(output, version)
        (work.parent / "artifacts.json").write_text(json.dumps({"files": len(paths), "source_sha256": source_hashes, "artifacts": artifacts, "source_documentation_checked": True, "clean_install_checked": True}, indent=2), encoding="utf-8")
    print(json.dumps({"output": str(output), "artifacts": artifacts}))


if __name__ == "__main__":
    main()
