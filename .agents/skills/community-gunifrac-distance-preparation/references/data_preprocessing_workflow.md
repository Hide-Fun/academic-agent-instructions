# 対象範囲

Intersect community features with tree tips, enforce a minimum overlap, and calculate generalized UniFrac at alpha zero and one. Use for a supplied count matrix and tree whose identifiers are already comparable.

# 入力契約

Supply community_matrix, phylogenetic_tree using the semantic roles listed below. Resolve all input_preconditions before execution; unimplemented input safety checks are obligations on the supplied data, not additional transformation steps.

# 番号付きの原子的処理

## PREP-01 Intersect feature and tip identifiers

- 入力：community_matrix; phylogenetic_tree
- 操作：Compute the intersection of matrix column names and tree tip labels.
- 出力：shared_features
- 実行条件：The stated input role is supplied and all referenced author decisions are resolved.
- 停止条件：Pause before execution if a required role or referenced input precondition remains unresolved; this gate is not an additional source-implemented audit.
- パラメータ：`parameters_by_step.PREP-01`

## PREP-02 Check shared-feature minimum

- 入力：shared_features
- 操作：Stop when fewer than two shared features are available.
- 出力：overlap_check
- 実行条件：The stated input role is supplied and all referenced author decisions are resolved.
- 停止条件：Pause before execution if a required role or referenced input precondition remains unresolved; this gate is not an additional source-implemented audit.
- パラメータ：`parameters_by_step.PREP-02`

## PREP-03 Prune unmatched tree tips

- 入力：phylogenetic_tree; shared_features
- 操作：Remove tips not belonging to shared_features.
- 出力：pruned_tree
- 実行条件：The stated input role is supplied and all referenced author decisions are resolved.
- 停止条件：Pause before execution if a required role or referenced input precondition remains unresolved; this gate is not an additional source-implemented audit.
- パラメータ：`parameters_by_step.PREP-03`

## PREP-04 Subset community feature columns

- 入力：community_matrix; shared_features
- 操作：Select shared feature columns in the intersection order and preserve matrix dimensions.
- 出力：aligned_community
- 実行条件：The stated input role is supplied and all referenced author decisions are resolved.
- 停止条件：Pause before execution if a required role or referenced input precondition remains unresolved; this gate is not an additional source-implemented audit.
- パラメータ：`parameters_by_step.PREP-04`

## PREP-05 Calculate generalized UniFrac array

- 入力：aligned_community; pruned_tree
- 操作：Call GUniFrac with alpha zero and one; retain its unifracs component without expanding internal calculations.
- 出力：distance_variants
- 実行条件：The stated input role is supplied and all referenced author decisions are resolved.
- 停止条件：Pause before execution if a required role or referenced input precondition remains unresolved; this gate is not an additional source-implemented audit.
- パラメータ：`parameters_by_step.PREP-05`

## PREP-06 Extract distance variant names

- 入力：distance_variants
- 操作：Read names of the third array dimension.
- 出力：variant_names
- 実行条件：The stated input role is supplied and all referenced author decisions are resolved.
- 停止条件：Pause before execution if a required role or referenced input precondition remains unresolved; this gate is not an additional source-implemented audit.
- パラメータ：`parameters_by_step.PREP-06`

# 出力契約

Return distance_variants, variant_names. Required fields are semantic roles; a null unique_key requires a separate identity decision and does not assert source-enforced uniqueness.

# 完了条件

The ordered transformations produce the declared output roles; preserve explicit source warnings/failure branches. This specification remains execution-blocked wherever an applicable author decision is unresolved.

# 対象外

Inference, drawing, acquisition, persistence and environment setup are excluded. Do not add source-absent correction, deduplication or missing-value imputation.

# AUTHOR_INPUT_NEEDED

Resolve each applicable structured question before execution. Confirm input admissibility independently where the source has no corresponding audit. Do not turn an unresolved policy into a default.
