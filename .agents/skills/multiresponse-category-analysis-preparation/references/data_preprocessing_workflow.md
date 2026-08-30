# 対象範囲

Classify observations into ordered comparison roles, audit the expected category set and prepare nonmissing response-wise tables with group counts. Use before comparing multiple measured responses under one category definition.

# 入力契約

Supply category_response_data using the semantic roles listed below. Resolve all input_preconditions before execution; unimplemented input safety checks are obligations on the supplied data, not additional transformation steps.

# 番号付きの原子的処理

## PREP-01 Classify comparison roles

- 入力：category_response_data
- 操作：Apply ordered category-pattern rules: first include the target pattern without the excluded case-insensitive tissue pattern, then the reference pattern; otherwise assign missing.
- 出力：classified_records
- 実行条件：The stated input role is supplied and all referenced author decisions are resolved.
- 停止条件：Pause before execution if a required role or referenced input precondition remains unresolved; this gate is not an additional source-implemented audit.
- パラメータ：`parameters_by_step.PREP-01`

## PREP-02 Remove unclassified observations

- 入力：classified_records
- 操作：Retain rows with nonmissing comparison_group.
- 出力：classified_subset
- 実行条件：The stated input role is supplied and all referenced author decisions are resolved.
- 停止条件：Pause before execution if a required role or referenced input precondition remains unresolved; this gate is not an additional source-implemented audit.
- パラメータ：`parameters_by_step.PREP-02`

## PREP-03 Order comparison-group levels

- 入力：classified_subset
- 操作：Encode comparison_group as a factor with the explicitly chosen reference/target order.
- 出力：analysis_categories
- 実行条件：The stated input role is supplied and all referenced author decisions are resolved.
- 停止条件：Pause before execution if a required role or referenced input precondition remains unresolved; this gate is not an additional source-implemented audit.
- パラメータ：`parameters_by_step.PREP-03`

## PREP-04 Extract observed category identities

- 入力：analysis_categories
- 操作：Select distinct original category values and extract the category vector.
- 出力：observed_category_set
- 実行条件：The stated input role is supplied and all referenced author decisions are resolved.
- 停止条件：Pause before execution if a required role or referenced input precondition remains unresolved; this gate is not an additional source-implemented audit.
- パラメータ：`parameters_by_step.PREP-04`

## PREP-05 Sort observed categories

- 入力：observed_category_set
- 操作：Sort the distinct observed category vector.
- 出力：sorted_observed_categories
- 実行条件：The stated input role is supplied and all referenced author decisions are resolved.
- 停止条件：Pause before execution if a required role or referenced input precondition remains unresolved; this gate is not an additional source-implemented audit.
- パラメータ：`parameters_by_step.PREP-05`

## PREP-06 Audit the expected category set

- 入力：sorted_observed_categories
- 操作：Require identity with the sorted declared expected category vector; stop if they differ.
- 出力：category_set_check
- 実行条件：The stated input role is supplied and all referenced author decisions are resolved.
- 停止条件：Pause before execution if a required role or referenced input precondition remains unresolved; this gate is not an additional source-implemented audit.
- パラメータ：`parameters_by_step.PREP-06`

## PREP-07 Assign each response role

- 入力：analysis_categories
- 操作：For each selected response, copy its values into value and set response_id to that response identity; retain all other columns.
- 出力：response_tables_before_missing_filter
- 実行条件：The stated input role is supplied and all referenced author decisions are resolved.
- 停止条件：Pause before execution if a required role or referenced input precondition remains unresolved; this gate is not an additional source-implemented audit.
- パラメータ：`parameters_by_step.PREP-07`

## PREP-08 Remove missing response values

- 入力：response_tables_before_missing_filter
- 操作：Independently for each response table retain nonmissing value rows.
- 出力：response_tables
- 実行条件：The stated input role is supplied and all referenced author decisions are resolved.
- 停止条件：Pause before execution if a required role or referenced input precondition remains unresolved; this gate is not an additional source-implemented audit.
- パラメータ：`parameters_by_step.PREP-08`

## PREP-09 Count retained rows by group

- 入力：response_tables
- 操作：For each response count rows by comparison_group, naming the result group_n. These are row counts, not proof of independent replication.
- 出力：long_group_counts
- 実行条件：The stated input role is supplied and all referenced author decisions are resolved.
- 停止条件：Pause before execution if a required role or referenced input precondition remains unresolved; this gate is not an additional source-implemented audit.
- パラメータ：`parameters_by_step.PREP-09`

## PREP-10 Pivot group counts to wide form

- 入力：long_group_counts
- 操作：Within each response pivot comparison_group into columns of group_n with zero fill.
- 出力：wide_group_counts
- 実行条件：The stated input role is supplied and all referenced author decisions are resolved.
- 停止条件：Pause before execution if a required role or referenced input precondition remains unresolved; this gate is not an additional source-implemented audit.
- パラメータ：`parameters_by_step.PREP-10`

## PREP-11 Assign semantic count-column names

- 入力：wide_group_counts
- 操作：Rename the two comparison-group count columns according to the declared output roles.
- 出力：response_group_counts
- 実行条件：The stated input role is supplied and all referenced author decisions are resolved.
- 停止条件：Pause before execution if a required role or referenced input precondition remains unresolved; this gate is not an additional source-implemented audit.
- パラメータ：`parameters_by_step.PREP-11`

# 出力契約

Return response_tables, response_group_counts. Required fields are semantic roles; a null unique_key requires a separate identity decision and does not assert source-enforced uniqueness.

# 完了条件

The ordered transformations produce the declared output roles; preserve explicit source warnings/failure branches. This specification remains execution-blocked wherever an applicable author decision is unresolved.

# 対象外

Inference, drawing, acquisition, persistence and environment setup are excluded. Do not add source-absent correction, deduplication or missing-value imputation.

# AUTHOR_INPUT_NEEDED

Resolve each applicable structured question before execution. Confirm input admissibility independently where the source has no corresponding audit. Do not turn an unresolved policy into a default.
