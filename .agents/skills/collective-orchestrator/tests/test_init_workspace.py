from __future__ import annotations

import stat
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path


SCRIPT = Path(__file__).resolve().parents[1] / "scripts" / "init_workspace.py"


def run_initializer(root: Path, *, check: bool = True) -> subprocess.CompletedProcess[str]:
    return subprocess.run(
        [sys.executable, str(SCRIPT), "--root", str(root), "--goal", "test goal"],
        check=check,
        capture_output=True,
        text=True,
    )


class InitWorkspaceGitignoreTests(unittest.TestCase):
    def make_root(self) -> tuple[tempfile.TemporaryDirectory[str], Path]:
        temporary = tempfile.TemporaryDirectory()
        root = Path(temporary.name)
        subprocess.run(["git", "init", "-q", str(root)], check=True)
        return temporary, root

    def test_adds_rule_without_replacing_existing_content(self) -> None:
        temporary, root = self.make_root()
        with temporary:
            ignore = root / ".gitignore"
            ignore.write_text("build/\n", encoding="utf-8")

            run_initializer(root)

            self.assertEqual(
                ignore.read_text(encoding="utf-8"),
                "build/\n\n# Local collective-orchestrator state.\n.collective/\n",
            )
            ignored = subprocess.run(
                ["git", "-C", str(root), "check-ignore", "-q", ".collective/metadata.json"],
                check=False,
            )
            self.assertEqual(ignored.returncode, 0)

    def test_initialization_is_idempotent(self) -> None:
        temporary, root = self.make_root()
        with temporary:
            run_initializer(root)
            first = (root / ".gitignore").read_text(encoding="utf-8")
            run_initializer(root)
            second = (root / ".gitignore").read_text(encoding="utf-8")

            self.assertEqual(first, second)
            self.assertEqual(second.splitlines().count(".collective/"), 1)

    def test_preserves_existing_gitignore_mode(self) -> None:
        temporary, root = self.make_root()
        with temporary:
            ignore = root / ".gitignore"
            ignore.write_text("build/\n", encoding="utf-8")
            ignore.chmod(0o640)

            run_initializer(root)

            self.assertEqual(stat.S_IMODE(ignore.stat().st_mode), 0o640)

    def test_later_negation_is_overridden(self) -> None:
        temporary, root = self.make_root()
        with temporary:
            ignore = root / ".gitignore"
            ignore.write_text(".collective/\n!.collective/\n", encoding="utf-8")

            run_initializer(root)

            self.assertEqual(ignore.read_text(encoding="utf-8").splitlines()[-1], ".collective/")
            self.assertEqual(ignore.read_text(encoding="utf-8").splitlines().count(".collective/"), 2)

    def test_non_git_directory_does_not_gain_gitignore(self) -> None:
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)

            run_initializer(root)

            self.assertFalse((root / ".gitignore").exists())
            self.assertTrue((root / ".collective" / "metadata.json").is_file())

    def test_refuses_symbolic_link_gitignore(self) -> None:
        temporary, root = self.make_root()
        with temporary:
            external = root.parent / f"{root.name}-external-ignore"
            external.write_text("preserve\n", encoding="utf-8")
            try:
                (root / ".gitignore").symlink_to(external)

                result = run_initializer(root, check=False)

                self.assertNotEqual(result.returncode, 0)
                self.assertIn("symbolic-link .gitignore", result.stderr)
                self.assertEqual(external.read_text(encoding="utf-8"), "preserve\n")
                self.assertFalse((root / ".collective").exists())
            finally:
                external.unlink(missing_ok=True)

    def test_refuses_non_file_gitignore(self) -> None:
        temporary, root = self.make_root()
        with temporary:
            (root / ".gitignore").mkdir()

            result = run_initializer(root, check=False)

            self.assertNotEqual(result.returncode, 0)
            self.assertIn("not a regular file", result.stderr)
            self.assertFalse((root / ".collective").exists())


if __name__ == "__main__":
    unittest.main()
