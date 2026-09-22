from __future__ import annotations

import contextlib
import importlib.util
import io
import json
from pathlib import Path
import tarfile
import tempfile
import unittest
from unittest import mock


SCRIPT = Path(__file__).resolve().parents[1] / "manage-locked-skills.py"
SPEC = importlib.util.spec_from_file_location("manage_locked_skills", SCRIPT)
assert SPEC and SPEC.loader
MODULE = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(MODULE)


class LockedSkillManagementTests(unittest.TestCase):
    def test_cli_selection_limits_install_and_rejects_unknown(self) -> None:
        import sys
        with mock.patch.object(sys, "argv", [str(SCRIPT), "install", "--skill", "i-have-adhd", "--skill", "i-have-adhd"]), mock.patch.object(MODULE, "install_locked_skills") as install:
            MODULE.main()
        selected = install.call_args.args[0]
        self.assertEqual([skill["name"] for _, skill in MODULE.iter_skills(selected)], ["i-have-adhd"])
        with mock.patch.object(sys, "argv", [str(SCRIPT), "install", "--skill", "missing-skill"]), mock.patch.object(MODULE, "install_locked_skills") as install:
            with self.assertRaises(MODULE.SkillManagementError):
                MODULE.main()
            install.assert_not_called()
        with mock.patch.object(sys, "argv", [str(SCRIPT), "rollback", "--skill", "i-have-adhd"]):
            with self.assertRaises(MODULE.SkillManagementError):
                MODULE.main()

    def make_skill(self, root: Path, name: str, body: str) -> Path:
        skill = root / name
        skill.mkdir(parents=True)
        (skill / "SKILL.md").write_text(
            f"---\nname: {name}\ndescription: fixture\n---\n\n{body}\n",
            encoding="utf-8",
        )
        return skill

    def make_archive(self, archive: Path, source_tree: Path, top: str) -> None:
        with tarfile.open(archive, "w:gz") as output:
            output.add(source_tree, arcname=top)

    def test_install_backs_up_and_rollback_restores(self) -> None:
        with tempfile.TemporaryDirectory() as raw_tmp:
            temporary = Path(raw_tmp)
            source_root = temporary / "source"
            locked_source = self.make_skill(source_root / "skills", "fixture-skill", "locked")
            expected_hash = MODULE.tree_hash(locked_source)
            commit = "1" * 40
            lock = {
                "schema_version": 1,
                "tree_hash": "sha256-tree-v1",
                "system_skills": ["fixture-system"],
                "runtime_dependencies": [],
                "sources": [
                    {
                        "id": "fixture-source",
                        "classification": "external",
                        "repository": "https://github.com/example/fixture",
                        "commit": commit,
                        "license": "MIT",
                        "skills": [
                            {
                                "name": "fixture-skill",
                                "path": "skills/fixture-skill",
                                "sha256": expected_hash,
                            }
                        ],
                    }
                ],
            }
            lock_path = temporary / "skills.lock.json"
            lock_path.write_text(json.dumps(lock), encoding="utf-8")
            cache = temporary / "cache"
            cache.mkdir()
            archive = cache / f"fixture-source-{commit}.tar.gz"
            self.make_archive(archive, source_root, f"fixture-{commit}")

            codex_home = temporary / "codex-home"
            system_skill = codex_home / "skills" / ".system" / "fixture-system"
            system_skill.mkdir(parents=True)
            (system_skill / "SKILL.md").write_text("system\n", encoding="utf-8")
            existing = self.make_skill(codex_home / "skills", "fixture-skill", "existing")
            existing_hash = MODULE.tree_hash(existing)

            output = io.StringIO()
            with mock.patch.object(MODULE, "DEFAULT_LOCK", lock_path), mock.patch.object(
                MODULE, "require_clean_repository", return_value="2" * 40
            ), contextlib.redirect_stdout(output):
                MODULE.install_locked_skills(lock, codex_home, cache, offline=True)

            installed = codex_home / "skills" / "fixture-skill"
            self.assertEqual(MODULE.tree_hash(installed), expected_hash)
            backup_line = next(
                line for line in output.getvalue().splitlines() if line.startswith("backup=")
            )
            backup = Path(backup_line.removeprefix("backup="))
            self.assertEqual(
                MODULE.tree_hash(backup / "existing" / "fixture-skill"), existing_hash
            )

            MODULE.rollback_locked_skills(codex_home, str(backup))
            self.assertEqual(MODULE.tree_hash(installed), existing_hash)
            self.assertTrue((backup / "rolled-back").is_file())

    def test_hash_mismatch_stops_before_existing_target_moves(self) -> None:
        with tempfile.TemporaryDirectory() as raw_tmp:
            temporary = Path(raw_tmp)
            source_root = temporary / "source"
            self.make_skill(source_root / "skills", "fixture-skill", "downloaded")
            commit = "3" * 40
            lock = {
                "schema_version": 1,
                "tree_hash": "sha256-tree-v1",
                "system_skills": ["fixture-system"],
                "runtime_dependencies": [],
                "sources": [
                    {
                        "id": "fixture-source",
                        "classification": "external",
                        "repository": "https://github.com/example/fixture",
                        "commit": commit,
                        "license": "MIT",
                        "skills": [
                            {
                                "name": "fixture-skill",
                                "path": "skills/fixture-skill",
                                "sha256": "0" * 64,
                            }
                        ],
                    }
                ],
            }
            lock_path = temporary / "skills.lock.json"
            lock_path.write_text(json.dumps(lock), encoding="utf-8")
            cache = temporary / "cache"
            cache.mkdir()
            self.make_archive(
                cache / f"fixture-source-{commit}.tar.gz",
                source_root,
                f"fixture-{commit}",
            )
            codex_home = temporary / "codex-home"
            system_skill = codex_home / "skills" / ".system" / "fixture-system"
            system_skill.mkdir(parents=True)
            (system_skill / "SKILL.md").write_text("system\n", encoding="utf-8")
            existing = self.make_skill(codex_home / "skills", "fixture-skill", "existing")
            existing_hash = MODULE.tree_hash(existing)

            with mock.patch.object(MODULE, "DEFAULT_LOCK", lock_path), mock.patch.object(
                MODULE, "require_clean_repository", return_value="4" * 40
            ):
                with self.assertRaises(MODULE.SkillManagementError):
                    MODULE.install_locked_skills(lock, codex_home, cache, offline=True)

            self.assertEqual(MODULE.tree_hash(existing), existing_hash)
            backup_parent = codex_home / "backups" / "locked-skills"
            self.assertFalse(backup_parent.exists())

    def test_archive_link_is_rejected(self) -> None:
        with tempfile.TemporaryDirectory() as raw_tmp:
            temporary = Path(raw_tmp)
            archive = temporary / "unsafe.tar.gz"
            payload = temporary / "payload.txt"
            payload.write_text("payload", encoding="utf-8")
            with tarfile.open(archive, "w:gz") as output:
                output.add(payload, arcname="root/payload.txt")
                link = tarfile.TarInfo("root/link")
                link.type = tarfile.SYMTYPE
                link.linkname = "payload.txt"
                output.addfile(link)
            with self.assertRaises(MODULE.SkillManagementError):
                MODULE.safe_extract_archive(archive, temporary / "out")


if __name__ == "__main__":
    unittest.main()
