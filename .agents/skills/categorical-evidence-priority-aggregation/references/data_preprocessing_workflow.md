# 対象範囲

Reduce a set of evidence codes to the first supported priority state or its declared fallback. Use when categorical evidence has a confirmed code dictionary and ordered precedence.

# 入力契約

Supply evidence_code_set using the semantic roles listed below. Resolve all input_preconditions before execution; unimplemented input safety checks are obligations on the supplied data, not additional transformation steps.

# 番号付きの原子的処理

## PREP-01 Resolve the priority branch

- 入力：evidence_code_set
- 操作：Test membership in descending source priority and choose the first matching state; if no state matches, choose the declared fallback. This is one observable categorical reduction.
- 出力：aggregate_code
- 実行条件：The stated input role is supplied and all referenced author decisions are resolved.
- 停止条件：Pause before execution if a required role or referenced input precondition remains unresolved; this gate is not an additional source-implemented audit.
- パラメータ：`parameters_by_step.PREP-01`

# 出力契約

Return aggregate_code. Required fields are semantic roles; a null unique_key requires a separate identity decision and does not assert source-enforced uniqueness.

# 完了条件

The ordered transformations produce the declared output roles; preserve explicit source warnings/failure branches. This specification remains execution-blocked wherever an applicable author decision is unresolved.

# 対象外

Inference, drawing, acquisition, persistence and environment setup are excluded. Do not add source-absent correction, deduplication or missing-value imputation.

# AUTHOR_INPUT_NEEDED

Resolve each applicable structured question before execution. Confirm input admissibility independently where the source has no corresponding audit. Do not turn an unresolved policy into a default.
