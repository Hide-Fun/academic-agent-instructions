# 対象範囲

Fit and evaluate source-compatible mixed models over declared isotope response roles, with diagnostics and contrasts governed by one explicit design.

# 入力契約

Consume only the declared prepared data or supplied model roles. Match response/model/group identities and preserve the declared replication; no project pooling or implicit independent-row assumption is permitted. Supply a stable observation identifier where no natural row key exists; this is record identity only and never an independent experimental unit.

# 番号付きの原子的処理

## STAT-01 Fit one Gaussian model per response

- 入力：analysis_ready_data
- 操作：Fit the specified formula using the declared engine and explicit family/link arguments; do not add covariates, offsets, random effects, or package defaults.
- 出力：fitted_model
- 実行条件：The experimental-unit, replication, block and comparison decisions are resolved; response and predictor roles satisfy the formula.
- 停止条件：Stop for unresolved design, invalid response support, missing role mapping, or a failed fit; do not switch model branches in response to significance or convergence.
- パラメータ：`parameters_by_step.STAT-01`

## STAT-02 Estimate group marginal means per response

- 入力：response-indexed fitted models
- 操作：Call emmeans::emmeans(model, ~ group) for each fitted response model using the declared group grid and EMM settings.
- 出力：response_emm_grids
- 実行条件：The declared design is resolved and the required input is present.
- 停止条件：Stop for unresolved grid, response/model alignment or non-estimable group means.
- パラメータ：`parameters_by_step.STAT-02`

## STAT-03 Simulate model residuals

- 入力：fitted_model
- 操作：Simulate residuals with DHARMa::simulateResiduals using the author-supplied simulation configuration; retain the residual object without drawing a plot.
- 出力：simulated_residuals
- 実行条件：The declared design is resolved and the required input is present.
- 停止条件：Stop if seed, simulation count or fitted-model provenance is unresolved; plot rendering is outside this statistics contract.
- パラメータ：`parameters_by_step.STAT-03`

## STAT-04 Extract conditional model coefficients

- 入力：aligned response-indexed fitted models
- 操作：Apply broom.mixed::tidy(model, effects = "fixed", component = "cond") independently to each model.
- 出力：conditional_coefficient_tables
- 実行条件：The declared design is resolved and the required input is present.
- 停止条件：Stop if response/model identity or supported model component is unresolved.
- パラメータ：`parameters_by_step.STAT-04`

## STAT-05 Annotate conditional fixed-effect rows

- 入力：conditional_coefficient_tables and aligned response/group-count bundles
- 操作：Attach response identity, fixed_effect result type, model family, rows used and supplied group counts without changing coefficient estimates.
- 出力：fixed_effect_rows
- 実行条件：The declared design is resolved and the required input is present.
- 停止条件：Stop if bundles are misaligned; upstream counts are not asserted to be independent replicates.
- パラメータ：`parameters_by_step.STAT-05`

## STAT-06 Summarize marginal means with inference

- 入力：response_emm_grids and aligned metadata
- 操作：Call summary(emm_grid, infer = c(TRUE, TRUE)) per response to request confidence intervals and tests for the declared EMM settings.
- 出力：emm_inference_objects
- 実行条件：The declared design is resolved and the required input is present.
- 停止条件：Stop if EMMs are non-estimable or scale and confidence settings are unresolved.
- パラメータ：`parameters_by_step.STAT-06`

## STAT-07 Annotate marginal-mean summary rows

- 入力：emm_inference_objects and aligned response/group-count bundles
- 操作：Convert summaries to tabular rows with response identity, emmean result type, model family, rows used and supplied group counts.
- 出力：emm_summary_rows
- 実行条件：The declared design is resolved and the required input is present.
- 停止条件：Stop if model, response table and group counts are misaligned.
- パラメータ：`parameters_by_step.STAT-07`

## STAT-08 Combine fixed-effect and EMM summaries

- 入力：fixed_effect_rows and emm_summary_rows
- 操作：Concatenate fixed-effect and EMM rows using an explicit result_type discriminator, preserving response identity and the distinct meanings of coefficient and mean estimates.
- 出力：model_summary_table
- 実行条件：The declared design is resolved and the required input is present.
- 停止条件：Stop if effect and EMM records lose their result-type identity.
- パラメータ：`parameters_by_step.STAT-08`

## STAT-09 Construct response-wise Tukey EMM contrasts

- 入力：response_emm_grids
- 操作：Apply pairs(emm_grid, adjust = "tukey") within each declared response-specific all-pairs group family.
- 出力：response_contrast_objects
- 実行条件：The declared design is resolved and the required input is present.
- 停止条件：Stop for undefined response-specific families or non-estimable contrasts.
- パラメータ：`parameters_by_step.STAT-09`

## STAT-10 Summarize response-wise contrast uncertainty

- 入力：response_contrast_objects and aligned metadata
- 操作：Call summary(contrast, infer = c(TRUE, TRUE)) per response to request intervals and adjusted tests.
- 出力：contrast_inference_objects
- 実行条件：The declared design is resolved and the required input is present.
- 停止条件：Stop if requested unadjusted p-values or scale metadata lack an approved extraction policy.
- パラメータ：`parameters_by_step.STAT-10`

## STAT-11 Annotate response-wise contrast inference

- 入力：contrast_inference_objects and aligned response/group-count bundles
- 操作：Attach response identity, model family, rows used and supplied group counts to the source-returned contrast inference.
- 出力：response_contrast_summaries
- 実行条件：The declared design is resolved and the required input is present.
- 停止条件：Stop if response or group-count alignment is not one-to-one.
- パラメータ：`parameters_by_step.STAT-11`

## STAT-12 Coerce response contrast summaries to tables

- 入力：response_contrast_summaries
- 操作：Apply tibble::as_tibble separately to each response contrast summary without changing its inference values.
- 出力：response_contrast_tables
- 実行条件：The declared design is resolved and the required input is present.
- 停止条件：Stop if result columns cannot be mapped to the declared output contract.
- パラメータ：`parameters_by_step.STAT-12`

## STAT-13 Combine response contrast summaries

- 入力：response_contrast_tables
- 操作：Concatenate response contrast tables while preserving response_id and comparison_family_id.
- 出力：contrast_table
- 実行条件：The declared design is resolved and the required input is present.
- 停止条件：Stop if response or comparison-family keys collide.
- パラメータ：`parameters_by_step.STAT-13`

# 出力契約

Return fitted_model, simulated_residuals, model_summary_table, contrast_table. Required result columns distinguish source-retained fields from requested extraction metadata; unavailable inferential columns block the relevant extraction rather than being invented.

# 完了条件

Complete this static specification when each active source stage has coverage. Statistical execution remains blocked until every listed design decision is supplied; successful syntax validation does not establish scientific validity.

# 対象外

No CLD, no automatic response discovery, no reference normalization or data transformation. Source response names and fixed group labels are semantic roles, not a requirement to provide all isotope responses.

# AUTHOR_INPUT_NEEDED

Resolve each author-input path exactly once before statistical execution. Do not choose the design from diagnostic p-values, convergence or significance.
