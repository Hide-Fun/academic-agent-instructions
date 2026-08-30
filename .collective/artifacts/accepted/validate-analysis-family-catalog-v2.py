#!/usr/bin/env python3
"""Deterministic static validator for the integrated analysis-family catalog."""
import csv
import hashlib
import json
import re
import subprocess
import sys
from collections import Counter, defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
ACC = ROOT / ".collective/artifacts/accepted"
GITHUB = Path("/Users/hidefungi2/Github")
CATALOG = ACC / "analysis-family-catalog-v2.tsv"
PROVENANCE = ACC / "analysis-operation-provenance.tsv"
INITIAL = ACC / "analysis-family-catalog.tsv"
INDEX = ACC / "analysis-source-provenance-index.tsv"

CAT_FIELDS = "canonical_family module_scope action existing_skill source_units operation_count semantic_contract implementation_variants author_input_needed execution_readiness blocked_by verification_status notes".split()
PROV_FIELDS = "operation_id source_unit source_unit_role initial_family canonical_family disposition action module repo_root relative_path line_start line_end repository_revision content_sha256 tracked_state operation_summary source_confirmed_parameters author_input_needed evidence_note".split()
ACTIONS = {"create_new", "reuse_existing", "blocked_unresolved", "excluded_nonanalysis"}
CAT_ACTIONS = {"create_new", "reuse_existing"}
DISPOSITIONS = {"keep", "split", "merge", "rename", "reuse_existing", "exclude_nonanalysis", "blocked_unresolved"}
MODULES = {"PREP", "VIZ", "STAT"}
ROLES = {"primary", "split_component", "synthetic_addition"}
READINESS = {"ready", "review_required", "blocked", "not_applicable"}
MODULE_ORDER = {"PREP": 0, "VIZ": 1, "STAT": 2}
SYNTHETIC = {
    "coralloid_rhizome_in_opatens::orthofinder-orthogroup-inference",
    "coralloid_rhizome_in_opatens::orthogroup-support-summarization",
    "coralloid_rhizome_in_opatens::symbiosis-expression-orthology-ranking",
}
SPLIT_PARENTS = {
    "merge_siz001_0010::sequence-denoising": 2,
    "coralloid_rhizome_in_opatens::rnaseq-read-qc-and-quantification": 8,
    "biodiversity-survey-repo-2025hiroshima_::spatial-gpx-cleaning": 2,
    "dasineura_pollination_of_smilax_insularis::generalized-linear-model": 4,
    "suetsugulab_bait2026::generalized-linear-mixed-model": 2,
    "suetsugulab_bait2026::multiple-comparisons": 3,
    "isotope20250227::isotope-scatterplot": 2,
}
SKILLS = {
    "isotope-data-processing": "isotope-data-processing",
    "isotope-delta-plot": "isotope-plot-delta",
    "isotope-epsilon-plot": "isotope-plot-epsilon",
    "isotope-statistical-processing": "isotope-statistical-processing",
    "scientific-name-phylogeny-rendering": "create-sciname-phylogeny",
}

def fail(message):
    raise AssertionError(message)

def read_tsv(path, fields):
    with path.open(newline="", encoding="utf-8") as handle:
        reader = csv.DictReader(handle, delimiter="\t")
        if reader.fieldnames != fields:
            fail(f"wrong columns in {path.name}: {reader.fieldnames}")
        rows = list(reader)
    for number, row in enumerate(rows, 2):
        if None in row or any("\n" in value or "\r" in value for value in row.values()):
            fail(f"malformed physical row {path.name}:{number}")
    return rows

def parse_json(text, expected, where):
    try:
        value = json.loads(text)
    except json.JSONDecodeError as exc:
        fail(f"invalid JSON at {where}: {exc}")
    if not isinstance(value, expected):
        fail(f"wrong JSON type at {where}")
    if json.dumps(value, ensure_ascii=False, sort_keys=True, separators=(",", ":")) != text:
        fail(f"non-canonical JSON at {where}")
    return value

def git(args, cwd):
    return subprocess.check_output(["git", "-C", str(cwd), *args], text=True).strip()

def main():
    prov = read_tsv(PROVENANCE, PROV_FIELDS)
    cat = read_tsv(CATALOG, CAT_FIELDS)
    with INITIAL.open(newline="", encoding="utf-8") as handle:
        initial_fields = csv.DictReader(handle, delimiter="\t").fieldnames
    with INDEX.open(newline="", encoding="utf-8") as handle:
        index_fields = csv.DictReader(handle, delimiter="\t").fieldnames
    initial = read_tsv(INITIAL, initial_fields)
    index_rows = read_tsv(INDEX, index_fields)
    index = {(r["repo_root"], r["relative_path"]): r for r in index_rows}

    initial_units = [u for row in initial for u in row["source_units"].split(";") if u]
    if len(initial_units) != 370 or len(set(initial_units)) != 370:
        fail("initial catalog does not define exactly 370 unique source units")
    if [r["operation_id"] for r in prov] != sorted(r["operation_id"] for r in prov):
        fail("provenance is not deterministically sorted by operation_id")
    if len({r["operation_id"] for r in prov}) != len(prov):
        fail("duplicate operation_id")
    if [r["canonical_family"] for r in cat] != sorted(r["canonical_family"] for r in cat):
        fail("catalog is not deterministically sorted by canonical_family")
    if len({r["canonical_family"] for r in cat}) != len(cat):
        fail("duplicate catalog family")

    primary = [r for r in prov if r["source_unit_role"] == "primary"]
    pc = Counter(r["source_unit"] for r in primary)
    if set(pc) != set(initial_units) or any(n != 1 for n in pc.values()):
        fail("370 initial source units do not each have exactly one primary row")
    synthetic = [r for r in prov if r["source_unit_role"] == "synthetic_addition"]
    if {r["source_unit"] for r in synthetic} != SYNTHETIC or len(synthetic) != 3:
        fail("synthetic additions differ from the three approved orthology operations")
    splits = [r for r in prov if r["source_unit_role"] == "split_component"]
    if Counter(r["source_unit"] for r in splits) != Counter(SPLIT_PARENTS):
        fail("split-component cardinalities differ from the approved 8+2 expansion")
    primary_id = {r["source_unit"]: r["operation_id"] for r in primary}
    for row in splits:
        if f"split_component_of={primary_id[row['source_unit']]}" not in row["evidence_note"]:
            fail(f"split component is not explicitly linked: {row['operation_id']}")

    for row in prov:
        where = row["operation_id"]
        if row["source_unit_role"] not in ROLES or row["action"] not in ACTIONS or row["disposition"] not in DISPOSITIONS or row["module"] not in MODULES:
            fail(f"invalid vocabulary at {where}")
        if ";" in row["canonical_family"] or not re.fullmatch(r"[a-z0-9]+(?:-[a-z0-9]+)*", row["canonical_family"]):
            fail(f"invalid canonical family at {where}: {row['canonical_family']}")
        params = parse_json(row["source_confirmed_parameters"], dict, f"{where}.source_confirmed_parameters")
        parse_json(row["author_input_needed"], list, f"{where}.author_input_needed")
        if row["action"] == "blocked_unresolved" and params:
            fail(f"unresolved row leaks workflow facts: {where}")
        if row["action"] == "blocked_unresolved" and row["operation_summary"] != "Implementation block unresolved or intentionally retained as a split umbrella; excluded from executable family variants.":
            fail(f"unresolved row has a workflow-bearing summary: {where}")
        path = GITHUB / row["repo_root"] / row["relative_path"]
        if not path.is_file() or path.is_symlink():
            fail(f"missing or non-regular source path: {row['repo_root']}/{row['relative_path']}")
        try:
            start, end = int(row["line_start"]), int(row["line_end"])
        except ValueError:
            fail(f"non-integer line bound: {where}")
        line_count = len(path.read_bytes().splitlines())
        if start < 1 or end < start or end > line_count:
            fail(f"invalid line bounds at {where}: {start}-{end}/{line_count}")
        digest = hashlib.sha256(path.read_bytes()).hexdigest()
        if digest != row["content_sha256"]:
            fail(f"content SHA mismatch: {where}")
        key = (row["repo_root"], row["relative_path"])
        if key in index:
            rec = index[key]
            if (row["repository_revision"], row["content_sha256"], row["tracked_state"]) != (rec["repository_revision"], rec["content_sha256"], rec["tracked_state"]):
                fail(f"indexed provenance mismatch: {where}")
        else:
            repo = GITHUB / row["repo_root"]
            if row["repository_revision"] != git(["rev-parse", "HEAD"], repo):
                fail(f"unindexed repository revision mismatch: {where}")
            tracked = "tracked" if subprocess.run(["git", "-C", str(repo), "ls-files", "--error-unmatch", row["relative_path"]], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL).returncode == 0 else "untracked"
            if row["tracked_state"] != tracked:
                fail(f"unindexed tracked state mismatch: {where}")

    eligible = [r for r in prov if r["action"] in CAT_ACTIONS]
    by_family = defaultdict(list)
    for row in eligible:
        by_family[row["canonical_family"]].append(row)
    if set(by_family) != {r["canonical_family"] for r in cat}:
        fail("catalog families disagree with eligible provenance families")
    all_ops = {r["operation_id"]: r for r in prov}
    for row in cat:
        fam = row["canonical_family"]
        if row["action"] not in CAT_ACTIONS or row["execution_readiness"] not in READINESS:
            fail(f"invalid catalog vocabulary: {fam}")
        modules = row["module_scope"].split("/")
        if modules != sorted(set(modules), key=MODULE_ORDER.get) or any(m not in MODULES for m in modules):
            fail(f"invalid module scope: {fam}")
        questions = parse_json(row["author_input_needed"], list, f"{fam}.author_input_needed")
        blocked = parse_json(row["blocked_by"], list, f"{fam}.blocked_by")
        impl = parse_json(row["implementation_variants"], dict, f"{fam}.implementation_variants")
        variants = by_family[fam]
        expected_ops = {r["operation_id"] for r in variants}
        if set(impl) != expected_ops or int(row["operation_count"]) != len(variants):
            fail(f"operation count/variant disagreement: {fam}")
        if row["source_units"].split(";") != sorted({r["source_unit"] for r in variants}):
            fail(f"source-unit disagreement: {fam}")
        if modules != sorted({r["module"] for r in variants}, key=MODULE_ORDER.get):
            fail(f"module disagreement: {fam}")
        if {r["action"] for r in variants} != {row["action"]}:
            fail(f"action disagreement: {fam}")
        for oid, variant in impl.items():
            source = all_ops[oid]
            if source["action"] not in CAT_ACTIONS:
                fail(f"blocked/excluded row used as implementation variant: {oid}")
            expected = {"disposition": source["disposition"], "module": source["module"], "source_confirmed_parameters": json.loads(source["source_confirmed_parameters"]), "source_unit": source["source_unit"]}
            if variant != expected:
                fail(f"implementation variant disagrees with provenance: {oid}")
        expected_questions = sorted({q for r in variants for q in json.loads(r["author_input_needed"])})
        if questions != expected_questions:
            fail(f"author questions disagree with provenance: {fam}")
        if "STAT" in modules and questions and (row["execution_readiness"] != "blocked" or blocked != questions):
            fail(f"STAT family with unresolved design is not blocked: {fam}")
        if fam == "isotope-statistical-processing" and row["execution_readiness"] != "blocked":
            fail("isotope-statistical-processing reuse must remain execution-blocked")
        if fam in SKILLS:
            if row["action"] != "reuse_existing" or row["existing_skill"] != SKILLS[fam]:
                fail(f"existing-skill binding mismatch: {fam}")
        elif row["existing_skill"]:
            fail(f"unexpected existing skill: {fam}")
        leak = fam + " " + row["semantic_contract"]
        if re.search(r"(?:/Users/|[A-Za-z]:\\\\|\.(?:csv|tsv|xlsx|pdf|r|py|sh)\b|\b(?:Figure|panel|workbook|adapter|repository|project identifier)\b)", leak, re.I):
            fail(f"context or I/O identity leakage: {fam}")
        if any(blocked_row["canonical_family"] == fam for blocked_row in prov if blocked_row["action"] == "blocked_unresolved"):
            if not variants:
                fail(f"blocked-only family leaked into catalog: {fam}")

    print(
        "PASS "
        f"primary={len(primary)} synthetic={len(synthetic)} split_components={len(splits)} "
        f"provenance_rows={len(prov)} catalog_families={len(cat)} "
        f"provenance_actions={dict(sorted(Counter(r['action'] for r in prov).items()))} "
        f"catalog_actions={dict(sorted(Counter(r['action'] for r in cat).items()))}"
    )

if __name__ == "__main__":
    try:
        main()
    except (AssertionError, OSError, subprocess.CalledProcessError, ValueError) as exc:
        print(f"FAIL {exc}", file=sys.stderr)
        raise SystemExit(1)
