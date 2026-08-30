# 対象範囲

Select a declared sampling time, reshape carbon and nitrogen isotope responses and assign comparison labels. Use to prepare a time-restricted isotope audit input without fitting or plotting.

# 入力契約

Supply isotope_input using the semantic roles listed below. Resolve all input_preconditions before execution; unimplemented input safety checks are obligations on the supplied data, not additional transformation steps.

# 番号付きの原子的処理

## PREP-01 Apply the supplied isotope preparation helper

- 入力：isotope_input
- 操作：Apply the source preparation helper as an opaque upstream transformation; its internal contract is not present in this active block.
- 出力：prepared_isotope_data
- 実行条件：The stated input role is supplied and all referenced author decisions are resolved.
- 停止条件：Pause before execution if a required role or referenced input precondition remains unresolved; this gate is not an additional source-implemented audit.
- パラメータ：`parameters_by_step.PREP-01`

## PREP-02 Select the sampling time

- 入力：prepared_isotope_data
- 操作：Retain rows whose sampling_time equals the supplied target time.
- 出力：time_subset
- 実行条件：The stated input role is supplied and all referenced author decisions are resolved.
- 停止条件：Pause before execution if a required role or referenced input precondition remains unresolved; this gate is not an additional source-implemented audit.
- パラメータ：`parameters_by_step.PREP-02`

## PREP-03 Reshape isotope responses

- 入力：time_subset
- 操作：Pivot carbon and nitrogen isotope responses into response and value columns.
- 出力：long_isotope_subset
- 実行条件：The stated input role is supplied and all referenced author decisions are resolved.
- 停止条件：Pause before execution if a required role or referenced input precondition remains unresolved; this gate is not an additional source-implemented audit.
- パラメータ：`parameters_by_step.PREP-03`

## PREP-04 Remove missing isotope responses

- 入力：long_isotope_subset
- 操作：Retain rows with nonmissing value independently for each isotope response.
- 出力：complete_isotope_subset
- 実行条件：The stated input role is supplied and all referenced author decisions are resolved.
- 停止条件：Pause before execution if a required role or referenced input precondition remains unresolved; this gate is not an additional source-implemented audit.
- パラメータ：`parameters_by_step.PREP-04`

## PREP-05 Assign comparison display roles

- 入力：complete_isotope_subset
- 操作：Recode the declared reference group to its supplied display label while retaining other group labels.
- 出力：group_labeled_subset
- 実行条件：The stated input role is supplied and all referenced author decisions are resolved.
- 停止条件：Pause before execution if a required role or referenced input precondition remains unresolved; this gate is not an additional source-implemented audit.
- パラメータ：`parameters_by_step.PREP-05`

## PREP-06 Assign scientific isotope labels

- 入力：group_labeled_subset
- 操作：Recode the stable response identifiers to delta13C and delta15N labels.
- 出力：isotope_subset
- 実行条件：The stated input role is supplied and all referenced author decisions are resolved.
- 停止条件：Pause before execution if a required role or referenced input precondition remains unresolved; this gate is not an additional source-implemented audit.
- パラメータ：`parameters_by_step.PREP-06`

# 出力契約

Return isotope_subset. Required fields are semantic roles; a null unique_key requires a separate identity decision and does not assert source-enforced uniqueness.

# 完了条件

The ordered transformations produce the declared output roles; preserve explicit source warnings/failure branches. This specification remains execution-blocked wherever an applicable author decision is unresolved.

# 対象外

Inference, drawing, acquisition, persistence and environment setup are excluded. Do not add source-absent correction, deduplication or missing-value imputation.

# AUTHOR_INPUT_NEEDED

Resolve each applicable structured question before execution. Confirm input admissibility independently where the source has no corresponding audit. Do not turn an unresolved policy into a default.
