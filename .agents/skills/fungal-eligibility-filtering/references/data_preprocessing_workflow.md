# 対象範囲

Select fungal identifications using an eligible-family authority with explicit order-level inclusions. Use when both the authority table and higher-taxon eligibility policy are supplied.

# 入力契約

Supply eligibility_authority, identifications using the semantic roles listed below. Resolve all input_preconditions before execution; unimplemented input safety checks are obligations on the supplied data, not additional transformation steps.

# 番号付きの原子的処理

## PREP-01 Deduplicate authority families

- 入力：eligibility_authority
- 操作：Select distinct family values from the supplied eligibility authority.
- 出力：distinct_authority_families
- 実行条件：The stated input role is supplied and all referenced author decisions are resolved.
- 停止条件：Pause before execution if a required role or referenced input precondition remains unresolved; this gate is not an additional source-implemented audit.
- パラメータ：`parameters_by_step.PREP-01`

## PREP-02 Remove missing authority families

- 入力：distinct_authority_families
- 操作：Retain only nonmissing family values.
- 出力：eligible_families
- 実行条件：The stated input role is supplied and all referenced author decisions are resolved.
- 停止条件：Pause before execution if a required role or referenced input precondition remains unresolved; this gate is not an additional source-implemented audit.
- パラメータ：`parameters_by_step.PREP-02`

## PREP-03 Apply the eligibility predicate

- 入力：identifications; eligible_families
- 操作：Keep records in kingdom Fungi whose family is in the authority or whose order is in the declared inclusion list.
- 出力：eligible_identifications
- 実行条件：The stated input role is supplied and all referenced author decisions are resolved.
- 停止条件：Pause before execution if a required role or referenced input precondition remains unresolved; this gate is not an additional source-implemented audit.
- パラメータ：`parameters_by_step.PREP-03`

# 出力契約

Return eligible_identifications. Required fields are semantic roles; a null unique_key requires a separate identity decision and does not assert source-enforced uniqueness.

# 完了条件

The ordered transformations produce the declared output roles; preserve explicit source warnings/failure branches. This specification remains execution-blocked wherever an applicable author decision is unresolved.

# 対象外

Inference, drawing, acquisition, persistence and environment setup are excluded. Do not add source-absent correction, deduplication or missing-value imputation.

# AUTHOR_INPUT_NEEDED

Resolve each applicable structured question before execution. Confirm input admissibility independently where the source has no corresponding audit. Do not turn an unresolved policy into a default.
