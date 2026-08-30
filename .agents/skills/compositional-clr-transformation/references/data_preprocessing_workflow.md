# 対象範囲

Add half the global minimum positive value to every composition entry, take natural logs and center each row. Use when this specific pseudocount CLR definition is scientifically justified.

# 入力契約

Supply composition_data using the semantic roles listed below. Resolve all input_preconditions before execution; unimplemented input safety checks are obligations on the supplied data, not additional transformation steps.

# 番号付きの原子的処理

## PREP-01 Represent the composition as a matrix

- 入力：composition_data
- 操作：Convert supplied composition values to a matrix without changing their numeric values.
- 出力：composition_matrix
- 実行条件：The stated input role is supplied and all referenced author decisions are resolved.
- 停止条件：Pause before execution if a required role or referenced input precondition remains unresolved; this gate is not an additional source-implemented audit.
- パラメータ：`parameters_by_step.PREP-01`

## PREP-02 Find the global positive minimum

- 入力：composition_matrix
- 操作：Take min over all entries greater than zero, with no missing-value argument supplied.
- 出力：minimum_positive
- 実行条件：The stated input role is supplied and all referenced author decisions are resolved.
- 停止条件：Pause before execution if a required role or referenced input precondition remains unresolved; this gate is not an additional source-implemented audit.
- パラメータ：`parameters_by_step.PREP-02`

## PREP-03 Derive the pseudocount

- 入力：minimum_positive
- 操作：Divide the global minimum positive value by two.
- 出力：pseudocount
- 実行条件：The stated input role is supplied and all referenced author decisions are resolved.
- 停止条件：Pause before execution if a required role or referenced input precondition remains unresolved; this gate is not an additional source-implemented audit.
- パラメータ：`parameters_by_step.PREP-03`

## PREP-04 Shift all composition values

- 入力：composition_matrix; pseudocount
- 操作：Add the pseudocount to every entry, not only to zeros.
- 出力：shifted_composition
- 実行条件：The stated input role is supplied and all referenced author decisions are resolved.
- 停止条件：Pause before execution if a required role or referenced input precondition remains unresolved; this gate is not an additional source-implemented audit.
- パラメータ：`parameters_by_step.PREP-04`

## PREP-05 Take natural logarithms

- 入力：shifted_composition
- 操作：Apply the natural logarithm elementwise.
- 出力：log_composition
- 実行条件：The stated input role is supplied and all referenced author decisions are resolved.
- 停止条件：Pause before execution if a required role or referenced input precondition remains unresolved; this gate is not an additional source-implemented audit.
- パラメータ：`parameters_by_step.PREP-05`

## PREP-06 Center each log-composition row

- 入力：log_composition
- 操作：Subtract each row mean from every entry of that row; no missing-value argument is supplied to rowMeans.
- 出力：clr_matrix
- 実行条件：The stated input role is supplied and all referenced author decisions are resolved.
- 停止条件：Pause before execution if a required role or referenced input precondition remains unresolved; this gate is not an additional source-implemented audit.
- パラメータ：`parameters_by_step.PREP-06`

# 出力契約

Return clr_matrix. Required fields are semantic roles; a null unique_key requires a separate identity decision and does not assert source-enforced uniqueness.

# 完了条件

The ordered transformations produce the declared output roles; preserve explicit source warnings/failure branches. This specification remains execution-blocked wherever an applicable author decision is unresolved.

# 対象外

Inference, drawing, acquisition, persistence and environment setup are excluded. Do not add source-absent correction, deduplication or missing-value imputation.

# AUTHOR_INPUT_NEEDED

Resolve each applicable structured question before execution. Confirm input admissibility independently where the source has no corresponding audit. Do not turn an unresolved policy into a default.
