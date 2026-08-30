#!/usr/bin/env python3
"""Validate only O075's bounded amendment; this is not independent acceptance."""
from __future__ import annotations
import argparse
import copy
import importlib.util
import json
from pathlib import Path
import subprocess
import sys
from collections import Counter

sys.dont_write_bytecode=True
ART=Path(__file__).resolve().parent
ROOT=ART.parents[2]

def load_module(name,path):
    spec=importlib.util.spec_from_file_location(name,path);module=importlib.util.module_from_spec(spec);spec.loader.exec_module(module);return module
B=load_module('v12_builder',ART/'build-analysis-family-catalog-v12.py')
S=load_module('semantic_linter',ROOT/'scripts/validate-atomic-analysis-manifest-semantics.py')

def require(value,message):
    if not value:raise ValueError(message)

def validate_tables(outputs,parents):
    expected=B.render_tables(parents)
    require(set(outputs)==set(expected),'v12 output closure')
    for name in expected:require(outputs[name]==expected[name],'unexpected bounded delta or nondeterminism: '+name)
    cat=B.parse(outputs[B.OUTPUT_TABLES[0]]);prov=B.parse(outputs[B.OUTPUT_TABLES[1]]);audit=B.parse(outputs[B.OUTPUT_TABLES[2]]);matrix=B.parse(outputs[B.OUTPUT_TABLES[3]])
    pcat=B.parse(parents['analysis-family-catalog-v11.tsv']);pprov=B.parse(parents['analysis-operation-provenance-v11.tsv']);paudit=B.parse(parents['existing-skill-reuse-audit-v11.tsv']);pmatrix=B.parse(parents['existing-skill-reuse-pair-matrix-v11.tsv'])
    catmap={r['canonical_family']:r for r in cat};pmap={r['canonical_family']:r for r in pcat}
    require(len(cat)==len(catmap)==66 and set(catmap)==set(pmap),'exact 66-family closure')
    require(Counter(r['module_scope'] for r in cat)=={'PREP':31,'STAT':20,'VIZ':13,'PREP/STAT':2},'family module counts')
    require(all(r['action']=='create_new' for r in cat),'family action changed')
    require(len(prov)==len({r['operation_id'] for r in prov})==457,'457 unique provenance rows')
    require(Counter(r['action'] for r in prov)=={'create_new':94,'blocked_unresolved':358,'excluded_nonanalysis':5},'provenance action counts')
    active=[r for r in prov if r['action']=='create_new']
    require(Counter(r['module'] for r in active)=={'PREP':43,'STAT':34,'VIZ':17},'active module counts')
    byid={r['operation_id']:r for r in prov};oldbyid={r['operation_id']:r for r in pprov}
    newids={B.ZERO_PREP,B.WELCH_SAMPLE,B.WELCH_SUMMARY,B.WELCH_RESULT}
    require(set(byid)-set(oldbyid)==newids and not set(oldbyid)-set(byid),'exact new child IDs and no lost parent IDs')
    for oid,row in oldbyid.items():
        if oid not in B.OLD_IDS.values():require(byid[oid]==row,'unrelated parent provenance row changed: '+oid)
    require([r['operation_id'] for r in prov if r['operation_id'] not in newids]==[r['operation_id'] for r in pprov],'parent provenance order changed')
    for family,row in catmap.items():
        require(row['semantic_contract']==pmap[family]['semantic_contract'],'parent scientific intent changed')
        if family not in B.AFFECTED:require(row==pmap[family],'unrelated family row changed')
        members={r['operation_id']:r for r in active if r['canonical_family']==family};variants=json.loads(row['implementation_variants'])
        require(len(members)==int(row['operation_count']) and set(members)==set(variants),'variant closure')
        require(set(row['module_scope'].split('/'))=={p['module'] for p in members.values()},'slash-separated module scope')
        for oid,v in variants.items():
            require(v['module']==members[oid]['module'] and v['stage_summary']==members[oid]['operation_summary'],'variant stage/module mismatch')
            require(v['source_confirmed_parameters']==json.loads(members[oid]['source_confirmed_parameters']),'variant parameter mismatch')
        if 'STAT' in row['module_scope'].split('/'):
            questions=json.loads(row['author_input_needed']);require(row['execution_readiness']=='blocked' and B.CRITICAL<={q['field'] for q in questions if q['value'] is None},'STAT design unblocked or lost')
            for v in variants.values():
                if v['module']=='STAT':require(v['source_confirmed_parameters'].get('required_design')==dict.fromkeys(sorted(B.CRITICAL)),'STAT source design unresolved values changed')
    params=json.loads(byid[B.OLD_IDS[B.POISSON]]['source_confirmed_parameters'])
    require(params.get('link') is None and params['link_argument_specified'] is False,'unconfirmed Poisson default resurrected')
    require([int(byid[B.OLD_IDS[B.ZERO]][k]) for k in ['line_start','line_end']]==[163,166],'zero diagnostic bounds')
    require([int(byid[B.OLD_IDS[B.WELCH]][k]) for k in ['line_start','line_end']]==[57,60],'Welch test bounds')
    amendment=json.loads(outputs['analysis-family-amendment-v12.json'])
    for family in [B.ZERO,B.WELCH]:
        old=oldbyid[B.OLD_IDS[family]];parentlines=set(range(int(old['line_start']),int(old['line_end'])+1))
        children=[r for r in active if r['canonical_family']==family]
        lines=[]
        for row in children:
            require((row['repo_root'],row['relative_path'],row['content_sha256'])==(old['repo_root'],old['relative_path'],old['content_sha256']),'split source binding changed')
            require('parent_operation_id='+old['operation_id'] in row['evidence_note'],'missing parent lineage')
            lines.extend(range(int(row['line_start']),int(row['line_end'])+1))
        exclusions=set(amendment['source_coverage_exclusions'][family]['outside_child_bounds'])
        require(len(lines)==len(set(lines)) and set(lines).isdisjoint(exclusions) and set(lines)|exclusions==parentlines,'source block union, overlap or loss')
    require(len(audit)==66 and Counter(r['decision'] for r in audit)=={'create_new':66},'reuse decision closure')
    inventory=json.loads(parents['existing-skill-reuse-current-inventory-v11.json'])
    require(len(inventory['skills'])==27,'baseline27')
    require(len(matrix)==1782 and {(r['canonical_family'],r['existing_skill']) for r in matrix}=={(f,s) for f in catmap for s in inventory['skills']},'1782 unique family/skill pairs')
    require(sum(r['plausible']=='yes' for r in matrix)==13,'plausible pair closure changed')
    require(all(r['eligible_candidates']=='[]' for r in audit),'unexpected eligible reuse candidate')
    hashfields={'catalog_sha256','provenance_sha256','verification_sha256','family_row_sha256','matrix_sha256'}
    for old,new in zip(paudit,audit):
        if old['canonical_family'] not in B.AFFECTED:require({k:v for k,v in old.items() if k not in hashfields}=={k:v for k,v in new.items() if k not in hashfields},'one of63 inherited audit decisions changed')
    for old,new in zip(pmatrix,matrix):
        if old['canonical_family'] not in B.AFFECTED:require({k:v for k,v in old.items() if k not in hashfields}=={k:v for k,v in new.items() if k not in hashfields},'one of63 inherited family gate-evidence rows changed')
    return cat,prov

def validate_source_bindings(prov,source_root):
    cache={}
    for row in prov:
        relative=Path(row['repo_root'])/row['relative_path'];require(not relative.is_absolute() and '..' not in relative.parts,'nonportable source path')
        if relative not in cache:
            data=(source_root/relative).read_bytes();cache[relative]=(B.sha(data),len(data.decode().splitlines()))
        digest,count=cache[relative];require(digest==row['content_sha256'],'source content hash mismatch: '+str(relative));require(1<=int(row['line_start'])<=int(row['line_end'])<=count,'source bounds invalid')
    require(len(cache)==177,'177 distinct source bindings')
    return len(cache)

def baseline_skills(parents):
    inventory=json.loads(parents['existing-skill-reuse-current-inventory-v11.json']);count=0
    for name,skill in inventory['skills'].items():
        root=ROOT/'.agents/skills'/name;actual=sorted(p.relative_to(root).as_posix() for p in root.rglob('*') if p.is_file());recorded=sorted(f['path'] for f in skill['files'])
        require(actual==recorded,'baseline skill file set changed: '+name)
        digest_data=b''
        for entry in sorted(skill['files'],key=lambda x:x['path']):
            path=root/entry['path'];require(not path.is_symlink(),'symlink in baseline skill');digest=B.sha(path.read_bytes());require(digest==entry['sha256'],'baseline skill content changed: '+str(path));count+=1
            digest_data+=entry['path'].encode()+b'\0'+bytes.fromhex(digest)+b'\n'
        require(B.sha(digest_data)==skill['bundle_sha256'],'baseline bundle mismatch')
    require(count==152,'152 baseline files');return count

def validate_manifests(prov,check_unaffected=False):
    baseline=json.loads((ART/'atomic-analysis-v12-authoring-baseline.json').read_text());roster=json.loads((ART/'atomic-analysis-review-statistics.json').read_text())
    current={};expected={};diagnostics=S.Diagnostics()
    for family in sorted(B.AFFECTED):
        path=B.MROOT/(family+'.json');m=json.loads(path.read_text());current[family]=m
        require(B.correct_manifest(m,prov)==m,'manifest correction is not idempotent or a bounded semantic requirement changed')
        preserved=baseline['preserved_affected_fields'][family]
        allowed_bindings=[preserved['bindings']]
        verification=ART/'analysis-family-catalog-v12-verification.md'
        if verification.is_file():
            allowed_bindings.append({'catalog_sha256':B.sha((ART/B.OUTPUT_TABLES[0]).read_bytes()),'operation_provenance_sha256':B.sha((ART/B.OUTPUT_TABLES[1]).read_bytes()),'packaging_contract_sha256':B.PARENT_HASHES['skill-packaging-contract.md'],'verification_sha256':B.sha(verification.read_bytes())})
        require(m['bindings'] in allowed_bindings,'manifest binding is neither the preserved parent nor the independently accepted v12 binding')
        for key,value in preserved.items():
            if key=='bindings':continue  # Independent acceptance later rebinds all66; authoring does not.
            actual=m['provenance']['family_decisions'] if key=='family_decisions' else [{k:v for k,v in s.items() if k!='evidence'} for s in m['provenance']['sources']] if key=='source_locators' else m[key]
            require(actual==value,'unrelated affected-manifest identity/provenance field changed: '+family+'/'+key)
        expected[family]=[p for p in prov if p['canonical_family']==family and p['action']=='create_new']
        S.validate_manifest(path,B.MROOT,family,expected[family],{p['operation_id'] for p in prov if p['action']!='create_new'},m['bindings'],diagnostics)
        # Generator check renders only a temporary contract package; it never runs source analysis.
        result=subprocess.run([sys.executable,'-B',str(ROOT/'scripts/generate-atomic-analysis-skill.py'),'--manifest',str(path),'--check-manifest'],capture_output=True,text=True)
        require(result.returncode==0,'generator check failed: '+result.stdout+result.stderr)
        if family in {B.ZERO,B.WELCH}:
            prep=m['modules']['preprocessing'];stat=m['modules']['statistics']
            for key,shape in prep['output_contract'].items():require(stat['input_contract'].get(key)==shape,'mixed contract role/key mismatch')
        if family==B.POISSON:
            stat=m['modules']['statistics'];require(stat['design_parameters']['link'] is None and 'link' not in stat['steps'][0]['parameters'],'Poisson default in manifest')
    selected={'schema_version':roster['schema_version'],'families':[e for e in roster['families'] if e['family'] in B.AFFECTED]}
    S.validate_roster(ART/'atomic-analysis-review-statistics.json',selected,expected,current,diagnostics)
    for entry in roster['families']:
        if entry['family'] not in B.AFFECTED:require(B.rowhash(entry)==baseline['unaffected_statistics_roster_sha256'][entry['family']],'unrelated statistics roster entry changed')
    if check_unaffected:
        for name,digest in baseline['parent_manifest_semantic_sha256'].items():
            if name not in B.AFFECTED:require(B.semantic_digest(json.loads((B.MROOT/(name+'.json')).read_text()))==digest,'unrelated manifest changed since O075 snapshot: '+name)
    diagnostics.emit();require(not diagnostics.items,'semantic shard diagnostics')
    counts={f:{'steps':{k:len(v['steps']) for k,v in m['modules'].items()},'questions':sum(len(v['author_input_needed']) for v in m['modules'].values())} for f,m in current.items()}
    return counts

def negative_manifest_tests(prov):
    rejected=0
    for family in sorted(B.AFFECTED):
        m=json.loads((B.MROOT/(family+'.json')).read_text());bad=copy.deepcopy(m)
        bad['modules']['statistics']['author_input_needed']=[q for q in bad['modules']['statistics']['author_input_needed'] if q['path']!='design_parameters.experimental_unit']
        diagnostics=S.Diagnostics();S.validate_module_semantics(family,bad,diagnostics);require(bool(diagnostics.items),'missing experimental-unit author link accepted');rejected+=1
    for family in [B.ZERO,B.WELCH]:
        m=json.loads((B.MROOT/(family+'.json')).read_text());m['modules']['statistics']['input_contract']['analysis_ready_data']['unique_key']=['wrong_key']
        diagnostics=S.Diagnostics();S.validate_module_semantics(family,m,diagnostics);require(any(rule=='module-handoff' for _,rule,_ in diagnostics.items),'mixed key mismatch accepted');rejected+=1
    return rejected

def negative_tests(outputs,parents):
    cases=[]
    def reject(name,changed):
        try:validate_tables(changed,parents)
        except (ValueError,KeyError,TypeError):cases.append(name)
        else:raise AssertionError('Negative accepted: '+name)
    for name in outputs:
        modified=dict(outputs);modified[name]+=b'\n';reject('unexpected bytes '+name,modified)
    def mutate_table(name,label,fn):
        changed=dict(outputs);rows=B.parse(changed[name]);fn(rows);changed[name]=B.encode(rows);reject(label,changed)
    mutate_table(B.OUTPUT_TABLES[0],'lost family',lambda rows:rows.pop())
    mutate_table(B.OUTPUT_TABLES[0],'unrelated family change',lambda rows:next(r for r in rows if r['canonical_family'] not in B.AFFECTED).update(semantic_contract='changed'))
    mutate_table(B.OUTPUT_TABLES[0],'unblocked design',lambda rows:next(r for r in rows if r['canonical_family']==B.ZERO).update(execution_readiness='ready'))
    mutate_table(B.OUTPUT_TABLES[1],'lost split operation',lambda rows:rows.remove(next(r for r in rows if r['operation_id']==B.ZERO_PREP)))
    mutate_table(B.OUTPUT_TABLES[1],'PREP reclassified as STAT',lambda rows:next(r for r in rows if r['operation_id']==B.WELCH_SAMPLE).update(module='STAT'))
    mutate_table(B.OUTPUT_TABLES[1],'widened source bounds',lambda rows:next(r for r in rows if r['operation_id']==B.OLD_IDS[B.ZERO]).update(line_start='162'))
    def resurrect(rows):
        row=next(r for r in rows if r['operation_id']==B.OLD_IDS[B.POISSON]);p=json.loads(row['source_confirmed_parameters']);p['link']='log';row['source_confirmed_parameters']=B.canonical(p)
    mutate_table(B.OUTPUT_TABLES[1],'Poisson default resurrected',resurrect)
    mutate_table(B.OUTPUT_TABLES[2],'changed inherited reuse decision',lambda rows:next(r for r in rows if r['canonical_family'] not in B.AFFECTED).update(decision='reuse_existing'))
    mutate_table(B.OUTPUT_TABLES[3],'lost baseline pair',lambda rows:rows.pop())
    return len(cases)

def main():
    parser=argparse.ArgumentParser();parser.add_argument('--check-current-baseline',action='store_true');parser.add_argument('--check-unaffected-manifests',action='store_true');args=parser.parse_args()
    parents=B.load_parents();expected=B.render_tables(parents);outputs={name:(ART/name).read_bytes() for name in expected}
    require(B.render_tables(parents)==expected,'repeat render not deterministic')
    cat,prov=validate_tables(outputs,parents);sources=validate_source_bindings(prov,ROOT.parent);counts=validate_manifests(prov,args.check_unaffected_manifests);negatives=negative_tests(outputs,parents)+negative_manifest_tests(prov)
    baseline_count=baseline_skills(parents) if args.check_current_baseline else 'not_requested'
    print(json.dumps({'status':'PASS_pending_independent_acceptance','families':66,'family_modules':dict(Counter(r['module_scope'] for r in cat)),'provenance_rows':457,'active_operations':94,'active_modules':dict(Counter(r['module'] for r in prov if r['action']=='create_new')),'source_files':sources,'reuse_pairs':1782,'reassessed_families':3,'inherited_family_decisions':63,'negative_mutations_rejected':negatives,'baseline_skill_files_checked':baseline_count,'corrected_manifest_results':counts},indent=2))

if __name__=='__main__':main()
