from __future__ import annotations

import importlib.util
import argparse
from pathlib import Path
import tempfile
import unittest


REPO_ROOT = Path(__file__).resolve().parents[2]
SCRIPT = REPO_ROOT / "scripts" / "skillopt-all-skills.py"
SPEC = importlib.util.spec_from_file_location("skillopt_all_skills", SCRIPT)
assert SPEC and SPEC.loader
MODULE = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(MODULE)


class Task:
    def __init__(self, intent: str, context_excerpt: str = "") -> None:
        self.intent = intent
        self.context_excerpt = context_excerpt


class SkillOptAllSkillsTests(unittest.TestCase):
    def test_inventory_covers_every_repository_skill(self) -> None:
        result = MODULE.inventory()
        expected = sorted(
            path.parent.name for path in (REPO_ROOT / ".agents" / "skills").glob("*/SKILL.md")
        )
        self.assertEqual(result["skill_count"], len(expected))
        self.assertEqual([row["name"] for row in result["skills"]], expected)
        self.assertTrue(all(len(row["sha256"]) == 64 for row in result["skills"]))

    def test_relevance_rejects_generic_unrelated_task(self) -> None:
        skill = "---\ndescription: Coordinate GitHub Issue work safely.\n---\n# Claims and labels"
        unrelated = Task("Update Quarto references and render the project")
        self.assertEqual(
            MODULE.relevance_score("github-issue-collaboration", skill, unrelated), 0
        )

    def test_relevance_accepts_explicit_skill_invocation(self) -> None:
        task = Task("Use github-issue-collaboration for issue 27")
        self.assertEqual(
            MODULE.relevance_score("github-issue-collaboration", "", task), 100
        )

    def test_relevance_rejects_partial_generic_name_overlap(self) -> None:
        skill = "---\ndescription: Compare total counts across analysis outputs.\n---"
        task = Task("Summarize the pipeline count and describe the project")
        self.assertEqual(
            MODULE.relevance_score("pipeline-count-total-comparison", skill, task), 0
        )

    def test_backend_json_ignores_progress_prefix(self) -> None:
        value = MODULE.parse_backend_json("progress\n{\"accepted\": false}\n")
        self.assertEqual(value, {"accepted": False})

    def test_write_json_uses_a_trailing_newline(self) -> None:
        with tempfile.TemporaryDirectory() as raw:
            path = Path(raw) / "out.json"
            MODULE.write_json(path, {"ok": True})
            self.assertTrue(path.read_bytes().endswith(b"\n"))

    def test_mock_smoke_rejects_nonempty_archive(self) -> None:
        with tempfile.TemporaryDirectory() as raw:
            root = Path(raw)
            (root / "skillopt" / "plugins").mkdir(parents=True)
            (root / "skillopt" / "plugins" / "run-sleep.sh").write_text("")
            (root / "codex" / "archived_sessions").mkdir(parents=True)
            (root / "codex" / "archived_sessions" / "session.jsonl").write_text("{}\n")
            args = argparse.Namespace(
                skillopt_root=root / "skillopt",
                codex_home=root / "codex",
                state_root=root / "state",
                output=root / "out.json",
                timeout=1,
            )
            with self.assertRaisesRegex(ValueError, "empty archived_sessions"):
                MODULE.command_smoke(args)


if __name__ == "__main__":
    unittest.main()
