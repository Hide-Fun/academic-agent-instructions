# Analysis family catalog v4 independent verification

## Disposition

`RECONCILE`

The v4 validator passed and most v3 contradictions were corrected conservatively, but eight remaining source-operation, module, atomicity, and exclusion-isolation problems prevent manifest authoring. No original analysis or external operation was executed.

## Confirmed

- Validator result: `PASS primary=370 synthetic=3 split_components=34 provenance_rows=407 catalog_families=134 provenance_actions={'blocked_unresolved': 44, 'create_new': 358, 'excluded_nonanalysis': 5} catalog_actions={'create_new': 134}`.
- Catalog and provenance hashes match their summary.
- All existing-Skill reuse actions and bindings were removed.
- The reviewed v3 contradiction set was either corrected or blocked, including unsupported epsilon rendering, false model/plot locators, tree grammar, isotope and transcriptome settings, and the additional A-M/N-Z challenge rows.
- All 44 unresolved primaries are isolated from catalog variants.

## Remaining contradictions

### FASTA and table comparison atomization

- Family: `bioinformatics-pipeline-output-comparison`.
- Operations: `op-2ea800c2af5e831a`, `opv4-6b716750d3905340`.
- Source: `compare_claident_results/analysis.R:12-39`.
- The first conversion continues through line 22. Lines 24-39 contain distinct FASTA comparison, tabular read/comparison, and total-count operations rather than only converted-record counts.
- Correction: split exact blocks at 12-22, 24, 26-34, and 36-38 with accurate PREP semantics.

### Spatial-track summary parity

- Operation: `op-315dadf584c4d2b9`.
- Source: `biodiversity-survey-repo-2025hiroshima_/scripts/r/clean_gpx.R:10-23`.
- The source selects files by regex and combines transformed tracks; it does not filter records by date. The parameters already say `date_filter=false`, but the summary still claims date filtering.
- Correction: remove the unsupported date-filter operation from the summary.

### Default-driven redundancy reduction

- Operation: `op-4dde89e7853fddce`.
- Source: `coralloid_rhizome_in_opatens/transcriptome/analysis.sh:153-173`.
- Explicit values are CPU, memory, and identifier prefix; no identity/coverage threshold is given. Parameters record this correctly, but the summary still claims source-fixed identity/coverage rules.
- Correction: describe default-driven EvidentialGene reduction and retain only explicit invocation settings.

### UMAP module and readiness

- Family: `orthogroup-umap-visualization`.
- Operation: `opv4-84885e44035d102e`.
- Source: `omf_genome_analysis/scripts/analysis.R:210-218`.
- Line 210 computes the UMAP embedding, while later lines normalize/join metadata. Treating the whole block as PREP hides a result-affecting ordination and avoids STAT design blocking.
- Correction: split embedding to STAT and metadata join to PREP; mark the family blocked while design choices are unresolved.

### Presence/absence and label operations

- Family: `community-ordination-and-permutation`.
- Operation: `op-59f4afb4c9e35d5b`.
- Source: `temporal_turnover_of_sceptridium/script/01_preprocess_data.R:53-70`.
- Presence/absence conversion, richness extrema, label-map construction, and actual column renaming are distinct operations; the current summary merges them and misstates the label role.
- Correction: split the operations and include lines 68-70 only for actual renaming.

### Community metadata and count aggregation

- Family: `fungal-community-composition`.
- Operation: `op-619ed4bd0e5d9f62`.
- Source: `biogeo_monotropoideae/script/preprocess_data.R:47-69`.
- Metadata assembly is at 47-58, lines 60-61 are I/O, and kingdom count aggregation is 66-69. The current 58-71 locator is incomplete and includes excluded I/O.
- Correction: split the two PREP operations and omit I/O lines.

### Camera outlier identification versus removal

- Family: `camera-event-interval-outlier-filtering`.
- Operations: `op-502fed2d7abbc31e`, `op-d3b4dc344cdd613d`.
- Source: `pollination_of_Smilax_nervomarginata/scripts/analysis.R:271-290`.
- Lines 271-284 identify the interval-tail outlier set; actual removal is 286-290. The same incomplete locator is currently counted twice as implementation variants.
- Correction: separate outlier-set preparation from removal, or use one complete filtering operation; preserve duplicate initial source-unit lineage as aliases rather than duplicate variants.

### Excluded-row implementation facts

- Five excluded rows do not enter catalog variants, but several retain file-format, sheet-count, adapter, or workflow parameters.
- This contradicts the ledger's strong statement that excluded rows provide no implementation facts, and the validator only enforces empty facts for blocked rows.
- Correction: empty `source_confirmed_parameters` and use generic classification summaries/questions for every excluded row; extend the validator to enforce both blocked and excluded isolation.

## Evidence-backed but not fully verified

- Fixed settings for WGCNA, seasonal models/plots, sequence filtering, assembly, quality assessment, quantification, ASR audit, and transition sensitivity are present in their source blocks.
- Existing-Skill reuse is absent, but v4 does not include a complete re-runnable five-criterion comparison table for all 134 families; therefore the broader claim that no existing Skill could match any family remains evidence-limited.
- Readiness counts are structurally consistent with v4, but UMAP reclassification will change them.

## Excluded and unresolved

- Five excluded rows create no family variants.
- Forty-four unresolved primary rows create no package facts.
- Validator success proves path/hash/cardinality/parity, not semantic atomicity.

## Decision

Catalog v4 is rejected as the manifest source. Reconcile these eight groups, regenerate bindings and counts, and run fresh verification again.
