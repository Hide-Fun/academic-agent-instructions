# Catalog v7 independent verification

## Disposition

`RECONCILE`

Catalog/provenance v7 is structurally valid, and all four direct O039 corrections are present. It is not yet safe as the semantic source for production manifests because independent static review found additional high-impact operation-boundary, module-question, and family-contract contradictions.

## Confirmed

- The deterministic validator exited 0 with:
  `PASS primary=370 synthetic=3 split_components=42 provenance_rows=415 catalog_families=137 audit_families=137 provenance_actions={'blocked_unresolved': 50, 'create_new': 360, 'excluded_nonanalysis': 5} catalog_readiness={'blocked': 34, 'ready': 2, 'review_required': 101}`
- The catalog, provenance, and reuse-audit hashes agree with the v7 summary.
- The accession-label comparison is corrected: `terebrantia_tree/analysis.R:73-84` maps metadata into labels, whereas `.agents/skills/create-sciname-phylogeny/SKILL.md:38-42` only cleans and styles labels already present on a tree. The v7 gates `partial/fail/fail/fail/fail` are supported.
- `vtx_from_amf/scripts/validate_dataset.py:15-28` declares constants only. Its provenance row is blocked and its former matrix family is absent from catalog and audit.
- `vtx_from_amf/scripts/visualize_long_table.py:167-176` supports only the fixed priority `D > ? > 1 > M` and fallback `1`; v7 removes the unrelated ordination questions.
- `vtx_from_amf/scripts/validate_dataset.py:50-93` is the retained validation core. Fixed-path input at lines 46-48 and reporting at lines 94-107 are excluded.
- The audit and catalog each contain the same 137 families, and the current personal-Skill inventory contains 27 contracts.

## Contradicted

### Unsupported family contract

Catalog line 43 describes `community-visualization-data-preparation` as rendering layers, scales, grouping, and annotations. Its only source operation, `vtx_from_amf/scripts/visualize_long_table.py:167-176`, is a categorical priority aggregation without rendering. The family contract must describe the PREP transformation actually present.

### PREP locator includes file output

Provenance line 4, `op-04c391e6d9a181ce`, cites `japanese_arisaema/scripts/rerun_table425_statistical_analyses.R:583-608`. The matrix transformation is at lines 583-589 and 597-608, while lines 591-595 call `write_excel_csv()`. A PREP operation must not include file I/O. A static token scan found 138 create-new PREP/VIZ locators requiring individual boundary classification; the count is a risk roster, not a claim that all 138 are violations.

### Incomplete VIZ locator

Provenance line 22, `op-14059dccd7ee84b7`, cites `ecology_of_sambuscus/script/fruit_rate.R:148-161`. The plot starts at line 152, but the cited block ends inside the theme while the expression continues to line 187. The locator does not cover one complete observable plotting operation.

### VIZ row inherits statistical-design questions

The same `op-14059dccd7ee84b7` asks for experimental unit, numerator and denominator, overdispersion policy, repeated or blocked structure, and comparison family. Those questions do not control the cited visualization grammar and must not be inherited into the VIZ operation.

## Evidence-backed but not fully verified

Forty-eight audit rows name a nearby existing Skill and generally cite a concrete contract mismatch. The other 89 rows use `none` with a deterministic token-index statement. The validator proves audit shape and family equality, but it does not prove that every one of those 89 families was compared gate-by-gate against all 27 current personal Skills. The complete-reuse claim therefore needs inspectable evidence strengthening before package creation.

## Excluded

- Five `excluded_nonanalysis` provenance rows remain isolated from catalog and reuse audit.
- No original analysis, model, plot, pipeline, download, network request, or source-repository mutation was performed.

## Unresolved work

1. Classify every PREP/VIZ I/O/save-token hit and narrow, block, or explain each locator deterministically.
2. Audit all PREP/VIZ author questions and remove family-wide questions not required by that operation.
3. Recheck family semantic contracts and incomplete operation boundaries affected by those corrections.
4. Strengthen the 89 no-candidate reuse decisions with inspectable all-contract evidence.

## Static evidence locators

- `.collective/artifacts/accepted/analysis-family-catalog-v7.tsv:43`
- `.collective/artifacts/accepted/analysis-operation-provenance-v7.tsv:4`
- `.collective/artifacts/accepted/analysis-operation-provenance-v7.tsv:22`
- `.collective/artifacts/accepted/existing-skill-reuse-audit-v7.tsv:2`
- `.collective/artifacts/accepted/skill-packaging-contract.md:51-54`
- `.collective/artifacts/accepted/skill-packaging-contract.md:263-281`
- `.collective/artifacts/accepted/skill-packaging-contract.md:307-325`
- `terebrantia_tree/analysis.R:73-84`
- `vtx_from_amf/scripts/validate_dataset.py:15-28`
- `vtx_from_amf/scripts/validate_dataset.py:46-107`
- `vtx_from_amf/scripts/visualize_long_table.py:167-176`
- `japanese_arisaema/scripts/rerun_table425_statistical_analyses.R:583-608`
- `ecology_of_sambuscus/script/fruit_rate.R:148-187`
