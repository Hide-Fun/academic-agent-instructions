"""Retired entrypoints resolve to retained contracts without rewriting inference."""

import hashlib
import importlib.util
import json
from pathlib import Path
import re
import shutil
import tempfile
import unittest


ROOT = Path(__file__).resolve().parents[2]
SKILLS = ROOT / ".agents/skills"
MIGRATION = json.loads((ROOT / "scripts/skill-consolidation-2026-09.json").read_text())
SPEC = importlib.util.spec_from_file_location(
    "consolidated_atomic_validator", ROOT / "scripts/atomic-analysis-skill-validator.py"
)
VALIDATOR = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(VALIDATOR)


class ApprovedConsolidationTests(unittest.TestCase):
    def test_retired_entrypoints_are_absent_and_replacements_discoverable(self):
        self.assertEqual(len(MIGRATION["retired_skills"]), 13)
        for row in MIGRATION["retired_skills"]:
            with self.subTest(name=row["name"]):
                self.assertFalse((SKILLS / row["name"]).exists())
                self.assertTrue((SKILLS / row["replacement"] / "SKILL.md").is_file())
        self.assertEqual(len(list(SKILLS.glob("*/SKILL.md"))), 71)
        # No nested SKILL.md files accidentally reintroduce obsolete discovery.
        self.assertEqual(set(SKILLS.rglob("SKILL.md")), set(SKILLS.glob("*/SKILL.md")))

    def test_all_nine_migrated_contracts_preserve_reference_bytes_and_semantics(self):
        self.assertEqual(len(MIGRATION["migrated_atomic"]), 9)
        for row in MIGRATION["migrated_atomic"]:
            with self.subTest(name=row["name"]):
                directory = ROOT / row["references"]
                actual = {
                    path.name: hashlib.sha256(path.read_bytes()).hexdigest()
                    for path in directory.iterdir() if path.is_file()
                }
                self.assertEqual(actual, row["reference_sha256"])
                with tempfile.TemporaryDirectory() as temporary:
                    package = Path(temporary)
                    shutil.copytree(directory, package / "references")
                    diagnostics = VALIDATOR.Diagnostics()
                    modules = {name: VALIDATOR.check_module(package, name, diagnostics)
                               for name in VALIDATOR.MODULES}
                    VALIDATOR.check_cross_module_contracts(modules, diagnostics)
                    self.assertEqual(diagnostics.items, set())

    def test_migrated_statistics_still_reject_unresolved_ready_state(self):
        for row in MIGRATION["migrated_atomic"]:
            if row["replacement"] != "community-permanova-analysis":
                continue
            with self.subTest(mode=row["mode"]), tempfile.TemporaryDirectory() as temporary:
                package = Path(temporary)
                shutil.copytree(ROOT / row["references"], package / "references")
                params = package / "references/statistical_analysis_params.json"
                data = json.loads(params.read_text())
                self.assertEqual(data["execution_readiness"]["status"], "blocked")
                self.assertTrue(data["execution_readiness"]["blocked_by"])
                data["execution_readiness"] = {"status": "ready", "blocked_by": []}
                params.write_text(json.dumps(data))
                diagnostics = VALIDATOR.Diagnostics()
                VALIDATOR.check_module(package, "statistics", diagnostics)
                self.assertTrue(diagnostics.items, "unresolved design must not become ready")

    def test_atomic_membership_and_counts_match_inventory(self):
        active = json.loads((ROOT / "scripts/atomic-analysis-active-index.json").read_text())
        active_names = {row["family_id"] for row in active["families"]}
        migrated_names = {row["name"] for row in MIGRATION["migrated_atomic"]}
        self.assertTrue(active_names.isdisjoint(migrated_names))
        self.assertEqual(len(active_names), 37)
        self.assertEqual(active["create_new_count"], len(active_names))
        text = (ROOT / "ATOMIC_ANALYSIS_SKILLS.md").read_text()
        reported = set(re.findall(r"^\| \[([a-z0-9-]+)\]\(", text, re.M))
        self.assertEqual(reported, active_names)

    def test_consolidated_reference_links_resolve(self):
        replacement_names = {row["replacement"] for row in MIGRATION["retired_skills"]}
        for name in replacement_names:
            for document in (SKILLS / name).rglob("*.md"):
                for target in re.findall(r"\[[^\]]+\]\(([^)]+)\)", document.read_text()):
                    if re.match(r"^[a-zA-Z][a-zA-Z0-9+.-]*:", target) or target.startswith("#"):
                        continue
                    path = target.split("#", 1)[0]
                    with self.subTest(document=str(document.relative_to(ROOT)), target=target):
                        self.assertTrue((document.parent / path).exists())


if __name__ == "__main__":
    unittest.main()
