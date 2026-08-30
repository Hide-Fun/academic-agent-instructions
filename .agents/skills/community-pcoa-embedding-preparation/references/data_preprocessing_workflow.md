# 対象範囲

Derive Cailliez-corrected PCoA coordinates and retain uncorrected eigenvalue diagnostics. Use to prepare geometric embeddings from supplied distance objects without hypothesis testing.

# 入力契約

Supply distance_objects using the semantic roles listed below. Resolve all input_preconditions before execution; unimplemented input safety checks are obligations on the supplied data, not additional transformation steps.

# 番号付きの原子的処理

## PREP-01 Compute the declared PCoA embedding

- 入力：one supplied distance object
- 操作：Call ape::pcoa with the declared Cailliez correction and capture a thrown error as a failed result. This is geometric embedding, not statistical fitting.
- 出力：corrected_embedding_or_error
- 実行条件：The stated input role is supplied and all referenced author decisions are resolved.
- 停止条件：Pause before execution if a required role or referenced input precondition remains unresolved; this gate is not an additional source-implemented audit.
- パラメータ：`parameters_by_step.PREP-01`

## PREP-02 Branch on corrected embedding failure

- 入力：corrected_embedding_or_error
- 操作：If the corrected call failed, return empty scores and eigenvalues plus status fail and the error message; skip subsequent success-only steps for this distance.
- 出力：embedding_branch
- 実行条件：After the corrected embedding call.
- 停止条件：Pause before execution if a required role or referenced input precondition remains unresolved; this gate is not an additional source-implemented audit.
- パラメータ：`parameters_by_step.PREP-02`

## PREP-03 Compute uncorrected diagnostic embedding

- 入力：valid corrected embedding; same distance object
- 操作：Call ape::pcoa with correction none and capture any error without discarding the corrected result.
- 出力：raw_embedding_or_error
- 実行条件：The corrected embedding succeeded.
- 停止条件：Pause before execution if a required role or referenced input precondition remains unresolved; this gate is not an additional source-implemented audit.
- パラメータ：`parameters_by_step.PREP-03`

## PREP-04 Count raw negative eigenvalues

- 入力：raw_embedding_or_error
- 操作：Count raw Eigenvalues below zero with na.rm TRUE; produce a missing integer if the raw diagnostic call failed.
- 出力：raw_negative_count
- 実行条件：The corrected embedding succeeded.
- 停止条件：Pause before execution if a required role or referenced input precondition remains unresolved; this gate is not an additional source-implemented audit.
- パラメータ：`parameters_by_step.PREP-04`

## PREP-05 Check corrected eigenvalue fields

- 入力：valid corrected embedding
- 操作：Require Corr_eig and Rel_corr_eig; stop if either field is absent.
- 出力：corrected_field_check
- 実行条件：The corrected embedding succeeded.
- 停止条件：Pause before execution if a required role or referenced input precondition remains unresolved; this gate is not an additional source-implemented audit.
- パラメータ：`parameters_by_step.PREP-05`

## PREP-06 Select corrected spectral components

- 入力：valid corrected embedding
- 操作：Select corrected eigenvalues, relative eigenvalues and vectors.cor for subsequent output.
- 出力：corrected_components
- 実行条件：Required corrected eigenvalue fields exist.
- 停止条件：Pause before execution if a required role or referenced input precondition remains unresolved; this gate is not an additional source-implemented audit.
- パラメータ：`parameters_by_step.PREP-06`

## PREP-07 Branch on missing corrected scores

- 入力：corrected_components
- 操作：If vectors.cor is absent, return empty scores and eigenvalues with status fail and an unavailable-scores reason.
- 出力：score_availability_branch
- 実行条件：Corrected spectral components have been selected.
- 停止条件：Pause before execution if a required role or referenced input precondition remains unresolved; this gate is not an additional source-implemented audit.
- パラメータ：`parameters_by_step.PREP-07`

## PREP-08 Expose sample identifiers in scores

- 入力：corrected score matrix
- 操作：Convert the score matrix to a table and expose row names as sample_id.
- 出力：sample_score_table
- 実行条件：Corrected scores are available.
- 停止条件：Pause before execution if a required role or referenced input precondition remains unresolved; this gate is not an additional source-implemented audit.
- パラメータ：`parameters_by_step.PREP-08`

## PREP-09 Attach the distance identity to scores

- 入力：sample_score_table
- 操作：Add the supplied distance_id to every score row.
- 出力：pcoa_scores
- 実行条件：Corrected scores are available.
- 停止条件：Pause before execution if a required role or referenced input precondition remains unresolved; this gate is not an additional source-implemented audit.
- パラメータ：`parameters_by_step.PREP-09`

## PREP-10 Expose axis identifiers in eigenvalues

- 入力：corrected embedding values
- 操作：Convert the complete values table to a table with its row names as axis.
- 出力：axis_eigenvalue_table
- 実行条件：Corrected scores are available.
- 停止条件：Pause before execution if a required role or referenced input precondition remains unresolved; this gate is not an additional source-implemented audit.
- パラメータ：`parameters_by_step.PREP-10`

## PREP-11 Attach the distance identity to eigenvalues

- 入力：axis_eigenvalue_table
- 操作：Add distance_id to every eigenvalue row.
- 出力：eigenvalue_table
- 実行条件：Corrected scores are available.
- 停止条件：Pause before execution if a required role or referenced input precondition remains unresolved; this gate is not an additional source-implemented audit.
- パラメータ：`parameters_by_step.PREP-11`

## PREP-12 Summarize spectral diagnostics

- 入力：corrected_components; raw_embedding_or_error; raw_negative_count
- 操作：Create the source diagnostic record, retaining raw failure missingness, corrected sign counts, first-two-axis proportions, their total, correction note and success status.
- 出力：embedding_diagnostics
- 実行条件：Corrected scores and at least the two accessed relative eigenvalues are available.
- 停止条件：The source does not guard fewer than two eigenvalues; resolve the input dimensionality precondition before execution.
- パラメータ：`parameters_by_step.PREP-12`

# 出力契約

Return pcoa_scores, eigenvalue_table, embedding_diagnostics. Required fields are semantic roles; a null unique_key requires a separate identity decision and does not assert source-enforced uniqueness.

# 完了条件

The ordered transformations produce the declared output roles; preserve explicit source warnings/failure branches. This specification remains execution-blocked wherever an applicable author decision is unresolved.

# 対象外

Distance calculation, hypothesis tests, statistical models, plotting and automatic correction selection are excluded.

# AUTHOR_INPUT_NEEDED

Resolve each applicable structured question before execution. Confirm input admissibility independently where the source has no corresponding audit. Do not turn an unresolved policy into a default.
