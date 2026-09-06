---
name: glm-glmm-modeling
description: Build and revise user-confirmed GLM or GLMM models in three interactive steps, show model summaries and DHARMa diagnostics, then export an approved model and emmeans comparisons. Use for binomial, count, or positive continuous responses with optional random effects, dispersion, zero inflation, and priors.
---

# GLM / GLMM modeling

Use one single-project analysis at a time. This Skill combines preparation, fitting, diagnostics, revision, and approved-model comparisons. It does not select a model automatically from significance or diagnostic p-values.

Read [the three-step workflow](references/workflow.md) first. Use [decision guidance](references/decisions.md) for recommendations and [the R interface](references/r-interface.md) when executing. The [parameter template](references/parameters.json) records proposals separately from confirmed choices.

## Interview and execution gates

Use the grilling interview format: ask the currently answerable questions together, number them, and attach a recommendation with its reason. Questions depending on an unanswered choice belong to the next round. Inspect discoverable facts yourself; the user decides scientific choices. This pattern is self-contained and does not require installing another Skill.

```text
❓ Q1 — モデル式: 実験単位と反復構造に対して、このformulaでよいですか？
➡️ 推奨: <formulaと理由。不明な研究デザインは推測しない>

❓ Q2 — 応答分布とlink: この応答の生成過程に合う候補を採用しますか？
➡️ 推奨: <family / linkと理由>
```

Wait for answers. Do not treat recommendations, silence, a constructor default, or a synthetic-example confirmation as consent. Record the actual answer and the exact choices it approves.

First reuse actual answers already provided for the same data, specification and applicable model revision. Ask only about unresolved or changed choices, grouping independent questions into one round. A request to resume is not a reason to repeat answered questions. Do not manufacture confirmation flags or apply consent to a different revision; the displayed-model approval and stage contracts below still apply.

1. **Basic model.** Confirm preparation, research design, `formula`, `family`, `link`, and the complete base specification. Fit only after confirmation. Show `summary(mod)`, the DHARMa residual plot, diagnostic table and fit warnings. The real API is `DHARMa::simulateResiduals()` (plural).
2. **Review and update.** Explain the diagnostics and review the recorded choices for overdispersion, the mean/random structure, `dispformula`, `ziformula`, and priors. Ask only about unresolved choices or changes warranted by the new evidence. Do not add a component because a test is significant. Show the confirmed second-stage summary and diagnostics. Reuse a valid fit and its saved diagnostics only when data, specification and recorded computation conditions are identical; otherwise refit. A diagnostic concern can request a refit with an explicit reason. Reuse still creates a second-stage revision with its computation source recorded. Repeat this stage as needed. Require an explicit **OK for this displayed model revision** before proceeding; reuse an existing OK for that exact revision on resume.
3. **Compare and save.** For the approved second-stage model, confirm the EMM targets, `by` families, covariate settings, scale, weights and model component. Propose pairwise Tukey adjustment by default. Run `emmeans` and save the fitted-model RDS, `broom.mixed::tidy()` CSV, EMM CSV and pairwise-comparison CSV in a new output directory. Keep decisions, diagnostic evidence and session versions with them.

`glm_glmm_confirm()` records caller-supplied consent; it cannot authenticate a human. Set its confirmation flag only from an actual user answer. Spec/data hashes and model revisions prevent accidental reuse after changes. Neither step1 nor step2 exports final comparisons.

## Execution resources

- [Project script template](references/project-template.md): initialize a standalone analysis directory with editable settings and separate Step 1/2/3 scripts. Use this for a real project; keep every consent field unconfirmed until the actual answer arrives.
- `scripts/glm_glmm_modeling.R`: staged GLM/GLMM fitting through `glmmTMB`, DHARMa, revision checks and final export. A fixed-only formula is a GLM even though the engine is named glmmTMB.
- `scripts/glm_glmm_preparation.R`: optional explicit success/trial conversion and binary-trial aggregation. Never invent a denominator or round proportions into counts.
- [Synthetic example](references/example.md): runnable demonstration with fictional data, not permission to approve real models.
- [Migration](references/migration.md): the 15 retired entrypoints and intentional changes in engines and comparisons. LM/LMM isotope analysis remains in `isotope-statistical-processing`.

No package installation, original-study execution, global setup or external upload is implicit. Missing dependencies, failed fits, unsupported settings and incomplete diagnostics are reported, not silently replaced with another method. Candidate checkpoints and model RDS files may contain the input data; save them only to the agreed local destination, not automatically into Git.
