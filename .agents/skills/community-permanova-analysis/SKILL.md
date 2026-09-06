---
name: community-permanova-analysis
description: Run explicitly selected community PERMANOVA or pairwise permutation tests on prepared distances or raw Bray composition, preserving the chosen engine, blocked exchangeability, separate-predictor interpretation and multiplicity scope. Use for overall, pairwise or separate single-predictor community tests, not distance calculation or joint multivariable model selection.
---

# Community PERMANOVA and permutation comparisons

Select the requested mode from the input and scientific question. These are alternative contracts, not steps of one default testing pipeline. Read only the selected workflow and its paired parameters.

| Mode | When to use | Workflow | Parameters |
| --- | --- | --- | --- |
| `single-predictor` | Separate tests of two supplied predictors on prepared Bray distance; neither is adjusted for the other | [Workflow](references/modes/single-predictor/statistical_analysis_workflow.md) | [Parameters](references/modes/single-predictor/statistical_analysis_params.json) |
| `blocked-overall` | Overall group effect on a supplied distance with within-block permutations | [Workflow](references/modes/blocked-overall/statistical_analysis_workflow.md) | [Parameters](references/modes/blocked-overall/statistical_analysis_params.json) |
| `blocked-pairwise` | Declared pairwise groups with within-block permutations and BH within one distance | [Workflow](references/modes/blocked-pairwise/statistical_analysis_workflow.md) | [Parameters](references/modes/blocked-pairwise/statistical_analysis_params.json) |
| `raw-bray` | Raw-composition Bray global PERMANOVA, pairwise permutation MANOVA, or pairwise Adonis with its declared correction | [Workflow](references/modes/raw-bray/statistical_analysis_workflow.md) | [Parameters](references/modes/raw-bray/statistical_analysis_params.json) |

## Execute the selected contract

1. Establish the experimental unit, metadata/distance alignment, distance geometry, predictor or group roles, comparison family, block restrictions, seed and permutation count. Reuse unchanged choices already recorded by the user or project.
2. Record the mode and, for `raw-bray`, the exact analysis branch and requested corrections. Do not choose modes, restrictions or corrections from p-values, and do not run all branches automatically.
3. Resolve applicable null bindings and `author_input_needed` fields before dependent inference. Preserve their `execution_readiness` conditions; continue independent inspection while an input is missing. Structural validity is not scientific validation.
4. Implement the selected workflow in the target project's reproducible analysis code. Preserve the selected engine and result fields. The bundled files specify procedures; they are not a numerical analysis runner.
5. Check input alignment and retained observations, successful fits, term/contrast identities, permutation restrictions on each pairwise subset and the exact multiplicity family. Report failed or unavailable tests without inventing results.

## Preserve mode boundaries

- `single-predictor` uses separate `adonis2` fits; do not describe these as a joint model or adjusted effects.
- `blocked-overall` uses `adonis2` with the declared within-block design.
- `blocked-pairwise` uses `pairwiseAdonis::pairwise.adonis2`, distance-order-derived seed and BH across retained pairwise Model rows within a single distance. Do not pool distances or discard failed comparisons before correction without resolving the family.
- `raw-bray` preserves `adonis2`, `pairwise.perm.manova` and `pairwise.adonis` as distinct explicitly selected branches, including their original correction and seed contracts. This mode does not grant an unrestricted-permutation default.
- Keep distance calculation, dispersion tests and ordination outside this skill. Do not trigger extra analysis merely because this entrypoint contains multiple modes.

Return the requested test tables with mode, engine, distance, unit, restriction, seed, permutation count and correction scope. Mode directories retain original provenance and all three module contracts for inspection; out-of-scope modules are not additional work.
