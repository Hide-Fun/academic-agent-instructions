import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path


REPO_ROOT = Path(__file__).resolve().parents[2]
RUNTIME = (
    REPO_ROOT
    / ".agents"
    / "skills"
    / "github-issue-collaboration"
    / "scripts"
    / "autonomy_runtime.py"
)


class GitHubIssueCollaborationRuntimeTests(unittest.TestCase):
    def setUp(self) -> None:
        self.temporary = tempfile.TemporaryDirectory()
        self.root = Path(self.temporary.name)
        self.repo = self.root / "repo"
        rules = self.repo / ".codex" / "rules" / "github-issue-collaboration.rules"
        rules.parent.mkdir(parents=True)
        rules.write_text("# approved fixture\n", encoding="utf-8")
        self.run_runtime(
            "manifest-init",
            "--repo-root",
            str(self.repo),
            "--repository",
            "owner/repo",
            "--remote",
            "origin",
            "--base-branch",
            "main",
            "--push-remote",
            "origin",
            "--worktree-root",
            ".worktrees/repo",
            "--max-items",
            "2",
            "--max-minutes",
            "60",
            "--execute-created-issue-same-cycle",
        )

    def tearDown(self) -> None:
        self.temporary.cleanup()

    def run_runtime(self, *arguments: str, expected: int = 0) -> dict:
        result = subprocess.run(
            [sys.executable, str(RUNTIME), *arguments],
            check=False,
            capture_output=True,
            text=True,
        )
        self.assertEqual(result.returncode, expected, result.stderr or result.stdout)
        output = result.stdout if expected == 0 else result.stderr
        return json.loads(output)

    def cycle(self, issue: str = "12") -> dict:
        return self.run_runtime(
            "cycle-init",
            "--repo-root",
            str(self.repo),
            "--issue",
            issue,
            "--agent",
            "codex-test",
            "--head",
            "a" * 40,
        )

    def cycle_args(self, cycle: dict) -> list[str]:
        return ["--repo-root", str(self.repo), "--cycle-dir", cycle["cycle_dir"]]

    def transition(self, cycle: dict, expect: str, target: str) -> dict:
        return self.run_runtime(
            "transition",
            *self.cycle_args(cycle),
            "--expect",
            expect,
            "--to",
            target,
        )

    def test_manifest_hash_and_worktree_plan(self) -> None:
        validated = self.run_runtime("manifest-validate", "--repo-root", str(self.repo))
        self.assertEqual(validated["config"]["repository"], "owner/repo")
        self.assertEqual(validated["config"]["autonomy"]["max_items_per_cycle"], 2)

        plan = self.run_runtime(
            "worktree-plan",
            "--repo-root",
            str(self.repo),
            "--issue",
            "12",
            "--slug",
            "Fix Retry Race",
        )
        self.assertTrue(plan["auto_create"])
        self.assertEqual(plan["branch"], "codex/issue-12-fix-retry-race")
        self.assertTrue(plan["destination"].endswith("issue-12-fix-retry-race"))

        duplicate = self.run_runtime(
            "manifest-init",
            "--repo-root",
            str(self.repo),
            "--repository",
            "owner/repo",
            "--remote",
            "origin",
            "--base-branch",
            "main",
            "--push-remote",
            "origin",
            expected=2,
        )
        self.assertIn("refusing to replace", duplicate["error"])

        rules = self.repo / ".codex" / "rules" / "github-issue-collaboration.rules"
        rules.write_text("# changed without setup review\n", encoding="utf-8")
        error = self.run_runtime(
            "manifest-validate", "--repo-root", str(self.repo), expected=2
        )
        self.assertIn("hash does not match", error["error"])

    def test_cycle_transitions_resume_and_multiple_items(self) -> None:
        cycle = self.cycle()
        active = self.run_runtime(
            "cycle-list",
            "--repo-root",
            str(self.repo),
            "--agent",
            "codex-test",
            "--active-only",
        )
        self.assertEqual(
            [item["cycle_id"] for item in active["cycles"]], [cycle["cycle_id"]]
        )

        invalid = self.run_runtime(
            "transition",
            *self.cycle_args(cycle),
            "--expect",
            "created",
            "--to",
            "reported",
            expected=2,
        )
        self.assertIn("invalid stage transition", invalid["error"])

        self.transition(cycle, "created", "claimed")
        self.transition(cycle, "claimed", "synced")
        self.transition(cycle, "synced", "working")
        self.transition(cycle, "working", "verified")
        self.transition(cycle, "verified", "reported")
        incomplete = self.run_runtime(
            "transition",
            *self.cycle_args(cycle),
            "--expect",
            "reported",
            "--to",
            "complete",
            expected=2,
        )
        self.assertIn("complete the current issue", incomplete["error"])
        self.run_runtime("complete-item", *self.cycle_args(cycle), "--issue", "12")

        next_item = self.run_runtime(
            "next-item",
            *self.cycle_args(cycle),
            "--issue",
            "13",
            "--head",
            "b" * 40,
        )
        self.assertEqual(next_item["state"]["stage"], "created")
        self.assertEqual(next_item["state"]["issue"], 13)
        self.assertTrue(next_item["budget"]["continue"])

        self.transition(cycle, "created", "claimed")
        self.transition(cycle, "claimed", "synced")
        self.transition(cycle, "synced", "working")
        self.transition(cycle, "working", "verified")
        self.transition(cycle, "verified", "reported")
        self.run_runtime("complete-item", *self.cycle_args(cycle), "--issue", "13")
        budget = self.run_runtime("budget", *self.cycle_args(cycle))
        self.assertFalse(budget["continue"])
        self.assertEqual(budget["reason"], "item_budget_exhausted")
        completed = self.transition(cycle, "reported", "complete")
        self.assertEqual(completed["state"]["stage"], "complete")

    def test_operation_marker_reconciliation_and_retry(self) -> None:
        cycle = self.cycle()
        prepared = self.run_runtime(
            "prepare-operation",
            *self.cycle_args(cycle),
            "--kind",
            "comment",
            "--target",
            "issue:12:claim",
        )
        repeated = self.run_runtime(
            "prepare-operation",
            *self.cycle_args(cycle),
            "--kind",
            "comment",
            "--target",
            "issue:12:claim",
        )
        self.assertFalse(prepared["reused"])
        self.assertTrue(repeated["reused"])
        self.assertEqual(prepared["operation"]["id"], repeated["operation"]["id"])
        self.assertIn("github-issue-collaboration cycle=", prepared["marker"])

        operation = prepared["operation"]["id"]
        self.run_runtime(
            "resolve-operation",
            *self.cycle_args(cycle),
            "--operation",
            operation,
            "--result",
            "uncertain",
        )
        uncertain = self.run_runtime(
            "prepare-operation",
            *self.cycle_args(cycle),
            "--kind",
            "comment",
            "--target",
            "issue:12:claim",
        )
        self.assertTrue(uncertain["reused"])
        self.run_runtime(
            "resolve-operation",
            *self.cycle_args(cycle),
            "--operation",
            operation,
            "--result",
            "absent",
        )
        retried = self.run_runtime(
            "retry-operation",
            *self.cycle_args(cycle),
            "--operation",
            operation,
        )
        self.assertEqual(retried["operation"]["attempts"], 2)
        self.assertEqual(retried["marker"], prepared["marker"])
        self.run_runtime(
            "resolve-operation",
            *self.cycle_args(cycle),
            "--operation",
            operation,
            "--result",
            "confirmed",
            "--remote-id",
            "comment:100",
        )
        confirmed = self.run_runtime(
            "prepare-operation",
            *self.cycle_args(cycle),
            "--kind",
            "comment",
            "--target",
            "issue:12:claim",
        )
        self.assertTrue(confirmed["reused"])
        self.assertEqual(confirmed["operation"]["status"], "confirmed")

        report = self.run_runtime(
            "prepare-operation",
            *self.cycle_args(cycle),
            "--kind",
            "comment",
            "--target",
            "issue:12:report",
        )["operation"]
        self.run_runtime(
            "resolve-operation",
            *self.cycle_args(cycle),
            "--operation",
            report["id"],
            "--result",
            "absent",
        )
        self.run_runtime(
            "retry-operation",
            *self.cycle_args(cycle),
            "--operation",
            report["id"],
        )
        self.run_runtime(
            "resolve-operation",
            *self.cycle_args(cycle),
            "--operation",
            report["id"],
            "--result",
            "absent",
        )
        exhausted = self.run_runtime(
            "retry-operation",
            *self.cycle_args(cycle),
            "--operation",
            report["id"],
            expected=2,
        )
        self.assertIn("retry limit is exhausted", exhausted["error"])

    def test_retry_matrix_distinguishes_reads_and_writes(self) -> None:
        read = self.run_runtime(
            "retry-plan",
            "--kind",
            "read",
            "--attempt",
            "1",
            "--sandbox-limited",
        )
        self.assertEqual(read["action"], "retry_outside_sandbox")

        unknown_write = self.run_runtime(
            "retry-plan", "--kind", "create", "--attempt", "1"
        )
        self.assertEqual(unknown_write["action"], "reconcile")

        absent_write = self.run_runtime(
            "retry-plan",
            "--kind",
            "create",
            "--attempt",
            "1",
            "--reconciliation",
            "absent",
        )
        self.assertEqual(absent_write["action"], "retry_after_absence")

        uncertain_merge = self.run_runtime(
            "retry-plan", "--kind", "merge", "--attempt", "1"
        )
        self.assertEqual(uncertain_merge["action"], "reconcile")

        absent_merge = self.run_runtime(
            "retry-plan",
            "--kind",
            "merge",
            "--attempt",
            "1",
            "--reconciliation",
            "absent",
        )
        self.assertEqual(absent_merge["action"], "retry_after_absence")

    def test_merge_plan_requires_verified_head_and_checks(self) -> None:
        head = "c" * 40
        common = [
            "merge-plan",
            "--repo-root",
            str(self.repo),
            "--pr",
            "12",
            "--state",
            "OPEN",
            "--base",
            "main",
            "--head-branch",
            "codex/issue-12",
            "--expected-head-branch",
            "codex/issue-12",
            "--head",
            head,
            "--expected-head",
            head,
            "--mergeable",
            "MERGEABLE",
            "--merge-state-status",
            "CLEAN",
            "--checks",
            "pass",
            "--review-decision",
            "APPROVED",
            "--method",
            "squash",
            "--allowed-method",
            "merge",
            "--allowed-method",
            "squash",
        ]
        plan = self.run_runtime(*common)
        self.assertEqual(plan["operation"]["kind"], "merge")
        self.assertEqual(
            plan["argv"],
            [
                "gh",
                "pr",
                "merge",
                "--match-head-commit",
                head,
                "--squash",
                "12",
                "--repo",
                "owner/repo",
            ],
        )

        changed_head = common.copy()
        changed_head[changed_head.index("--expected-head") + 1] = "d" * 40
        error = self.run_runtime(*changed_head, expected=2)
        self.assertIn("head commit changed", error["error"])

        failed_checks = common.copy()
        failed_checks[failed_checks.index("--checks") + 1] = "fail"
        error = self.run_runtime(*failed_checks, expected=2)
        self.assertIn("checks are not all successful", error["error"])

        cross_repository = [*common, "--cross-repository"]
        error = self.run_runtime(*cross_repository, expected=2)
        self.assertIn("cross-repository", error["error"])

        disallowed_method = common.copy()
        first_allowed = disallowed_method.index("--allowed-method")
        del disallowed_method[first_allowed : first_allowed + 2]
        second_allowed = disallowed_method.index("--allowed-method")
        del disallowed_method[second_allowed : second_allowed + 2]
        disallowed_method.extend(["--allowed-method", "merge"])
        error = self.run_runtime(*disallowed_method, expected=2)
        self.assertIn("merge method is not enabled", error["error"])

    def test_cycle_can_record_merge_before_reporting(self) -> None:
        cycle = self.cycle()
        self.transition(cycle, "created", "claimed")
        self.transition(cycle, "claimed", "synced")
        self.transition(cycle, "synced", "working")
        self.transition(cycle, "working", "verified")
        self.transition(cycle, "verified", "committed")
        self.transition(cycle, "committed", "pushed")
        self.transition(cycle, "pushed", "merging")
        self.transition(cycle, "merging", "merged")
        reported = self.transition(cycle, "merged", "reported")
        self.assertEqual(reported["state"]["stage"], "reported")

    def test_exploration_can_adopt_created_issue_in_same_cycle(self) -> None:
        cycle = self.cycle("explore")
        self.transition(cycle, "created", "exploring")
        adopted = self.run_runtime(
            "adopt-created-issue",
            *self.cycle_args(cycle),
            "--issue",
            "44",
        )
        self.assertTrue(adopted["continue_same_cycle"])
        self.assertEqual(adopted["state"]["stage"], "issue_created")
        budget = self.run_runtime("budget", *self.cycle_args(cycle))
        self.assertTrue(budget["continue"])

    def test_claim_winner_is_deterministic(self) -> None:
        first = "20260904T030000Z-issue12-a1b2c3d4"
        second = "20260904T030000Z-issue12-e5f6a7b8"
        claims = self.root / "claims.json"
        claims.write_text(
            json.dumps(
                [
                    {"cycle_id": second, "created_at": "2026-09-04T03:00:03Z"},
                    {"cycle_id": first, "created_at": "2026-09-04T03:00:02Z"},
                ]
            ),
            encoding="utf-8",
        )
        winner = self.run_runtime(
            "claim-winner",
            "--claims-file",
            str(claims),
            "--current-cycle",
            first,
        )
        self.assertEqual(winner["winner"]["cycle_id"], first)
        self.assertTrue(winner["current_cycle_wins"])

    def test_cycle_creation_rejects_symlinked_runtime_root(self) -> None:
        outside = self.root / "outside"
        outside.mkdir()
        (self.repo / "tmp").symlink_to(outside, target_is_directory=True)
        error = self.run_runtime(
            "cycle-init",
            "--repo-root",
            str(self.repo),
            "--issue",
            "12",
            "--agent",
            "codex-test",
            "--head",
            "a" * 40,
            expected=2,
        )
        self.assertTrue(
            "link or reparse point" in error["error"]
            or "resolves outside allowed root" in error["error"]
        )

    def test_cycle_list_stops_on_corrupt_resumable_state(self) -> None:
        cycle = self.cycle()
        state_path = Path(cycle["cycle_dir"]) / "state.json"
        state = json.loads(state_path.read_text(encoding="utf-8"))
        del state["history"]
        state_path.write_text(json.dumps(state), encoding="utf-8")

        error = self.run_runtime(
            "cycle-list",
            "--repo-root",
            str(self.repo),
            "--active-only",
            expected=2,
        )
        self.assertIn("invalid cycle directory", error["error"])

    def test_cycle_list_scopes_stale_cycles_to_requested_agent(self) -> None:
        terminal = self.run_runtime(
            "cycle-init",
            "--repo-root",
            str(self.repo),
            "--issue",
            "explore",
            "--agent",
            "codex-old",
            "--head",
            "a" * 40,
        )
        self.transition(terminal, "created", "exploring")
        self.transition(terminal, "exploring", "complete")
        stale_active = self.run_runtime(
            "cycle-init",
            "--repo-root",
            str(self.repo),
            "--issue",
            "21",
            "--agent",
            "codex-other",
            "--head",
            "b" * 40,
        )

        manifest_path = self.repo / ".github" / "github-issue-collaboration.json"
        manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
        manifest["autonomy"]["max_minutes_per_cycle"] = 90
        manifest_path.write_text(json.dumps(manifest), encoding="utf-8")

        current = self.run_runtime(
            "cycle-init",
            "--repo-root",
            str(self.repo),
            "--issue",
            "22",
            "--agent",
            "codex-current",
            "--head",
            "c" * 40,
        )
        current_only = self.run_runtime(
            "cycle-list",
            "--repo-root",
            str(self.repo),
            "--active-only",
            "--agent",
            "codex-current",
        )
        self.assertEqual(
            [item["cycle_id"] for item in current_only["cycles"]],
            [current["cycle_id"]],
        )

        completed_old = self.run_runtime(
            "cycle-list",
            "--repo-root",
            str(self.repo),
            "--active-only",
            "--agent",
            "codex-old",
        )
        self.assertEqual(completed_old["cycles"], [])

        stale_error = self.run_runtime(
            "cycle-list",
            "--repo-root",
            str(self.repo),
            "--active-only",
            "--agent",
            "codex-other",
            expected=2,
        )
        self.assertIn(stale_active["cycle_id"], stale_error["error"])
        self.assertIn("different manifest", stale_error["error"])


if __name__ == "__main__":
    unittest.main()
