#!/usr/bin/env python3
"""Validate the complete v7 family x personal-Skill reuse audit."""

from __future__ import annotations

import csv
import hashlib
import subprocess
import sys
import tempfile
from collections import Counter, defaultdict
from pathlib import Path


ROOT = Path(__file__).resolve().parents[3]
ACCEPTED = ROOT / ".collective" / "artifacts" / "accepted"
SKILLS = ROOT / ".agents" / "skills"
BUILDER = ROOT / ".collective" / "artifacts" / "temporary" / "build_existing_skill_reuse_audit_v7_complete.py"
CATALOG = ACCEPTED / "analysis-family-catalog-v7.tsv"
PAIR = ACCEPTED / "existing-skill-reuse-pair-matrix-v7.tsv"
AUDIT = ACCEPTED / "existing-skill-reuse-audit-v7-complete.tsv"
SUMMARY = ACCEPTED / "existing-skill-reuse-audit-v7-complete-summary.md"
PRIOR = ACCEPTED / "existing-skill-reuse-audit-v7.tsv"
OUTPUTS = (PAIR.name, AUDIT.name, SUMMARY.name)
GATES = (
    "intent_gate",
    "semantic_input_output_gate",
    "canonical_operations_interpretation_gate",
    "invariant_scope_boundary_gate",
    "parameter_branch_fit_gate",
)
VALID = {"fail", "partial", "pass", "not_evaluated_after_prior_fail"}
SCORE = {"pass": 3, "partial": 1, "fail": 0, "not_evaluated_after_prior_fail": -1}


def read_tsv(path: Path) -> list[dict[str, str]]:
    with path.open(newline="", encoding="utf-8") as handle:
        return list(csv.DictReader(handle, delimiter="\t"))


def sha(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def contract_hash(skill_dir: Path) -> str:
    digest = hashlib.sha256()
    for path in sorted(p for p in skill_dir.rglob("*") if p.is_file()):
        digest.update(path.relative_to(skill_dir).as_posix().encode())
        digest.update(b"\0")
        digest.update(hashlib.sha256(path.read_bytes()).digest())
        digest.update(b"\n")
    return digest.hexdigest()


def fail(message: str) -> None:
    raise AssertionError(message)


def main() -> int:
    catalog = [r for r in read_tsv(CATALOG) if r["action"] == "create_new"]
    pairs = read_tsv(PAIR)
    audit = read_tsv(AUDIT)
    prior = {r["canonical_family"]: r for r in read_tsv(PRIOR)}
    families = sorted(r["canonical_family"] for r in catalog)
    skills = sorted(p.name for p in SKILLS.iterdir() if p.is_dir() and (p / "SKILL.md").is_file())

    if len(families) != 137 or len(skills) != 27:
        fail(f"inventory mismatch: families={len(families)} skills={len(skills)}")
    if len(pairs) != 3699:
        fail(f"pair count mismatch: {len(pairs)}")
    keys = [(r["canonical_family"], r["skill_name"]) for r in pairs]
    expected = [(f, s) for f in families for s in skills]
    if len(set(keys)) != 3699 or sorted(keys) != expected:
        fail("pair matrix is not the exact family x Skill Cartesian product")

    skill_contracts = {s: contract_hash(SKILLS / s) for s in skills}
    skill_md = {s: sha(SKILLS / s / "SKILL.md") for s in skills}
    for row in pairs:
        s = row["skill_name"]
        if row["skill_contract_sha256"] != skill_contracts[s] or row["skill_md_sha256"] != skill_md[s]:
            fail(f"stale Skill hash: {row['canonical_family']} x {s}")
        statuses = [row[g] for g in GATES]
        if any(v not in VALID for v in statuses):
            fail(f"invalid gate status: {row['canonical_family']} x {s}")
        stopped = False
        for status in statuses:
            if stopped and status != "not_evaluated_after_prior_fail":
                fail(f"invalid gate sequencing: {row['canonical_family']} x {s}")
            if status == "not_evaluated_after_prior_fail":
                stopped = True
        all_pass = all(v == "pass" for v in statuses)
        if (row["pair_decision"] == "reuse_existing") != all_pass:
            fail(f"reuse without five passes or missed reuse: {row['canonical_family']} x {s}")
        if not row["first_decisive_mismatch"] or not all(row[e] for e in (
            "intent_evidence", "semantic_input_output_evidence", "canonical_operations_interpretation_evidence",
            "invariant_scope_boundary_evidence", "parameter_branch_fit_evidence",
        )):
            fail(f"missing evidence: {row['canonical_family']} x {s}")

    if len(audit) != 137 or sorted(r["canonical_family"] for r in audit) != families:
        fail("family audit does not contain exactly one row per family")
    by_family: dict[str, list[dict[str, str]]] = defaultdict(list)
    for row in pairs:
        by_family[row["canonical_family"]].append(row)
    for row in audit:
        fid = row["canonical_family"]
        ranked = sorted(
            by_family[fid],
            key=lambda r: (
                -(r["plausible_candidate"] == "yes"),
                tuple(-SCORE[r[g]] for g in GATES),
                r["skill_name"],
            ),
        )
        selected = ranked[0]
        if row["strongest_candidate_skill"] != selected["skill_name"]:
            fail(f"strongest candidate mismatch: {fid}")
        plausible = sorted(r["skill_name"] for r in by_family[fid] if r["plausible_candidate"] == "yes")
        expected_plausible = "none" if not plausible else ";".join(plausible)
        if row["plausible_nearest_candidates"] != expected_plausible:
            fail(f"nearest-candidate derivation mismatch: {fid}")
        prior_plausible = prior[fid]["nearest_personal_skill_candidates"]
        if expected_plausible != ("none" if prior_plausible == "none" else ";".join(sorted(prior_plausible.split(";")))):
            fail(f"prior candidate set mismatch: {fid}")
        all_pass = any(all(p[g] == "pass" for g in GATES) for p in by_family[fid])
        expected_decision = "reuse_existing" if all_pass else "create_new"
        if row["reuse_decision"] != expected_decision:
            fail(f"family decision mismatch: {fid}")

    accession = next(r for r in audit if r["canonical_family"] == "accession-scientific-name-label-preparation")
    if accession["plausible_nearest_candidates"] != "create-sciname-phylogeny":
        fail("accession-label candidate was not explicitly verified")
    if accession["reuse_decision"] != "create_new" or accession["intent_gate"] not in {"partial", "fail"}:
        fail("accession-label decision is not supported")

    with tempfile.TemporaryDirectory(prefix="reuse-audit-v7-") as tmp:
        subprocess.run([sys.executable, str(BUILDER), "--output-dir", tmp], cwd=ROOT, check=True)
        for name in OUTPUTS:
            fresh = Path(tmp) / name
            current = ACCEPTED / name
            if fresh.read_bytes() != current.read_bytes():
                fail(f"fresh rebuild differs: {name}")

    decisions = Counter(r["reuse_decision"] for r in audit)
    print(
        "PASS complete existing-Skill reuse audit v7: "
        f"families=137 skills=27 pairs=3699 decisions={dict(sorted(decisions.items()))} "
        f"pair_sha256={sha(PAIR)} audit_sha256={sha(AUDIT)} summary_sha256={sha(SUMMARY)}"
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
