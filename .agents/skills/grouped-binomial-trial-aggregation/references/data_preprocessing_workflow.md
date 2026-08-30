# 対象範囲

Filter a declared control category and aggregate binary outcomes into successes and total trials. Use when each input row is a confirmed trial and the pooling policy is explicit.

# 入力契約

Supply binary_trials using the semantic roles listed below. Resolve all input_preconditions before execution; unimplemented input safety checks are obligations on the supplied data, not additional transformation steps.

# 番号付きの原子的処理

## PREP-01 Select the declared comparison group

- 入力：binary_trials
- 操作：Retain rows whose group is among the supplied inclusion values.
- 出力：selected_trials
- 実行条件：The stated input role is supplied and all referenced author decisions are resolved.
- 停止条件：Pause before execution if a required role or referenced input precondition remains unresolved; this gate is not an additional source-implemented audit.
- パラメータ：`parameters_by_step.PREP-01`

## PREP-02 Aggregate successes and trial rows

- 入力：selected_trials
- 操作：Group by group and compute sum(success) and n(); n counts rows, not only nonmissing outcomes. Do not reinterpret repeated rows as independent trials.
- 出力：grouped_trials
- 実行条件：The stated input role is supplied and all referenced author decisions are resolved.
- 停止条件：Pause before execution if a required role or referenced input precondition remains unresolved; this gate is not an additional source-implemented audit.
- パラメータ：`parameters_by_step.PREP-02`

# 出力契約

Return grouped_trials. Required fields are semantic roles; a null unique_key requires a separate identity decision and does not assert source-enforced uniqueness.

# 完了条件

The ordered transformations produce the declared output roles; preserve explicit source warnings/failure branches. This specification remains execution-blocked wherever an applicable author decision is unresolved.

# 対象外

Inference, drawing, acquisition, persistence and environment setup are excluded. Do not add source-absent correction, deduplication or missing-value imputation.

# AUTHOR_INPUT_NEEDED

Resolve each applicable structured question before execution. Confirm input admissibility independently where the source has no corresponding audit. Do not turn an unresolved policy into a default.
