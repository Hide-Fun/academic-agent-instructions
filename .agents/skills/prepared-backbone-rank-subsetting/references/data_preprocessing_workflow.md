# 対象範囲

Filter a prepared taxonomy backbone by one rank/value and retain taxon identities, authority links and lineage fields. Use for a rank-restricted taxonomy subset without downloading or rebuilding a backbone.

# 入力契約

Supply prepared_backbone using the semantic roles listed below. Resolve all input_preconditions before execution; unimplemented input safety checks are obligations on the supplied data, not additional transformation steps.

# 番号付きの原子的処理

## PREP-01 Filter the selected rank value

- 入力：prepared_backbone
- 操作：Retain rows whose selected rank field equals the supplied target value.
- 出力：rank_filtered_backbone
- 実行条件：The stated input role is supplied and all referenced author decisions are resolved.
- 停止条件：Pause before execution if a required role or referenced input precondition remains unresolved; this gate is not an additional source-implemented audit.
- パラメータ：`parameters_by_step.PREP-01`

## PREP-02 Retain identity and lineage roles

- 入力：rank_filtered_backbone
- 操作：Select taxon identity, accepted and original usage linkage, status, canonical name, rank and the contiguous lineage field range. Do not resolve synonyms or validate links here.
- 出力：rank_subset
- 実行条件：The stated input role is supplied and all referenced author decisions are resolved.
- 停止条件：Pause before execution if a required role or referenced input precondition remains unresolved; this gate is not an additional source-implemented audit.
- パラメータ：`parameters_by_step.PREP-02`

# 出力契約

Return rank_subset. Required fields are semantic roles; a null unique_key requires a separate identity decision and does not assert source-enforced uniqueness.

# 完了条件

The ordered transformations produce the declared output roles; preserve explicit source warnings/failure branches. This specification remains execution-blocked wherever an applicable author decision is unresolved.

# 対象外

Inference, drawing, acquisition, persistence and environment setup are excluded. Do not add source-absent correction, deduplication or missing-value imputation.

# AUTHOR_INPUT_NEEDED

Resolve each applicable structured question before execution. Confirm input admissibility independently where the source has no corresponding audit. Do not turn an unresolved policy into a default.
