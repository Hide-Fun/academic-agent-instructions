# 対象範囲

Fit a penalized binomial mixed-model sensitivity branch only after an explicit penalty or prior configuration is supplied.

# 入力契約

Consume only the declared prepared data or supplied model roles. Match response/model/group identities and preserve the declared replication; no project pooling or implicit independent-row assumption is permitted. Supply a stable observation identifier where no natural row key exists; this is record identity only and never an independent experimental unit.

# 番号付きの原子的処理

## STAT-01 Fit the declared model

- 入力：analysis_ready_data
- 操作：Fit the specified formula using the declared engine and explicit family/link arguments; do not add covariates, offsets, random effects, or package defaults.
- 出力：fitted_model
- 実行条件：The experimental-unit, replication, block and comparison decisions are resolved; response and predictor roles satisfy the formula.
- 停止条件：Stop for unresolved design, invalid response support, missing role mapping, or a failed fit; do not switch model branches in response to significance or convergence.
- パラメータ：`parameters_by_step.STAT-01`

## STAT-02 Construct all-pairs group contrasts

- 入力：fitted_model
- 操作：Construct multcomp::glht contrasts with multcomp::mcp(group = "Tukey") for the declared group comparison family; Tukey specifies the contrast matrix, not an assumed summary adjustment.
- 出力：contrast_object
- 実行条件：A compatible fitted model and an explicitly declared all-pairs group family are available.
- 停止条件：Stop for unresolved comparison family, non-estimable contrasts, or a requested conditional/interaction contrast not represented by this group-only model.
- パラメータ：`parameters_by_step.STAT-02`

## STAT-03 Summarize the group contrasts

- 入力：contrast_object
- 操作：Summarize the glht object using the author-confirmed adjustment; preserve the summary object without labelling absent intervals or raw p-values as source-retained.
- 出力：contrast_summary_object
- 実行条件：The declared design is resolved and the required input is present.
- 停止条件：Stop if adjustment or required extraction policy is unresolved, or contrasts are not estimable.
- パラメータ：`parameters_by_step.STAT-03`

## STAT-04 Extract the contrast summary table

- 入力：contrast_summary_object
- 操作：Use broom::tidy to extract the source contrast summary; apply the declared extraction policy for required intervals, unadjusted p-values and comparison metadata that the source does not explicitly request.
- 出力：contrast_summary
- 実行条件：The declared design is resolved and the required input is present.
- 停止条件：Stop if requested inference fields are absent or contrast identities are ambiguous; never manufacture unreported values.
- パラメータ：`parameters_by_step.STAT-04`

## STAT-05 Derive compact letters from adjusted contrasts

- 入力：contrast_summary with adjusted p-values and an unambiguous group-pair mapping
- 操作：Apply multcompView::multcompLetters to the named adjusted p-values after validating a collision-free semantic group-pair mapping. Shared letters mean nondetection at the stated adjustment and alpha, not equality. This is not an emmGrid CLD call.
- 出力：cld_table
- 実行条件：Letter annotations are explicitly requested; the comparison family, adjustment and pair mapping are resolved and every contrast is estimable.
- 停止条件：Block letters when comparison family, correction or annotation policy is unresolved, when contrasts are non-estimable, or when sanitized names collide; never interpret shared letters as equality.
- パラメータ：`parameters_by_step.STAT-05`

# 出力契約

Return fitted_model, contrast_summary, cld_table. Required result columns distinguish source-retained fields from requested extraction metadata; unavailable inferential columns block the relevant extraction rather than being invented. The source retains group letters; alpha, adjustment and family identity are required annotation metadata, not claimed source table columns.

# 完了条件

Complete this static specification when each active source stage has coverage. Statistical execution remains blocked until every listed design decision is supplied; successful syntax validation does not establish scientific validity.

# 対象外

Do not invent bglmer prior defaults, compare penalties automatically, fit an unpenalized branch, or choose this branch from convergence or significance. No diagnostic or EMM stage is present.

# AUTHOR_INPUT_NEEDED

Resolve each author-input path exactly once before statistical execution. Do not choose the design from diagnostic p-values, convergence or significance.
