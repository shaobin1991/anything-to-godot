"""Install the shared skill without changing agent configuration or calling a model."""

import hashlib
import json
import os
from pathlib import Path
import stat
import tempfile
import shutil

from . import __version__
from .helpers.validation_workspace import publish_directory


RECEIPT = ".anything-to-godot-install.json"
REQUIRED = {
    "SKILL.md", "references/tools.md", "references/workflow.md",
    "references/project-migration.md", "references/assets.md", "agents/openai.yaml", "LICENSE.txt",
    "references/execution-loop.md", "references/source-runtime.md", "scripts/migration_state.py",
    "references/migration-steps.md",
}
HOST_DIRECTORIES = {
    "codex": ".agents",
    "codebuddy": ".codebuddy",
    "gemini": ".gemini",
    "grok": ".grok",
    "cursor": ".cursor",
    "copilot": ".github",
    "opencode": ".opencode",
    "cline": ".cline",
    "roo": ".roo",
    "kiro": ".kiro",
    "antigravity": ".agents",
    "windsurf": ".windsurf",
}
USER_HOST_DIRECTORIES = {
    **HOST_DIRECTORIES,
    "copilot": ".copilot",
    "opencode": ".config/opencode",
    "antigravity": ".gemini/config",
    "windsurf": ".agents",
}


def bundle_directory():
    packaged = Path(__file__).parent / "skill_bundle"
    if packaged.is_dir():
        return packaged
    checkout = Path(__file__).resolve().parents[2]
    if (checkout / "pyproject.toml").is_file():
        return checkout / "skills/anything-to-godot"
    raise ValueError("Skill bundle missing; reinstall the package or use a source checkout")


def plain_path(path):
    path = Path(os.path.abspath(Path(path).expanduser()))
    for part in [path, *path.parents]:
        if part.is_symlink() or (part.exists() and
                getattr(part.lstat(), "st_file_attributes", 0) & getattr(stat, "FILE_ATTRIBUTE_REPARSE_POINT", 0x400)):
            raise ValueError(f"Redirected paths are not supported: {part}")
    return path


def inventory(directory):
    files = {}
    if not directory.is_dir():
        raise ValueError(f"Not a skill directory: {directory}")
    for path in sorted(directory.rglob("*")):
        plain_path(path)
        if path.is_file() and path != directory / RECEIPT:
            files[path.relative_to(directory).as_posix()] = hashlib.sha256(path.read_bytes()).hexdigest()
    return files


def destination_for(agent, *, user=False, project=None, destination=None):
    if agent not in HOST_DIRECTORIES:
        raise ValueError("Unknown agent")
    if sum((bool(user), project is not None, destination is not None)) != 1:
        raise ValueError("Choose exactly one of --user, --project or --destination")
    if destination is not None:
        return plain_path(destination)
    root = Path.home() if user else Path(project)
    folders = USER_HOST_DIRECTORIES if user else HOST_DIRECTORIES
    return plain_path(root / folders[agent] / "skills/anything-to-godot")


def read_receipt(destination):
    path = destination / RECEIPT
    if not path.exists():
        return None
    value = json.loads(path.read_text(encoding="utf-8"))
    if (not isinstance(value, dict) or value.get("schema_version") != 1 or
            value.get("skill") != "anything-to-godot" or not isinstance(value.get("files"), dict)):
        raise ValueError("Invalid installation receipt; existing files were not changed")
    for name, digest in value["files"].items():
        if (not isinstance(name, str) or not isinstance(digest, str) or len(digest) != 64 or
                name.startswith(("/", "\\")) or "\\" in name or ":" in name or
                any(part in {"", ".", ".."} for part in name.split("/"))):
            raise ValueError("Invalid file entry in installation receipt")
    return value


def manage_skill(action, agent, *, user=False, project=None, destination=None, dry_run=False):
    if action not in {"install", "update", "check"}:
        raise ValueError("Unknown skill action")
    source = plain_path(bundle_directory().resolve())
    expected = inventory(source)
    if not REQUIRED <= expected.keys():
        raise ValueError("Skill bundle is incomplete")
    target = destination_for(agent, user=user, project=project, destination=destination)
    if source == target or source.is_relative_to(target) or target.is_relative_to(source):
        raise ValueError("Installation must not overlap the maintained skill bundle")
    actual = inventory(target) if target.exists() else {}
    receipt = read_receipt(target) if target.exists() else None
    modified = [] if receipt is None else sorted(
        name for name, digest in actual.items() if receipt["files"].get(name) != digest)
    if not target.exists():
        status = "missing"
    elif modified:
        status = "modified"
    elif actual == expected:
        status = "current"
    elif receipt is None:
        status = "unmanaged"
    else:
        status = "outdated"
    report = {
        "schema_version": 1, "action": action, "agent": agent,
        "skill": "anything-to-godot", "tool_version": __version__,
        "destination": str(target), "status": status,
        "managed": receipt is not None, "modified_files": modified,
        "changes": {
            "added": sorted(expected.keys() - actual.keys()),
            "removed": sorted(actual.keys() - expected.keys()),
            "changed": sorted(k for k in expected.keys() & actual.keys() if expected[k] != actual[k]),
        },
        "runtime_verification": "not_run",
    }
    if action == "check":
        return report
    if action == "install" and target.exists():
        if status == "current":
            return report
        raise ValueError("Destination already exists; check it before updating; no files changed")
    if action == "update":
        if receipt is None:
            raise ValueError("Update requires an installer receipt; no files changed")
        if modified:
            raise ValueError("Local modifications or extra files found; no files changed: " + ", ".join(modified))
        if status == "current":
            return report
    report["status"] = "planned" if dry_run else ("installed" if action == "install" else "updated")
    if dry_run:
        return report
    target.parent.mkdir(parents=True, exist_ok=True)
    plain_path(target)
    staging = plain_path(tempfile.mkdtemp(prefix=".anything-to-godot-skill-", dir=target.parent))
    old = staging / "old"
    published = False
    try:
        if staging.parent != target.parent:
            raise ValueError("Skill staging escaped its destination parent")
        new = staging / "new"
        shutil.copytree(source, new)
        if inventory(new) != expected:
            raise ValueError("Skill bundle changed while copying; installation cancelled")
        (new / RECEIPT).write_text(json.dumps({
            "schema_version": 1, "skill": "anything-to-godot", "tool_version": __version__,
            "agent": agent, "files": expected,
        }, indent=2) + "\n", encoding="utf-8")
        if action == "update":
            if inventory(target) != actual or read_receipt(target) != receipt:
                raise ValueError("Installation changed during update; no files replaced")
            target.rename(old)
        try:
            if target.exists():
                raise ValueError("Destination appeared during installation")
            publish_directory(new, target)
            published = True
        except BaseException as error:
            if old.exists():
                if target.exists():
                    raise RuntimeError(f"Destination changed; original skill retained at {old}") from error
                try:
                    old.rename(target)
                except OSError as error:
                    raise RuntimeError(f"Restore failed; original skill retained at {old}") from error
            raise
    finally:
        # A failed rollback must retain the original files for manual recovery.
        if published or not old.exists():
            plain_path(staging)
            if staging.parent != target.parent:
                raise ValueError("Refusing to remove staging outside its destination parent")
            shutil.rmtree(staging)
    return report
