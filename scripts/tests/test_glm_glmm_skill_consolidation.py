"""GLM/GLMM consolidation keeps current discovery and historical evidence distinct."""

from __future__ import annotations

import hashlib
import json
from pathlib import Path
import re
import unittest
from urllib.parse import unquote


ROOT = Path(__file__).resolve().parents[2]
SKILLS = ROOT / ".agents/skills"
REPLACEMENT = SKILLS / "glm-glmm-modeling"
RETIRED = {
    "fixed-effect-binomial-count-model-analysis",
    "gamma-log-fixed-effect-model-analysis",
    "poisson-log-fixed-effect-model-analysis",
    "beta-binomial-mixed-count-model-analysis",
    "gamma-log-random-intercept-model-analysis",
    "nested-random-intercept-binomial-count-model-analysis",
    "penalized-binomial-mixed-model-sensitivity-analysis",
    "poisson-mixed-count-model-analysis",
    "random-intercept-binomial-count-model-analysis",
    "zero-inflated-binomial-mixed-model-analysis",
    "binomial-count-role-preparation",
    "binomial-denominator-count-preparation",
    "grouped-binomial-trial-aggregation",
    "binomial-zero-inflation-diagnostic-audit",
    "factorial-cell-tukey-contrast-analysis",
}
EARLIER_RETIREMENTS = {
    "amino-acid-isotope-direct-category-model-analysis",
    "multiresponse-isotope-mixed-model-analysis",
    "multiresponse-isotope-tukey-contrast-analysis",
    "seasonal-isotope-delta-visualization",
    "seasonal-isotope-epsilon-visualization",
}
DOCS = ("README.md", "INSTALL.md", "SKILLS.md", "ATOMIC_ANALYSIS_SKILLS.md")


def read_json(path: Path) -> dict:
    return json.loads(path.read_text(encoding="utf-8"))


class GlmGlmmConsolidationTests(unittest.TestCase):
    def test_exact_retirement_preserves_remaining_atomic_membership(self) -> None:
        historical = read_json(ROOT / ".collective/artifacts/accepted/atomic-analysis-acceptance-index.json")
        current = read_json(ROOT / "scripts/atomic-analysis-active-index.json")
        old = {row["family_id"]: row for row in historical["families"]}
        active = {row["family_id"]: row for row in current["families"]}
        self.assertEqual(current["bindings"], historical["bindings"])
        consolidation = read_json(ROOT / "scripts/skill-consolidation-2026-09.json")
        newly_retired = {row["name"] for row in consolidation["migrated_atomic"]}
        self.assertEqual(set(old) - set(active), EARLIER_RETIREMENTS | RETIRED | newly_retired)
        # Active package hashes evolve with reviewed updates. The atomic checker
        # verifies them against current files; historical provenance stays fixed.
        for name, row in active.items():
            self.assertEqual(
                {key: value for key, value in row.items() if key != "tree_sha256"},
                {key: value for key, value in old[name].items() if key != "tree_sha256"},
            )
        self.assertEqual(current["create_new_count"], len(active))
        self.assertEqual(len(active), 46 - len(newly_retired))
        self.assertNotIn(REPLACEMENT.name, active)

    def test_discovery_uses_one_replacement_and_keeps_isotope_skill(self) -> None:
        for name in RETIRED:
            with self.subTest(name=name):
                path = SKILLS / name
                self.assertFalse(path.exists())
                self.assertFalse(path.is_symlink())
        self.assertTrue((REPLACEMENT / "SKILL.md").is_file())
        self.assertTrue(any((REPLACEMENT / "scripts").glob("*.R")))
        self.assertTrue((SKILLS / "isotope-statistical-processing/SKILL.md").is_file())
        discovered = {path.parent.name for path in SKILLS.glob("*/SKILL.md")}
        active = read_json(ROOT / "scripts/atomic-analysis-active-index.json")
        self.assertTrue({row["family_id"] for row in active["families"]} <= discovered)
        self.assertFalse(discovered & (RETIRED | EARLIER_RETIREMENTS))

    def test_migration_preserves_full_provenance_and_input_hashes(self) -> None:
        migration = read_json(REPLACEMENT / "references/migration-provenance.json")
        self.assertEqual(migration["replacement_skill"], REPLACEMENT.name)
        self.assertEqual({row["name"] for row in migration["retired_packages"]}, RETIRED)
        self.assertEqual(len(migration["retired_packages"]), len(RETIRED))
        historical_path = ROOT / migration["historical_acceptance_index"]
        self.assertEqual(
            hashlib.sha256(historical_path.read_bytes()).hexdigest(),
            migration["historical_acceptance_index_sha256"],
        )
        historical = read_json(historical_path)
        hashes = {row["family_id"]: row["tree_sha256"] for row in historical["families"]}
        for row in migration["retired_packages"]:
            with self.subTest(name=row["name"]):
                manifest_path = ROOT / row["historical_manifest"]
                self.assertEqual(manifest_path.name, row["name"] + ".json")
                self.assertEqual(
                    hashlib.sha256(manifest_path.read_bytes()).hexdigest(),
                    row["historical_manifest_sha256"],
                )
                manifest = read_json(manifest_path)
                provenance = {
                    "schema_version": manifest["manifest_schema_version"],
                    "bindings": manifest["bindings"],
                    "operation_step_coverage": manifest["operation_step_coverage"],
                    **manifest["provenance"],
                }
                self.assertEqual(row["accepted_tree_sha256"], hashes[row["name"]])
                self.assertEqual(row["source_provenance"], provenance)
                frozen_bytes = (json.dumps(provenance, ensure_ascii=False, indent=2) + "\n").encode("utf-8")
                self.assertEqual(hashlib.sha256(frozen_bytes).hexdigest(), row["source_provenance_sha256"])
                self.assertTrue(provenance["sources"])
                for source in provenance["sources"]:
                    self.assertRegex(source["content_sha256"], r"^[0-9a-f]{64}$")
                    self.assertFalse(Path(source["relative_path"]).is_absolute())

    def test_current_docs_have_matching_counts_and_atomic_membership(self) -> None:
        current = read_json(ROOT / "scripts/atomic-analysis-active-index.json")
        names = {row["family_id"] for row in current["families"]}
        atomic_doc = (ROOT / "ATOMIC_ANALYSIS_SKILLS.md").read_text(encoding="utf-8")
        linked_rows = re.findall(r"^\| \[([a-z0-9-]+)\]\(", atomic_doc, re.MULTILINE)
        self.assertEqual(set(linked_rows), names)
        self.assertEqual(len(linked_rows), len(names))
        inventory = (ROOT / "SKILLS.md").read_text(encoding="utf-8")
        personal_count = re.search(r"^\| 個人作成 \|[^\n]*\| (\d+) \|$", inventory, re.MULTILINE)
        self.assertIsNotNone(personal_count)
        self.assertEqual(int(personal_count.group(1)), len(list(SKILLS.glob("*/SKILL.md"))))
        reported_atomic = re.search(r"現行の原子的解析仕様は(\d+)件", atomic_doc)
        self.assertIsNotNone(reported_atomic)
        self.assertEqual(int(reported_atomic.group(1)), len(names))

    def test_active_document_links_resolve_without_retired_entrypoints(self) -> None:
        for name in DOCS:
            document = ROOT / name
            content = document.read_text(encoding="utf-8")
            for target in re.findall(r"\[[^\]]+\]\(([^)]+)\)", content):
                if re.match(r"^[a-zA-Z][a-zA-Z0-9+.-]*:", target) or target.startswith("#"):
                    continue
                relative = unquote(target.split("#", 1)[0])
                if not relative:
                    continue
                with self.subTest(document=name, target=target):
                    resolved = document.parent / relative
                    self.assertTrue(resolved.exists(), target)
                    self.assertNotIn(Path(relative).parent.name, RETIRED)


if __name__ == "__main__":
    unittest.main()
