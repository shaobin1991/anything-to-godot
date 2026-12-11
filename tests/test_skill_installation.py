"""Exercise real skill installs without editing user agent settings or invoking models."""

import json
import os
from pathlib import Path
import shutil
import sys
import subprocess
import tempfile
import unittest
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

from anything_to_godot.skill_installation import (
    HOST_DIRECTORIES, RECEIPT, REQUIRED, bundle_directory, destination_for, inventory, manage_skill,
)


class SkillInstallationTests(unittest.TestCase):
    def test_transient_publication_lock_and_new_target_guard(self):
        for collision in (False, True):
            with self.subTest(collision=collision), tempfile.TemporaryDirectory() as directory:
                target = Path(directory).resolve() / "installed"
                original = Path.rename
                attempts = 0

                def locked(path, destination):
                    nonlocal attempts
                    if path.name == "new":
                        attempts += 1
                        if attempts == 1:
                            if collision:
                                target.mkdir()
                                (target / "personal.txt").write_text("keep")
                            error = PermissionError("temporary directory lock")
                            error.winerror = 5
                            raise error
                    return original(path, destination)

                with patch.object(Path, "rename", locked), \
                        patch("anything_to_godot.helpers.validation_workspace.time.sleep"):
                    if collision:
                        with self.assertRaises(FileExistsError):
                            manage_skill("install", "codex", destination=target)
                        self.assertEqual((target / "personal.txt").read_text(), "keep")
                        self.assertEqual(attempts, 1)
                    else:
                        self.assertEqual(manage_skill("install", "codex", destination=target)["status"], "installed")
                        self.assertEqual(inventory(target), inventory(bundle_directory()))
                        self.assertEqual(attempts, 2)
                self.assertFalse(list(target.parent.glob(".anything-to-godot-skill-*")))

    def test_bundle_license_and_missing_reference_guard(self):
        source_root = Path(__file__).resolve().parents[1]
        self.assertEqual((bundle_directory() / "LICENSE.txt").read_bytes(), (source_root / "LICENSE").read_bytes())
        for name in sorted(REQUIRED):
            with self.subTest(missing=name), tempfile.TemporaryDirectory() as directory:
                root = Path(directory).resolve()
                source = root / "source"
                shutil.copytree(bundle_directory(), source)
                (source / name).unlink()
                with patch("anything_to_godot.skill_installation.bundle_directory", return_value=source):
                    with self.assertRaisesRegex(ValueError, "incomplete"):
                        manage_skill("install", "codex", destination=root / "target")
                self.assertFalse((root / "target").exists())

    def test_project_and_user_destinations_follow_host_layouts(self):
        self.assertEqual(set(HOST_DIRECTORIES), {
            "codex", "codebuddy", "gemini", "grok", "cursor", "copilot",
            "opencode", "cline", "roo", "kiro", "antigravity", "windsurf",
        })
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory).resolve()
            with patch("pathlib.Path.home", return_value=root):
                for agent, folder in {"codex": ".agents", "codebuddy": ".codebuddy",
                                      "gemini": ".gemini", "grok": ".grok",
                                      "cursor": ".cursor", "cline": ".cline",
                                      "roo": ".roo", "kiro": ".kiro"}.items():
                    expected = root / folder / "skills/anything-to-godot"
                    self.assertEqual(destination_for(agent, user=True), expected)
                    self.assertEqual(destination_for(agent, project=root), expected)
                for agent, project_folder, user_folder in (
                        ("copilot", ".github", ".copilot"),
                        ("opencode", ".opencode", ".config/opencode"),
                        ("antigravity", ".agents", ".gemini/config"),
                        ("windsurf", ".windsurf", ".agents")):
                    self.assertEqual(destination_for(agent, project=root), root / project_folder / "skills/anything-to-godot")
                    self.assertEqual(destination_for(agent, user=True), root / user_folder / "skills/anything-to-godot")
                    self.assertEqual(destination_for(agent, destination=root / "custom"), root / "custom")
            self.assertEqual(list(root.iterdir()), [])
            with self.assertRaises(ValueError):
                destination_for("codex", user=True, project=root)

    def test_preview_is_read_only_and_all_agents_receive_the_same_bundle(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory).resolve()
            for agent in HOST_DIRECTORIES:
                target = root / agent / "anything-to-godot"
                plan = manage_skill("install", agent, destination=target, dry_run=True)
                self.assertEqual(plan["status"], "planned")
                self.assertFalse(target.parent.exists())
                result = manage_skill("install", agent, destination=target)
                self.assertEqual(result["status"], "installed")
                self.assertEqual(inventory(target), inventory(bundle_directory()))
                check = manage_skill("check", agent, destination=target)
                self.assertEqual(check["status"], "current")
                self.assertEqual(check["runtime_verification"], "not_run")
                self.assertTrue(check["managed"])
                self.assertEqual(manage_skill("install", agent, destination=target)["status"], "current")
                self.assertEqual([p.name for p in target.parent.iterdir()], ["anything-to-godot"])

    def test_new_hosts_support_managed_updates_and_preserve_customizations(self):
        for agent in HOST_DIRECTORIES:
            with self.subTest(agent=agent), tempfile.TemporaryDirectory() as directory:
                root = Path(directory).resolve()
                source = root / "source"
                shutil.copytree(bundle_directory(), source)
                with patch("anything_to_godot.skill_installation.bundle_directory", return_value=source):
                    result = manage_skill("install", agent, project=root / "project")
                    target = Path(result["destination"])
                    (source / "references/tools.md").write_text("new upstream instructions", encoding="utf-8")
                    plan = manage_skill("update", agent, project=root / "project", dry_run=True)
                    self.assertEqual(plan["status"], "planned")
                    self.assertNotEqual((target / "references/tools.md").read_text(encoding="utf-8"), "new upstream instructions")
                    self.assertEqual(manage_skill("update", agent, project=root / "project")["status"], "updated")
                    (target / "SKILL.md").write_text("local customization", encoding="utf-8")
                    with self.assertRaisesRegex(ValueError, "Local modifications"):
                        manage_skill("update", agent, project=root / "project")

    def test_cli_accepts_new_hosts_and_rejects_unknown_host(self):
        root = Path(__file__).resolve().parents[1]
        with tempfile.TemporaryDirectory() as directory:
            for agent in (*HOST_DIRECTORIES, "unknown"):
                target = Path(directory) / agent
                result = subprocess.run([sys.executable, str(root / "scripts/dev.py"), "skill", "install",
                                         "--agent", agent, "--destination", str(target), "--dry-run"],
                                        capture_output=True, text=True)
                self.assertEqual(result.returncode, 2 if agent == "unknown" else 0, result.stderr)
                self.assertFalse(target.exists())
                if agent != "unknown":
                    self.assertEqual(json.loads(result.stdout)["agent"], agent)

    def test_update_changes_only_an_unmodified_managed_install(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory).resolve()
            source = root / "source"
            shutil.copytree(bundle_directory(), source)
            target = root / "installed"
            with patch("anything_to_godot.skill_installation.bundle_directory", return_value=source):
                (source / "obsolete.md").write_text("old", encoding="utf-8")
                manage_skill("install", "codex", destination=target)
                (source / "obsolete.md").unlink()
                (source / "references/tools.md").write_text("new reference", encoding="utf-8")
                before = inventory(target)
                plan = manage_skill("update", "codex", destination=target, dry_run=True)
                self.assertEqual(plan["changes"]["removed"], ["obsolete.md"])
                self.assertEqual(inventory(target), before)
                self.assertEqual(manage_skill("update", "codex", destination=target)["status"], "updated")
                self.assertEqual(inventory(target), inventory(source))
                (target / "references/tools.md").write_text("personal change", encoding="utf-8")
                before = inventory(target)
                self.assertEqual(manage_skill("check", "codex", destination=target)["status"], "modified")
                with self.assertRaisesRegex(ValueError, "Local modifications"):
                    manage_skill("update", "codex", destination=target)
                self.assertEqual(inventory(target), before)

    def test_unmanaged_files_and_extra_files_are_preserved(self):
        with tempfile.TemporaryDirectory() as directory:
            target = Path(directory).resolve() / "skill"
            target.mkdir()
            (target / "personal.md").write_text("keep", encoding="utf-8")
            self.assertEqual(manage_skill("check", "codebuddy", destination=target)["status"], "unmanaged")
            for action in ("install", "update"):
                with self.assertRaises(ValueError):
                    manage_skill(action, "codebuddy", destination=target)
            self.assertEqual((target / "personal.md").read_text(), "keep")
            other = Path(directory).resolve() / "managed"
            manage_skill("install", "codex", destination=other)
            nested = other / "references" / RECEIPT
            nested.write_text("custom file", encoding="utf-8")
            with self.assertRaisesRegex(ValueError, "extra files"):
                manage_skill("update", "codex", destination=other)
            self.assertEqual(nested.read_text(), "custom file")

    def test_missing_install_and_missing_managed_file_are_detected(self):
        with tempfile.TemporaryDirectory() as directory:
            target = Path(directory).resolve() / "skill"
            self.assertEqual(manage_skill("check", "codex", destination=target)["status"], "missing")
            self.assertFalse(target.exists())
            manage_skill("install", "codex", destination=target)
            (target / "references/tools.md").unlink()
            check = manage_skill("check", "codex", destination=target)
            self.assertEqual(check["status"], "outdated")
            self.assertIn("references/tools.md", check["changes"]["added"])
            manage_skill("update", "codex", destination=target)
            self.assertEqual(inventory(target), inventory(bundle_directory()))

    def test_invalid_receipt_and_source_overlap_do_not_write(self):
        with tempfile.TemporaryDirectory() as directory:
            target = Path(directory).resolve() / "skill"
            manage_skill("install", "codex", destination=target)
            receipt = target / RECEIPT
            data = json.loads(receipt.read_text())
            data["files"]["../outside"] = "a" * 64
            receipt.write_text(json.dumps(data), encoding="utf-8")
            before = inventory(target)
            with self.assertRaisesRegex(ValueError, "Invalid file entry"):
                manage_skill("update", "codex", destination=target)
            self.assertEqual(inventory(target), before)
            for path in (bundle_directory(), bundle_directory() / "nested"):
                with self.assertRaisesRegex(ValueError, "overlap"):
                    manage_skill("install", "codex", destination=path)

    def test_redirected_destination_is_rejected(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory).resolve()
            real = root / "real"
            real.mkdir()
            link = root / "redirect"
            try:
                link.symlink_to(real, target_is_directory=True)
            except OSError:
                if os.name != "nt":
                    self.skipTest("Creating symlinks is unavailable")
                result = subprocess.run(["cmd", "/d", "/c", "mklink", "/J", str(link), str(real)],
                                        capture_output=True)
                if result.returncode:
                    self.skipTest("Creating symlinks and junctions is unavailable")
            with self.assertRaisesRegex(ValueError, "Redirected"):
                manage_skill("install", "codex", destination=link / "skill")
            self.assertEqual(list(real.iterdir()), [])

    def test_publish_failure_restores_the_original_install(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory).resolve()
            source = root / "source"
            shutil.copytree(bundle_directory(), source)
            target = root / "installed"
            with patch("anything_to_godot.skill_installation.bundle_directory", return_value=source):
                manage_skill("install", "codex", destination=target)
                before = inventory(target)
                receipt = (target / RECEIPT).read_bytes()
                (source / "references/tools.md").write_text("updated", encoding="utf-8")
                original = Path.rename

                def fail_publish(path, destination):
                    if path.name == "new":
                        raise OSError("simulated publication failure")
                    return original(path, destination)

                with patch.object(Path, "rename", fail_publish):
                    with self.assertRaisesRegex(OSError, "simulated publication"):
                        manage_skill("update", "codex", destination=target)
                self.assertEqual(inventory(target), before)
                self.assertEqual((target / RECEIPT).read_bytes(), receipt)
                self.assertFalse(list(root.glob(".anything-to-godot-skill-*")))

    def test_failed_rollback_retains_original_files_for_recovery(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory).resolve()
            source = root / "source"
            shutil.copytree(bundle_directory(), source)
            target = root / "installed"
            with patch("anything_to_godot.skill_installation.bundle_directory", return_value=source):
                manage_skill("install", "codex", destination=target)
                before = inventory(target)
                (source / "references/tools.md").write_text("updated", encoding="utf-8")
                original = Path.rename

                def fail_publish_and_restore(path, destination):
                    if path.name in {"new", "old"}:
                        raise OSError("simulated lock")
                    return original(path, destination)

                with patch.object(Path, "rename", fail_publish_and_restore):
                    with self.assertRaisesRegex(RuntimeError, "original skill retained"):
                        manage_skill("update", "codex", destination=target)
                backups = list(root.glob(".anything-to-godot-skill-*/old"))
                self.assertEqual(len(backups), 1)
                self.assertEqual(inventory(backups[0]), before)


if __name__ == "__main__":
    unittest.main()
