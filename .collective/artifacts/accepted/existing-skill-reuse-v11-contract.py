"""O055 current-contract evidence and deterministic serialization (no source execution)."""
from pathlib import Path
import csv
import hashlib
import io
import json
import re

CAT = 'analysis-family-catalog-v11r3-candidate.tsv'
PROV = 'analysis-operation-provenance-v11r3-candidate.tsv'
PACK = 'skill-packaging-contract.md'
VERIFY = 'analysis-family-catalog-v11r3-candidate-verification.md'
INPUT_HASHES = {
    CAT: '05806e37fb61f6af0507972b8e704c0df727e1a60abf870185b20db6cc40e561',
    PROV: '32b590813daf5dd9241335d46a49cdff5ace7b5351a36e44b40482eeae471d1d',
    PACK: '7327616555b9b02229a4c117b2703502d9cd9463f691dd182a354e692f4c72d2',
    VERIFY: '61ddb7d4f0b70b44fd09c72fa2dce997a9866e77baa1e7a9a991f1c253b93c12',
}
MATRIX = 'existing-skill-reuse-pair-matrix-v11.tsv'
AUDIT = 'existing-skill-reuse-audit-v11-candidate.tsv'
SUMMARY = 'existing-skill-reuse-summary-v11-candidate.md'
INVENTORY = 'existing-skill-reuse-current-inventory-v11.json'
GATES = ('intent', 'semantic_io', 'canonical_operations', 'invariant_scope', 'parameter_branch')
NE = 'not_evaluated_after_prior_fail'

# Exhaustive current-Skill scope adjudication, manually read from the current triggers.
# This is not a keyword classifier. Any inventory change stops for new human review.
SCOPES = {
    'annals-of-botany-submission-check': 'journal-specific manuscript submission compliance, not an atomic analysis',
    'bmc-plant-biology-submission-check': 'journal-specific manuscript submission compliance, not an atomic analysis',
    'cognitive-rhythm-writing': 'prose rhythm and cognitive pacing, not data transformation or inference',
    'collective-orchestrator': 'operation orchestration and evidence state, not a scientific analysis operation',
    'consolidate-csv-outputs': 'consolidating homogeneous existing output tables and modifying their producers while preserving values; not source data preparation or a scientific transform',
    'create-docx-redline-diff': 'Word OOXML comparison and tracked-change construction',
    'create-sciname-phylogeny': 'publication tree drawing with scientific tip labels and support filtering; not sequence/reference preparation, taxon-table normalization, or community ordination',
    'edit-xlsx-preserving-format': 'targeted existing Excel workbook editing with format preservation',
    'isotope-data-processing': 'isotope calibration input normalization, explicit autotroph/peloton references, enrichment calculation and descriptive groups; not inference, audits, seasonal plotting or unrelated preparation',
    'isotope-plot-delta': 'prepared single-project bivariate delta isotope scatter with fixed Figure-7 geometry',
    'isotope-plot-epsilon': 'prepared single-project bivariate epsilon isotope scatter with fixed reference-box and zero-line grammar',
    'isotope-statistical-processing': 'design-selected isotope model fitting plus diagnostic, EMM, Tukey and CLD results',
    'japanese-tech-writing': 'Japanese technical prose editing and rhetorical structure',
    'journal-submission-shared': 'internal manuscript-audit and CSV-to-workbook support for journal checks, not general CSV analysis',
    'manage-academic-agent-instructions': 'instruction and Skill distribution installation/rollback',
    'mycoheterotrophy-manuscript-writer': 'scholarly prose drafting in plant-fungal and isotope ecology, not execution of the analyses discussed',
    'mycorrhiza-submission-check': 'journal-specific manuscript submission compliance, not an atomic analysis',
    'naturalize-japanese-prose': 'Japanese prose naturalization while preserving meaning',
    'new-phytologist-submission-check': 'journal-specific manuscript submission compliance, not an atomic analysis',
    'optimize-map-labels': 'visual optimization of existing map point-label coordinates using a supplied map image/PDF; not occurrence-coordinate creation, scalar map rendering, generic repel labels or NMDS labels',
    'organize-project-artifacts': 'organizing/removing redundant project deliverables, not scientific transformation of input data',
    'paper-summary': 'critical paper summarization, not scientific data analysis',
    'rdna-phylogeny': 'rDNA alignment/trimming/tree-inference workflow choice; not supplied reference normalization, diversity sampling, name normalization or community analyses',
    'select-phylogeny-sequences': 'evidence-tiered ingroup/outgroup sequence selection and documented reference records',
    'unite-taxon-phylogeny': 'end-to-end local-UNITE fungal ITS screening, named-reference curation, inference and tree visualization',
    'word-tracked-editor': 'Word tracked edits with protected citation fields',
    'write-audit-academic-manuscript': 'manuscript drafting, traceability and methodological critique; not a callable atomic scientific analysis',
}

STAT = '.agents/skills/isotope-statistical-processing/scripts/isotope_statistical_processing.R'
DELTA = '.agents/skills/isotope-plot-delta/SKILL.md'
EPS = '.agents/skills/isotope-plot-epsilon/SKILL.md'
SELECT = '.agents/skills/select-phylogeny-sequences/SKILL.md'
UNITE = '.agents/skills/unite-taxon-phylogeny/SKILL.md'

def adjudication(statuses, reasons, citations, unmatched, extension_limit):
    assert len(statuses) == len(reasons) == 5
    return dict(statuses=statuses, reasons=reasons, citations=citations,
                unmatched_contract=unmatched, extension_limit=extension_limit)

P = 'pass'
Q = 'partial'
F = 'fail'
STOP = 'Not evaluated: an earlier gate failed.'
ADJ = {}
ADJ[('amino-acid-isotope-direct-category-model-analysis', 'isotope-statistical-processing')] = adjudication(
    [Q,Q,F,NE,NE],
    ['Both concern isotope-group inference, but the candidate requests only one-response fitting.',
     'A response subset is supported, but candidate response semantics/design are unresolved; fit-only output differs from the full result bundle.',
     'Candidate explicitly excludes contrast/effect-size helpers; after a successful fit the current runner attempts diagnostics, EMM, Tukey and CLD. Its independent_lm branch is not a fit-only public contract.', STOP,STOP],
    [STAT+':131-155',STAT+':279-334',STAT+':337-354',STAT+':412-469'],
    'One-response fit-only callable contract with confirmed response role and independent design.',
    'A fit-only branch and response mapping would need new API/output semantics; unresolved response_role and experimental design prevent a proven narrow extension.')
ADJ[('diversity-stratified-outgroup-sampling','select-phylogeny-sequences')] = adjudication(
    [P,Q,F,NE,NE],
    ['Selecting phylogenetic reference/outgroup sequences is a direct intent overlap.',
     'Both consume candidate records and return a selected set; source stratum, key, duplicate and eligibility policies are not yet specified.',
     'Evidence-tier triage and balanced reference guidance do not implement the candidate diversity-stratified eligibility and per-stratum sampling operation.',STOP,STOP],
    [SELECT+':16-19',SELECT+':21-40','.agents/skills/select-phylogeny-sequences/scripts/score_candidates.py:31-166'],
    'Configurable diversity-preserving per-stratum selection over supplied eligible records.',
    'Named diversity_stratified_sampling would require resolved length/stratum limits and duplicate/order policies plus unchanged-default regression proof; none is established.')
ADJ[('diversity-stratified-outgroup-sampling','unite-taxon-phylogeny')] = adjudication(
    [Q,Q,F,NE,NE],
    ['Outgroup curation overlaps, but the Skill is an end-to-end fungal ITS identification workflow.',
     'Candidate consumes supplied reference records; Skill starts with query FASTA, taxon, local release and trusted sources and returns a tree workflow.',
     'Exactly two named outgroups plus ecology/literature selection is not diversity-stratified configurable sampling.',STOP,STOP],
    [UNITE+':10-24',UNITE+':54-78'],
    'Diversity-stratified sampling independent of ITS identification and exactly-two named outgroup assumptions.',
    'Changing cardinality/strata and detaching a sampler changes mandatory scope; source limits and policies remain unresolved.')
for family, skill, citation, role in [
    ('dynamic-limit-isotope-delta-visualization','isotope-plot-delta',DELTA,'delta'),
    ('dynamic-limit-isotope-epsilon-visualization','isotope-plot-epsilon',EPS,'epsilon')]:
    ADJ[(family,skill)] = adjudication([P,Q,Q,F,NE],
        ['Both render bivariate '+role+' isotope scatter with uncertainty and labels.',
         'Prepared summary/point/label roles overlap, but candidate axis, grouping/reference, uncertainty and label role mappings remain unresolved.',
         'Scatter layers and singleton concepts overlap; exact uncertainty helper and data-derived limit behavior are not proven equivalent.',
         'Current Skill requires fixed plot-spec axes and reports unresolved overlap rather than changing specification; candidate explicitly requires dynamic limits with an unresolved fixed-vs-dynamic branch.',STOP],
        [citation+':3-16',citation+':27-33'],
        'Data-derived limits, exact uncertainty/label helper contract and source-compatible dynamic plot grammar.',
        'A dynamic_limits branch is only a proposal: data_derived_limit_rule, fixed_vs_dynamic_branch and other branch-affecting inputs are unresolved; no unchanged-default regression proof exists.')
ADJ[('factorial-cell-tukey-contrast-analysis','isotope-statistical-processing')] = adjudication(
    [Q,Q,F,NE,NE],
    ['Tukey isotope-group inference overlaps, but this candidate is a supplied-model contrast stage.',
     'A supplied factorial/cell model is not the public data/design/label-level interface; internal EMM helper supports only a fixed label grid.',
     'Current runner rejects interactions/covariates and uses specs ~label with equal weights; factorial all-cell comparison semantics and a contrast-only path are not represented.',STOP,STOP],
    [STAT+':91-96',STAT+':279-299',STAT+':337-354'],
    'Supplied factorial/cell-label models with explicit all-cell comparison family and contrast-only outputs.',
    'New supplied-model/factorial branch changes model and EMM semantics; comparison_family and design questions remain unresolved.')
ADJ[('multiresponse-isotope-mixed-model-analysis','isotope-statistical-processing')] = adjudication(
    [P,Q,Q,F,NE],
    ['Both fit and evaluate isotope mixed models with diagnostics and contrasts.',
     'Nonempty response subsets are accepted; candidate per-response tables/aligned bundles and unresolved response/cluster roles have not been mapped to the single data frame and label/plot roles.',
     'Gaussian random-intercept fitting, DHARMa and Tukey overlap, but response-specific grids and diagnostic/contrast contracts are not proven identical to fixed label EMM plus CLD outputs.',
     'Skill requires declared design, finite mapped responses, single-project scope and branch/plot-role agreement; current family leaves response roles, cluster semantics and marginal-mean grid unresolved, so containment cannot be demonstrated.',STOP],
    [STAT+':42-97',STAT+':131-155',STAT+':279-334',STAT+':337-381'],
    'Per-response prepared-table and aligned diagnostic bundle interface, confirmed response/cluster roles and marginal-mean grid.',
    'An aligned_response_bundle adapter cannot yet be proven backward-compatible because response_roles, cluster_semantics, marginal_mean_grid and design are unresolved.')
ADJ[('multiresponse-isotope-tukey-contrast-analysis','isotope-statistical-processing')] = adjudication(
    [Q,Q,F,NE,NE],
    ['Isotope Tukey inference overlaps, but candidate explicitly begins with fitted models.',
     'Current public API consumes data/design and its internal EMM helper accepts one model, not the declared multi-model contrast aggregation contract.',
     'Candidate extracts/combines multcomp::glht Tukey summaries from supplied models; current runner refits and emits label EMM, pairwise results and CLD. Equivalence of comparison family and outputs is unproven.',STOP,STOP],
    [STAT+':279-334',STAT+':337-354',STAT+':412-469'],
    'Supplied fitted-model-set input and glht-compatible combined Tukey summary output.',
    'A supplied_models_tukey branch requires explicit comparison family and model compatibility plus unchanged-default tests; unresolved design prevents extension approval.')
ADJ[('phylogeny-reference-record-preparation','select-phylogeny-sequences')] = adjudication(
    [P,Q,F,NE,NE],
    ['Both prepare/verify phylogenetic reference records before inference.',
     'Metadata records overlap, but candidate requires normalized sequence records with marker/inclusion/clustering/authority decisions, not only reliability-tier table output.',
     'Tier scoring and caveat flags do not implement the candidate source-bound record normalization and sequence metadata construction.',STOP,STOP],
    [SELECT+':16-19',SELECT+':29-45','.agents/skills/select-phylogeny-sequences/scripts/score_candidates.py:31-166'],
    'Supplied-reference normalization with explicit marker boundaries, clustering and metadata authority.',
    'A normalize_supplied_references branch remains unproven while marker/inclusion/clustering/authority and key/duplicate policies are unresolved.')
ADJ[('phylogeny-reference-record-preparation','unite-taxon-phylogeny')] = adjudication(
    [Q,Q,F,NE,NE],
    ['Reference curation overlaps only as one stage of the end-to-end ITS workflow.',
     'Candidate supplied records do not establish the required query/taxon/UNITE/trusted-source inputs or tree outputs.',
     'Screening, literature/ecology curation and tree inference do not equal the standalone supplied-record normalization stage.',STOP,STOP],
    [UNITE+':10-24',UNITE+':35-42',UNITE+':54-87'],
    'Standalone supplied-reference and metadata normalization without query screening/inference.',
    'Extracting a new standalone preparation API would change invocation scope and remains blocked on source marker/clustering/authority questions.')
for family,skill,citation,role in [
    ('seasonal-isotope-delta-visualization','isotope-plot-delta',DELTA,'delta'),
    ('seasonal-isotope-epsilon-visualization','isotope-plot-epsilon',EPS,'epsilon')]:
    ADJ[(family,skill)] = adjudication([P,Q,Q,F,NE],
        ['Both render bivariate carbon-versus-nitrogen '+role+' isotope scatter; season is a view selector, not a univariate geometry.',
         'Response/uncertainty/group/label roles overlap but selected season, uncertainty summary and label positions are unresolved.',
         'Source-bound seasonal view uses uncertainty/mean/annotation layers; equivalence to prepared fixed-spec layer grammar is not established.',
         'Current Skill requires exact fixed axes/theme/nudges'+(' plus reference boxes, filtered labels and last-layer zero lines' if role=='epsilon' else '')+'; candidate seasonal scale/annotation/uncertainty policy is unresolved, so existing invariants cannot yet be shown to contain it.',STOP],
        [citation+':3-16',citation+':27-33'],
        'Selected-season prepared view with confirmed uncertainty, scale/order and annotation contracts.',
        'A seasonal_view branch is not proven narrow: selected_season, uncertainty_summary, label_positions and annotation_or_scale_policy remain unresolved. Renaming/filtering alone cannot prove identical rendering.')
ADJ[('two-group-welch-audit','isotope-statistical-processing')] = adjudication(
    [Q,Q,F,NE,NE],
    ['Both concern group inference on isotope observations, but Welch mean-difference auditing is not the model-runner intent.',
     'Numeric group observations overlap; Welch CI/test summaries differ from model diagnostic/EMM/CLD bundles.',
     'Independent lm and label EMM Tukey comparisons do not implement unequal-variance Welch standard error and degrees-of-freedom inference.',STOP,STOP],
    [STAT+':131-155',STAT+':279-334',STAT+':337-354'],
    'Two-group Welch mean difference, unequal-variance standard error, degrees of freedom and confidence interval.',
    'A welch_audit branch changes inferential method and output contract; intended comparison/design remain unresolved and no regression proof is available.')

STRONGEST = {f:s for f,s in ADJ if s != 'unite-taxon-phylogeny'}
PREFERENCE = {
    'diversity-stratified-outgroup-sampling': 'select-phylogeny-sequences directly selects documented reference/outgroup records and is closer than the mandatory end-to-end ITS workflow and exactly-two named outgroups in unite-taxon-phylogeny; neither is eligible.',
    'phylogeny-reference-record-preparation': 'select-phylogeny-sequences directly prepares/verifies reference metadata before inference; unite-taxon-phylogeny requires additional screening and tree-inference intent. Preference is semantic, not a reuse decision; neither is eligible.',
}

def sha(data):
    return hashlib.sha256(data).hexdigest()

def canonical(value):
    return json.dumps(value,ensure_ascii=False,sort_keys=True,separators=(',',':'))

def row_hash(row):
    return sha(canonical(row).encode())

def read_tsv(path):
    with path.open(newline='',encoding='utf-8') as handle:
        reader=csv.DictReader(handle,delimiter='\t')
        return reader.fieldnames,list(reader)

def tsv(fields,rows):
    stream=io.StringIO(newline='')
    writer=csv.DictWriter(stream,fieldnames=fields,delimiter='\t',lineterminator='\n')
    writer.writeheader();writer.writerows(rows)
    return stream.getvalue().encode()

def require(condition,message):
    if not condition: raise ValueError(message)

def bundle(path):
    require(not path.is_symlink(),'symlink Skill root')
    digest=hashlib.sha256();files=[]
    for child in sorted(path.rglob('*'),key=lambda p:p.relative_to(path).as_posix()):
        require(not child.is_symlink(),'symlink in Skill bundle')
        if child.is_dir(): continue
        require(child.is_file(),'nonregular Skill entry')
        rel=child.relative_to(path).as_posix();h=sha(child.read_bytes())
        digest.update(rel.encode()+b'\0'+bytes.fromhex(h)+b'\n')
        files.append({'path':rel,'sha256':h})
    return digest.hexdigest(),files

def load(root):
    root=root.resolve()
    accepted=root/'.collective/artifacts/accepted'
    for name,expected in INPUT_HASHES.items():
        require(sha((accepted/name).read_bytes())==expected,'current input hash '+name)
    _,families=read_tsv(accepted/CAT);_,operations=read_tsv(accepted/PROV)
    active=[r for r in operations if r['action']=='create_new']
    require((len(families),len(operations),len(active))==(66,453,90),'current ledger counts')
    checked={}
    for operation in active:
        relative=Path(operation['repo_root'])/operation['relative_path']
        require(not relative.is_absolute() and '..' not in relative.parts,'nonportable source path')
        if relative not in checked:
            checked[relative]=sha((root.parent/relative).read_bytes())
        require(checked[relative]==operation['content_sha256'],'current source content hash '+str(relative))
    skills={}
    for path in sorted((root/'.agents/skills').iterdir()):
        require(not path.is_symlink(),'symlink Skill entry')
        if not path.is_dir() or not (path/'SKILL.md').is_file(): continue
        lines=(path/'SKILL.md').read_text().splitlines()
        require(lines[0]=='---' and '---' in lines[1:],'frontmatter delimiters')
        end=lines[1:].index('---')+1
        front=dict(line.split(':',1) for line in lines[1:end] if ':' in line)
        require(front.get('name','').strip()==path.name,'frontmatter name/path mismatch')
        trigger_line=next(i for i,line in enumerate(lines,1) if line.startswith('description:'))
        bh,files=bundle(path)
        skills[path.name]={'skill_md_sha256':sha((path/'SKILL.md').read_bytes()),'bundle_sha256':bh,'files':files,'trigger':front['description'].strip(),'citation':f'.agents/skills/{path.name}/SKILL.md:{trigger_line}'}
    require(set(skills)==set(SCOPES),'Skill inventory changed: new semantic review required')
    require(len(skills)==27,'expected reviewed current inventory')
    require(len(ADJ)==13 and len(STRONGEST)==11,'explicit adjudication closure')
    return families,operations,active,skills

M_FIELDS=['canonical_family','existing_skill','plausible','catalog_sha256','provenance_sha256','packaging_sha256','verification_sha256','family_row_sha256','module_scope','active_operations','skill_md_sha256','skill_bundle_sha256','family_evidence','skill_trigger_evidence','skill_trigger','skill_scope','decision','unmatched_contract','extension_branch','extension_proof','extension_limit']
for g in GATES: M_FIELDS += [g+'_status',g+'_evidence']
A_FIELDS=['canonical_family','decision','plausible_candidate_skills','strongest_candidate_skill','strongest_reason','selected_skill_md_sha256','selected_bundle_sha256','eligible_candidates','matrix_sha256','family_row_sha256','catalog_sha256','provenance_sha256','packaging_sha256','verification_sha256','unresolved_author_input','conclusion']

def rows(root):
    families,operations,active,skills=load(root)
    line_by_op={r['operation_id']:i for i,r in enumerate(operations,2)}
    result=[]
    for line,family in enumerate(families,2):
        name=family['canonical_family']
        ops=sorted([r for r in active if r['canonical_family']==name],key=lambda r:r['operation_id'])
        require(len(ops)==int(family['operation_count']),'active operation membership/count')
        require(set(json.loads(family['implementation_variants']))=={r['operation_id'] for r in ops},'catalog/provenance operation closure')
        operation_evidence=[{'operation_id':r['operation_id'],'module':r['module'],'row_sha256':row_hash(r),'citation':f'.collective/artifacts/accepted/{PROV}:{line_by_op[r["operation_id"]]}','source_locator':f'{r["repo_root"]}/{r["relative_path"]}:{r["line_start"]}-{r["line_end"]}','source_content_sha256':r['content_sha256']} for r in ops]
        fc=f'.collective/artifacts/accepted/{CAT}:{line}'
        for skill,info in skills.items():
            explicit=ADJ.get((name,skill))
            row={'canonical_family':name,'existing_skill':skill,'plausible':'yes' if explicit else 'no','catalog_sha256':INPUT_HASHES[CAT],'provenance_sha256':INPUT_HASHES[PROV],'packaging_sha256':INPUT_HASHES[PACK],'verification_sha256':INPUT_HASHES[VERIFY],'family_row_sha256':row_hash(family),'module_scope':family['module_scope'],'active_operations':canonical(operation_evidence),'skill_md_sha256':info['skill_md_sha256'],'skill_bundle_sha256':info['bundle_sha256'],'family_evidence':fc,'skill_trigger_evidence':info['citation'],'skill_trigger':info['trigger'],'skill_scope':SCOPES[skill],'decision':'create_new','unmatched_contract':explicit['unmatched_contract'] if explicit else family['semantic_contract'],'extension_branch':'','extension_proof':'','extension_limit':explicit['extension_limit'] if explicit else 'No matching callable intent; extension would introduce a distinct scientific operation.'}
            for index,gate in enumerate(GATES):
                status=explicit['statuses'][index] if explicit else (F if index==0 else NE)
                row[gate+'_status']=status
                if status==NE:
                    row[gate+'_evidence']=STOP
                elif explicit:
                    row[gate+'_evidence']=canonical({'reason':explicit['reasons'][index],'family_contract':family['semantic_contract'],'family_citation':fc,'skill_trigger_citation':info['citation'],'skill_contract_citations':explicit['citations']})
                else:
                    row[gate+'_evidence']=canonical({'reason':'Explicit scope adjudication: candidate intent is '+family['semantic_contract']+' Existing callable intent is '+SCOPES[skill]+'. These are distinct requests; shared subject matter, data words or helper functions alone do not establish intent equivalence.','family_contract':family['semantic_contract'],'family_citation':fc,'skill_trigger_citation':info['citation'],'skill_contract_citations':[info['citation']]})
            result.append(row)
    result.sort(key=lambda r:(r['canonical_family'],r['existing_skill']))
    matrix=tsv(M_FIELDS,result);matrix_hash=sha(matrix)
    audit=[]
    for f in sorted(families,key=lambda r:r['canonical_family']):
        n=f['canonical_family'];candidates=sorted(s for x,s in ADJ if x==n);best=STRONGEST.get(n,'none')
        audit.append({'canonical_family':n,'decision':'create_new','plausible_candidate_skills':canonical(candidates),'strongest_candidate_skill':best,'strongest_reason':PREFERENCE.get(n,'Only explicitly plausible current Skill; closest intent, but failed ordered contract gate.' if candidates else 'No current Skill has a plausible matching callable intent after the complete scope comparison.'),'selected_skill_md_sha256':skills[best]['skill_md_sha256'] if best!='none' else '','selected_bundle_sha256':skills[best]['bundle_sha256'] if best!='none' else '','eligible_candidates':'[]','matrix_sha256':matrix_hash,'family_row_sha256':row_hash(f),'catalog_sha256':INPUT_HASHES[CAT],'provenance_sha256':INPUT_HASHES[PROV],'packaging_sha256':INPUT_HASHES[PACK],'verification_sha256':INPUT_HASHES[VERIFY],'unresolved_author_input':f['author_input_needed'],'conclusion':'No current reusable contract or proven narrow backward-compatible extension. Preserve author questions; create_new does not authorize execution.'})
    return result,audit,skills

def render(root):
    matrix,audit,skills=rows(root)
    outputs={MATRIX:tsv(M_FIELDS,matrix),AUDIT:tsv(A_FIELDS,audit)}
    inventory={'schema':'O055-v11-current-contract-1','input_sha256':INPUT_HASHES,'bundle_hash_recipe':'SHA256(concatenate for every regular file sorted by relative POSIX path: UTF8(path), NUL, raw SHA256(file bytes), LF). Reject all symlinks; include every regular file, no exclusions; no mode/mtime/absolute path.','row_hash_recipe':'SHA256(UTF8(json.dumps(row, ensure_ascii=False, sort_keys=True, separators=(comma,colon))))','skills':skills,'explicit_plausible_pairs':[{'family':f,'skill':s,**ADJ[(f,s)]} for f,s in sorted(ADJ)],'strongest_candidate_adjudication':STRONGEST,'scope_inventory':SCOPES}
    outputs[INVENTORY]=(json.dumps(inventory,ensure_ascii=False,sort_keys=True,indent=2)+'\n').encode()
    lines=['# Current-contract existing-Skill reuse audit v11','', 'O055 uses the independently accepted v11r3 candidate; all decisions are static contract adjudications, not source execution.', '', '- Families: 66; current personal Skills: 27; exact Cartesian pairs: 1782.', '- Active operations: 90; total provenance rows: 453.', '- Explicit plausible pairs: 13 across 11 families; nonplausible pairs: 1769.', '- No-plausible-candidate families: 55; strongest candidate is none with empty selected hashes.', '- Family decisions: create_new=66; reuse_existing=0; extend_existing=0.', '- Every first fail short-circuits all later gates; partial never establishes reuse.', '- Statistical runner accepts a nonempty unique subset of d13c/d15n/e13c/e15n; mandatory-all-four is not a rejection premise.', '- Seasonal delta/epsilon views are bivariate carbon-versus-nitrogen; univariate geometry is not a rejection premise.', '- Proposed branch names in rejection explanations are not implemented or approved extensions.', '', '## Input bindings','']
    lines += [f'- `{n}`: `{h}`' for n,h in INPUT_HASHES.items()]
    lines += ['', '## Output bindings','']+[f'- `{n}`: `{sha(b)}`' for n,b in outputs.items()]
    lines += ['', '## Hash recipes and limits','',inventory['bundle_hash_recipe'], '',inventory['row_hash_recipe'], '', 'All current Skill triggers and whole-file bundle hashes are bound in the inventory. Every matrix row cites the current catalog row and current Skill trigger; plausible gates add current implementation citations. Historical operation IDs remain valid identifiers and are not references to superseded audits.', '', 'The complete explicit scope inventory determines plausible intents; no token overlap, file-name heuristic, old audit verdict, or alphabetical tie-break is used. The two multi-candidate phylogeny families prefer select-phylogeny-sequences because its supplied-record/selection intent is closer than the mandatory end-to-end ITS workflow; neither candidate is eligible.', '', 'Deterministic validation proves serialization, bindings, gate order and declared adjudication consistency, not biological correctness. O065 verified the source-bound candidate; a separate operation must independently verify this reuse interpretation. Author-input questions remain unresolved. No existing Skill, source analysis, deployment, workflow state or network service is modified.','']
    outputs[SUMMARY]='\n'.join(lines).encode()
    return outputs
