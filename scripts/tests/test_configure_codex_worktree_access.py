#!/usr/bin/env python3
from __future__ import annotations

import json
import subprocess
import sys
import tempfile
import tomllib
import unittest
from pathlib import Path


REPO_ROOT = Path(__file__).resolve().parents[2]
SCRIPT = (
    REPO_ROOT
    / ".agents"
    / "skills"
    / "github-issue-collaboration"
    / "scripts"
    / "configure_codex_worktree_access.py"
)


class ConfigureCodexWorktreeAccessTest(unittest.TestCase):
    def make_layout(self, root: Path) -> tuple[Path, Path, Path]:
        repo = root / "project"
        codex_home = root / ".codex"
        repo.mkdir()
        codex_home.mkdir()
        (repo / ".git").mkdir()
        manifest_dir = repo / ".github"
        manifest_dir.mkdir()
        manifest = {"worktree_root": "project-worktrees/github-issue-collaboration"}
        (manifest_dir / "github-issue-collaboration.json").write_text(
            json.dumps(manifest), encoding="utf-8"
        )
        expected_root = (
            repo.resolve().parent / "project-worktrees" / "github-issue-collaboration"
        )
        return repo, codex_home, expected_root

    def run_helper(
        self, mode: str, repo: Path, codex_home: Path
    ) -> subprocess.CompletedProcess[str]:
        return subprocess.run(
            [
                sys.executable,
                str(SCRIPT),
                mode,
                "--repo-root",
                str(repo),
                "--codex-home",
                str(codex_home),
            ],
            text=True,
            capture_output=True,
            check=False,
        )

    def test_install_creates_config_and_is_idempotent(self) -> None:
        with tempfile.TemporaryDirectory() as temporary:
            repo, codex_home, expected_root = self.make_layout(Path(temporary))

            inspected = self.run_helper("inspect", repo, codex_home)
            self.assertEqual(inspected.returncode, 0, inspected.stderr)
            self.assertTrue(json.loads(inspected.stdout)["change_required"])
            self.assertFalse((codex_home / "config.toml").exists())

            installed = self.run_helper("install", repo, codex_home)
            self.assertEqual(installed.returncode, 0, installed.stderr)
            installed_result = json.loads(installed.stdout)
            self.assertTrue(installed_result["changed"])
            self.assertIsNone(installed_result["backup_path"])

            parsed = tomllib.loads(
                (codex_home / "config.toml").read_text(encoding="utf-8")
            )
            self.assertEqual(parsed["sandbox_mode"], "workspace-write")
            self.assertEqual(
                parsed["sandbox_workspace_write"]["writable_roots"],
                [str(expected_root)],
            )

            repeated = self.run_helper("install", repo, codex_home)
            self.assertEqual(repeated.returncode, 0, repeated.stderr)
            repeated_result = json.loads(repeated.stdout)
            self.assertFalse(repeated_result["changed"])
            self.assertIsNone(repeated_result["backup_path"])

    def test_install_preserves_existing_config_and_creates_backup(self) -> None:
        with tempfile.TemporaryDirectory() as temporary:
            repo, codex_home, expected_root = self.make_layout(Path(temporary))
            config = codex_home / "config.toml"
            original = (
                'model = "gpt-test"\n'
                'sandbox_mode = "workspace-write"\n\n'
                'approval_policy = "on-request"\n'
                'approvals_reviewer = "user"\n\n'
                "[sandbox_workspace_write]\n"
                "network_access = false\n"
                'writable_roots = ["/existing/root"]\n\n'
                '[projects."/example"]\n'
                'trust_level = "trusted"\n'
            )
            config.write_text(original, encoding="utf-8")

            installed = self.run_helper("install", repo, codex_home)
            self.assertEqual(installed.returncode, 0, installed.stderr)
            result = json.loads(installed.stdout)
            backup = Path(result["backup_path"])
            self.assertEqual(backup.read_text(encoding="utf-8"), original)

            parsed = tomllib.loads(config.read_text(encoding="utf-8"))
            self.assertEqual(parsed["model"], "gpt-test")
            self.assertEqual(parsed["approval_policy"], "on-request")
            self.assertEqual(parsed["approvals_reviewer"], "user")
            self.assertFalse(parsed["sandbox_workspace_write"]["network_access"])
            self.assertEqual(
                parsed["sandbox_workspace_write"]["writable_roots"],
                ["/existing/root", str(expected_root)],
            )
            self.assertEqual(parsed["projects"]["/example"]["trust_level"], "trusted")

    def test_non_workspace_write_mode_is_rejected_without_changes(self) -> None:
        with tempfile.TemporaryDirectory() as temporary:
            repo, codex_home, _ = self.make_layout(Path(temporary))
            config = codex_home / "config.toml"
            original = 'sandbox_mode = "read-only"\n'
            config.write_text(original, encoding="utf-8")

            installed = self.run_helper("install", repo, codex_home)
            self.assertEqual(installed.returncode, 1)
            self.assertIn("other than workspace-write", installed.stdout)
            self.assertEqual(config.read_text(encoding="utf-8"), original)
            self.assertFalse((codex_home / "backups").exists())


if __name__ == "__main__":
    unittest.main()
