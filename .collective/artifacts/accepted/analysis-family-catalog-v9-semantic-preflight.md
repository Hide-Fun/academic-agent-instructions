# v9 candidate semantic preflight

## Disposition

`RECONCILE_BEFORE_REUSE`

The 41-family v9 candidate passes structural source-bound safety checks, but it is not yet an atomic or semantically complete Skill catalog. Reuse adjudication was stopped before publishing a pair matrix because family splitting, overlap removal, module correction, readiness correction, and source-contract correction would change the compared contracts.

This preflight is static only. No source analysis, model, plot, pipeline, import, download, or network operation was executed. Repositories below `/Users/hidefungi2/Github` were read only.

## High-impact contradictions

| Candidate family | Exact evidence | Required reconciliation |
| --- | --- | --- |
| `binomial-count-response-analysis` | Eleven operations spanning `ecology_of_sambuscus/script/fruit_rate.R:152-187`, `dasineura_pollination_of_smilax_insularis/scripts/03_bioassay.R:22-28`, `02_breeding_system.R:70-118`, `suetsugulab_bait2026/0224_habenaria/analysis.qmd:156-199`, `kawashima_pollination_20251120/1_seed_set/seedset_and_fate.R:146-196`, `pollination_of_Heterosmilax_japonica/results/fruit_and_seed_set.qmd:121-191` | Split PREP pooling, two incompatible VIZ grammars, fixed-effect binomial model, random-intercept model variants, zero-inflated sensitivity, penalized sensitivity, and model-linked CLD. Do not assert one PREP/VIZ/STAT handoff. |
| `community-ordination-and-permutation` | Nine operations across `japanese_arisaema`, `mycorrhizal_association_sceptridium`, `mycorrhizal_association_sciaphila`, and `temporal_turnover_of_sceptridium` | Split count-matrix preparation, PCoA eigenvalue analysis, Bray NMDS, PERMANOVA design variants, and ordination visualization. The present family conflates distinct methods and incompatible permutation designs. |
| `compositional-multivariate-analysis` | `fatty_acid_of_mycoheterotrophs/scripts/脂肪酸解析_論文用.R:267-273,555-585,619-621` | Split CLR transformation, raw-composition Bray/PERMANOVA/dispersion, and SIMPER. Source STAT uses raw `fa_data`, not the computed CLR matrix; the current PREP→STAT handoff is false. |
| `fungal-community-composition` / `fungal-community-metadata-assembly` | `biogeo_monotropoideae/script/preprocess_data.R:47-58` is duplicated across the two families; other operations add taxonomy eligibility, GUniFrac, and kingdom summaries | Merge the duplicate metadata-assembly operation, then separate annotated OTU assembly, fungal eligibility, GUniFrac preparation, and kingdom abundance summary into independent intents. |
| `red-list-source-record-normalization` / `taxon-name-normalization` | Overlap at `fungal_sp_list/clean_nihonkinokomokuroku2026_5.R:602-668` | Merge the shared scalar/core/component normalization or cut non-overlapping source bounds and contracts. Never create two Skills for the same core transformation. |
| `seasonal-isotope-composite-visualization` | Operations cover `isotope_of_schizaea_dichotoma/scripts/01_isotope.R:250-478`; actual composite is at lines 536-568 outside provenance | Remove the unsupported composite claim. Separate delta and epsilon panel intents and re-evaluate reuse/extension against existing isotope plot Skills. |
| `dynamic-limit-isotope-delta-visualization` / `dynamic-limit-isotope-epsilon-visualization` | `isotope20250227/script/analysis.R:375-542` versus current `isotope-plot-delta` and `isotope-plot-epsilon` contracts | Perform current five-gate reuse/extension review only after fixed-versus-dynamic variants and helper-contract gaps are explicit. |
| `heteroscedastic-test-method-comparison` | `dispformula_in_isotopic_data/simulate_dispformula.R:99-188` | Resolve the source semantic defect: MLE SD values are named as variances, their ratio is called a variance ratio, and a further square root is called an SD ratio. Do not turn the apparent bug into a normative contract. |
| `occurrence-environment-screening` | `distribution_mycoheterotroph/script/relictithismia_kimotsukiensis.R:168-199` calls an external mutable `envsearch::inspect_env` helper | Keep blocked or exclude until the helper predicate and fixed version are statically available. Remove project-specific place, CRS, layer, and query literals from any generic contract. |
| `orthogroup-umap-visualization` | `omf_genome_analysis/scripts/analysis.R:210-230` | Treat UMAP embedding as PREP, not inferential STAT. `umap2` is unresolved and algorithm, scaling, seed, metadata join, and highlight roles must remain explicit unknowns. |
| `unfiltered-support-scientific-name-tree-visualization` | `thrips_of_smilax_insularis/scripts/analysis.R:120-176` computes thresholded `label2` but renders raw `label` | Represent the raw-versus-thresholded support conflict explicitly; do not enshrine an apparent implementation mismatch. Correct module scope to PREP/VIZ if retained. |

## Required contract and readiness corrections

- `amino-acid-isotope-category-model-analysis`: represent its two implementations as alternatives, not a sequence; block on experimental unit, replicate structure, block role, comparison family, category ontology, and unresolved helper behavior.
- `amino-acid-isotope-mixed-model-analysis`: restore source-confirmed `glmmTMB`, Gaussian family, `value ~ comparison_group + (1 | cluster)`, DHARMa, and Tukey details; preserve missing upstream construction and design roles as blocked unknowns.
- `amplicon-abundance-summary`: source filters after aggregation. Replace the false ordering question with type-code semantics, exclusion rationale, NA, and duplicate policy.
- `amplicon-demultiplexed-length-summary`: require sample-key, length-field semantics, and missing-length policy; do not call it unconditionally ready.
- `beta-binomial-count-response-analysis`: collapse the overlapping operation subset and block on denominator validity, count integrity, independent unit, cluster role, comparison scope, and boundary-count policy.
- `bioinformatics-pipeline-output-comparison`: treat structural comparison and denoised-count-total comparison as independent QC variants, not sequential steps.
- `camera-event-interval-outlier-filtering`: replace implicit all-common-column anti-join with an explicit stable identity-key contract.
- `camera-time-series-normalization`: narrow the contract to timestamp mapping, parsing, `force_tz`, and component extraction. Exclude species, sex, absolute-path mutation, directory grouping, and unsupported nesting claims.
- `community-distance-environment-association`: restore GUniFrac alpha, metadata alignment, dbRDA formula environment, overall/term permutation tests, and block on experimental unit, formula, conditioning, distance applicability, seed, permutation count, and strata.
- `community-feature-label-normalization`, `community-presence-absence-preparation`, `diversity-stratified-outgroup-sampling`, `event-timeline-visualization`: retain only with exact input roles, collision/NA/order policies, and normalized configurable source defaults.
- `community-heatmap-visualization`: block or review zero/nonpositive, log, missingness, ordering, facet, and abundance-grain policies.
- `community-richness-extrema-audit`: downgrade `ready`; source omits `na.rm`, and unit, binary validation, empty input, and missingness policies are unresolved.
- Rename `community-visualization-data-preparation` to a categorical evidence-code priority aggregation contract and block on code dictionary, fallback, and unknown-code policy.
- `occurrence-spatial-data-preparation`: merge overlapping operations and require both longitude and latitude completeness, finiteness, range, invalid-coordinate, duplicate, and unique-key policies.
- `phylogenetic-transition-sensitivity-heatmap`: downgrade `ready` to review until scenario/focal ordering and non-estimable label policy are supplied.
- Rename and narrow `phylogeny-input-preparation` to reference-record preparation; clustering and marker-boundary questions are outside its source block.
- `poisson-count-response-analysis`, `gamma-response-model-analysis`, `isotope-factorial-cell-contrast-analysis`, `multiresponse-isotope-contrast-analysis`, and the Welch audit remain callable only as blocked contracts with all four critical STAT design fields explicit.
- Rename the Welch family because the accepted bounds contain no Shapiro/normality test.
- `rnaseq-expression-pca-visualization`: retain only as visualization of prepared scores and explained variance, excluding PCA computation.
- Narrow `scientific-visual-composition` to a two-row tagged plot composition with explicit backend/layout variants.
- Rename and generalize `taxonomy-backbone-snapshot-and-subset-preparation` to prepared-backbone rank subsetting. Snapshot download is out of bounds; target rank/value must replace a fixed phylum, and the adjacent same-shape variant must be considered.

## Atomicity gate for the next candidate

The next candidate must prove all of the following before any existing-Skill pair matrix is computed:

1. Every active operation belongs to exactly one atomic intent family, except evidence-backed duplicate implementations represented as variants.
2. No family claims a PREP→VIZ/STAT handoff absent from the accepted source blocks.
3. Overlapping locators are merged, narrowed, or blocked with an explicit disposition.
4. Apparent source bugs, mutable external helper semantics, and incomplete helper contracts are blocked rather than normalized into facts.
5. Every applicable STAT family contains `experimental_unit`, `replicate_structure`, `block_role`, and `comparison_family`; unresolved values are `null` and block execution.
6. Readiness reflects all unresolved role, NA, key, collision, unit, design, and comparison decisions.
7. A deterministic validator rejects the overclustered v9 families and reconstructs the new candidate byte-identically.
