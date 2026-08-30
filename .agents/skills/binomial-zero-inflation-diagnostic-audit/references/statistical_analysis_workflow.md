# 対象範囲

Simulate residuals and test zero inflation in the supplied fitted binomial model; no observed-data transformation is an inference step.

# 入力契約

fitted_model is the sole computational input to DHARMa; analysis_ready_data and zero_rate_counts are associated observed-data evidence, never substituted for the fitted-model response or simulation result. PREP and STAT are independent branches sharing model/sample provenance; the source orders STAT before PREP.

# 番号付きの原子的処理

## STAT-01 Simulate model residuals

- 入力：fitted_model
- 操作：Simulate residuals with DHARMa::simulateResiduals using the author-supplied simulation configuration; retain the residual object without drawing a plot.
- 出力：simulated_residuals
- 実行条件：The declared design is resolved and the required input is present.
- 停止条件：Stop if seed, simulation count or fitted-model provenance is unresolved; plot rendering is outside this statistics contract.
- パラメータ：`parameters_by_step.STAT-01`

## STAT-02 Test zero inflation

- 入力：simulated_residuals
- 操作：Apply DHARMa::testZeroInflation to the simulated residual object.
- 出力：zero_inflation_diagnostic
- 実行条件：The declared design is resolved and the required input is present.
- 停止条件：Stop if residuals were not simulated from the declared model; do not infer an alternative design from the p-value.
- パラメータ：`parameters_by_step.STAT-02`

# 出力契約

Return simulated_residuals and zero_inflation_diagnostic only; observed zero_rate_counts remains a PREP output.

# 完了条件

Complete this static specification when each active source stage has coverage. Statistical execution remains blocked until every listed design decision is supplied; successful syntax validation does not establish scientific validity.

# 対象外

No rate calculation, classification, aggregation, model fitting, model replacement, contrast, letter display or plotting.

# AUTHOR_INPUT_NEEDED

Resolve each author-input path exactly once before statistical execution. Do not choose the design from diagnostic p-values, convergence or significance.
