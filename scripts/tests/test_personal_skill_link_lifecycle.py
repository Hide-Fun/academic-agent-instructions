"""Offline regression of the real Bash installer in an isolated temporary home.

Run: python3 -B -m unittest discover -s scripts/tests \
    -p test_personal_skill_link_lifecycle.py -v
No Skill helper is executed and no environment home variable is reassigned.
"""

from __future__ import annotations

import hashlib
import os
from pathlib import Path
import shutil
import stat
import subprocess
import tempfile
import unittest


REPO_ROOT = Path(__file__).resolve().parents[2]
SOURCE_ROOT = REPO_ROOT / ".agents" / "skills"
INSTALLER = REPO_ROOT / "scripts" / "manage-personal-skills.sh"


def snapshot(root: Path) -> dict[str, tuple]:
    """Record names, types, modes and exact bytes without traversing any link."""
    entries = {}

    def visit(path: Path) -> None:
        info = path.lstat()
        key = path.relative_to(root).as_posix()
        mode = stat.S_IMODE(info.st_mode)
        if stat.S_ISLNK(info.st_mode):
            entries[key] = ("link", mode, os.readlink(path))
        elif stat.S_ISDIR(info.st_mode):
            entries[key] = ("directory", mode)
            for child in sorted(path.iterdir()):
                visit(child)
        elif stat.S_ISREG(info.st_mode):
            entries[key] = ("file", mode, path.read_bytes())
        else:
            raise AssertionError(f"Unexpected special file: {path}")

    visit(root)
    return entries


def source_digest() -> str:
    """Hash the source tree read-only, retaining link boundaries."""
    digest = hashlib.sha256()
    for name, entry in sorted(snapshot(SOURCE_ROOT).items()):
        for field in (name, *entry):
            data = field if isinstance(field, bytes) else str(field).encode("utf-8")
            digest.update(len(data).to_bytes(8, "big"))
            digest.update(data)
    return digest.hexdigest()


@unittest.skipUnless(shutil.which("bash"), "Bash is required for this installer")
class PersonalSkillLinkLifecycleTests(unittest.TestCase):
    def test_all_discovered_skills_install_validate_and_rollback(self) -> None:
        before_source = source_digest()
        self.addCleanup(lambda: self.assertEqual(source_digest(), before_source))
        names = sorted(
            path.name
            for path in SOURCE_ROOT.iterdir()
            if not path.is_symlink() and path.is_dir() and (path / "SKILL.md").is_file()
        )
        self.assertGreaterEqual(len(names), 3, "Need two conflicts and one correct link")
        directory_name, file_name, kept_name = names[:3]
        managed = set(names) - {kept_name}
        replaced = {directory_name, file_name}
        created = managed - replaced

        # TemporaryDirectory's cleanup removes symlinks without following them.
        with tempfile.TemporaryDirectory(prefix="personal-skill-lifecycle-") as raw_tmp:
            temporary = Path(raw_tmp).resolve()
            fixture_home = temporary / "isolated-codex-home"
            self.assertTrue(fixture_home.is_absolute())
            self.assertNotIn(REPO_ROOT, fixture_home.parents)
            self.assertNotIn(fixture_home, REPO_ROOT.parents)
            target = fixture_home / "skills"
            target.mkdir(parents=True)

            conflict = target / directory_name
            (conflict / "nested" / "empty").mkdir(parents=True)
            (conflict / "SKILL.md").write_bytes(b"original local skill\r\n")
            (conflict / "nested" / "payload.bin").write_bytes(bytes(range(256)))
            (conflict / "nested" / "payload.bin").chmod(0o640)
            (target / file_name).write_bytes(b"plain conflict\x00\xff\n")
            kept = target / kept_name
            kept.symlink_to(SOURCE_ROOT / kept_name, target_is_directory=True)
            kept_identity = (kept.lstat().st_dev, kept.lstat().st_ino)
            unmanaged_name = "unmanaged-fixture"
            while unmanaged_name in names:
                unmanaged_name += "-extra"
            unmanaged = target / unmanaged_name
            unmanaged.mkdir()
            (unmanaged / "notes.bin").write_bytes(b"leave untouched\x00\xff")
            original_unmanaged = snapshot(unmanaged)
            original_skills = snapshot(target)
            original_home = snapshot(fixture_home)

            def run(mode: str, *extra: str) -> str:
                # Every invocation, including read-only modes, has this exact target.
                self.assertEqual(fixture_home.parent, temporary)
                self.assertFalse(fixture_home.is_symlink())
                result = subprocess.run(
                    ["bash", str(INSTALLER), mode, "--codex-home", str(fixture_home), *extra],
                    cwd=REPO_ROOT,
                    capture_output=True,
                    text=True,
                    timeout=60,
                    check=False,
                )
                self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
                self.assertEqual(result.stderr, "")
                return result.stdout

            def fields(output: str) -> dict[str, str]:
                return dict(line.split("=", 1) for line in output.splitlines() if "=" in line)

            def states(output: str) -> dict[str, str]:
                rows = [line.split("\t") for line in output.splitlines() if "\t" in line]
                self.assertEqual(len(rows), len(names))
                self.assertEqual({row[1] for row in rows}, set(names))
                return {row[1]: row[0] for row in rows}

            for mode in ("inspect", "dry-run"):
                output = run(mode)
                self.assertEqual(fields(output), {
                    "source_root": str(SOURCE_ROOT),
                    "codex_home": str(fixture_home),
                    "skills_target": str(target),
                })
                labels = ("linked", "existing-path", "missing") if mode == "inspect" else (
                    "keep", "backup-and-link", "link"
                )
                self.assertEqual(states(output), {
                    name: labels[0] if name == kept_name else labels[1] if name in replaced else labels[2]
                    for name in names
                })
                self.assertEqual(snapshot(fixture_home), original_home)

            installed = fields(run("install"))
            self.assertEqual(installed["linked"], str(len(managed)))
            self.assertEqual(installed["source_root"], str(SOURCE_ROOT))
            self.assertEqual(installed["codex_home"], str(fixture_home))
            backup = Path(installed["backup"])
            self.assertEqual(backup.parent, fixture_home / "backups" / "personal-skills")
            self.assertFalse(backup.is_symlink())
            self.assertEqual((backup / "completed").read_bytes(), b"")
            self.assertEqual((backup / "source-root.txt").read_text(), str(SOURCE_ROOT) + "\n")
            for filename, expected in (
                ("managed.txt", managed), ("replaced.txt", replaced),
                ("created.txt", created), ("linked.txt", managed),
            ):
                recorded = (backup / filename).read_text().splitlines()
                self.assertEqual(len(recorded), len(expected))
                self.assertEqual(set(recorded), expected)
            self.assertEqual({path.name for path in (backup / "existing").iterdir()}, replaced)
            for name in replaced:
                expected = {
                    "." if key == name else key[len(name) + 1:]: value
                    for key, value in original_skills.items()
                    if key == name or key.startswith(name + "/")
                }
                self.assertEqual(snapshot(backup / "existing" / name), expected)
            for name in names:
                self.assertTrue((target / name).is_symlink())
                self.assertEqual(os.readlink(target / name), str(SOURCE_ROOT / name))
            self.assertEqual((kept.lstat().st_dev, kept.lstat().st_ino), kept_identity)
            self.assertEqual(snapshot(unmanaged), original_unmanaged)

            validation = run("validate")
            self.assertEqual(states(validation), dict.fromkeys(names, "ok"))
            self.assertEqual(fields(validation), {"validated": str(len(names))})
            before_second_install = snapshot(fixture_home)
            self.assertEqual(fields(run("install")), {"already_linked": str(len(names))})
            self.assertEqual(snapshot(fixture_home), before_second_install)
            self.assertEqual(list(backup.parent.iterdir()), [backup])

            self.assertEqual(fields(run("rollback", "--backup", str(backup))), {"rolled_back": str(backup)})
            self.assertEqual(snapshot(target), original_skills)
            self.assertEqual((kept.lstat().st_dev, kept.lstat().st_ino), kept_identity)
            self.assertEqual(list((backup / "existing").iterdir()), [])
            self.assertEqual(source_digest(), before_source)
            print(
                f"personal_skill_lifecycle: discovered={len(names)} linked_first={len(managed)} "
                f"already_linked={len(names)} validated={len(names)} restored=true source_unchanged=true"
            )


if __name__ == "__main__":
    unittest.main()
