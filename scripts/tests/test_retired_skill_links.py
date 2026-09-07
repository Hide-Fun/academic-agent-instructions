"""Scoped retirement transactions on disposable homes and committed fixture repos."""
import importlib.util
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import unittest
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[2]


class RetiredSkillLinksTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory(prefix="retired-skill-tests-")
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name).resolve()
        self.repo = self.root / "repo"
        (self.repo / "scripts").mkdir(parents=True)
        (self.repo / ".agents" / "skills").mkdir(parents=True)
        for name in ("manage-personal-skills.sh", "manage-personal-skills.ps1",
                     "manage-retired-skill-links.py", "skill-consolidation-2026-09.json"):
            shutil.copy2(ROOT / "scripts" / name, self.repo / "scripts" / name)
        for args in (("init", "-q"), ("add", "."),
                     ("-c", "user.name=Test", "-c", "user.email=test@example.invalid", "commit", "-qm", "fixture")):
            subprocess.run(["git", *args], cwd=self.repo, check=True, capture_output=True)
        self.home = self.root / "home"
        (self.home / "skills").mkdir(parents=True)
        self.names = ["cognitive-rhythm-writing", "naturalize-japanese-prose"]
        for name in self.names:
            (self.home / "skills" / name).symlink_to(self.repo / ".agents" / "skills" / name)

    def run_mode(self, mode, *extra, good=True):
        result = subprocess.run(["bash", str(self.repo / "scripts" / "manage-personal-skills.sh"),
                                 mode, "--codex-home", str(self.home), *extra],
                                cwd=self.repo, capture_output=True, text=True)
        self.assertEqual(result.returncode == 0, good, result.stdout + result.stderr)
        return result.stdout

    def selection(self):
        return [value for name in self.names for value in ("--skill", name)]

    def install(self):
        text = self.run_mode("retire", *self.selection())
        return Path(dict(line.split("=", 1) for line in text.splitlines())["backup"])

    def module(self):
        spec = importlib.util.spec_from_file_location("retired", self.repo / "scripts" / "manage-retired-skill-links.py")
        module = importlib.util.module_from_spec(spec)
        # Import must not dirty the committed fixture before the transaction.
        with patch.object(sys, "dont_write_bytecode", True):
            spec.loader.exec_module(module)
        return module

    def test_retire_and_restore_only_selected_links(self):
        unrelated = self.home / "skills" / "local-skill"
        unrelated.write_bytes(b"keep\x00me")
        for mode in ("retire-inspect", "retire-dry-run"):
            self.assertEqual(self.run_mode(mode, *self.selection()).count("retirable-link"), 2)
            self.assertFalse((self.home / "backups").exists())
        backup = self.install()
        for name in self.names:
            self.assertFalse(os.path.lexists(self.home / "skills" / name))
            self.assertTrue((backup / "existing" / name).is_symlink())
        self.run_mode("retire-validate", *self.selection())
        self.assertIn("retired=0", self.run_mode("retire", *self.selection()))
        self.run_mode("retire-rollback", "--backup", str(backup))
        for name in self.names:
            self.assertEqual(os.readlink(self.home / "skills" / name), str(self.repo / ".agents" / "skills" / name))
        self.assertEqual(unrelated.read_bytes(), b"keep\x00me")

    def test_protect_real_custom_and_occupied_restore_paths(self):
        for custom in (False, True):
            target = self.home / "skills" / self.names[1]
            target.unlink()
            if custom:
                target.symlink_to(self.root / "different-source")
            else:
                target.write_text("local content")
            self.run_mode("retire", *self.selection(), good=False)
            self.assertTrue((self.home / "skills" / self.names[0]).is_symlink())
            self.assertFalse((self.home / "backups").exists())
        target.unlink()
        target.symlink_to(self.repo / ".agents" / "skills" / self.names[1])
        backup = self.install()
        target.write_text("new user content")
        self.run_mode("retire-rollback", "--backup", str(backup), good=False)
        self.assertEqual(target.read_text(), "new user content")
        self.assertTrue((backup / "existing" / self.names[0]).is_symlink())

    def test_reject_unknown_missing_selection_dirty_source_and_linked_parents(self):
        self.run_mode("retire", good=False)
        self.run_mode("retire", "--skill", "unknown", good=False)
        (self.repo / "dirty").write_text("uncommitted")
        self.run_mode("retire", *self.selection(), good=False)
        (self.repo / "dirty").unlink()
        (self.home / "backups").symlink_to(self.root)
        self.run_mode("retire", *self.selection(), good=False)
        self.assertTrue((self.home / "skills" / self.names[0]).is_symlink())

    def test_partial_move_failure_restores_the_prior_links(self):
        module = self.module()
        real_rename = os.rename
        calls = 0

        def fail_second(source, target):
            nonlocal calls
            calls += 1
            if calls == 2:
                raise OSError("injected move failure")
            return real_rename(source, target)

        with patch.object(module.os, "rename", side_effect=fail_second):
            with self.assertRaises(OSError):
                module.retire(self.home, self.names)
        self.assertTrue(all((self.home / "skills" / name).is_symlink() for name in self.names))
        metadata = next((self.home / "backups" / "retired-personal-skills").glob("*/retirement.json"))
        self.assertEqual(json.loads(metadata.read_text())["state"], "recovered")

    def test_lock_and_metadata_tampering_fail_closed(self):
        lock = self.home / ".retired-skill-links.lock"
        lock.write_text("another operation")
        self.run_mode("retire", *self.selection(), good=False)
        self.assertEqual(lock.read_text(), "another operation")
        lock.unlink()
        backup = self.install()
        metadata = backup / "retirement.json"
        record = json.loads(metadata.read_text())
        record["names"] = ["../../outside"]
        metadata.write_text(json.dumps(record))
        self.run_mode("retire-rollback", "--backup", str(backup), good=False)
        self.assertTrue((backup / "existing" / self.names[0]).is_symlink())

    def test_explicit_source_checkout_must_share_git_identity(self):
        sibling = self.root / "sibling"
        subprocess.run(["git", "worktree", "add", "--detach", str(sibling), "HEAD"],
                       cwd=self.repo, check=True, capture_output=True)
        args = ["bash", str(sibling / "scripts" / "manage-personal-skills.sh"), "retire",
                "--source-repo", str(self.repo), "--codex-home", str(self.home), *self.selection()]
        result = subprocess.run(args, cwd=sibling, capture_output=True, text=True)
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        backup = Path(dict(line.split("=", 1) for line in result.stdout.splitlines())["backup"])
        result = subprocess.run([*args[:2], "retire-rollback", "--source-repo", str(self.repo),
                                 "--codex-home", str(self.home), "--backup", str(backup)],
                                cwd=sibling, capture_output=True, text=True)
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        other = self.root / "unrelated"
        other.mkdir()
        subprocess.run(["git", "init", "-q"], cwd=other, check=True)
        self.run_mode("retire-inspect", "--source-repo", str(other), *self.selection(), good=False)
        self.assertTrue(all((self.home / "skills" / name).is_symlink() for name in self.names))

    def test_bash_and_powershell_delegate_the_same_modes_and_arguments(self):
        bash = (ROOT / "scripts" / "manage-personal-skills.sh").read_text()
        powershell = (ROOT / "scripts" / "manage-personal-skills.ps1").read_text()
        for mode in self.module().MODES:
            self.assertIn(mode, bash)
            self.assertIn(mode, powershell)
        for value in ("manage-retired-skill-links.py", "--codex-home", "--backup", "--skill", "--source-repo"):
            self.assertIn(value, powershell)


if __name__ == "__main__":
    unittest.main()
