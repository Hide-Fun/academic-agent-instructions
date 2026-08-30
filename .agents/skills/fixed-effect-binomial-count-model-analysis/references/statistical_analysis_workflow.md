# 対象範囲

Fit a fixed-effect binomial success/failure model to validated count roles under an explicit design.

# 入力契約

Consume only the declared prepared data or supplied model roles. Match response/model/group identities and preserve the declared replication; no project pooling or implicit independent-row assumption is permitted. Supply a stable observation identifier where no natural row key exists; this is record identity only and never an independent experimental unit.

# 番号付きの原子的処理

## STAT-01 Declare coefficient priors

- 入力：declared group coefficient roles
- 操作：Construct the two source-specified prior rows for fixed-effect intercept and remaining fixed-effect coefficients.
- 出力：prior_specification
- 実行条件：The declared design is resolved and the required input is present.
- 停止条件：Stop if fixed-effect coefficient coding is unresolved or does not match the supplied prior scope.
- パラメータ：`parameters_by_step.STAT-01`

## STAT-02 Fit the declared model

- 入力：analysis_ready_data
- 操作：Fit the specified formula using the declared engine and explicit family/link arguments; do not add covariates, offsets, random effects, or package defaults.
- 出力：fitted_model
- 実行条件：The experimental-unit, replication, block and comparison decisions are resolved; response and predictor roles satisfy the formula.
- 停止条件：Stop for unresolved design, invalid response support, missing role mapping, or a failed fit; do not switch model branches in response to significance or convergence.
- パラメータ：`parameters_by_step.STAT-02`

# 出力契約

Return fitted_model. Required result columns distinguish source-retained fields from requested extraction metadata; unavailable inferential columns block the relevant extraction rather than being invented.

# 完了条件

Complete this static specification when each active source stage has coverage. Statistical execution remains blocked until every listed design decision is supplied; successful syntax validation does not establish scientific validity.

# 対象外

No random effects, diagnostics, contrasts or letter display; denominator construction is upstream.

# AUTHOR_INPUT_NEEDED

Resolve each author-input path exactly once before statistical execution. Do not choose the design from diagnostic p-values, convergence or significance.
