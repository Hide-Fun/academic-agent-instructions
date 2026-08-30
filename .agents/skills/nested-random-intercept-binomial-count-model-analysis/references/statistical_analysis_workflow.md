# 対象範囲

Fit a binomial success/failure model with two declared nested or crossed random-intercept roles and compute its bound Tukey contrast.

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
- 出力：contrast_summary
- 実行条件：The declared design is resolved and the required input is present.
- 停止条件：Stop if adjustment or required extraction policy is unresolved, or contrasts are not estimable.
- パラメータ：`parameters_by_step.STAT-03`

# 出力契約

Return fitted_model, contrast_summary. Required result columns distinguish source-retained fields from requested extraction metadata; unavailable inferential columns block the relevant extraction rather than being invented.

# 完了条件

Complete this static specification when each active source stage has coverage. Statistical execution remains blocked until every listed design decision is supplied; successful syntax validation does not establish scientific validity.

# 対象外

The formula has two additive random intercepts; nesting versus crossing is not inferred from labels. Separately cataloged zero-inflation/overdispersion diagnostics and alternative zero-inflated fitting are excluded; no CLD.

# AUTHOR_INPUT_NEEDED

Resolve each author-input path exactly once before statistical execution. Do not choose the design from diagnostic p-values, convergence or significance.
