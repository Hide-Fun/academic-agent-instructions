from __future__ import annotations

import importlib.util
import json
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from unittest import mock


SCRIPT = Path(__file__).resolve().parents[1] / "scripts" / "workspace_plan.py"


def load_planner():
    spec = importlib.util.spec_from_file_location("collective_workspace_plan_test", SCRIPT)
    if spec is None or spec.loader is None:
        raise AssertionError("could not load workspace planner")
    module = importlib.util.module_from_spec(spec)
    sys.modules[spec.name] = module
    spec.loader.exec_module(module)
    return module


def run_plan(*args: str, check: bool = True) -> tuple[subprocess.CompletedProcess[str], dict]:
    # Each existing fixture is itself the task project. Mismatch tests supply
    # a distinct explicit anchor; the production CLI never defaults this value.
    if "--project-root" not in args:
        args = (*args, "--project-root", args[args.index("--root") + 1])
    result = subprocess.run(
        [sys.executable, str(SCRIPT), *args],
        check=False,
        capture_output=True,
        text=True,
    )
    if check and result.returncode != 0:
        raise AssertionError(result.stderr)
    payload = json.loads((result.stdout if result.returncode == 0 else result.stderr).strip())
    return result, payload


class WorkspacePlanTests(unittest.TestCase):
    def make_repo(self) -> tuple[tempfile.TemporaryDirectory[str], Path]:
        temporary = tempfile.TemporaryDirectory()
        repo = Path(temporary.name).resolve() / "repo"
        repo.mkdir()
        subprocess.run(["git", "init", "-q", str(repo)], check=True)
        subprocess.run(["git", "-C", str(repo), "config", "user.email", "test@example.invalid"], check=True)
        subprocess.run(["git", "-C", str(repo), "config", "user.name", "Test User"], check=True)
        (repo / "tracked.txt").write_text("initial\n", encoding="utf-8")
        subprocess.run(["git", "-C", str(repo), "add", "tracked.txt"], check=True)
        subprocess.run(["git", "-C", str(repo), "commit", "-qm", "initial"], check=True)
        return temporary, repo

    def git_args(self, repo: Path, writable: Path, *extra: str) -> tuple[str, ...]:
        return (
            "--root",
            str(repo),
            "--write-path",
            ".agents/skills/example.py",
            "--writable-root",
            str(repo),
            "--read-only-root",
            str(repo / ".agents"),
            "--writable-root",
            str(writable),
            *extra,
        )

    def test_clean_protected_source_selects_dedicated_worktree(self) -> None:
        temporary, repo = self.make_repo()
        with temporary:
            worktrees = repo.parent / "worktrees"
            _, plan = run_plan(*self.git_args(repo, worktrees, "--worktree-root", str(worktrees), "--branch", "codex/task"))

            self.assertEqual(plan["action"], "use_worktree")
            self.assertEqual(plan["reason"], "create_dedicated_worktree")
            self.assertFalse(plan["source_dirty"])
            self.assertEqual(plan["argv"][:3], ["git", "worktree", "add"])
            self.assertNotIn("-C", plan["argv"])
            self.assertEqual(plan["cwd"], str(repo))
            self.assertEqual(plan["project_root"], str(repo))
            self.assertEqual(plan["argv"][-1], subprocess.check_output(["git", "-C", str(repo), "rev-parse", "HEAD"], text=True).strip())
            self.assertIn(str(Path(plan["workspace"]) / ".collective"), plan["required_paths"])
            self.assertIn(str(Path(plan["workspace"]) / ".gitignore"), plan["required_paths"])
            self.assertFalse(worktrees.exists())

    def test_dirty_source_is_preserved_and_head_is_pinned(self) -> None:
        temporary, repo = self.make_repo()
        with temporary:
            worktrees = repo.parent / "worktrees"
            (repo / "tracked.txt").write_text("dirty\n", encoding="utf-8")
            before = (repo / "tracked.txt").read_text(encoding="utf-8")

            _, plan = run_plan(*self.git_args(repo, worktrees, "--worktree-root", str(worktrees)))

            self.assertTrue(plan["source_dirty"])
            self.assertEqual((repo / "tracked.txt").read_text(encoding="utf-8"), before)
            self.assertEqual(plan["argv"][-1], plan["head"])
            self.assertFalse(worktrees.exists())

    def test_unregistered_worktree_root_fails_without_creating_files(self) -> None:
        temporary, repo = self.make_repo()
        with temporary:
            worktrees = repo.parent / "unregistered"
            result, plan = run_plan(
                "--root", str(repo),
                "--write-path", "result.txt",
                "--writable-root", str(repo),
                "--worktree-root", str(worktrees),
                check=False,
            )

            self.assertEqual(result.returncode, 3)
            self.assertEqual(plan["action"], "setup_required")
            self.assertEqual(plan["reason"], "worktree_destination_not_declared_writable")
            self.assertFalse(worktrees.exists())

    def test_rejects_write_path_escape_and_symlink_components(self) -> None:
        temporary, repo = self.make_repo()
        with temporary:
            result, plan = run_plan(
                "--root", str(repo), "--write-path", "../escape", "--writable-root", str(repo), check=False
            )
            self.assertEqual(result.returncode, 2)
            self.assertIn("project-relative", plan["error"])

            outside = repo.parent / "outside"
            outside.mkdir()
            (repo / "linked").symlink_to(outside, target_is_directory=True)
            result, plan = run_plan(
                "--root", str(repo), "--write-path", "linked/result", "--writable-root", str(repo), check=False
            )
            self.assertEqual(result.returncode, 2)
            self.assertIn("symbolic-link or reparse", plan["error"])
            self.assertFalse((outside / "result").exists())

    def test_reuses_only_registered_worktree_with_matching_branch(self) -> None:
        temporary, repo = self.make_repo()
        with temporary:
            worktrees = repo.parent / "worktrees"
            _, create_plan = run_plan(*self.git_args(repo, worktrees, "--worktree-root", str(worktrees), "--branch", "codex/reuse"))
            subprocess.run(create_plan["argv"], cwd=create_plan["cwd"], check=True, capture_output=True, text=True)

            _, reuse_plan = run_plan(*self.git_args(repo, worktrees, "--worktree-root", str(worktrees), "--branch", "codex/reuse"))

            self.assertEqual(reuse_plan["action"], "use_worktree")
            self.assertEqual(reuse_plan["reason"], "matching_registered_worktree")
            self.assertEqual(reuse_plan["workspace"], create_plan["workspace"])
            self.assertNotIn("argv", reuse_plan)

    def test_rejects_branch_checked_out_in_another_worktree(self) -> None:
        temporary, repo = self.make_repo()
        with temporary:
            registered = repo.parent / "elsewhere"
            subprocess.run(
                ["git", "-C", str(repo), "worktree", "add", "-qb", "codex/conflict", str(registered), "HEAD"],
                check=True,
            )
            worktrees = repo.parent / "worktrees"

            result, plan = run_plan(*self.git_args(repo, worktrees, "--worktree-root", str(worktrees), "--branch", "codex/conflict"), check=False)

            self.assertEqual(result.returncode, 3)
            self.assertEqual(plan["reason"], "branch_already_checked_out_elsewhere")

    def test_rejects_unregistered_destination_directory(self) -> None:
        temporary, repo = self.make_repo()
        with temporary:
            worktrees = repo.parent / "worktrees"
            _, proposed = run_plan(*self.git_args(repo, worktrees, "--worktree-root", str(worktrees), "--branch", "codex/occupied"))
            destination = Path(proposed["workspace"])
            destination.mkdir(parents=True)

            result, plan = run_plan(*self.git_args(repo, worktrees, "--worktree-root", str(worktrees), "--branch", "codex/occupied"), check=False)

            self.assertEqual(result.returncode, 3)
            self.assertEqual(plan["reason"], "destination_exists_but_is_not_registered_worktree")

    def test_rejects_unsafe_branch_name(self) -> None:
        temporary, repo = self.make_repo()
        with temporary:
            worktrees = repo.parent / "worktrees"
            result, plan = run_plan(*self.git_args(repo, worktrees, "--worktree-root", str(worktrees), "--branch", "../unsafe"), check=False)
            self.assertEqual(result.returncode, 2)
            self.assertIn("unsafe branch", plan["error"])
            self.assertFalse(worktrees.exists())

    def test_non_git_directory_can_use_current_workspace(self) -> None:
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary).resolve()
            _, plan = run_plan(
                "--root", str(root), "--write-path", "output/result.json", "--writable-root", str(root)
            )
            self.assertEqual(plan["action"], "use_current")
            self.assertFalse(plan["git"])
            self.assertFalse((root / "output").exists())

    def test_most_specific_protected_subtree_overrides_writable_root(self) -> None:
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary).resolve()
            result, plan = run_plan(
                "--root", str(root),
                "--write-path", "protected/result.json",
                "--writable-root", str(root),
                "--read-only-root", str(root / "protected"),
                check=False,
            )
            self.assertEqual(result.returncode, 3)
            self.assertEqual(plan["reason"], "current_workspace_not_declared_writable")
            self.assertFalse((root / "protected").exists())

    def test_broad_targets_reject_nested_read_only_boundaries(self) -> None:
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary).resolve()
            for target, protected in (
                ("src", root / "src" / "protected"),
                ("result.json", root / ".collective" / "runtime"),
            ):
                result, plan = run_plan(
                    "--root", str(root),
                    "--write-path", target,
                    "--writable-root", str(root),
                    "--read-only-root", str(protected),
                    check=False,
                )
                self.assertEqual(result.returncode, 3)
                self.assertEqual(plan["reason"], "current_workspace_not_declared_writable")

    def test_rc128_other_than_not_a_repository_is_not_masked(self) -> None:
        planner = load_planner()
        failure = subprocess.CompletedProcess(
            ["git"],
            128,
            stdout="",
            stderr="fatal: detected dubious ownership in repository\n",
        )
        with mock.patch.object(planner.subprocess, "run", return_value=failure):
            with self.assertRaises(planner.ContractError) as caught:
                planner._run_git(Path.cwd(), "rev-parse", "--show-toplevel", allow_not_repo=True)
        self.assertIn("dubious ownership", str(caught.exception))

    def test_matching_registration_rejects_unrelated_replacement_repository(self) -> None:
        temporary, repo = self.make_repo()
        with temporary:
            worktrees = repo.parent / "worktrees"
            _, proposed = run_plan(*self.git_args(repo, worktrees, "--worktree-root", str(worktrees), "--branch", "codex/replaced"))
            destination = Path(proposed["workspace"])
            subprocess.run(proposed["argv"], cwd=proposed["cwd"], check=True, capture_output=True, text=True)
            shutil.rmtree(destination)
            destination.mkdir()
            subprocess.run(["git", "init", "-qb", "codex/replaced", str(destination)], check=True)
            subprocess.run(["git", "-C", str(destination), "config", "user.email", "test@example.invalid"], check=True)
            subprocess.run(["git", "-C", str(destination), "config", "user.name", "Test User"], check=True)
            (destination / "other.txt").write_text("other\n", encoding="utf-8")
            subprocess.run(["git", "-C", str(destination), "add", "other.txt"], check=True)
            subprocess.run(["git", "-C", str(destination), "commit", "-qm", "other"], check=True)

            result, plan = run_plan(*self.git_args(repo, worktrees, "--worktree-root", str(worktrees), "--branch", "codex/replaced"), check=False)

            self.assertEqual(result.returncode, 3)
            self.assertEqual(plan["reason"], "registered_worktree_common_git_dir_mismatch")

    def test_matching_registration_rejects_missing_destination(self) -> None:
        temporary, repo = self.make_repo()
        with temporary:
            worktrees = repo.parent / "worktrees"
            _, proposed = run_plan(*self.git_args(repo, worktrees, "--worktree-root", str(worktrees), "--branch", "codex/missing"))
            subprocess.run(proposed["argv"], cwd=proposed["cwd"], check=True, capture_output=True, text=True)
            shutil.rmtree(Path(proposed["workspace"]))

            result, plan = run_plan(*self.git_args(repo, worktrees, "--worktree-root", str(worktrees), "--branch", "codex/missing"), check=False)

            self.assertEqual(result.returncode, 3)
            self.assertEqual(plan["reason"], "registered_worktree_destination_missing")

    def test_read_only_declaration_without_writable_root_requires_setup(self) -> None:
        result, plan = run_plan(
            "--root", ".",
            "--write-path", "result.json",
            "--read-only-root", str(Path.cwd().resolve()),
            check=False,
        )
        self.assertEqual(result.returncode, 3)
        self.assertEqual(plan["reason"], "no_declared_writable_root")

    def test_writable_external_temporary_directory_is_not_the_task_project(self) -> None:
        temporary, repo = self.make_repo()
        with temporary:
            outside = repo.parent / "temporary-audit"
            outside.mkdir()
            result, plan = run_plan(
                "--root", str(outside), "--project-root", str(repo),
                "--write-path", "report.md", "--writable-root", str(repo.parent),
                check=False,
            )
            self.assertEqual(result.returncode, 2)
            self.assertIn("outside the declared project", plan["error"])
            self.assertEqual(list(outside.iterdir()), [])
            self.assertFalse((repo / ".collective").exists())

    def test_registered_worktree_can_use_original_project_anchor(self) -> None:
        temporary, repo = self.make_repo()
        with temporary:
            worktrees = repo.parent / "worktrees"
            _, creation = run_plan(*self.git_args(repo, worktrees, "--worktree-root", str(worktrees)))
            subprocess.run(creation["argv"], cwd=creation["cwd"], check=True, capture_output=True)
            _, plan = run_plan(
                "--root", creation["workspace"], "--project-root", str(repo),
                "--write-path", "report.md", "--writable-root", str(worktrees),
            )
            self.assertEqual(plan["action"], "use_current")
            self.assertEqual(plan["project_root"], str(repo))
            self.assertEqual(plan["workspace"], creation["workspace"])
            self.assertNotIn("argv", plan)

    def test_project_anchor_must_be_explicit(self) -> None:
        with tempfile.TemporaryDirectory() as temporary:
            result = subprocess.run(
                [sys.executable, str(SCRIPT), "--root", temporary, "--writable-root", temporary],
                capture_output=True, text=True,
            )
            self.assertEqual(result.returncode, 2)
            self.assertIn("--project-root", result.stderr)
            self.assertEqual(list(Path(temporary).iterdir()), [])


if __name__ == "__main__":
    unittest.main()
