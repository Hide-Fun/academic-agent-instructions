# Analysis family catalog v2 independent verification

## Disposition

`RECONCILE_THEN_GENERATE`

The deterministic catalog validator passed, but independent static source review contradicted several semantic mappings and reuse decisions. No package generation is accepted from catalog v2 as currently written. Original analyses, models, plots, and pipelines were not executed.

## Confirmed

- The validator reported `PASS primary=370 synthetic=3 split_components=23 provenance_rows=396 catalog_families=111`.
- The catalog and provenance hashes match the values recorded in `analysis-family-catalog-v2-summary.md`.
- Every catalog family has at least one eligible provenance row; blocked and excluded rows do not provide implementation variants by themselves.
- STAT-scoped families with unresolved author decisions are structurally marked `blocked`, including the current isotope statistical reuse row.
- Five excluded rows and 23 unresolved rows remain outside executable family variants.

These confirmations establish structural coverage and identity only. They do not establish that the selected source block or existing Skill implements the claimed semantic operation.

## Contradicted mappings

### `event-timeline-visualization`

- Provenance: `op-c73c163b341e43de`, `suetsugulab_bait2026::timeline-plot`.
- Recorded locator: `suetsugulab_bait2026/0224_habenaria/analysis.qmd:171-184`.
- Static evidence: lines 171-177 contain overdispersion/DHARMa diagnostics and lines 179-184 begin Tukey comparisons, not timeline rendering. No supporting timeline implementation was found in that repository.
- Impact: the family has no currently supported implementation row.
- Minimum reconciliation: replace the locator with a verified timeline block or move the row to unresolved/excluded and remove the unsupported family.

### `binomial-count-response-analysis`

- Provenance: `op-d67ab74ee9a9b868`, `pollination_of_Heterosmilax_japonica::fruit-and-seed-set-model`.
- Recorded locator: `pollination_of_Heterosmilax_japonica/results/fruit_and_seed_set.qmd:1-40`.
- Static evidence: lines 1-40 contain metadata, package setup, helpers, and headings. The binomial mixed model is at lines 121-143; the penalized sensitivity branch begins at lines 164-180.
- Impact: the model variant lacks a supporting block and loses formula, random-effect, and separation-handling facts.
- Minimum reconciliation: remap the ordinary model and penalized sensitivity branch to their exact blocks and retain their distinction explicitly.

### `community-ordination-and-permutation`

- Provenance: `op-04c391e6d9a181ce`, recorded at `japanese_arisaema/scripts/rerun_table425_statistical_analyses.R:27-40`.
- Static evidence: those lines create paths. Matrix preparation occurs at lines 583-600, NMDS at 615-689, plotting after 731, and PERMANOVA after 852.
- Provenance: `op-b28ba1f5544a101b`, recorded as STAT at `japanese_arisaema/scripts/create_nmds_leader_lines_figure.R:224-237`.
- Static evidence: lines 229-237 construct a `ggplot` with `geom_polygon`, so the operation is VIZ.
- Impact: source blocks are missing or misclassified, and the catalog omits the VIZ scope.
- Minimum reconciliation: split exact matrix, ordination, plot, and permutation blocks and change the plot component to VIZ.

### `amplicon-processing-qc`

- Provenance: `op-d2923fef0ab76ac0`, `siz008/script/01_check_claident_params.R:94-196`, currently VIZ.
- Static evidence: lines 99-169 aggregate, join, and complete stage summaries; lines 174-196 render the heatmap/dot plot.
- Impact: a VIZ-only package would omit required source transformations.
- Minimum reconciliation: split PREP and VIZ components and give the family PREP/VIZ scope.

### `longitudinal-mixed-response-analysis`

- Provenance: `op-8022e4fb79d4f73f` and `op-f523415d70b94656`.
- Source: `time_course_isotope_of_sceptridium/scripts/04_pre_experimental_normality_welch_audit.R:40-105,107-142`.
- Static evidence: these blocks are a standalone pre-experimental normality/Welch audit, separate from the active-period repeated-measures model.
- Impact: an auxiliary distribution audit is falsely merged into the longitudinal model workflow.
- Minimum reconciliation: create a separate callable audit family when its intent is independently supported; otherwise exclude it from the model family.

## Contradicted reuse decisions

### `isotope-data-processing`

- Provenance: `op-22e2ed6de78dd7a9` at `isotope_of_schizaea_dichotoma/scripts/01_isotope.R:64-77,84-99`.
- Static evidence: enrichment is grouped by project, time, and plot; summaries are grouped by project, time, label, and type.
- Existing contract: `.agents/skills/isotope-data-processing/references/parameters.json:63-99` fixes project/plot and project/label/type groupings without time.
- Additional mismatch: `op-cb741b999f0c91c9` combines bulk and amino-acid processing while the existing Skill has fixed bulk isotope columns and two reference profiles.
- Impact: cross-time pooling or unsupported amino-acid transformations could be applied.
- Minimum reconciliation: reuse only an exact single-project bulk component; route different group keys and amino-acid operations to new or explicitly extended families.

### `isotope-plot-delta` and `isotope-plot-epsilon`

- Provenance: `op-529156b15a7f73d9`, `op-4c70934902af9390`, `op-a636e76264393cc7`, and `op-e46dd836a1a51255`.
- Source evidence: `isotope_of_schizaea_dichotoma/scripts/01_isotope.R:250-478` renders seasonal multi-panel outputs; `isotope_of_two_cremastra/scripts/analysis.R:55-301` renders four data-source panels with dynamic axes.
- Existing contracts: the delta and epsilon plot specs describe a fixed single-project, single-panel grammar.
- Impact: multi-panel composition, partitioning, and dynamic-scale variants are not implemented by the reuse targets.
- Minimum reconciliation: reuse only exact single-panel grammar components; create a separate composition/dynamic-scale family or explicitly extend and reverify the existing Skills.

### `isotope-statistical-processing`

- Provenance: `op-7802ba6432e62ff6` at `isotope_of_schizaea_dichotoma/scripts/01_isotope.R:838-875`.
- Static evidence: the source fits six responses, including concentration responses, by project and season using `lmer`.
- Existing contract: `.agents/skills/isotope-statistical-processing/references/input-contract.md:3-14` and `parameters.json:2-57` cover one project, four isotope responses, and `glmmTMB`/`lm` branches.
- Impact: response set, partition, and model engine are incompatible.
- Minimum reconciliation: reuse only exact four-response single-project components that match an allowed branch; split concentration, amino-acid, seasonal, and different-engine variants.

### `create-sciname-phylogeny`

- Provenance: `op-ea8f398eb8ece38b` at `amf_reference_phylogeny/scripts/render_base_tree_figures.R:496-540`.
- Static evidence: the source passes tip colors, support-dependent branch widths, and clade annotations.
- Existing CLI: `.agents/skills/create-sciname-phylogeny/scripts/render_sciname_phylogeny.R:9-35` has no corresponding options.
- Impact: the annotated tree grammar cannot be produced by the reuse target.
- Minimum reconciliation: reuse only the ordinary tree core and route clade/tip/branch annotation to a distinct family, or extend and independently verify the existing Skill first.

## Evidence-backed but not fully verified

- The RNA-seq stage split, count-distribution split, spatial operation split, and three added orthology operations reflect prior audit corrections structurally.
- `heteroscedastic-regression-simulation` retained source-confirmed simulation and comparison settings, and no contradiction was found in the sampled static review.
- The remaining review-required families have not been proven semantically correct merely by the validator pass.

## Excluded and unresolved

- Confirmed excluded: the five excluded provenance rows do not create executable families.
- Confirmed unresolved: the 23 blocked primary rows do not supply workflow facts.
- Refuted verifier-path concern: the packaging contract exists as `skill-packaging-contract.md`; the earlier requested filename `analysis-skill-packaging-contract.md` was incorrect. Full contract compliance must be checked again after reconciliation using the correct artifact.

## Decision

Catalog v2 is rejected as a direct generation input. Reconciliation and a new independent verification are required before package generation.
