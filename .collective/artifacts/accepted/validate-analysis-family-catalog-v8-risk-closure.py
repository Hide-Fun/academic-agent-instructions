#!/usr/bin/env python3
"""Prove exact O043/O044 risk-roster closure in v8 provenance/catalog."""
import argparse,csv,json,sys
from pathlib import Path

ROOT=Path(__file__).resolve().parents[3]; ACC=ROOT/".collective/artifacts/accepted"
def read(p):
    with p.open(newline="",encoding="utf-8") as h:return list(csv.DictReader(h,delimiter="\t"))
def fail(m): raise AssertionError(m)

def main():
    ap=argparse.ArgumentParser(); ap.add_argument("--artifact-dir",type=Path,default=ACC); ap.add_argument("--root",type=Path,default=ROOT); a=ap.parse_args()
    src=a.root/".collective/artifacts/accepted"
    v7={r["operation_id"]:r for r in read(src/"analysis-operation-provenance-v7.tsv")}
    v8={r["operation_id"]:r for r in read(a.artifact_dir/"analysis-operation-provenance-v8.tsv")}
    loc={r["operation_id"]:r for r in read(src/"prep-viz-locator-boundary-audit-v7.tsv")}
    sem={r["operation_id"]:r for r in read(src/"operation-module-semantic-audit-v7.tsv")}
    expected_block=set(); clean_survive=set()
    for oid,row in v7.items():
        if row["action"]!="create_new":continue
        L=loc.get(oid); S=sem[oid]
        reasons=[]
        if L and L["classification"]=="block_unresolved":reasons.append("O043")
        if S["status"]=="block" or S["proposed_action"] in {"block_pending_module_reconciliation","reconcile_locator"}:reasons.append("O044")
        if reasons:expected_block.add(oid)
        elif L and L["classification"]=="clean_non_io_token":clean_survive.add(oid)
    for oid in expected_block:
        if oid not in v8 or v8[oid]["action"]!="blocked_unresolved" or v8[oid]["disposition"]!="blocked_unresolved":fail("unclosed risk "+oid)
    for oid in clean_survive:
        if v8[oid]["action"]!="create_new":fail("clean row lost "+oid)
    if "op-04c391e6d9a181ce" in v8:fail("unsplit op-04c retained")
    arow=v8["op-04c391e6d9a181ce-a"]; brow=v8["op-04c391e6d9a181ce-b"]
    if (arow["source_unit_role"],arow["line_start"],arow["line_end"])!=("primary","583","589"):fail("op-04c child a")
    if (brow["source_unit_role"],brow["line_start"],brow["line_end"])!=("split_component","597","608"):fail("op-04c child b")
    if "split_component_of=op-04c391e6d9a181ce-a" not in brow["evidence_note"]:fail("op-04c child link")
    plot=v8["op-14059dccd7ee84b7"]
    if (plot["line_start"],plot["line_end"],plot["module"])!=("152","187","VIZ"):fail("op-140 correction")
    if json.loads(plot["author_input_needed"])!=["semantic x and y role mapping","category display order and axis labels"]:fail("op-140 questions")
    question_rows=0
    for oid,S in sem.items():
        if S["proposed_action"]!="reconcile_questions" or oid not in v8 or v8[oid]["action"]!="create_new":continue
        expected=json.loads(S["proposed_author_questions_json"])
        if json.loads(v8[oid]["author_input_needed"])!=expected:fail("question reconciliation "+oid)
        question_rows+=1
    cat={r["canonical_family"]:r for r in read(a.artifact_dir/"analysis-family-catalog-v8.tsv")}
    expected_contract="Aggregate observed categorical evidence codes with the fixed priority D, ?, 1, M and use 1 for an empty set, yielding one aggregate evidence code."
    if cat["community-visualization-data-preparation"]["semantic_contract"]!=expected_contract:fail("categorical family contract")
    family_audit={r["canonical_family"]:r for r in read(src/"family-semantic-corrections-v7.tsv")}
    surviving_by_family={}
    for r in v8.values():
        if r["action"]=="create_new":surviving_by_family.setdefault(r["canonical_family"],[]).append(r)
    rebuilt_block_families=0; removed_block_families=0
    for family,F in family_audit.items():
        if F["status"]!="block":continue
        survivors=surviving_by_family.get(family,[])
        if not survivors:
            if family in cat:fail("blocked family retained without survivors "+family)
            removed_block_families+=1;continue
        rebuilt_block_families+=1
        if family not in cat:fail("surviving corrected family absent "+family)
        impl=json.loads(cat[family]["implementation_variants"])
        if set(impl)!={r["operation_id"] for r in survivors}:fail("family survivor parity "+family)
        questions=sorted({q for r in survivors for q in json.loads(r["author_input_needed"])})
        if json.loads(cat[family]["author_input_needed"])!=questions:fail("family question rebuild "+family)
        if F["semantic_contract_support_status"] in {"review_required_generic_contract","contradicted_cross_module_language"}:
            expected_prefix="Source-supported surviving operations: "
            if not cat[family]["semantic_contract"].startswith(expected_prefix):fail("unsafe blocked-family contract "+family)
        elif cat[family]["semantic_contract"]!=F["current_semantic_contract"]:fail("confirmed blocked-family contract changed "+family)
        original_ids=set(json.loads(F["operation_ids_json"])); surviving_original={oid for oid in original_ids if oid in v8 and v8[oid]["action"]=="create_new"}
        if surviving_original==original_ids:fail("family block carried without member removal "+family)
    print(f"PASS v8 risk closure: blocked={len(expected_block)} clean_survivors={len(clean_survive)} reconciled_question_rows={question_rows} rebuilt_block_families={rebuilt_block_families} removed_block_families={removed_block_families} op04_children=2 op140=152-187")

if __name__=="__main__":
    try:main()
    except (AssertionError,OSError,ValueError) as e:print("FAIL "+str(e),file=sys.stderr);raise SystemExit(1)
