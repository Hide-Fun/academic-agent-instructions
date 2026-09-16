# 対象範囲

Calculate generalized UniFrac at alpha 0.5 and reorder the selected distance to metadata sample order. Use when the supplied network, tree and metadata are already restricted to one analysis.

# 入力契約

Supply feature_by_sample_counts, phylogenetic_tree, sample_metadata, metadata_flags using the semantic roles listed below. Resolve all input_preconditions before execution; unimplemented input safety checks are obligations on the supplied data, not additional transformation steps.

# 番号付きの原子的処理

## PREP-01 Transpose the supplied network

- 入力：feature_by_sample_counts
- 操作：Transpose feature-by-sample counts into sample-by-feature orientation.
- 出力：sample_by_feature_counts
- 実行条件：The stated input role is supplied and all referenced author decisions are resolved.
- 停止条件：Pause before execution if a required role or referenced input precondition remains unresolved; this gate is not an additional source-implemented audit.
- パラメータ：`parameters_by_step.PREP-01`

## PREP-02 Calculate the UniFrac array

- 入力：sample_by_feature_counts; phylogenetic_tree
- 操作：Call GUniFrac with alpha 0.5 and retain unifracs.
- 出力：unifrac_array
- 実行条件：The stated input role is supplied and all referenced author decisions are resolved.
- 停止条件：Pause before execution if a required role or referenced input precondition remains unresolved; this gate is not an additional source-implemented audit.
- パラメータ：`parameters_by_step.PREP-02`

## PREP-03 Select the source distance slice

- 入力：unifrac_array
- 操作：Select the first third-dimension slice exactly as the source; do not substitute a different named distance.
- 出力：selected_distance_matrix
- 実行条件：The stated input role is supplied and all referenced author decisions are resolved.
- 停止条件：Pause before execution if a required role or referenced input precondition remains unresolved; this gate is not an additional source-implemented audit.
- パラメータ：`parameters_by_step.PREP-03`

## PREP-04 Align both distance dimensions

- 入力：selected_distance_matrix; sample_metadata
- 操作：Index rows and columns by the sample_id vector in metadata order.
- 出力：ordered_distance_matrix
- 実行条件：The stated input role is supplied and all referenced author decisions are resolved.
- 停止条件：Pause before execution if a required role or referenced input precondition remains unresolved; this gate is not an additional source-implemented audit.
- パラメータ：`parameters_by_step.PREP-04`

## PREP-05 Represent the ordered distance

- 入力：ordered_distance_matrix
- 操作：Convert the ordered matrix to a distance object.
- 出力：aligned_distance
- 実行条件：The stated input role is supplied and all referenced author decisions are resolved.
- 停止条件：Pause before execution if a required role or referenced input precondition remains unresolved; this gate is not an additional source-implemented audit.
- パラメータ：`parameters_by_step.PREP-05`

## PREP-06 Assemble the aligned data bundle

- 入力：aligned_distance; sample_metadata; metadata_flags; feature_by_sample_counts; phylogenetic_tree
- 操作：Return the distance together with the unchanged supplied metadata, flags, network and tree.
- 出力：aligned_data_bundle
- 実行条件：The stated input role is supplied and all referenced author decisions are resolved.
- 停止条件：Pause before execution if a required role or referenced input precondition remains unresolved; this gate is not an additional source-implemented audit.
- パラメータ：`parameters_by_step.PREP-06`

# 出力契約

Return aligned_distance, sample_metadata, metadata_flags, feature_by_sample_counts, phylogenetic_tree. Required fields are semantic roles; a null unique_key requires a separate identity decision and does not assert source-enforced uniqueness.

# 完了条件

The ordered transformations produce the declared output roles; preserve explicit source warnings/failure branches. This specification remains execution-blocked wherever an applicable author decision is unresolved.

# 対象外

Inference, drawing, acquisition, persistence and environment setup are excluded. Do not add source-absent correction, deduplication or missing-value imputation.

# AUTHOR_INPUT_NEEDED

Resolve each applicable structured question before execution. Confirm input admissibility independently where the source has no corresponding audit. Do not turn an unresolved policy into a default.
