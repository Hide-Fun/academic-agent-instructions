import re
import subprocess
import tempfile
import unittest
from pathlib import Path


REPO_ROOT = Path(__file__).resolve().parents[2]
SKILL_ROOT = REPO_ROOT / ".agents" / "skills" / "github-issue-collaboration"
RULE_TEMPLATE = SKILL_ROOT / "assets" / "github-issue-collaboration.rules"
ACTIVE_RULE = REPO_ROOT / ".codex" / "rules" / "github-issue-collaboration.rules"
AUTONOMOUS_RUNTIME = SKILL_ROOT / "scripts" / "autonomy_runtime.py"
AUTONOMOUS_REFERENCE = SKILL_ROOT / "references" / "autonomous-runtime.md"
CANONICAL_TEMP_ROOT = "tmp/github-issue-collaboration"
LEGACY_PROTECTED_ROOT = ".codex/tmp/github-issue-collaboration"


def reachable_markdown():
    """Read only Markdown reachable from the entrypoint; reject broken local links."""
    pending = [SKILL_ROOT / "SKILL.md"]
    documents = {}
    while pending:
        path = pending.pop().resolve()
        if path in documents:
            continue
        text = path.read_text(encoding="utf-8")
        documents[path] = text
        for target in re.findall(r"\[[^\]]+\]\(([^)]+)\)", text):
            if "://" in target or target.startswith("#"):
                continue
            relative = target.split("#", 1)[0]
            linked = (path.parent / relative).resolve()
            if not linked.is_file():
                raise AssertionError(f"Broken local link in {path}: {target}")
            if linked.suffix == ".md":
                pending.append(linked)
    return documents


def skill_contract_text():
    return "\n".join(reachable_markdown().values())


class GitHubIssueCollaborationContractTests(unittest.TestCase):
    def test_all_procedures_are_reachable_from_the_entrypoint(self):
        documents = reachable_markdown()
        references = set((SKILL_ROOT / "references").glob("*.md"))
        self.assertLessEqual({path.resolve() for path in references}, set(documents))

    def test_autonomous_runtime_is_wired_without_hiding_external_commands(self):
        skill_text = skill_contract_text()
        runtime_text = AUTONOMOUS_RUNTIME.read_text(encoding="utf-8")
        reference_text = AUTONOMOUS_REFERENCE.read_text(encoding="utf-8")

        self.assertIn(
            "[自律runtimeの運用契約](references/autonomous-runtime.md)", skill_text
        )
        self.assertIn("versioned manifest", skill_text)
        self.assertIn("prepare-operation", reference_text)
        self.assertIn("claim-winner", reference_text)
        self.assertNotIn("subprocess", runtime_text)
        self.assertNotIn("import shlex", runtime_text)

    def test_new_cycles_stay_outside_protected_codex_config(self):
        canonical_markers = {
            SKILL_ROOT / "references" / "cycle-storage.md": (
                "rootにある `tmp/github-issue-collaboration/` だけを使う",
                "例は `tmp/github-issue-collaboration/20260901T021530Z-issue61-a1b2c3d4/`",
            ),
            SKILL_ROOT / "references" / "setup-and-authorization.md": (
                "rootにある `tmp/github-issue-collaboration/` とする",
                "\n/tmp/github-issue-collaboration/\n",
                "git check-ignore --quiet --no-index tmp/github-issue-collaboration/probe",
            ),
            RULE_TEMPLATE: (
                "--body-file tmp/github-issue-collaboration/cycle/comment.md",
                "git check-ignore --quiet --no-index tmp/github-issue-collaboration/probe",
            ),
            ACTIVE_RULE: (
                "--body-file tmp/github-issue-collaboration/cycle/comment.md",
                "git check-ignore --quiet --no-index tmp/github-issue-collaboration/probe",
            ),
        }

        for path, markers in canonical_markers.items():
            text = path.read_text(encoding="utf-8")
            for marker in markers:
                self.assertIn(marker, text, path)

        for path in (RULE_TEMPLATE, ACTIVE_RULE):
            self.assertNotIn(
                LEGACY_PROTECTED_ROOT,
                path.read_text(encoding="utf-8"),
            )

    def test_legacy_cycle_root_is_preserved_for_recovery_only(self):
        skill_text = skill_contract_text()
        setup_text = (
            SKILL_ROOT / "references" / "setup-and-authorization.md"
        ).read_text(encoding="utf-8")

        self.assertIn(
            "旧版の `.codex/tmp/github-issue-collaboration/` に内容が残っていれば"
            "回復対象として扱う。新しいサイクルには再利用しない。",
            skill_text,
        )
        self.assertIn(
            "旧領域にファイルが残っていれば回復対象として `owner.json` と"
            "repo/worktreeを照合し、新しいサイクルには再利用しない。",
            setup_text,
        )

    def test_cycle_root_must_resolve_inside_the_worktree(self):
        containment_marker = (
            "既存path componentがsymbolic linkまたはreparse pointでないことを確認し、"
            "解決後のpathが同じworktree内に収まることを確認する"
        )
        for path in (
            SKILL_ROOT / "references" / "cycle-storage.md",
            SKILL_ROOT / "references" / "setup-and-authorization.md",
        ):
            self.assertIn(
                containment_marker,
                path.read_text(encoding="utf-8"),
                path,
            )

    def test_active_rule_preserves_template_outside_approved_cleanup(self):
        active = ACTIVE_RULE.read_text(encoding="utf-8")
        base, cleanup = active.split("# Issue #26: user-approved cleanup exception;", 1)
        restored = base.rstrip().replace(
            '["git", "branch", ["-D", "--delete"]]',
            '["git", "branch", ["-d", "-D", "--delete"]]',
        ).replace(
            '["git", "worktree", ["prune", "move"]]',
            '["git", "worktree", ["remove", "prune", "move"]]',
        )
        self.assertEqual(RULE_TEMPLATE.read_text(encoding="utf-8").rstrip(), restored)
        self.assertEqual(cleanup.count("prefix_rule("), 2)
        self.assertIn('["git", "worktree", "remove", "--", [', cleanup)
        self.assertIn('["git", "branch", "-d", "--", [', cleanup)
        for protected in ("issue-1-isotope-dynamic-limits", "issue-1-jitter-plot-skill-v2"):
            self.assertNotIn(protected, cleanup)


    def test_pr_merge_requires_runtime_verified_head_command(self):
        rules_text = RULE_TEMPLATE.read_text(encoding="utf-8")
        skill_text = skill_contract_text()
        reference_text = AUTONOMOUS_REFERENCE.read_text(encoding="utf-8")

        self.assertIn(
            'pattern = ["gh", "pr", "merge", "--match-head-commit"]',
            rules_text,
        )
        self.assertNotIn(
            'pattern = ["gh", "pr", "merge"],\n    decision = "forbidden"',
            rules_text,
        )
        self.assertIn("`merge-plan`", skill_text)
        self.assertIn("--match-head-commit HEAD", skill_text)
        self.assertIn("`--admin`", skill_text)
        self.assertIn("## 6. 検証済みPR merge", reference_text)

    def test_auth_retry_is_single_read_only_escalation(self):
        skill_text = skill_contract_text()
        setup_text = (
            SKILL_ROOT / "references" / "setup-and-authorization.md"
        ).read_text(encoding="utf-8")

        for text in (skill_text, setup_text):
            self.assertIn("同じargvとcwdの読取りcommand", text)
            self.assertIn("sandbox外へ1回だけ", text)
            self.assertIn("`sandbox_permissions`", text)
            self.assertIn("`require_escalated`", text)
            self.assertIn("`--show-token`", text)
            self.assertIn("`gh auth token`", text)

        self.assertIn("書込み操作", skill_text)
        self.assertIn("書込みcommand", setup_text)

        rules_text = RULE_TEMPLATE.read_text(encoding="utf-8")
        self.assertIn(
            'pattern = ["gh", "auth", "status"],\n    decision = "allow"',
            rules_text,
        )
        self.assertIn(
            'pattern = ["gh", "repo", "view"],\n    decision = "allow"',
            rules_text,
        )
        self.assertIn(
            'pattern = ["gh", "auth", ["login", "logout", "refresh", '
            '"switch", "setup-git"]],\n    decision = "forbidden"',
            rules_text,
        )

    def test_write_capable_cycles_choose_registered_worktree_before_claim(self):
        skill_text = skill_contract_text()
        reference_text = AUTONOMOUS_REFERENCE.read_text(encoding="utf-8")
        setup_text = (
            SKILL_ROOT / "references" / "setup-and-authorization.md"
        ).read_text(encoding="utf-8")
        prompt_text = (SKILL_ROOT / "agents" / "openai.yaml").read_text(
            encoding="utf-8"
        )

        for text in (skill_text, reference_text, setup_text):
            self.assertIn("source checkout", text)
            self.assertIn("書込み境界", text)
            self.assertIn("cycle", text)
        self.assertIn("checkoutがcleanでも`worktree-plan`", skill_text)
        self.assertIn("cycleの`owner.json`、`state.json`、claim本文", skill_text)
        self.assertIn("`mkdir`、`touch`、`apply_patch`", skill_text)
        self.assertIn("書込み確認には使わない", reference_text)
        self.assertIn("source checkoutがcleanでも", setup_text)
        self.assertIn("保護pathへの書込み承認を発生させず", prompt_text)

    def test_generic_api_reads_always_declare_get_before_the_endpoint(self):
        skill_text = skill_contract_text()
        reference_text = AUTONOMOUS_REFERENCE.read_text(encoding="utf-8")
        setup_text = (
            SKILL_ROOT / "references" / "setup-and-authorization.md"
        ).read_text(encoding="utf-8")
        prompt_text = (SKILL_ROOT / "agents" / "openai.yaml").read_text(
            encoding="utf-8"
        )
        rules_text = RULE_TEMPLATE.read_text(encoding="utf-8")

        event_read = (
            "gh api --method GET repos/OWNER/REPO/issues/NUMBER/events "
            "--paginate --jq"
        )
        self.assertIn(event_read, skill_text)
        self.assertIn(event_read, setup_text)
        self.assertIn("`gh api --method GET ENDPOINT`", reference_text)
        self.assertIn("`gh api --method GET`", prompt_text)
        self.assertIn(
            'pattern = ["gh", "api", ["--method", "-X"], "GET"]',
            rules_text,
        )
        self.assertIn('"gh api repos/owner/repo/issues/61"', rules_text)
        for text in (skill_text, reference_text, setup_text):
            self.assertIn("`--method GET`", text)
            self.assertIn("shell", text)

    def test_distributed_ignore_pattern_is_narrow_and_effective(self):
        with tempfile.TemporaryDirectory() as directory:
            repo = Path(directory)
            global_excludes = repo / "empty-global-excludes"
            global_excludes.write_text("", encoding="utf-8")
            (repo / ".gitignore").write_text(
                "/tmp/github-issue-collaboration/\n",
                encoding="utf-8",
            )
            subprocess.run(
                ["git", "init", "--quiet"],
                cwd=repo,
                check=True,
                capture_output=True,
                text=True,
            )

            def check_ignore(path: str) -> subprocess.CompletedProcess[str]:
                return subprocess.run(
                    [
                        "git",
                        "-c",
                        f"core.excludesFile={global_excludes}",
                        "check-ignore",
                        "--quiet",
                        "--no-index",
                        path,
                    ],
                    cwd=repo,
                    check=False,
                    capture_output=True,
                    text=True,
                )

            canonical = check_ignore(f"{CANONICAL_TEMP_ROOT}/probe")
            sibling = check_ignore("tmp/other/probe")
            self.assertEqual(canonical.returncode, 0, canonical.stderr)
            self.assertEqual(sibling.returncode, 1, sibling.stderr)

    def test_checkout_configuration_ignores_the_canonical_root(self):
        with tempfile.TemporaryDirectory() as directory:
            global_excludes = Path(directory) / "empty-global-excludes"
            global_excludes.write_text("", encoding="utf-8")
            result = subprocess.run(
                [
                    "git",
                    "-c",
                    f"core.excludesFile={global_excludes}",
                    "check-ignore",
                    "--quiet",
                    "--no-index",
                    f"{CANONICAL_TEMP_ROOT}/probe",
                ],
                cwd=REPO_ROOT,
                check=False,
                capture_output=True,
                text=True,
            )
            self.assertEqual(result.returncode, 0, result.stderr)


if __name__ == "__main__":
    unittest.main()
