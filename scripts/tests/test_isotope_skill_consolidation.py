"""Current distribution stays tied to the historical acceptance without reviving retired Skills."""

from __future__ import annotations

import json
from pathlib import Path
import unittest


ROOT = Path(__file__).resolve().parents[2]
RETIRED = {
    "amino-acid-isotope-direct-category-model-analysis",
    "multiresponse-isotope-mixed-model-analysis",
    "multiresponse-isotope-tukey-contrast-analysis",
}
REMOVED = {
    "seasonal-isotope-delta-visualization",
    "seasonal-isotope-epsilon-visualization",
}


class IsotopeConsolidationTests(unittest.TestCase):
    def test_active_index_preserves_all_other_accepted_membership(self) -> None:
        historical = json.loads((ROOT / ".collective/artifacts/accepted/atomic-analysis-acceptance-index.json").read_text())
        current = json.loads((ROOT / "scripts/atomic-analysis-active-index.json").read_text())
        self.assertEqual(current["bindings"], historical["bindings"])
        old = {row["family_id"]: row for row in historical["families"]}
        active = {row["family_id"]: row for row in current["families"]}
        glm_migration = json.loads(
            (ROOT / ".agents/skills/glm-glmm-modeling/references/migration-provenance.json").read_text()
        )
        glm_retired = {row["name"] for row in glm_migration["retired_packages"]}
        self.assertEqual(glm_migration["replacement_skill"], "glm-glmm-modeling")
        self.assertTrue(glm_retired.isdisjoint(RETIRED | REMOVED))
        consolidation = json.loads((ROOT / "scripts/skill-consolidation-2026-09.json").read_text())
        newly_retired = {row["name"] for row in consolidation["migrated_atomic"]}
        all_retired = RETIRED | REMOVED | glm_retired | newly_retired
        self.assertEqual(set(old) - set(active), all_retired)
        # Current content is checked against the active index by the atomic
        # checker; do not freeze maintained packages to their acceptance bytes.
        for name, row in active.items():
            self.assertEqual(
                {key: value for key, value in row.items() if key != "tree_sha256"},
                {key: value for key, value in old[name].items() if key != "tree_sha256"},
            )
        self.assertEqual(current["create_new_count"], len(active))

    def test_removed_seasonal_packages_are_not_discoverable(self) -> None:
        for name in REMOVED:
            self.assertFalse((ROOT / ".agents/skills" / name).exists())

    def test_retired_provenance_is_retained_in_the_replacement(self) -> None:
        replacement = ROOT / ".agents/skills/isotope-statistical-processing"
        migration = json.loads((replacement / "references/migration-provenance.json").read_text())
        historical = json.loads((ROOT / migration["historical_acceptance_index"]).read_text())
        hashes = {row["family_id"]: row["tree_sha256"] for row in historical["families"]}
        self.assertEqual(migration["replacement_skill"], replacement.name)
        self.assertEqual({row["name"] for row in migration["retired_packages"]}, RETIRED)
        for row in migration["retired_packages"]:
            self.assertEqual(row["accepted_tree_sha256"], hashes[row["name"]])
            self.assertTrue(row["source_provenance"]["sources"])
            self.assertFalse((ROOT / ".agents/skills" / row["name"]).exists())
        self.assertTrue((replacement / "scripts/example_isotope_statistical_processing.R").is_file())


if __name__ == "__main__":
    unittest.main()
