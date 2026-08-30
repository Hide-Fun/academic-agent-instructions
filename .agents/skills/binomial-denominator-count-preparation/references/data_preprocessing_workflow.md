# 対象範囲

Treat a supplied percentage measurement as a success count under an explicitly confirmed denominator and audit approximate integrality. Use only when the measurement process supports that denominator interpretation.

# 入力契約

Supply percentage_observations using the semantic roles listed below. Resolve all input_preconditions before execution; unimplemented input safety checks are obligations on the supplied data, not additional transformation steps.

# 番号付きの原子的処理

## PREP-01 Assign the success-count role

- 入力：percentage_observations
- 操作：Copy percentage into success_count without rescaling or rounding.
- 出力：success_counts
- 実行条件：The stated input role is supplied and all referenced author decisions are resolved.
- 停止条件：Pause before execution if a required role or referenced input precondition remains unresolved; this gate is not an additional source-implemented audit.
- パラメータ：`parameters_by_step.PREP-01`

## PREP-02 Derive the complementary count

- 入力：success_counts
- 操作：Subtract success_count from the source denominator assumption.
- 出力：complementary_counts
- 実行条件：The stated input role is supplied and all referenced author decisions are resolved.
- 停止条件：Pause before execution if a required role or referenced input precondition remains unresolved; this gate is not an additional source-implemented audit.
- パラメータ：`parameters_by_step.PREP-02`

## PREP-03 Convert character fields to factors

- 入力：complementary_counts
- 操作：Convert every character column to a factor.
- 出力：denominator_counts
- 実行条件：The stated input role is supplied and all referenced author decisions are resolved.
- 停止条件：Pause before execution if a required role or referenced input precondition remains unresolved; this gate is not an additional source-implemented audit.
- パラメータ：`parameters_by_step.PREP-03`

## PREP-04 Audit approximate integer successes

- 入力：denominator_counts
- 操作：Warn if any absolute difference between success_count and round(success_count) exceeds the tolerance; omit missing values in any. Do not round or remove records.
- 出力：integrality_audit
- 実行条件：The stated input role is supplied and all referenced author decisions are resolved.
- 停止条件：Pause before execution if a required role or referenced input precondition remains unresolved; this gate is not an additional source-implemented audit.
- パラメータ：`parameters_by_step.PREP-04`

# 出力契約

Return denominator_counts, integrality_audit. Required fields are semantic roles; a null unique_key requires a separate identity decision and does not assert source-enforced uniqueness.

# 完了条件

The ordered transformations produce the declared output roles; preserve explicit source warnings/failure branches. This specification remains execution-blocked wherever an applicable author decision is unresolved.

# 対象外

Inference, drawing, acquisition, persistence and environment setup are excluded. Do not add source-absent correction, deduplication or missing-value imputation.

# AUTHOR_INPUT_NEEDED

Resolve each applicable structured question before execution. Confirm input admissibility independently where the source has no corresponding audit. Do not turn an unresolved policy into a default.
