#!/usr/bin/env python3
"""Deterministic structural/static-source validator for accepted catalog v7."""

import argparse
import csv
import hashlib
import json
import subprocess
import sys
from collections import Counter, defaultdict
from pathlib import Path


ROOT = Path(__file__).resolve().parents[3]
DEFAULT_ACC = ROOT / ".collective/artifacts/accepted"
GITHUB = Path("/Users/hidefungi2/Github")
PF = "operation_id source_unit source_unit_role initial_family canonical_family disposition action module repo_root relative_path line_start line_end repository_revision content_sha256 tracked_state operation_summary source_confirmed_parameters author_input_needed evidence_note".split()
CF = "canonical_family module_scope action existing_skill source_units operation_count semantic_contract implementation_variants author_input_needed execution_readiness blocked_by verification_status notes".split()
AF = "canonical_family nearest_personal_skill_candidates intent_gate semantic_input_output_gate canonical_operations_interpretation_gate invariant_scope_boundary_gate parameter_branch_fit_gate catalog_action reuse_decision evidence".split()
GENERIC_BLOCKED = "Implementation contract is unresolved; retained as locator-only provenance and excluded from executable family variants."
GENERIC_EXCLUDED = "Source unit is classified as a non-analysis adapter and is excluded from executable family variants."


def fail(message):
    raise AssertionError(message)


def read(path, fields=None):
    with path.open(newline="", encoding="utf-8") as handle:
        reader = csv.DictReader(handle, delimiter="\t")
        if fields and reader.fieldnames != fields:
            fail(f"wrong columns {path.name}")
        return list(reader)


def js(text, expected, where):
    try:
        value = json.loads(text)
    except json.JSONDecodeError as error:
        fail(f"invalid JSON {where}: {error}")
    if not isinstance(value, expected):
        fail(f"wrong JSON type {where}")
    if json.dumps(value, ensure_ascii=False, sort_keys=True, separators=(",", ":")) != text:
        fail(f"noncanonical JSON {where}")
    return value


def git(args, cwd):
    return subprocess.check_output(["git", "-C", str(cwd), *args], text=True).strip()


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--artifact-dir", type=Path, default=DEFAULT_ACC)
    parser.add_argument("--root", type=Path, default=ROOT)
    args = parser.parse_args()
    acc = args.artifact_dir
    source_acc = args.root / ".collective/artifacts/accepted"
    provenance = read(acc / "analysis-operation-provenance-v7.tsv", PF)
    catalog = read(acc / "analysis-family-catalog-v7.tsv", CF)
    audit = read(acc / "existing-skill-reuse-audit-v7.tsv", AF)
    v6 = read(source_acc / "analysis-operation-provenance-v6.tsv", PF)
    initial = read(source_acc / "analysis-family-catalog.tsv")
    index = {(row["repo_root"], row["relative_path"]): row for row in read(source_acc / "analysis-source-provenance-index.tsv")}
    units = [unit for row in initial for unit in row["source_units"].split(";") if unit]

    if len(units) != 370 or len(set(units)) != 370:
        fail("initial unit cardinality")
    if [row["operation_id"] for row in provenance] != sorted(row["operation_id"] for row in provenance):
        fail("provenance sort")
    if len({row["operation_id"] for row in provenance}) != len(provenance):
        fail("duplicate operation id")
    if [row["canonical_family"] for row in catalog] != sorted(row["canonical_family"] for row in catalog):
        fail("catalog sort")
    if [row["canonical_family"] for row in audit] != sorted(row["canonical_family"] for row in audit):
        fail("audit sort")

    primary = [row for row in provenance if row["source_unit_role"] == "primary"]
    synthetic = [row for row in provenance if row["source_unit_role"] == "synthetic_addition"]
    splits = [row for row in provenance if row["source_unit_role"] == "split_component"]
    if Counter(row["source_unit"] for row in primary) != Counter(units):
        fail("one primary per initial source unit")
    if (len(primary), len(synthetic), len(splits), len(provenance)) != (370, 3, 42, 415):
        fail("role coverage")
    if {(row["operation_id"], row["source_unit"], row["source_unit_role"]) for row in provenance} != {(row["operation_id"], row["source_unit"], row["source_unit_role"]) for row in v6}:
        fail("v6 lineage changed")
    primary_ids = {row["source_unit"]: row["operation_id"] for row in primary}
    for row in splits:
        if f"split_component_of={primary_ids[row['source_unit']]}" not in row["evidence_note"]:
            fail(f"unlinked split {row['operation_id']}")

    for row in provenance:
        operation_id = row["operation_id"]
        params = js(row["source_confirmed_parameters"], dict, operation_id + ".params")
        questions = js(row["author_input_needed"], list, operation_id + ".questions")
        if row["action"] == "blocked_unresolved" and (params or row["operation_summary"] != GENERIC_BLOCKED):
            fail(f"blocked fact leakage {operation_id}")
        if row["action"] == "excluded_nonanalysis" and (params or questions or row["operation_summary"] != GENERIC_EXCLUDED):
            fail(f"excluded fact leakage {operation_id}")
        path = GITHUB / row["repo_root"] / row["relative_path"]
        if not path.is_file() or path.is_symlink():
            fail(f"path {operation_id}")
        start, end = int(row["line_start"]), int(row["line_end"])
        if start < 1 or end < start or end > len(path.read_bytes().splitlines()):
            fail(f"bounds {operation_id}")
        if hashlib.sha256(path.read_bytes()).hexdigest() != row["content_sha256"]:
            fail(f"hash {operation_id}")
        record = index.get((row["repo_root"], row["relative_path"]))
        if record:
            expected = (record["repository_revision"], record["content_sha256"], record["tracked_state"])
            if (row["repository_revision"], row["content_sha256"], row["tracked_state"]) != expected:
                fail(f"index provenance {operation_id}")
        else:
            repo = GITHUB / row["repo_root"]
            tracked = "tracked" if subprocess.run(["git", "-C", str(repo), "ls-files", "--error-unmatch", row["relative_path"]], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL).returncode == 0 else "untracked"
            if row["repository_revision"] != git(["rev-parse", "HEAD"], repo) or row["tracked_state"] != tracked:
                fail(f"derived provenance {operation_id}")

    by_id = {row["operation_id"]: row for row in provenance}
    constants = by_id["op-bafcbf1699ae4763"]
    if constants["action"] != "blocked_unresolved" or constants["source_confirmed_parameters"] != "{}" or constants["author_input_needed"] != "[]":
        fail("constants-only lineage isolation")

    forbidden = {"experimental unit", "transformation", "distance metric", "permutation strata", "comparison family", "environmental vectors"}
    aggregation = by_id["op-4945ee91687f81e8"]
    if (aggregation["line_start"], aggregation["line_end"]) != ("167", "176"):
        fail("aggregation locator")
    if js(aggregation["source_confirmed_parameters"], dict, "aggregation params") != {"empty_set_fallback": "1", "priority": ["D", "?", "1", "M"]}:
        fail("aggregation fixed priority")
    if js(aggregation["author_input_needed"], list, "aggregation questions"):
        fail("aggregation inherited questions")

    validation = by_id["op-f116d79ad50f969d"]
    if (validation["line_start"], validation["line_end"]) != ("50", "93"):
        fail("validation I/O-free locator")
    validation_params = js(validation["source_confirmed_parameters"], dict, "validation params")
    expected_keys = {"allowed_codes", "allowed_sequencing_methods", "comparator_constraints", "disallowed_development_stages", "disallowed_sample_contexts", "disallowed_vtx_labels", "formal_vtx_pattern", "nonempty_rows_required", "required_columns", "required_nonblank_fields", "unique_record_id"}
    if set(validation_params) != expected_keys or validation_params["formal_vtx_pattern"] != r"^VTX\d{5}$" or validation_params["allowed_codes"] != ["D", "1", "M", "?"]:
        fail("validation source-fixed rules")
    validation_questions = js(validation["author_input_needed"], list, "validation questions")
    if validation_questions != ["Confirm that the source-fixed evidence-code and ontology vocabularies apply to the target dataset."]:
        fail("validation applicability question")
    for operation_id in {"op-4945ee91687f81e8", "op-bafcbf1699ae4763", "op-f116d79ad50f969d"}:
        if forbidden.intersection(js(by_id[operation_id]["author_input_needed"], list, operation_id + ".question isolation")):
            fail(f"forbidden inherited question {operation_id}")

    groups = defaultdict(list)
    for row in provenance:
        if row["action"] == "create_new":
            groups[row["canonical_family"]].append(row)
    if set(groups) != {row["canonical_family"] for row in catalog}:
        fail("family parity")
    if "evidence-record-matrix-preparation" in groups or any(row["canonical_family"] == "evidence-record-matrix-preparation" for row in catalog + audit):
        fail("unsupported matrix family retained")

    order = {"PREP": 0, "VIZ": 1, "STAT": 2}
    for family_row in catalog:
        family = family_row["canonical_family"]
        variants = groups[family]
        modules = sorted({row["module"] for row in variants}, key=order.get)
        questions = js(family_row["author_input_needed"], list, family + ".questions")
        blocked = js(family_row["blocked_by"], list, family + ".blocked")
        implementations = js(family_row["implementation_variants"], dict, family + ".impl")
        ids = {row["operation_id"] for row in variants}
        if family_row["action"] != "create_new" or family_row["existing_skill"] or family_row["module_scope"].split("/") != modules:
            fail(f"catalog action/modules {family}")
        if set(implementations) != ids or int(family_row["operation_count"]) != len(ids):
            fail(f"variant count {family}")
        if family_row["source_units"].split(";") != sorted({row["source_unit"] for row in variants}):
            fail(f"source unit parity {family}")
        expected_questions = sorted({q for row in variants for q in json.loads(row["author_input_needed"])})
        if questions != expected_questions:
            fail(f"question parity {family}")
        readiness = "blocked" if "STAT" in modules and questions else ("review_required" if questions else "ready")
        if family_row["execution_readiness"] != readiness or blocked != (questions if readiness == "blocked" else []):
            fail(f"readiness {family}")
        for operation_id, variant in implementations.items():
            operation = by_id[operation_id]
            expected = {"disposition": operation["disposition"], "module": operation["module"], "source_confirmed_parameters": json.loads(operation["source_confirmed_parameters"]), "source_unit": operation["source_unit"]}
            if variant != expected:
                fail(f"implementation parity {operation_id}")

    audit_families = [row["canonical_family"] for row in audit]
    catalog_families = {row["canonical_family"] for row in catalog}
    if len(audit_families) != len(set(audit_families)) or set(audit_families) != catalog_families:
        fail("reuse audit family equality")
    gates = ["intent_gate", "semantic_input_output_gate", "canonical_operations_interpretation_gate", "invariant_scope_boundary_gate", "parameter_branch_fit_gate"]
    for row in audit:
        if not row["nearest_personal_skill_candidates"] or not row["evidence"] or any(not row[g] for g in gates):
            fail(f"empty reuse field {row['canonical_family']}")
        if any(row[g] not in {"pass", "partial", "fail"} for g in gates):
            fail(f"reuse gate vocabulary {row['canonical_family']}")
        if all(row[g] == "pass" for g in gates) or row["catalog_action"] != "create_new" or row["reuse_decision"] != "not_reusable":
            fail(f"reuse decision mismatch {row['canonical_family']}")
    accession = next(row for row in audit if row["canonical_family"] == "accession-scientific-name-label-preparation")
    if [accession[g] for g in gates] != ["partial", "fail", "fail", "fail", "fail"]:
        fail("accession reuse gates")
    if "terebrantia_tree/analysis.R:63-79" not in accession["evidence"] or ".agents/skills/create-sciname-phylogeny/SKILL.md:38-42" not in accession["evidence"]:
        fail("accession reuse evidence")

    actions = Counter(row["action"] for row in provenance)
    readiness = Counter(row["execution_readiness"] for row in catalog)
    if actions != Counter({"create_new": 360, "blocked_unresolved": 50, "excluded_nonanalysis": 5}):
        fail(f"action counts {dict(actions)}")
    if len(catalog) != 137 or len(audit) != 137:
        fail("final family count")
    print(
        f"PASS primary={len(primary)} synthetic={len(synthetic)} split_components={len(splits)} "
        f"provenance_rows={len(provenance)} catalog_families={len(catalog)} audit_families={len(audit)} "
        f"provenance_actions={dict(sorted(actions.items()))} catalog_readiness={dict(sorted(readiness.items()))}"
    )


if __name__ == "__main__":
    try:
        main()
    except (AssertionError, OSError, ValueError, subprocess.CalledProcessError) as error:
        print("FAIL " + str(error), file=sys.stderr)
        raise SystemExit(1)
