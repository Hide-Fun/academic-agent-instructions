# Catalog v8 independent verification

## Disposition

`RECONCILE`

All five structural and risk-roster validators pass, but fresh static inspection found false-clean I/O rows, wrapper-only locators, stale reuse evidence after family-contract changes, and overbroad post-pruning family contracts. Production manifest authoring remains stopped.

## Confirmed

- O043 validator: `PASS eligible=272 roster=197 token_locators=164 boundary_locators=93 classifications={'block_unresolved': 165, 'clean_non_io_token': 30, 'replace_locator': 1, 'split_locator': 1}`.
- O044 validator: `PASS operations=360 families=137 source_hashes=360 source_bounds=360 cross_module_questions=0 known_corrections=4`.
- O045 validator: `PASS complete existing-Skill reuse audit v7: families=137 skills=27 pairs=3699 decisions={'create_new': 137} pair_sha256=7786bd43bd435ef268be2c7b5936a9fea24ec064ca5a09b0fdf831b62700b755 audit_sha256=3fa244a3d5827860d5dc46a388ff9eebc3deb7d0df633a7e8e99a76691680abc summary_sha256=66228563ff8c0552a5537f0caa6bdf355cc2ed76b8522ca94e99563c03ac3443`.
- v8 catalog validator: `PASS v8 catalog: primary=370 synthetic=3 split_components=43 provenance_rows=416 catalog_families=67 audit_families=67 actions={'blocked_unresolved': 264, 'create_new': 147, 'excluded_nonanalysis': 5} readiness={'blocked': 19, 'ready': 3, 'review_required': 45}`.
- v8 risk closure validator: `PASS v8 risk closure: blocked=214 clean_survivors=27 reconciled_question_rows=11 rebuilt_block_families=9 removed_block_families=9 op04_children=2 op140=152-187`.
- v8 preserves 370 primary source units, three synthetic additions, and 43 split components. Blocked rows are excluded from catalog facts.
- The direct O042 corrections remain present: accession-label and constants-only rows are blocked; the categorical priority contract is corrected; the fruit-rate plot is bounded to lines 152-187 with VIZ-specific questions; and the community-table PREP operation is split around the excluded export block.

## Contradicted

### False-clean I/O locators

At least four O043 `clean_non_io_token` rows contain executable I/O or output operations and survive as create-new facts:

- `op-364367be5e1b02da`: `coralloid_rhizome_in_opatens/transcriptome/R/script/additional_analysis.R:482-489` starts `cairo_pdf(file.path(...))`; `dev.off()` is outside the locator at line 490. It is both device I/O and an incomplete block.
- `op-40eaa6a3b940505b`: `an003/scripts/analysis.sh:34-62` creates directories and files, runs FastQC/MultiQC with output destinations, and removes temporary outputs.
- `op-52655ad8078864bb`: `merge_siz001_0010/_setup.R:4-7` discovers files with `dir_ls()` and reads them with `read_csv()`; it is the sole variant of `amplicon-sample-metadata-merge`.
- `op-69db58e1eb6eef4c`: `an003/scripts/analysis.sh:132-147` writes through shell redirection and generates filtered files.

The risk-closure validator treats the O043 classification as an input fact and does not independently recognize shell redirection, CLI output options, R graphics devices, or file-read functions.

### Wrapper-only and source-unsupported operations

- `op-95bd2f3bf51f24b9`: `biogeography_monotropastrum3/00_run_final_outputs.sh:2-15` configures a shell, changes directory, and invokes other scripts; it does not implement the claimed community-table preprocessing.
- `op-da96db75a6699573`: the same entrypoint at lines 10-20 invokes heterogeneous scripts and does not implement one atomic ordination plot.
- `op-5643eb332d0a049d`: `pollination_of_Heterosmilax_japonica/scripts/data.R:97-110` reorders nested data and contains a commented export; the retained experimental-unit and numerator/denominator questions are not supported by that block.

### Stale five-gate reuse evidence

The O045 pair matrix is bound to v7 catalog/provenance hashes. Thirty-four retained families have a different v8 semantic contract. For `community-visualization-data-preparation`, v8 correctly describes categorical aggregation, while the pair evidence and v8 reuse row still evaluate the former rendering contract. Appending a note does not re-run the five gates for the changed intent.

### Post-pruning family-contract and question mismatches

A complete 67-family survivor scan found high-impact overbroad contracts in 11 families, including `amplicon-community-table-assembly`, `camera-observation-event-analysis`, `event-timeline-visualization`, `fungal-community-reference-sensitivity-analysis`, `heteroscedastic-regression-simulation`, `isotope-factorial-interaction-analysis`, `metabolomics-multivariate-analysis`, `multiresponse-isotope-mixed-model-analysis`, `occurrence-distribution-mapping`, `orthogroup-umap-visualization`, and `phylogenetic-trait-transition-analysis`.

Two VIZ-only families retain PREP/STAT decisions: `community-heatmap-visualization` asks for denominator and matrix grain, and `fungal-guild-annotated-phylogeny-visualization` reintroduces taxonomy/tip-label preparation. Amplicon and RNA-seq/transcriptome stages also retain pipeline-wide question bundles unrelated to the surviving operation.

## Evidence-backed but not fully verified

- The 18 O044-block families are structurally closed as nine removed and nine rebuilt. However, a rebuilt name/contract is not semantically safe merely because contradicted member rows were removed.
- STAT readiness, questions, and blocked-by arrays are structurally consistent, but source-specific applicability still requires the survivor audit.
- Root independently confirmed that the external prompt exists at `/Users/hidefungi2/Documents/Codex/2026-08-30/new-chat/outputs/atomic_analysis_spec_prompt.md`, has 334 lines, and SHA-256 `5b4f7f762b389a4b07ebc3c18a8c42592b7e8abe5d1379203844d2be9dff9198`. The delegated verifier could not read the external file, so its content-hash check was not independent.

## Excluded

- 264 blocked and five non-analysis provenance rows remain isolated from catalog facts.
- No source analysis, model, plot, pipeline, download, network operation, or source-repository mutation was performed.

## Required reconciliation

1. Re-audit all 147 surviving operations, not only prior token hits, for complete I/O-free implementation blocks, shell redirection, CLI output options, graphics devices, file reads, and wrapper-only entrypoints.
2. Re-audit every surviving operation's module-specific author questions and every post-pruning family contract.
3. Build the next catalog exclusively from operations that pass that full survivor audit.
4. Recompute the all-27-Skill five-gate matrix from the resulting current family contracts rather than projecting v7 decisions.

## Static evidence locators

- `.collective/artifacts/accepted/analysis-operation-provenance-v8.tsv:70,89,129,170,227,341`
- `.collective/artifacts/accepted/analysis-family-catalog-v8.tsv:5,9,17-18,23-24,30,34,42-50,55`
- `.collective/artifacts/accepted/existing-skill-reuse-audit-v8.tsv:24`
- `.collective/artifacts/accepted/skill-packaging-contract.md:51-54,97-105,263-281,307-325`
- `coralloid_rhizome_in_opatens/transcriptome/R/script/additional_analysis.R:482-490`
- `an003/scripts/analysis.sh:34-62,132-147`
- `merge_siz001_0010/_setup.R:4-7`
- `biogeography_monotropastrum3/00_run_final_outputs.sh:2-20`
- `pollination_of_Heterosmilax_japonica/scripts/data.R:97-110`
