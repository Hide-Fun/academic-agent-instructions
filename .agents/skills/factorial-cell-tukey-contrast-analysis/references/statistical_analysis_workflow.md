# 対象範囲

Compute all-cell Tukey contrasts for a supplied compatible factorial or cell-label model under a declared comparison family.

# 入力契約

Consume only the declared prepared data or supplied model roles. Match response/model/group identities and preserve the declared replication; no project pooling or implicit independent-row assumption is permitted.

# 番号付きの原子的処理

## STAT-01 Choose the supplied-model grid contract

- 入力：fitted_models indexed by response_id
- 操作：Select combined_cell or factorial_cells from the supplied model design, never by AIC, p-value or the spelling of a model label.
- 出力：selected_grid_contract
- 実行条件：The declared design is resolved and the required input is present.
- 停止条件：Stop if model-grid correspondence or requested conditional comparison direction is unresolved.
- パラメータ：`parameters_by_step.STAT-01`

## STAT-02 Estimate all-cell marginal means

- 入力：fitted_models and selected_grid_contract
- 操作：Use emmeans::emmeans(model, ~ cell_group) for a combined-cell model or emmeans::emmeans(model, ~ factor_a * factor_b) for a factorial model; do not collapse an interaction to marginal main effects.
- 出力：emm_grid
- 実行条件：The declared design is resolved and the required input is present.
- 停止条件：Stop if cells are non-estimable or the request requires conditional simple effects outside this all-cell contract.
- パラメータ：`parameters_by_step.STAT-02`

## STAT-03 Compute all-cell Tukey contrasts

- 入力：emm_grid
- 操作：Apply pairs(emm_grid, adjust = "tukey") to the complete declared EMM family.
- 出力：cell_contrasts
- 実行条件：The declared design is resolved and the required input is present.
- 停止条件：Stop if the declared family is not all pairwise comparisons within the same EMM grid or contrasts are non-estimable.
- パラメータ：`parameters_by_step.STAT-03`

## STAT-04 Extract each all-cell contrast table

- 入力：cell_contrasts
- 操作：Coerce each pairs result to a tibble without inventing unreturned inference columns.
- 出力：cell_contrast_tables
- 実行条件：The declared design is resolved and the required input is present.
- 停止条件：Stop if required interval or raw-p fields have no declared extraction policy.
- パラメータ：`parameters_by_step.STAT-04`

## STAT-05 Attach response identity to cell contrasts

- 入力：cell_contrast_tables
- 操作：Attach the supplied response_id to each contrast row and place it before the contrast identifier.
- 出力：response_cell_contrast_tables
- 実行条件：The declared design is resolved and the required input is present.
- 停止条件：Stop if a response/model identity is ambiguous.
- パラメータ：`parameters_by_step.STAT-05`

## STAT-06 Combine all-cell contrast tables

- 入力：response_cell_contrast_tables
- 操作：Concatenate the response-labelled contrast tables while preserving distinct comparison-family identities.
- 出力：cell_contrast_table
- 実行条件：The declared design is resolved and the required input is present.
- 停止条件：Stop if concatenation loses response or comparison-family identity.
- パラメータ：`parameters_by_step.STAT-06`

# 出力契約

Return emm_grid, cell_contrast_table. Required result columns distinguish source-retained fields from requested extraction metadata; unavailable inferential columns block the relevant extraction rather than being invented.

# 完了条件

Complete this static specification when each active source stage has coverage. Statistical execution remains blocked until every listed design decision is supplied; successful syntax validation does not establish scientific validity.

# 対象外

Model fitting, AIC selection, conditional simple-effect computation and CLD are excluded. A conditional request requires a different accepted contract.

# AUTHOR_INPUT_NEEDED

Resolve each author-input path exactly once before statistical execution. Do not choose the design from diagnostic p-values, convergence or significance.
