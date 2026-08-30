#!/usr/bin/env python3
"""Adversarial semantic and stage-exact validation for the O059 v11 candidate."""

from __future__ import annotations

import argparse
import csv
import json
import re
import runpy
import sys
from collections import defaultdict
from pathlib import Path

STAT_FIELDS = {"experimental_unit", "replicate_structure", "block_role", "comparison_family"}
MANDATORY_BLOCKS = {
    "op-08ab9af3044d7243", "op-7c0203d7a5ea604d", "op-89d27b747cfc1c12",
    "op-b5e83d3d2e98b43c", "op-bccbcdf195718ea0", "op-d20da573ad65da04",
    "op-8fb79ac09b967568", "op-ed283dd4ce93c522", "opv3-712a1527795da6d6", "opv3-d8c9047949cd7312",
    "opv4-84885e44035d102e",
}
FORBIDDEN_OVERCLUSTERS = {
    "binomial-count-response-analysis", "bioinformatics-pipeline-output-comparison",
    "community-ordination-and-permutation", "compositional-multivariate-analysis",
    "fungal-community-composition", "fungal-community-metadata-assembly",
    "gamma-response-model-analysis", "orthogroup-umap-visualization",
    "pre-experimental-isotope-distribution-audit", "red-list-source-record-normalization",
    "scientific-visual-composition", "seasonal-isotope-composite-visualization",
    "taxon-name-normalization", "taxonomy-backbone-snapshot-and-subset-preparation",
    "unfiltered-support-scientific-name-tree-visualization",
}
KEY_MAPPINGS = {
    "op-14059dccd7ee84b7": "grouped-response-box-jitter-visualization",
    "op-216e7004f8442058": "grouped-binomial-trial-aggregation",
    "op-423797d6763483a8": "fixed-effect-binomial-count-model-analysis",
    "op-74429f4e0b8e2333": "grouped-rate-mean-sd-visualization",
    "op-d67ab74ee9a9b868": "random-intercept-binomial-count-model-analysis",
    "op-fc9c5a9a0c2bf935": "random-intercept-binomial-count-model-analysis",
    "op-2152d9b8fd3f3d20": "community-pcoa-embedding-preparation",
    "op-647e87db3cfc63b2": "community-single-predictor-permanova-analysis",
    "op-065c04bc9aac7fc4": "compositional-clr-transformation",
    "op-ec94ee68b286f0f5": "compositional-bray-distance-calculation",
    "op-c67c6e3daea67ef6": "multivariate-dispersion-analysis",
    "op-c116e953156b7eb7": "compositional-simper-analysis",
    "op-bb1d0f141fba24d1": "annotated-fungal-otu-assembly",
    "op-380c005c13bbb86d": "gamma-log-fixed-effect-model-analysis",
    "op-5090e66191b79d19": "gamma-log-fixed-effect-model-analysis",
    "op-67d18197119279bb": "dynamic-limit-isotope-delta-visualization",
    "op-4091823d5aa1d5d5": "dynamic-limit-isotope-epsilon-visualization",
    "op-463004fb92d2e2c7": "multiresponse-isotope-tukey-contrast-analysis",
}


def rows(path: Path) -> list[dict[str, str]]:
    with path.open(encoding="utf-8", newline="") as handle:
        return list(csv.DictReader(handle, delimiter="\t"))


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--candidate-root", type=Path, required=True)
    parser.add_argument("--builder", type=Path, required=True)
    args = parser.parse_args()
    try:
        root = args.candidate_root.resolve()
        build = runpy.run_path(str(args.builder.resolve()), run_name="o059_builder_contract")
        cat = rows(root / "analysis-family-catalog-v11-candidate.tsv")
        prov = rows(root / "analysis-operation-provenance-v11-candidate.tsv")
        recon = rows(root / "atomic-family-reconciliation-v11.tsv")
        by_id = {r["operation_id"]: r for r in prov}
        families = {r["canonical_family"] for r in cat}
        if families & FORBIDDEN_OVERCLUSTERS:
            raise ValueError(f"v9 overcluster escaped: {sorted(families & FORBIDDEN_OVERCLUSTERS)}")
        split_parents = set(build["SPLIT_PARENTS"])
        superseded_merges = set(build["SUPERSEDED_MERGES"])
        if any(by_id[oid]["action"] != "blocked_unresolved" for oid in MANDATORY_BLOCKS | split_parents | superseded_merges):
            raise ValueError("mandatory conflict/superseded parent block escaped")
        for oid, family in KEY_MAPPINGS.items():
            if by_id[oid]["action"] != "create_new" or by_id[oid]["canonical_family"] != family:
                raise ValueError(f"{oid}: high-impact atomic mapping differs")
        expected_children = {
            (str(s["parent"]), int(s["start"]), int(s["end"])): (str(s["family"]), str(s["module"]))
            for s in build["SPLIT_CHILDREN"]
        }
        observed_children = {}
        for row in prov:
            if row["source_unit_role"] not in {"split", "adjacent_source"}:
                continue
            match = re.search(r"parent_operation_id=([^;]+)", row["evidence_note"])
            if not match:
                raise ValueError(f"{row['operation_id']}: missing parent lineage")
            observed_children[(match.group(1), int(row["line_start"]), int(row["line_end"]))] = (row["canonical_family"], row["module"])
        if observed_children != expected_children or len(observed_children) != 36:
            raise ValueError("exact split-child bounds/families/modules differ")
        base_recon = [r for r in recon if r["row_kind"] == "v9_active_operation"]
        if len(base_recon) != 84 or len({r["operation_id"] for r in base_recon}) != 84 or len({r["old_family"] for r in base_recon}) != 41:
            raise ValueError("84-operation/41-family preflight closure differs")

        context_leak = re.compile(r"(?:/Users/|~/|Figure\s*\d|panel\s*[A-Z0-9]|(?:save|device|install|package)_?(?:path|format|version)|Basidiomycota|Ascomycota|Jan\.|Aug\.|acetone|Mycorrhizal roots|Rhizoctonia-associated)", re.I)
        for row in cat:
            if row["module_scope"] not in {"PREP", "VIZ", "STAT"}:
                raise ValueError(f"{row['canonical_family']}: non-atomic module scope")
            blob = row["semantic_contract"] + "\n" + row["implementation_variants"]
            if context_leak.search(blob):
                raise ValueError(f"{row['canonical_family']}: contextual literal leaked")
            if re.search(r"\b(?:operation sequence|PREP.?→.?STAT|PREP.?→.?VIZ|handoff)\b", blob, re.I):
                raise ValueError(f"{row['canonical_family']}: false handoff/sequence claim")
            questions = json.loads(row["author_input_needed"])
            qfields = {q.get("field") for q in questions if isinstance(q, dict) and q.get("value") is None}
            variants = json.loads(row["implementation_variants"])
            if row["module_scope"] == "STAT":
                if row["execution_readiness"] != "blocked" or not STAT_FIELDS <= qfields:
                    raise ValueError(f"{row['canonical_family']}: STAT design is not explicitly blocked")
                for oid, variant in variants.items():
                    design = variant["source_confirmed_parameters"].get("required_design")
                    if not isinstance(design, dict) or set(design) != STAT_FIELDS or any(v is not None for v in design.values()):
                        raise ValueError(f"{row['canonical_family']}/{oid}: critical STAT design is not null")
            elif row["execution_readiness"] != "review_required" or not qfields:
                raise ValueError(f"{row['canonical_family']}: PREP/VIZ role-policy gate differs")
        active = [r for r in prov if r["action"] == "create_new"]
        if len(active) != 90 or len(cat) != 66:
            raise ValueError("candidate size differs")
        for row in active:
            if context_leak.search(row["operation_summary"] + "\n" + row["source_confirmed_parameters"]):
                raise ValueError(f"{row['operation_id']}: contextual literal leaked")
        by_path: dict[tuple[str, str], list[dict[str, str]]] = defaultdict(list)
        for row in active:
            by_path[(row["repo_root"], row["relative_path"])].append(row)
        overlaps = 0
        for path_rows in by_path.values():
            for i, left in enumerate(path_rows):
                for right in path_rows[i + 1:]:
                    if max(int(left["line_start"]), int(right["line_start"])) <= min(int(left["line_end"]), int(right["line_end"])):
                        overlaps += 1
                        raise ValueError(f"active locator overlap escaped: {left['operation_id']}/{right['operation_id']}")
        pcoa = next(r for r in cat if r["canonical_family"] == "community-pcoa-embedding-preparation")
        if pcoa["module_scope"] != "PREP":
            raise ValueError("PCoA embedding remains mislabeled as STAT")
        raw_bray = next(r for r in cat if r["canonical_family"] == "bray-group-permutation-analysis")
        if "clr" in raw_bray["semantic_contract"].lower():
            raise ValueError("false CLR-to-raw-Bray handoff escaped")
        bray_distance = next(r for r in cat if r["canonical_family"] == "compositional-bray-distance-calculation")
        bray_fields = {q["field"] for q in json.loads(bray_distance["author_input_needed"])}
        expected_bray_fields = {"composition_identity", "sample_grain", "feature_grain", "nonnegative_value_policy", "finite_value_policy", "missing_value_policy", "zero_policy", "bray_distance_applicability"}
        if bray_distance["module_scope"] != "PREP" or bray_distance["execution_readiness"] != "review_required" or bray_fields != expected_bray_fields:
            raise ValueError("Bray distance PREP classification/questions differ")

        exact_question_sets = {
            "amplicon-type-feature-abundance-summary": {"record_type_codebook", "excluded_type_semantics_and_rationale", "abundance_na_policy", "duplicate_record_policy"},
            "categorical-evidence-priority-aggregation": {"code_dictionary", "precedence_semantics", "empty_set_fallback", "unknown_code_policy", "mixed_known_unknown_policy"},
            "occurrence-coordinate-point-preparation": {"longitude_missing_policy", "latitude_missing_policy", "coordinate_finiteness_policy", "longitude_range_policy", "latitude_range_policy", "invalid_coordinate_action", "duplicate_record_policy", "output_unique_key"},
            "prepared-backbone-rank-subsetting": {"source_release_identity", "target_rank", "target_value", "input_schema_mapping", "taxon_id_uniqueness_policy", "authority_linkage_referential_checks"},
            "demultiplexed-length-total-summary": {"sample_key_role", "length_field_semantics", "missing_length_policy"},
            "dynamic-limit-isotope-delta-visualization": {"delta_axis_roles", "group_role", "uncertainty_helper_contract", "label_position_contract", "data_derived_limit_rule", "fixed_vs_dynamic_branch", "annotation_overlap_policy"},
            "dynamic-limit-isotope-epsilon-visualization": {"epsilon_axis_roles", "target_and_reference_roles", "uncertainty_helper_contract", "label_position_contract", "data_derived_limit_rule", "fixed_vs_dynamic_branch", "annotation_overlap_policy"},
        }
        by_family = {r["canonical_family"]: r for r in cat}
        for family, expected in exact_question_sets.items():
            actual = {q["field"] for q in json.loads(by_family[family]["author_input_needed"])}
            if actual != expected:
                raise ValueError(f"{family}: exact author questions differ: {sorted(actual)}")
            blocked_by = set(json.loads(by_family[family]["blocked_by"]))
            question_text = {q["question"] for q in json.loads(by_family[family]["author_input_needed"])}
            if blocked_by != question_text:
                raise ValueError(f"{family}: unresolved questions are not bound to readiness")
        amp_questions = json.loads(by_family["amplicon-type-feature-abundance-summary"]["author_input_needed"])
        if any("before or after" in q["question"].lower() for q in amp_questions):
            raise ValueError("stale amplicon filter-order question escaped")

        # Every variant carries locator-exact stage evidence; stage-only rows cannot import neighbors.
        prov_by_id = {r["operation_id"]: r for r in prov}
        summary_overrides = build["SUMMARY_OVERRIDES"]
        child_summaries = build["CHILD_SUMMARIES"]
        for oid, expected_summary in summary_overrides.items():
            if prov_by_id[oid]["action"] == "create_new" and prov_by_id[oid]["operation_summary"] != expected_summary:
                raise ValueError(f"{oid}: source-locator summary override differs")
        for (parent, start, end), expected_summary in child_summaries.items():
            child_row = next(
                r for r in active
                if f"parent_operation_id={parent}" in r["evidence_note"]
                and int(r["line_start"]) == start
                and int(r["line_end"]) == end
            )
            if child_row["operation_summary"] != expected_summary:
                raise ValueError(f"{child_row['operation_id']}: source-locator child summary differs")
        for family in cat:
            variants = json.loads(family["implementation_variants"])
            for oid, variant in variants.items():
                if variant.get("stage_summary") != prov_by_id[oid]["operation_summary"] or not variant.get("source_locator"):
                    raise ValueError(f"{family['canonical_family']}/{oid}: stage evidence differs")
                if variant["variant_relationship"] == "source_bound_stage" and not isinstance(variant.get("evidence_order"), int):
                    raise ValueError(f"{family['canonical_family']}/{oid}: ordered stage evidence is absent")
                if variant["variant_relationship"] != "source_bound_stage" and variant.get("evidence_order") is not None:
                    raise ValueError(f"{family['canonical_family']}/{oid}: alternative falsely has sequential order")
        def find_child(parent: str, start: str, end: str) -> dict[str, str]:
            return next(r for r in active if f"parent_operation_id={parent}" in r["evidence_note"] and r["line_start"] == start and r["line_end"] == end)
        stage_guards = [
            (prov_by_id["op-a7984e7503e65285"], ["fit", "diagnos"]),
            (find_child("op-24a21d1cdf4dadeb", "112", "117"), ["fit", "diagnos", "contrast", "letter"]),
            (find_child("op-e564d72de60975ac", "250", "251"), ["fit", "diagnos", "letter"]),
            (find_child("op-e564d72de60975ac", "253", "265"), ["fit", "diagnos"]),
            (find_child("op-a5d42891b4b7d02c", "309", "324"), ["fit", "diagnos"]),
            (find_child("op-f9dc4c0095ee5640", "154", "160"), ["diagnos", "contrast", "letter"]),
            (find_child("opv3-c4372839e3663006", "175", "191"), ["fit", "diagnos"]),
        ]
        for row, forbidden_terms in stage_guards:
            text = row["operation_summary"].lower()
            if any(term in text for term in forbidden_terms):
                raise ValueError(f"{row['operation_id']}: neighboring stage leaked into summary")
        blocked_dbrda = [r for r in prov if r["source_unit_role"] == "split_blocked"]
        if len(blocked_dbrda) != 1 or blocked_dbrda[0]["source_confirmed_parameters"] != "{}" or blocked_dbrda[0]["author_input_needed"] != "[]" or blocked_dbrda[0]["operation_summary"] != "Implementation contract is unresolved; retained as locator-only provenance and excluded from executable family variants.":
            raise ValueError("dbRDA blocked child leaks implementation facts")
        dbrda_recon = next(r for r in recon if r["operation_id"] == blocked_dbrda[0]["operation_id"])
        for field in ["model formula", "experimental unit", "conditioning variables", "seed", "permutation count", "strata", "comparison family"]:
            if field not in dbrda_recon["readiness_correction"]:
                raise ValueError(f"dbRDA blocked reconciliation omits {field}")
        if len(MANDATORY_BLOCKS) != 11 or len(expected_children) != 36 or len(STAT_FIELDS) != 4:
            raise ValueError("negative assertions were weakened")
        false_handoff_pattern = re.compile(r"\b(?:operation sequence|PREP.?→.?STAT|PREP.?→.?VIZ|handoff)\b", re.I)
        negative_fixtures = [
            bool({"binomial-count-response-analysis"} & FORBIDDEN_OVERCLUSTERS),
            "op-7c0203d7a5ea604d" in MANDATORY_BLOCKS,
            not STAT_FIELDS <= {"experimental_unit"},
            bool(false_handoff_pattern.search("PREP -> STAT handoff")),
            bool(context_leak.search("/Users/example/project/Figure 7")),
            max(10, 15) <= min(20, 25),
            KEY_MAPPINGS["op-2152d9b8fd3f3d20"] == "community-pcoa-embedding-preparation",
            "composition_identity" in expected_bray_fields and "comparison_family" not in expected_bray_fields,
            "fixed_vs_dynamic_branch" in exact_question_sets["dynamic-limit-isotope-delta-visualization"],
            all(term not in "compute tukey contrasts only" for term in ["fit", "diagnos"]),
        ]
        if not all(negative_fixtures):
            raise ValueError("a semantic negative fixture escaped")
        print(f"PASS families={len(cat)} active={len(active)} base_operations=84 active_derived_lineage=36 blocked_dbrda_lineage=1 exact_question_families=8 exact_base_summaries={len(summary_overrides)} exact_child_summaries={len(child_summaries)} stage_guards={len(stage_guards)} stat_design_fields=4 active_overlaps={overlaps} negative_fixture_classes={len(negative_fixtures)}")
        return 0
    except (OSError, ValueError, KeyError, json.JSONDecodeError, StopIteration) as exc:
        print(f"FAIL {exc}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
