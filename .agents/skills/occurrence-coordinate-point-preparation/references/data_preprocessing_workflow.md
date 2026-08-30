# 対象範囲

Bind occurrence tables, retain nonmissing latitude, derive italic label text and create longitude-latitude points in EPSG 4326. Use when coordinate validity is already established upstream.

# 入力契約

Supply occurrence_tables using the semantic roles listed below. Resolve all input_preconditions before execution; unimplemented input safety checks are obligations on the supplied data, not additional transformation steps.

# 番号付きの原子的処理

## PREP-01 Bind occurrence tables

- 入力：occurrence_tables
- 操作：Bind supplied tables by rows without inventing duplicate resolution.
- 出力：bound_occurrences
- 実行条件：The stated input role is supplied and all referenced author decisions are resolved.
- 停止条件：Pause before execution if a required role or referenced input precondition remains unresolved; this gate is not an additional source-implemented audit.
- パラメータ：`parameters_by_step.PREP-01`

## PREP-02 Remove missing latitudes

- 入力：bound_occurrences
- 操作：Keep only rows with nonmissing latitude; the source does not test longitude, ranges or finiteness.
- 出力：latitude_complete_occurrences
- 実行条件：The stated input role is supplied and all referenced author decisions are resolved.
- 停止条件：Pause before execution if a required role or referenced input precondition remains unresolved; this gate is not an additional source-implemented audit.
- パラメータ：`parameters_by_step.PREP-02`

## PREP-03 Decorate taxon display labels

- 入力：latitude_complete_occurrences
- 操作：Surround display_taxon with one asterisk on each side, preserving the original taxon identity.
- 出力：labeled_occurrences
- 実行条件：The stated input role is supplied and all referenced author decisions are resolved.
- 停止条件：Pause before execution if a required role or referenced input precondition remains unresolved; this gate is not an additional source-implemented audit.
- パラメータ：`parameters_by_step.PREP-03`

## PREP-04 Construct point geometries

- 入力：labeled_occurrences
- 操作：Call st_as_sf with longitude then latitude as the point fields and CRS 4326. No spatial validation is added.
- 出力：occurrence_points
- 実行条件：The stated input role is supplied and all referenced author decisions are resolved.
- 停止条件：Pause before execution if a required role or referenced input precondition remains unresolved; this gate is not an additional source-implemented audit.
- パラメータ：`parameters_by_step.PREP-04`

# 出力契約

Return occurrence_points. Required fields are semantic roles; a null unique_key requires a separate identity decision and does not assert source-enforced uniqueness.

# 完了条件

The ordered transformations produce the declared output roles; preserve explicit source warnings/failure branches. This specification remains execution-blocked wherever an applicable author decision is unresolved.

# 対象外

Inference, drawing, acquisition, persistence and environment setup are excluded. Do not add source-absent correction, deduplication or missing-value imputation.

# AUTHOR_INPUT_NEEDED

Resolve each applicable structured question before execution. Confirm input admissibility independently where the source has no corresponding audit. Do not turn an unresolved policy into a default.
