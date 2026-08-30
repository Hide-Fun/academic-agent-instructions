# 対象範囲

Fit and diagnose a zero-inflated binomial mixed model while explicitly preserving that its random-effect structure may differ from the base model.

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

## STAT-02 Simulate model residuals

- 入力：fitted_model
- 操作：Simulate residuals with DHARMa::simulateResiduals using the author-supplied simulation configuration; retain the residual object without drawing a plot.
- 出力：simulated_residuals
- 実行条件：The declared design is resolved and the required input is present.
- 停止条件：Stop if seed, simulation count or fitted-model provenance is unresolved; plot rendering is outside this statistics contract.
- パラメータ：`parameters_by_step.STAT-02`

## STAT-03 Test zero inflation

- 入力：simulated_residuals
- 操作：Apply DHARMa::testZeroInflation to the simulated residual object.
- 出力：zero_inflation_diagnostic
- 実行条件：The declared design is resolved and the required input is present.
- 停止条件：Stop if residuals were not simulated from the declared model; do not infer an alternative design from the p-value.
- パラメータ：`parameters_by_step.STAT-03`

## STAT-04 Check model overdispersion

- 入力：fitted_model
- 操作：Apply performance::check_overdispersion to the supplied fitted model; retain the diagnostic object.
- 出力：overdispersion_diagnostic
- 実行条件：The declared design is resolved and the required input is present.
- 停止条件：Stop if the fitted model is unsupported; a diagnostic p-value never chooses the design or replacement model.
- パラメータ：`parameters_by_step.STAT-04`

# 出力契約

Return fitted_model, simulated_residuals, zero_inflation_diagnostic, overdispersion_diagnostic. Required result columns distinguish source-retained fields from requested extraction metadata; unavailable inferential columns block the relevant extraction rather than being invented.

# 完了条件

Complete this static specification when each active source stage has coverage. Statistical execution remains blocked until every listed design decision is supplied; successful syntax validation does not establish scientific validity.

# 対象外

This one-intercept zero-inflated model changes the random-effect structure relative to the separately cataloged two-intercept base model; do not call it a one-factor sensitivity comparison. No base-model fitting, contrasts, letters or diagnostic plots.

# AUTHOR_INPUT_NEEDED

Resolve each author-input path exactly once before statistical execution. Do not choose the design from diagnostic p-values, convergence or significance.
