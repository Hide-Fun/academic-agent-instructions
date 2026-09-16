# 対象範囲

Calculate separate total counts for two supplied denoised count tables. Use for side-by-side total inspection after confirming comparable stages and denominators; no numerical concordance test is implemented.

# 入力契約

Supply first_count_table, second_count_table using the semantic roles listed below. Resolve all input_preconditions before execution; unimplemented input safety checks are obligations on the supplied data, not additional transformation steps.

# 番号付きの原子的処理

## PREP-01 Convert the first count table

- 入力：first_count_table
- 操作：Call tibble_to_matrix using the sample_id role. Do not expand the helper internals.
- 出力：first_count_matrix
- 実行条件：The stated input role is supplied and all referenced author decisions are resolved.
- 停止条件：Pause before execution if a required role or referenced input precondition remains unresolved; this gate is not an additional source-implemented audit.
- パラメータ：`parameters_by_step.PREP-01`

## PREP-02 Total the first count matrix

- 入力：first_count_matrix
- 操作：Sum every matrix value with no explicit missing-value argument.
- 出力：first_total
- 実行条件：The stated input role is supplied and all referenced author decisions are resolved.
- 停止条件：Pause before execution if a required role or referenced input precondition remains unresolved; this gate is not an additional source-implemented audit.
- パラメータ：`parameters_by_step.PREP-02`

## PREP-03 Convert the second count table

- 入力：second_count_table
- 操作：Call the same tibble_to_matrix helper with its sample_id role.
- 出力：second_count_matrix
- 実行条件：The stated input role is supplied and all referenced author decisions are resolved.
- 停止条件：Pause before execution if a required role or referenced input precondition remains unresolved; this gate is not an additional source-implemented audit.
- パラメータ：`parameters_by_step.PREP-03`

## PREP-04 Total the second count matrix

- 入力：second_count_matrix
- 操作：Sum every matrix value with no explicit missing-value argument. Output it separately from the first total; the source performs no subtraction or tolerance decision.
- 出力：second_total
- 実行条件：The stated input role is supplied and all referenced author decisions are resolved.
- 停止条件：Pause before execution if a required role or referenced input precondition remains unresolved; this gate is not an additional source-implemented audit.
- パラメータ：`parameters_by_step.PREP-04`

# 出力契約

Return first_total, second_total. Required fields are semantic roles; a null unique_key requires a separate identity decision and does not assert source-enforced uniqueness.

# 完了条件

The ordered transformations produce the declared output roles; preserve explicit source warnings/failure branches. This specification remains execution-blocked wherever an applicable author decision is unresolved.

# 対象外

Automatic equality assertions, difference statistics, tolerance testing and stage execution are excluded.

# AUTHOR_INPUT_NEEDED

Resolve each applicable structured question before execution. Confirm input admissibility independently where the source has no corresponding audit. Do not turn an unresolved policy into a default.
