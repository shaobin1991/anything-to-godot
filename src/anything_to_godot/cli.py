"""Migration command entry point. Listing an engine does not imply support."""

import argparse
import json
import sys
import subprocess
from pathlib import Path

from .samples import SAMPLE, migrate_sample
from .creator_inspection import inspect_project
from .creator2d import draft_project
from .laya_inspection import inspect_project as inspect_laya
from .laya2d import draft_project as draft_laya
from .cocos_inspection import inspect_project as inspect_cocos
from .egret import inspect_project as inspect_egret, convert_assets as convert_egret
from .laya_legacy_ui import draft_ui as draft_laya_ui
from .egret_exml import convert_exml as convert_egret_exml

from . import __version__
from .skill_installation import HOST_DIRECTORIES


ENGINE_NAMES = {
    "unity": "Unity",
    "unreal": "Unreal Engine",
    "cocos-creator": "Cocos Creator",
    "cocos2d-x": "Cocos2d-x",
    "layaair": "LayaAir",
    "egret": "Egret",
}
HELPERS = {
    "export": "managed_export",
    "clean": "cleanup_workspace",
    "inspect-unity": "inspect_unity_context",
    "draft-unity-scene": "draft_unity_sprites",
    "draft-unity2d": "draft_unity_sprites",
    "inspect-unreal": "inspect_unreal_context",
}
ENGINE_WORKFLOWS = {
    "unity": ["inspect-unity", "draft-unity-scene"],
    "unreal": ["inspect-unreal"],
    "cocos-creator": ["inspect-creator", "draft-creator2d"],
    "cocos2d-x": ["inspect-cocos2dx", "migrate-sample", "run-sample"],
    "layaair": ["inspect-laya", "draft-laya2d", "draft-laya-ui"],
    "egret": ["inspect-egret", "convert-egret-assets", "convert-egret-exml"],
}


def main(argv: list[str] | None = None) -> int:
    argv = list(sys.argv[1:] if argv is None else argv)
    if argv and argv[0] in HELPERS:
        from importlib import import_module
        helper = import_module(".helpers." + HELPERS[argv[0]], __package__)
        try:
            helper.main(argv[1:])
        except (OSError, ValueError, KeyError, RuntimeError, subprocess.TimeoutExpired) as error:
            print(f"Migration failed: {error}", file=sys.stderr)
            return 1
        return 0
    parser = argparse.ArgumentParser(
        prog="anything-to-godot",
        description="Agent-assisted game project migration. General converters are not available.",
    )
    parser.add_argument("--version", action="version", version=f"%(prog)s {__version__}")
    commands = parser.add_subparsers(dest="command", required=True)
    engines = commands.add_parser("engines", help="List source engines, limited workflows and general conversion status.")
    engines.add_argument("--json", action="store_true", help="Print the versioned machine-readable report.")
    migrate = commands.add_parser("migrate-sample", help="Build a prepared port of one pinned sample; not general C++ translation.")
    migrate.add_argument("sample", choices=[SAMPLE])
    migrate.add_argument("--source", type=Path, required=True)
    migrate.add_argument("--output", type=Path, required=True)
    pipeline = commands.add_parser("run-sample", help="Prepare, compile original logic, verify and optionally export a pinned sample; not general conversion.")
    pipeline.add_argument("sample", choices=[SAMPLE])
    for option in ("source", "output", "workspace", "godot", "cxx"):
        pipeline.add_argument("--" + option, type=Path, required=True)
    pipeline.add_argument("--export-web", action="store_true", help="Export Web Release after checks; requires installed templates.")
    inspect = commands.add_parser("inspect-creator", help="Inspect Creator 3.x or 2.4.x assets and serialized references offline; no conversion.")
    inspect.add_argument("--source", type=Path, required=True)
    inspect.add_argument("--output", type=Path, required=True)
    creator2d = commands.add_parser("draft-creator2d", help="Draft static Creator 2.4 2D scenes; no JavaScript/gameplay conversion.")
    creator2d.add_argument("--source", type=Path, required=True)
    creator2d.add_argument("--output", type=Path, required=True)
    laya = commands.add_parser("inspect-laya", help="Inspect LayaAir 3.x metadata, scenes and UUID references offline; no conversion.")
    laya.add_argument("--source", type=Path, required=True)
    laya.add_argument("--output", type=Path, required=True)
    laya_draft = commands.add_parser("draft-laya2d", help="Draft one static LayaAir 3.x 2D scene; no script/gameplay translation.")
    laya_draft.add_argument("--source", type=Path, required=True)
    laya_draft.add_argument("--scene", required=True)
    laya_draft.add_argument("--output", type=Path, required=True)
    legacy_ui = commands.add_parser("draft-laya-ui", help="Draft a static legacy LayaAir .ui page; no gameplay/animation conversion.")
    legacy_ui.add_argument("--source", type=Path, required=True)
    legacy_ui.add_argument("--scene", required=True)
    legacy_ui.add_argument("--source-version", choices=["1.7.19.1beta"], required=True)
    legacy_ui.add_argument("--output", type=Path, required=True)
    cocos = commands.add_parser("inspect-cocos2dx", help="Inspect bounded Cocos2d-x C++ source context offline; textual evidence only.")
    cocos.add_argument("--source", type=Path, required=True)
    cocos.add_argument("--output", type=Path, required=True)
    cocos.add_argument("--summary", action="store_true", help="Print compact counts/report paths; retain full evidence on disk.")
    for name in ("inspect-egret", "convert-egret-assets"):
        command = commands.add_parser(name, help="Inspect Egret 5 metadata/resources or convert static image/sheet assets; no TypeScript execution.")
        command.add_argument("--source", type=Path, required=True)
        command.add_argument("--output", type=Path, required=True)
    exml = commands.add_parser("convert-egret-exml", help="Convert bounded static EUI/EXML skins and state assets; no bindings or gameplay execution.")
    exml.add_argument("--source", type=Path, required=True)
    exml.add_argument("--exml", required=True)
    exml.add_argument("--output", type=Path, required=True)
    exml.add_argument("--width", type=float)
    exml.add_argument("--height", type=float)
    skill = commands.add_parser("skill", help="Install, update or check the shared migration skill; no model calls.")
    skill_actions = skill.add_subparsers(dest="skill_action", required=True)
    for action in ("install", "update", "check"):
        operation = skill_actions.add_parser(action)
        operation.add_argument("--agent", choices=list(HOST_DIRECTORIES), required=True)
        target = operation.add_mutually_exclusive_group(required=True)
        target.add_argument("--user", action="store_true", help="Use the agent's user-level skill directory")
        target.add_argument("--project", type=Path, help="Agent workspace root, not the protected source game")
        target.add_argument("--destination", type=Path, help="Explicit complete skill directory")
        if action != "check":
            operation.add_argument("--dry-run", action="store_true", help="Preview without writing files")
    for command in HELPERS:
        help_text = "Scoped native inspection or static draft; use its --help for arguments."
        if command in {"export", "clean"}:
            help_text = {"export": "Publish a fixed Godot build.",
                         "clean": "Plan or apply reviewed cleanup."}[command]
        elif command == "draft-unity-scene":
            help_text = "Draft covered static Unity Sprite/UI scenes; no gameplay or 3D conversion."
        elif command == "draft-unity2d":
            help_text = "Compatibility alias for draft-unity-scene."
        commands.add_parser(command, help=help_text)
    args = parser.parse_args(argv)

    if args.command == "run-sample":
        from .sample_pipeline import run_sample
        try:
            report = run_sample(args.source, args.output, args.workspace, args.godot, args.cxx, args.export_web)
        except (OSError, ValueError, RuntimeError, subprocess.SubprocessError) as error:
            parser.exit(1, f"Sample pipeline failed: {error}\n")
        print(json.dumps(report, ensure_ascii=False, indent=2))
        return 0

    if args.command == "skill":
        from .skill_installation import manage_skill
        try:
            report = manage_skill(args.skill_action, args.agent, user=args.user, project=args.project,
                                  destination=args.destination, dry_run=getattr(args, "dry_run", False))
        except (OSError, ValueError, RuntimeError) as error:
            parser.exit(1, f"Skill operation failed: {error}\n")
        print(json.dumps(report, ensure_ascii=False, indent=2))
        return int(args.skill_action == "check" and report["status"] != "current")

    if args.command == "convert-egret-exml":
        try:
            report = convert_egret_exml(args.source,args.exml,args.output,args.width,args.height)
        except (OSError, ValueError) as error:
            parser.exit(1,f"Migration failed: {error}\n")
        print(json.dumps(report,ensure_ascii=False,indent=2))
        return 0

    if args.command in {"draft-laya2d", "draft-laya-ui"}:
        try:
            report = draft_laya_ui(args.source, args.scene, args.output, args.source_version) if args.command == "draft-laya-ui" else draft_laya(args.source, args.scene, args.output)
        except (OSError, ValueError) as error:
            parser.exit(1, f"Migration failed: {error}\n")
        print(json.dumps(report, ensure_ascii=False, indent=2))
        return 0

    if args.command in {"migrate-sample", "inspect-creator", "draft-creator2d", "inspect-laya", "inspect-cocos2dx", "inspect-egret", "convert-egret-assets"}:
        try:
            operation = {"migrate-sample": migrate_sample, "inspect-creator": inspect_project, "draft-creator2d": draft_project, "inspect-laya": inspect_laya, "inspect-cocos2dx": inspect_cocos, "inspect-egret": inspect_egret, "convert-egret-assets": convert_egret}[args.command]
            report = operation(args.source, args.output)
        except (OSError, ValueError) as error:
            parser.exit(1, f"Migration failed: {error}\n")
        if args.command == "inspect-cocos2dx" and args.summary:
            report = {"schema_version": 1, "status": report["status"], "engine": "cocos2d-x",
                      "report": str(args.output.resolve() / "inspection-report.json"),
                      "counts": report.get("counts", {"documents": len(report.get("documents", [])), "methods": len(report.get("methods", []))}),
                      "whole_game_conversion": False, "runtime_verification": "not_run"}
        print(json.dumps(report, ensure_ascii=False, indent=2))
        return 1 if report.get("status") == "blocked" else 0

    report = {
        "schema_version": 1,
        "sample_profiles": [{"id": SAMPLE, "engine": "cocos2d-x", "output_mode": "code", "requires_external_inputs": True}],
        "engines": [
            {"id": engine_id, "name": name, "status": "partial" if engine_id in ENGINE_WORKFLOWS else "planned", "conversion_available": False,
               "inspection_available": engine_id in ENGINE_WORKFLOWS, "cli_workflows": ENGINE_WORKFLOWS.get(engine_id, [])}
            for engine_id, name in ENGINE_NAMES.items()
        ],
    }
    if args.json:
        print(json.dumps(report, ensure_ascii=False, indent=2))
    else:
        print("Source engines (limited workflows; no general project converter):")
        for engine in report["engines"]:
            workflows = ", ".join(engine["cli_workflows"]) or "none"
            print(f"  {engine['id']:<16} {engine['name']:<16} {engine['status']}; workflows: {workflows}")
        print(f"Sample-only port: {SAMPLE} (migrate-sample; no general converter).")
    return 0
