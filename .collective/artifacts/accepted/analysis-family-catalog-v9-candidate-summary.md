# O049 v9 candidate reconciliation summary

This candidate is a deterministic reconciliation of the v8 provenance/catalog with the O048 strict survivor audit. No source code was executed or imported.

## Exact coverage

- lineage rows preserved: 416
- provenance actions: {"blocked_unresolved":327,"create_new":84,"excluded_nonanalysis":5}
- O048 create-new decisions: {"block":60,"correct":34,"retain":53}
- candidate families: 41
- family readiness: {"blocked":14,"ready":5,"review_required":22}
- corrected create-new operations: 31
- retained create-new operations: 53
- newly blocked create-new operations: 63
- removed v8 families: 26
- collision-free proposed family names: yes

## Reconciliation rules

- O048 `retain` rows keep their exact bounds and source-supported semantics.
- O048 `correct` rows use the exact proposed bounds, module, summary, parameters, and operation questions unless the exact bound fails the O049 incomplete-block stop condition.
- O048 `block` rows and all prior unresolved rows are locator-only provenance with the same generic summary, empty parameters, empty questions, a generic evidence note, and `canonical_family=blocked-unresolved`.
- Three O048 corrections fail the independent incomplete-block stop condition and are blocked without unsafe extension: `op-4a66843b28f690e0`, `op-7b0f778e3f304578`, and `op-7e2614ec9d1267b6`.
- The candidate catalog is reconstructed only from the 84 safe surviving operations and 41 remaining families. Two single-operation families are removed; the community ordination contract and questions omit the incomplete NMDS operation.
- The inherited action spelling `excluded_nonanalysis` is preserved for the five non-analysis lineage rows.

## Renamed surviving families

- `amino-acid-isotope-model-selection-analysis` -> `amino-acid-isotope-category-model-analysis`
- `amplicon-community-table-assembly` -> `amplicon-abundance-summary`
- `amplicon-sequence-denoising` -> `amplicon-demultiplexed-length-summary`
- `camera-observation-event-analysis` -> `camera-time-series-normalization`
- `heteroscedastic-regression-simulation` -> `heteroscedastic-test-method-comparison`
- `isotope-factorial-interaction-analysis` -> `isotope-factorial-cell-contrast-analysis`
- `multiresponse-isotope-mixed-model-analysis` -> `multiresponse-isotope-contrast-analysis`
- `occurrence-distribution-mapping` -> `occurrence-spatial-data-preparation`
- `phylogenetic-trait-transition-analysis` -> `phylogenetic-transition-sensitivity-heatmap`

## Removed v8 families

- `amplicon-chimera-removal`
- `amplicon-contaminant-removal`
- `amplicon-read-demultiplexing`
- `amplicon-read-quality-control`
- `amplicon-sample-metadata-merge`
- `amplicon-sequence-clustering`
- `amplicon-taxonomic-assignment`
- `comparative-genome-quality-summary`
- `evidence-record-data-validation`
- `fungal-community-reference-sensitivity-analysis`
- `fungal-guild-annotated-phylogeny-visualization`
- `fungal-reference-database-validation`
- `fungal-reference-sequence-database-curation`
- `gaussian-physiological-response-analysis`
- `genome-ortholog-phylogeny`
- `habitat-screening-helper-preparation`
- `metabolomics-multivariate-analysis`
- `molecular-sequence-phylogeny-inference`
- `rnaseq-raw-read-qc`
- `rnaseq-read-filtering`
- `rnaseq-rrna-filtering`
- `transcript-functional-annotation`
- `transcript-quantification`
- `transcriptome-de-novo-assembly`
- `transcriptome-quality-assessment`
- `transcriptome-redundancy-reduction`
