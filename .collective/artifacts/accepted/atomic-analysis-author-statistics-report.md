# O028 STAT manifest authoring report

Static specification only: no source analysis, model, statistical test, plot, pipeline, download or source helper was executed.

## Coverage

| Family | Source operations | STAT steps | Author questions |
|---|---:|---:|---:|
| amino-acid-isotope-direct-category-model-analysis | 1 | 1 | 6 |
| beta-binomial-mixed-count-model-analysis | 2 | 8 | 14 |
| binomial-zero-inflation-diagnostic-audit | 1 | 5 | 10 |
| bray-group-permutation-analysis | 3 | 6 | 9 |
| community-single-predictor-permanova-analysis | 1 | 2 | 8 |
| community-stratified-group-permanova-analysis | 1 | 3 | 8 |
| community-stratified-pairwise-permanova-analysis | 1 | 7 | 10 |
| compositional-simper-analysis | 1 | 2 | 8 |
| factorial-cell-tukey-contrast-analysis | 1 | 6 | 11 |
| fixed-effect-binomial-count-model-analysis | 1 | 2 | 7 |
| gamma-log-fixed-effect-model-analysis | 2 | 1 | 7 |
| gamma-log-random-intercept-model-analysis | 3 | 8 | 14 |
| multiresponse-isotope-mixed-model-analysis | 3 | 13 | 16 |
| multiresponse-isotope-tukey-contrast-analysis | 1 | 4 | 9 |
| multivariate-dispersion-analysis | 1 | 2 | 8 |
| nested-random-intercept-binomial-count-model-analysis | 2 | 3 | 12 |
| penalized-binomial-mixed-model-sensitivity-analysis | 2 | 5 | 13 |
| poisson-log-fixed-effect-model-analysis | 1 | 1 | 7 |
| poisson-mixed-count-model-analysis | 1 | 7 | 12 |
| random-intercept-binomial-count-model-analysis | 2 | 10 | 17 |
| two-group-welch-audit | 1 | 6 | 6 |
| zero-inflated-binomial-mixed-model-analysis | 1 | 4 | 10 |

Total: 22 STAT-only families, 33 active source operations, 106 STAT steps, 222 author questions; all 22 remain execution-blocked. PREP/VIZ each have zero steps.

## Reproducible checks

Run `python3 -B .collective/artifacts/temporary/author_stat_o028.py --validate-only` for 22 individual generator `--check-manifest` checks plus the existing semantic-linter functions scoped to the STAT roster. No validator was modified.

Source scope: all active create_new STAT blocks selected from the frozen operation provenance were read with their exact line ranges. Locators, source IDs, source hashes, operation IDs and four frozen binding hashes are preserved. The source-specific stage citations are recorded in each manifest provenance.

## Semantic decisions

- Fits, summaries, diagnostics, EMMs, contrasts and extraction are separately observable. Contrast-only and diagnostic-only families never fit a new model. Nested binomial fitting excludes its separately cataloged diagnostic branches.
- Gamma duplicate fits consolidate once. Bray global/pairwise engines and binomial diagnostic alternatives are explicitly gated. glmmTMB direct diagnose is not falsely represented as DHARMa.
- Source letters use multcompView::multcompLetters on adjusted glht p-values; no emmGrid CLD is invented. Letters require resolved correction/family/estimability and mean nondetection, not equality.
- Local taxa, sites, groups, filenames, plot calls and saving settings are excluded. Factor normalization is an upstream precondition; diagnostic zero-rate and Welch test-sample handling remain within their narrowly accepted statistical contracts.
- The four critical design fields and every additional unknown remain null, singly author-linked and blocked. Semantic duplicates are consolidated with per-family roster rationale.
- Existing isotope-statistical-processing accepts nonempty response subsets; rejection is based on the supplied-model, fit-only, per-response bundle, interaction-grid or Welch contract mismatch, never a mandatory-all-four claim.

## Unverified scientific issues

Independent unit, replication, blocking, comparison family, unknown simulation and permutation settings, engine-default corrections, missing-data policy, response/cluster/grid identity and requested output extraction remain unverified author decisions. A Welch standalone-versus-upper-longitudinal inclusion decision remains unresolved without declaring Welch invalid. No model assumptions, estimates, p-values, source execution adoption, runtime package compatibility or scientific reproducibility were verified. O031 must independently inspect semantic equivalence before package generation.

## Files

The 22 catalog-selected STAT manifests and `atomic-analysis-review-statistics.json` are the deliverables. This report and the uniquely named temporary deterministic authoring helper provide reproducible static checks. Shared review-roster.json, frozen artifacts, tooling, source repositories and other authors’ files were not modified.

## Validation outcome

PASS: 22 generator manifest checks, 22 semantic-linter manifest checks and the 22-entry shard roster check. The four frozen artifact binding hashes match their actual files. All 14 distinct source file hashes match frozen provenance. All 95 exact design-parameter references in step parameters resolve to existing design leaves.

The authoring process is deterministic: compare SHA-256 values of the 22 assigned manifests, the shard roster and this report before and after rerunning the helper. No scientific calculation is part of this check.
