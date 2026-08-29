from __future__ import annotations

import json
import stat
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path


SCRIPT = Path(__file__).resolve().parents[1] / "scripts" / "init_workspace.py"
MARKER = "# BEGIN collective-orchestrator managed ignores"


def run_initializer(root: Path, *, check: bool = True) -> subprocess.CompletedProcess[str]:
    return subprocess.run(
        [sys.executable, str(SCRIPT), "--root", str(root), "--goal", "test goal"],
        check=check,
        capture_output=True,
        text=True,
    )


def is_ignored(root: Path, path: str) -> bool:
    result = subprocess.run(
        ["git", "-C", str(root), "check-ignore", "-q", "--no-index", path],
        check=False,
    )
    return result.returncode == 0


class InitWorkspaceGitignoreTests(unittest.TestCase):
    def make_root(self) -> tuple[tempfile.TemporaryDirectory[str], Path]:
        temporary = tempfile.TemporaryDirectory()
        root = Path(temporary.name)
        subprocess.run(["git", "init", "-q", str(root)], check=True)
        return temporary, root

    def test_tracks_portable_state_and_ignores_runtime(self) -> None:
        temporary, root = self.make_root()
        with temporary:
            ignore = root / ".gitignore"
            ignore.write_text("build/\n", encoding="utf-8")

            run_initializer(root)

            content = ignore.read_text(encoding="utf-8")
            workflow = json.loads(
                (root / ".collective" / "workflow.json").read_text(encoding="utf-8")
            )
            self.assertTrue(content.startswith("build/\n"))
            self.assertIn(MARKER, content)
            self.assertFalse(is_ignored(root, ".collective/workflow.json"))
            self.assertFalse(is_ignored(root, ".collective/checkpoint.json"))
            self.assertFalse(is_ignored(root, ".collective/evidence-index.jsonl"))
            self.assertTrue(is_ignored(root, ".collective/runtime/state.sqlite3"))
            self.assertTrue(is_ignored(root, ".collective/artifacts/temporary/log.txt"))
            self.assertFalse(is_ignored(root, ".collective/artifacts/accepted/report.md"))
            self.assertEqual(
                workflow["operator_defaults"],
                {"model": "gpt-5.6-sol", "reasoning_effort": "medium"},
            )

    def test_initialization_is_idempotent(self) -> None:
        temporary, root = self.make_root()
        with temporary:
            run_initializer(root)
            first_ignore = (root / ".gitignore").read_text(encoding="utf-8")
            first_checkpoint = (root / ".collective" / "checkpoint.json").read_text(
                encoding="utf-8"
            )
            run_initializer(root)
            second_ignore = (root / ".gitignore").read_text(encoding="utf-8")
            second_checkpoint = (root / ".collective" / "checkpoint.json").read_text(
                encoding="utf-8"
            )

            self.assertEqual(first_ignore, second_ignore)
            self.assertEqual(first_checkpoint, second_checkpoint)
            self.assertEqual(second_ignore.count(MARKER), 1)

    def test_preserves_existing_gitignore_mode(self) -> None:
        temporary, root = self.make_root()
        with temporary:
            ignore = root / ".gitignore"
            ignore.write_text("build/\n", encoding="utf-8")
            ignore.chmod(0o640)

            run_initializer(root)

            self.assertEqual(stat.S_IMODE(ignore.stat().st_mode), 0o640)

    def test_managed_block_overrides_legacy_blanket_ignore(self) -> None:
        temporary, root = self.make_root()
        with temporary:
            ignore = root / ".gitignore"
            ignore.write_text(".collective/\n", encoding="utf-8")

            run_initializer(root)

            self.assertFalse(is_ignored(root, ".collective/workflow.json"))
            self.assertTrue(is_ignored(root, ".collective/runtime/state.sqlite3"))

    def test_non_git_directory_does_not_gain_gitignore(self) -> None:
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)

            run_initializer(root)

            self.assertFalse((root / ".gitignore").exists())
            self.assertTrue((root / ".collective" / "workflow.json").is_file())
            self.assertTrue((root / ".collective" / "checkpoint.json").is_file())
            self.assertTrue((root / ".collective" / "runtime" / "state.sqlite3").is_file())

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
