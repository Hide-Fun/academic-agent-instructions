# 対象範囲

Declare category roles, audit block diversity and construct response-by-category input bundles. Use to prepare downstream analysis inputs without executing a model helper.

# 入力契約

Supply category_measurements using the semantic roles listed below. Resolve all input_preconditions before execution; unimplemented input safety checks are obligations on the supplied data, not additional transformation steps.

# 番号付きの原子的処理

## PREP-01 Declare category targets

- 入力：author-supplied category ontology
- 操作：Construct the ordered category target vector independently of filtering observations.
- 出力：category_targets
- 実行条件：The stated input role is supplied and all referenced author decisions are resolved.
- 停止条件：Pause before execution if a required role or referenced input precondition remains unresolved; this gate is not an additional source-implemented audit.
- パラメータ：`parameters_by_step.PREP-01`

## PREP-02 Apply category exclusions

- 入力：category_measurements
- 操作：Retain observations whose category does not match the supplied exclusion pattern.
- 出力：eligible_measurements
- 実行条件：The stated input role is supplied and all referenced author decisions are resolved.
- 停止条件：Pause before execution if a required role or referenced input precondition remains unresolved; this gate is not an additional source-implemented audit.
- パラメータ：`parameters_by_step.PREP-02`

## PREP-03 Count distinct blocks by category

- 入力：eligible_measurements
- 操作：Group by category and compute length(unique(block)); this expression includes a missing block as a distinct value.
- 出力：block_counts
- 実行条件：The stated input role is supplied and all referenced author decisions are resolved.
- 停止条件：Pause before execution if a required role or referenced input precondition remains unresolved; this gate is not an additional source-implemented audit.
- パラメータ：`parameters_by_step.PREP-03`

## PREP-04 Identify single-block categories

- 入力：block_counts
- 操作：Retain block_count equal to one.
- 出力：single_block_count_rows
- 実行条件：The stated input role is supplied and all referenced author decisions are resolved.
- 停止条件：Pause before execution if a required role or referenced input precondition remains unresolved; this gate is not an additional source-implemented audit.
- パラメータ：`parameters_by_step.PREP-04`

## PREP-05 Extract single-block category identifiers

- 入力：single_block_count_rows
- 操作：Extract the category vector for the downstream metadata branch.
- 出力：single_block_categories
- 実行条件：The stated input role is supplied and all referenced author decisions are resolved.
- 停止条件：Pause before execution if a required role or referenced input precondition remains unresolved; this gate is not an additional source-implemented audit.
- パラメータ：`parameters_by_step.PREP-05`

## PREP-06 Construct response-category combinations

- 入力：category_targets; eligible_measurements
- 操作：Construct the Cartesian product of category targets and selected response names, carrying the eligible measurement table as a list element.
- 出力：response_category_grid
- 実行条件：The stated input role is supplied and all referenced author decisions are resolved.
- 停止条件：Pause before execution if a required role or referenced input precondition remains unresolved; this gate is not an additional source-implemented audit.
- パラメータ：`parameters_by_step.PREP-06`

## PREP-07 Assign explanatory-role metadata

- 入力：response_category_grid; single_block_categories
- 操作：Record category as the explanatory role on both the single-block and other branches, exactly as the source. This does not select a model or infer block effects.
- 出力：grid_with_explanatory_role
- 実行条件：The stated input role is supplied and all referenced author decisions are resolved.
- 停止条件：Pause before execution if a required role or referenced input precondition remains unresolved; this gate is not an additional source-implemented audit.
- パラメータ：`parameters_by_step.PREP-07`

## PREP-08 Construct symbolic response metadata

- 入力：grid_with_explanatory_role
- 操作：Construct the response-name, tilde and explanatory-role text and parse it as symbolic metadata only; do not fit it.
- 出力：grid_with_rhs_metadata
- 実行条件：The stated input role is supplied and all referenced author decisions are resolved.
- 停止条件：Pause before execution if a required role or referenced input precondition remains unresolved; this gate is not an additional source-implemented audit.
- パラメータ：`parameters_by_step.PREP-08`

## PREP-09 Encode category factors in input tables

- 入力：grid_with_rhs_metadata
- 操作：Convert category to a factor within each data list element.
- 出力：category_factor_inputs
- 実行条件：The stated input role is supplied and all referenced author decisions are resolved.
- 停止条件：Pause before execution if a required role or referenced input precondition remains unresolved; this gate is not an additional source-implemented audit.
- パラメータ：`parameters_by_step.PREP-09`

## PREP-10 Encode block factors in input tables

- 入力：category_factor_inputs
- 操作：Convert block to a factor within each data list element.
- 出力：block_factor_inputs
- 実行条件：The stated input role is supplied and all referenced author decisions are resolved.
- 停止条件：Pause before execution if a required role or referenced input precondition remains unresolved; this gate is not an additional source-implemented audit.
- パラメータ：`parameters_by_step.PREP-10`

## PREP-11 Apply the declared per-category table helper

- 入力：block_factor_inputs
- 操作：Call filter_data with each prepared table and its target category; leave the helper boundary explicit because its internal contract is not provided by this active block.
- 出力：category_response_inputs
- 実行条件：The stated input role is supplied and all referenced author decisions are resolved.
- 停止条件：Pause before execution if a required role or referenced input precondition remains unresolved; this gate is not an additional source-implemented audit.
- パラメータ：`parameters_by_step.PREP-11`

# 出力契約

Return category_response_inputs, single_block_categories. Required fields are semantic roles; a null unique_key requires a separate identity decision and does not assert source-enforced uniqueness.

# 完了条件

The ordered transformations produce the declared output roles; preserve explicit source warnings/failure branches. This specification remains execution-blocked wherever an applicable author decision is unresolved.

# 対象外

Model fitting, model selection, inference, diagnostics and the unresolved external analysis helper are excluded; symbolic response metadata does not authorize them.

# AUTHOR_INPUT_NEEDED

Resolve each applicable structured question before execution. Confirm input admissibility independently where the source has no corresponding audit. Do not turn an unresolved policy into a default.
