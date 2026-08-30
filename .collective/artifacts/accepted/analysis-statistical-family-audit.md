# Statistical-family audit

Operation: `O016`  
Disposition: **reject for STAT packaging**

This audit inspected source files statically. It did not fit a model or run a
simulation, permutation, plot, or source pipeline.

## Disposition of the 27 proposed STAT families

### Boundary supported, with parameter corrections still required

- `community-distance-environment-association`
- `community-diversity-analysis`
- `community-ordination-source-adoption` (correctly unresolved and blocked)
- `compositional-multivariate-analysis`
- `fungal-community-reference-sensitivity-analysis`
- `fungal-reference-database-validation`
- `gamma-response-model-analysis`
- `gaussian-physiological-response-analysis`
- `genome-ortholog-phylogeny`
- `heteroscedastic-regression-simulation`
- `longitudinal-mixed-response-analysis`
- `metabolomics-multivariate-analysis`
- `molecular-sequence-phylogeny-inference`
- `phylogenetic-trait-transition-analysis`
- `rnaseq-differential-expression-and-enrichment`

### Catalog boundary or readiness contradicted

- The three binomial families are a redundant split and contain repository-wide
  path contamination.
- `generalized-response-model-analysis` and
  `generalized-mixed-response-model-analysis` falsely merge incompatible
  distribution and dependence designs.
- The STAT portion of `isotope-enrichment-and-response-analysis` overlaps the
  existing isotope statistical Skill and inherits unrelated paths.
- `isotope-statistical-processing` is incorrectly marked verified with no
  author input.
- `metabolome-transcriptome-integration` is unsupported by its source.
- `pollinator-visitation-network-analysis` duplicates the ordinary bipartite
  network intent.

### Evidence-backed but not fully verified

- `community-ordination-and-permutation`
- `ecological-bipartite-network-analysis`
- `isotope-factorial-interaction-analysis`

The last item has an explicit interaction model, but its implementation performs
all-cell Tukey comparisons rather than the conditional estimated-marginal-mean
comparisons claimed by the catalog.

## High-impact findings and exact corrections

### Operation-level provenance is mandatory

Repository-wide execution-path fan-out assigns unrelated formulas to a family.
For example, the `suetsugulab_bait2025` row in
`analysis-execution-path-map.tsv` associates binomial, isotope, ordination,
physiology, and visitation units with the same nine files. Gamma and Poisson
models in `0916_heterosmilax/analysis.R:41-75` are consequently attributed to a
binomial family, although the binomial GLMM is in `0425_balanophora/docs.qmd:74-100`.

Correction: map each source unit to an exact source block, represented by a file
and line range or an extracted static formula record. Recalculate families from
that mapping. A whole-file content hash proves byte identity, not semantic
membership.

### Binomial and generalized responses

Merge the three binomial rows into `binomial-count-response-analysis` with
explicit fixed, mixed, and sensitivity branches selected by the declared design.
Do not split by “treatment” versus “reproductive success.” Preserve source-fixed
random structures, including `(1|site) + (1|site_tree)` in
`kawashima_pollination_20251120/1_seed_set/seedset_and_fate.R:145-194`.

Delete the two catch-all generalized response families. Route their source
blocks by response distribution and dependence design into binomial,
beta-binomial, Poisson/negative-binomial count, Gamma, or Gaussian fixed/mixed
families. Offsets and dispersion formulas remain explicit source variants.

### Unsupported cross-omics family

`metabolome-transcriptome-integration` is unsupported. Its only source constructs
WGCNA module eigengenes against one-hot transcriptomic sample groups
(`coralloid_rhizome_in_opatens/transcriptome/R/script/additional_analysis.R:751-806`);
no metabolite matrix is present.

Correction: remove the cross-omics family. If retained after source-level review,
the supported intent is `transcriptome-coexpression-module-trait-association`.

### Existing isotope statistical contract

`isotope-statistical-processing` requires label levels, experimental unit,
technical-replicate policy, plot role, singleton policy, and branch selection
(`.agents/skills/isotope-statistical-processing/references/parameters.json:14-22,59-64`
and `SKILL.md:8-17`). Its catalog state must be `blocked`, with every unresolved
path listed, rather than `verified_family` with `author_input_needed=none`.

For `isotope-enrichment-and-response-analysis`, retain source-backed enrichment
PREP and VIZ. Route compatible one-factor Gaussian inference through the existing
isotope statistical Skill rather than duplicating its contract.

### Heteroscedastic simulation

The source implements a manual Gaussian maximum-likelihood/Wald approximation;
it does not call `glmmTMB`
(`dispformula_in_isotopic_data/simulate_dispformula.R:135-183`). The two ratio
labels are inverted by transformation: if `disp_hat_*` is an SD, then
`sd_ratio_hat = disp_hat_auto / disp_hat_myco` and
`var_ratio_hat = (disp_hat_auto / disp_hat_myco)^2`.

Correction: use the actual engine name and corrected labels. The source fixes
`n_sims=2000`, `alpha=.05`, `seed=1234`, deltas, variance ratios, and the sample
size grid (`:30-63`), so these are recorded implementation values, not author
unknowns. The family can be ready only after the method and label correction.

### Source-confirmed design values

- Longitudinal: primary unit `individual_id`; formula
  `sampling_time * treatment + locality + (1|individual_id)`; plot random
  intercept as sensitivity; Tukey treatment-within-time contrasts
  (`time_course_isotope_of_sceptridium/scripts/01_reanalysis.R:531-636`). Keep
  one blocking decision about plot-level treatment assignment and main
  clustering.
- RNA-seq: the source parses `individual` and `tissue` but uses
  `design = ~ tissue + phenotype` and explicit contrasts
  (`coralloid_rhizome_in_opatens/transcriptome/R/script/analysis.R:20-38,200-230,312-335`).
  Preserve the formula and contrasts as source values; ask whether repeated
  tissues require subject blocking or paired contrasts, and block execution.
- Factorial isotope: formula `response ~ species * organ + (1|data_source)` when
  the source role exists, followed by global all-cell Tukey pairs
  (`isotope_of_two_cremastra/stat_interaction_vs_label.qmd:21-61,154-190`). Ask
  for a simple-effect direction and multiplicity family before conditional EMM
  or CLD.
- Community distance: the source fixes GUniFrac alpha 0.5, constrained formula
  with latitude and longitude conditioning, 9,999 permutations, and seeds. Keep
  only the unresolved permutation-strata decision.
- Compositional: the source fixes half-minimum-positive replacement and CLR, with
  Bray and Aitchison sensitivity outputs. Do not erase these values.
- Gamma: the source fixes Gamma with log link.
- Gaussian physiology: the source fixes one-way ANOVA, EMM, and Tukey; unit and
  repeated-structure questions remain.

## Network and ordination boundaries

- Merge `pollinator-visitation-network-analysis` into the ordinary ecological
  bipartite family with an explicit effort-normalization PREP branch.
- Keep compositional analysis separate from generic ordination because its zero
  replacement and CLR/Aitchison geometry change the input interpretation.
- Keep distance-environment association separate from group-separation
  ordination/PERMANOVA because the hypothesis and result contract differ.
- All ordination, permutation, compositional, diversity, and network branches
  must declare the sampling unit and restricted permutation or null-model
  design; do not infer package defaults.

## Readiness rule

Any empirical STAT package with unresolved experimental unit, technical
replication, block/repeated-measure role, random structure, comparison family, or
restricted permutation design remains `blocked`. A source-fixed value is stored
as a named implementation variant; only its unresolved applicability condition
is `null`.

`metabolome-transcriptome-integration` is rejected rather than blocked.
`heteroscedastic-regression-simulation` can become ready after its deterministic
method and ratio-label correction; its simulation design is otherwise fully
specified by the source.

## Verification limitation

The external `atomic_analysis_spec_prompt.md` was not present inside this
checkout, so this operator verified the repository packaging contract and source
files but did not independently reread that external file. Prompt-specific
equivalence therefore remains evidence-backed, not independently verified by
this operation.
