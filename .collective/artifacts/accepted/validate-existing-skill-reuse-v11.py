#!/usr/bin/env python3
"""Validate frozen O055 adjudications and run full-table negative mutations.

This deterministic consistency validator is not independent semantic peer review.
It imports only the local audit contract, never source analyses or Skill code.
"""
import argparse
import copy
import importlib.util
import io
import csv
import json
from pathlib import Path
import re
import sys
import tempfile

sys.dont_write_bytecode=True
CONTRACT_NAME='existing-skill-reuse-v11-contract.py'
CONTRACT_SHA='34e18ca053f7179c9f73d32f92ab4d85fed8e6dd96735b2fe1ab328cd4951ecc'
INVENTORY_SHA='8f906f0362fe19ac92b360e8df1ea3f3d46be33dd57c642dfdb6dc4d20a93af3'

def module_at(root):
    path=root/'.collective/artifacts/accepted'/CONTRACT_NAME
    import hashlib
    if hashlib.sha256(path.read_bytes()).hexdigest()!=CONTRACT_SHA:
        raise ValueError('frozen explicit adjudication support hash')
    spec=importlib.util.spec_from_file_location('o055_contract',path)
    module=importlib.util.module_from_spec(spec);spec.loader.exec_module(module)
    return module

def parse(content):
    reader=csv.DictReader(io.StringIO(content.decode()),delimiter='\t')
    return reader.fieldnames,list(reader)

def compare_outputs(actual,expected):
    if set(actual)!=set(expected): raise ValueError('output closure')
    for name,value in expected.items():
        if actual[name]!=value: raise ValueError('byte-different rebuild '+name)

def validate_bindings(c,actual,expected):
    c.require(set(actual)==set(expected),'input binding closure')
    for name,content in actual.items():
        c.require(c.sha(content)==expected[name],'current input or Skill hash mutation '+name)

def validate_tables(c,root,matrix,audit,expected_matrix,expected_audit):
    families,operations,active,skills=c.load(root)
    by_family={r['canonical_family']:r for r in families}
    expected_keys={(f,s) for f in by_family for s in skills}
    keys=[(r['canonical_family'],r['existing_skill']) for r in matrix]
    c.require(len(keys)==len(set(keys)),'duplicate pair')
    c.require(set(keys)==expected_keys,'Cartesian closure / missing or extra pair')
    c.require(keys==sorted(keys),'matrix sort')
    audit_keys=[r['canonical_family'] for r in audit]
    c.require(len(audit_keys)==len(set(audit_keys)) and set(audit_keys)==set(by_family),'one audit row per family')
    c.require(audit_keys==sorted(audit_keys),'audit sort')
    allowed={'pass','partial','fail',c.NE}
    eligible={f:[] for f in by_family}
    for row in matrix:
        statuses=[row[g+'_status'] for g in c.GATES]
        failed=False
        for gate,status in zip(c.GATES,statuses):
            c.require(status in allowed,'invalid gate status')
            c.require(not failed or status==c.NE,'gate after first fail must short-circuit')
            c.require(failed or status!=c.NE,'premature short-circuit')
            if status=='fail': failed=True
            evidence=row[gate+'_evidence']
            if status==c.NE:
                c.require(evidence==c.STOP,'short-circuit evidence')
            else:
                evidence=json.loads(evidence)
                c.require(evidence['family_citation']==row['family_evidence'],'stale family evidence')
                c.require(evidence['skill_trigger_citation']==row['skill_trigger_evidence'],'stale Skill evidence')
                c.require(evidence['family_contract']==by_family[row['canonical_family']]['semantic_contract'],'current family contract evidence')
                for citation in [evidence['family_citation'],evidence['skill_trigger_citation']]+evidence['skill_contract_citations']:
                    match=re.fullmatch(r'(.+):(\d+)(?:-(\d+))?',citation)
                    c.require(match is not None,'citation syntax')
                    path,start,end=match.groups();start=int(start);end=int(end or start)
                    c.require(path=='.collective/artifacts/accepted/'+c.CAT or path.startswith('.agents/skills/'+row['existing_skill']+'/'),'stale or cross-Skill contract evidence')
                    lines=(root/path).read_text().splitlines()
                    c.require(1<=start<=end<=len(lines),'citation line bounds')
        decision=row['decision']
        c.require(decision in {'create_new','reuse_existing','extend_existing'},'unknown decision')
        c.require((decision=='reuse_existing')==(statuses==['pass']*5),'reuse iff five passes')
        if decision=='extend_existing':
            c.require('fail' not in statuses and c.NE not in statuses,'extension cannot bypass failed gates')
            c.require(re.fullmatch(r'[a-z][a-z0-9_]+',row['extension_branch']) is not None,'named extension branch')
            c.require(bool(row['unmatched_contract']),'exact unmatched extension contract')
            proof=json.loads(row['extension_proof'])
            c.require(proof.get('backward_compatible') is True and proof.get('unchanged_defaults_regression') and proof.get('scope_evidence'),'extension regression and scope proof')
            c.require(not json.loads(by_family[row['canonical_family']]['author_input_needed']),'extension unresolved branch-affecting author input')
        if decision in {'reuse_existing','extend_existing'}:
            eligible[row['canonical_family']].append(row['existing_skill'])
    for family,candidates in eligible.items():
        c.require(len(candidates)<=1,'multiple eligible candidates: fail, never tie-break')
    matrix_hash=c.sha(c.tsv(c.M_FIELDS,matrix))
    for row in audit:
        f=row['canonical_family'];plausible=sorted(s for family,s in c.ADJ if family==f)
        c.require(json.loads(row['plausible_candidate_skills'])==plausible,'plausible candidate set')
        expected_strongest=c.STRONGEST.get(f,'none')
        c.require(row['strongest_candidate_skill']==expected_strongest,'arbitrary/alphabetical strongest candidate')
        if expected_strongest=='none':
            c.require(row['selected_skill_md_sha256']==row['selected_bundle_sha256']=='','no candidate selected hashes')
        else:
            c.require(row['selected_skill_md_sha256']==skills[expected_strongest]['skill_md_sha256'] and row['selected_bundle_sha256']==skills[expected_strongest]['bundle_sha256'],'selected current Skill hash')
        c.require(row['matrix_sha256']==matrix_hash,'matrix hash propagation')
        c.require(json.loads(row['eligible_candidates'])==eligible[f],'eligible audit candidates')
    # Frozen, explicitly authored semantics rather than accepting a self-consistent lie.
    c.require(matrix==expected_matrix,'current exact matrix contract/hash/evidence mismatch')
    c.require(audit==expected_audit,'current exact audit contract/evidence mismatch')

def negative_tests(c,root,matrix,audit,expected_outputs):
    passed=[]
    def reject(name,mutate):
        m=copy.deepcopy(matrix);a=copy.deepcopy(audit)
        mutate(m,a)
        try: validate_tables(c,root,m,a,matrix,audit)
        except (ValueError,KeyError,TypeError): passed.append(name)
        else: raise AssertionError('negative fixture accepted: '+name)
    plausible=next(i for i,r in enumerate(matrix) if r['plausible']=='yes')
    dynamic=next(i for i,r in enumerate(matrix) if r['canonical_family']=='dynamic-limit-isotope-delta-visualization' and r['plausible']=='yes')
    no_candidate=next(i for i,r in enumerate(audit) if r['strongest_candidate_skill']=='none')
    reject('missing_pair',lambda m,a:m.pop())
    reject('duplicate_pair',lambda m,a:m.append(copy.deepcopy(m[0])))
    reject('matrix_sort',lambda m,a:m.reverse())
    reject('missing_family',lambda m,a:a.pop())
    reject('duplicate_family',lambda m,a:a.append(copy.deepcopy(a[0])))
    reject('stale_input_hash',lambda m,a:m[0].update(catalog_sha256='0'*64))
    reject('current_family_row_hash',lambda m,a:m[0].update(family_row_sha256='0'*64))
    reject('current_skill_bundle_hash',lambda m,a:m[0].update(skill_bundle_sha256='0'*64))
    def stale_evidence(m,a):
        ev=json.loads(m[plausible]['intent_evidence']);ev['family_citation']=ev['family_citation'].replace('v11r3','v8');m[plausible]['intent_evidence']=c.canonical(ev)
    reject('stale_source_evidence',stale_evidence)
    def stale_operation(m,a):
        ops=json.loads(m[0]['active_operations']);ops[0]['source_content_sha256']='0'*64;m[0]['active_operations']=c.canonical(ops)
    reject('stale_active_source_hash',stale_operation)
    def operation_identity(m,a):
        ops=json.loads(m[0]['active_operations']);ops[0]['operation_id']='invented-operation';ops[0]['module']='VIZ';ops[0]['row_sha256']='0'*64;m[0]['active_operations']=c.canonical(ops)
    reject('active_operation_identity_module_row_hash',operation_identity)
    reject('gate_after_fail',lambda m,a:m[0].update(semantic_io_status='pass',semantic_io_evidence=m[0]['intent_evidence']))
    reject('premature_short_circuit',lambda m,a:m[plausible].update(intent_status=c.NE,intent_evidence=c.STOP))
    reject('forced_reuse_with_fail',lambda m,a:m[plausible].update(decision='reuse_existing'))
    def forced_partial(m,a):
        for g in c.GATES:m[plausible][g+'_status']='partial';m[plausible][g+'_evidence']=m[plausible]['intent_evidence']
        m[plausible]['decision']='reuse_existing'
    reject('forced_reuse_with_partial',forced_partial)
    def forced_extension(m,a):
        r=m[dynamic]
        for g in c.GATES:r[g+'_status']='partial';r[g+'_evidence']=r['intent_evidence']
        r.update(decision='extend_existing',extension_branch='dynamic_limits',extension_proof=c.canonical({'backward_compatible':True,'unchanged_defaults_regression':'claimed','scope_evidence':'claimed'}))
    reject('forced_extension_unresolved_branch_fields',forced_extension)
    reject('alphabetical_strongest_no_plausible',lambda m,a:a[no_candidate].update(strongest_candidate_skill=sorted(c.SCOPES)[0]))
    reject('audit_matrix_hash',lambda m,a:a[0].update(matrix_sha256='0'*64))
    reject('selected_hash',lambda m,a:a[0].update(selected_bundle_sha256='0'*64))
    def eligible_tie(m,a):
        indices=[i for i,r in enumerate(m) if r['canonical_family']=='diversity-stratified-outgroup-sampling' and r['plausible']=='yes']
        for i in indices:
            for g in c.GATES:m[i][g+'_status']='pass';m[i][g+'_evidence']=m[i]['intent_evidence']
            m[i]['decision']='reuse_existing'
    reject('multiple_eligible_candidates_tie',eligible_tie)
    def fabricated_passes(m,a):
        for g in c.GATES:m[plausible][g+'_status']='pass';m[plausible][g+'_evidence']=m[plausible]['intent_evidence']
        m[plausible]['decision']='reuse_existing'
    reject('fabricated_all_pass_reuse',fabricated_passes)
    def false_premise(m,a):
        ev=json.loads(m[plausible]['intent_evidence']);ev['reason']='All four responses are mandatory.';m[plausible]['intent_evidence']=c.canonical(ev)
    reject('false_all_four_response_premise',false_premise)
    def false_seasonal(m,a):
        i=next(i for i,r in enumerate(m) if r['canonical_family']=='seasonal-isotope-delta-visualization' and r['plausible']=='yes')
        ev=json.loads(m[i]['intent_evidence']);ev['reason']='Seasonal source is univariate.';m[i]['intent_evidence']=c.canonical(ev)
    reject('false_seasonal_univariate_premise',false_seasonal)
    for name in [c.CAT,c.PROV,c.PACK,c.VERIFY]:
        source={n:(root/'.collective/artifacts/accepted'/n).read_bytes() for n in c.INPUT_HASHES}
        source[name]+=b'\n'
        try:validate_bindings(c,source,c.INPUT_HASHES)
        except ValueError:passed.append('current_input_mutation_'+name)
        else:raise AssertionError('input mutation accepted')
    skill_path=root/'.agents/skills/isotope-statistical-processing/scripts/isotope_statistical_processing.R'
    current_skill_bytes=skill_path.read_bytes()
    try:validate_bindings(c,{'Skill script':current_skill_bytes+b'\n'},{'Skill script':c.sha(current_skill_bytes)})
    except ValueError:passed.append('whole_regular_file_Skill_content_mutation')
    else:raise AssertionError('Skill content mutation accepted')
    mutated=dict(expected_outputs);mutated[c.SUMMARY]+=b'\n'
    try:compare_outputs(mutated,expected_outputs)
    except ValueError:passed.append('byte_different_rebuild_and_summary')
    else:raise AssertionError('byte difference accepted')
    fields,records=parse(expected_outputs[c.MATRIX]);fields[0]='wrong_header'
    try:c.require(fields==c.M_FIELDS,'exact header')
    except ValueError:passed.append('invalid_header')
    else:raise AssertionError('header mutation accepted')
    with tempfile.TemporaryDirectory(prefix='o055-symlink-') as temporary:
        path=Path(temporary);(path/'linked').symlink_to(root/'.agents/skills/isotope-plot-delta/SKILL.md')
        try:c.bundle(path)
        except ValueError:passed.append('skill_symlink')
        else:raise AssertionError('symlink accepted')
    print('PASS O055 negative fixtures: '+str(len(passed))+' full-table/binding/rebuild mutations rejected')
    print('Fixtures: '+', '.join(passed))

def main():
    parser=argparse.ArgumentParser()
    parser.add_argument('--root',type=Path,default=Path.cwd())
    parser.add_argument('--artifact-dir',type=Path)
    args=parser.parse_args();root=args.root.resolve();c=module_at(root)
    accepted=args.artifact_dir or root/'.collective/artifacts/accepted'
    expected=c.render(root)
    actual={name:(accepted/name).read_bytes() for name in expected}
    for name in [CONTRACT_NAME,Path(__file__).name]:
        c.require((accepted/name).read_bytes()==(root/'.collective/artifacts/accepted'/name).read_bytes(),'copied validator/support mismatch')
    c.require(c.sha(actual[c.INVENTORY])==INVENTORY_SHA,'frozen current Skill inventory hash')
    mf,m=parse(actual[c.MATRIX]);af,a=parse(actual[c.AUDIT])
    c.require(mf==c.M_FIELDS and af==c.A_FIELDS,'exact headers')
    em,ea,_=c.rows(root)
    validate_tables(c,root,m,a,em,ea)
    compare_outputs(actual,expected)
    print('PASS O055 current inputs: v11r3 catalog/provenance/packaging/verification; 27 frontmatter and whole-bundle hashes; 37 source content hashes')
    print('PASS O055 closure: 66 families x 27 Skills = 1782 pairs; 90 active operations; 13 plausible pairs; 55 no-candidate families')
    print('PASS O055 ordered decisions: create_new=66 reuse_existing=0 extend_existing=0; no arbitrary strongest or unsupported extension')
    print('PASS O055 exact headers/sort/evidence/hashes/audit/summary/rebuild consistency')
    negative_tests(c,root,m,a,expected)

if __name__=='__main__':main()
