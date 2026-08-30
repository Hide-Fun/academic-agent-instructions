# 対象範囲

Run global and pairwise group permutation tests on raw-composition Bray geometry under an explicit design and multiplicity scope.

# 入力契約

Consume only the declared prepared data or supplied model roles. Match response/model/group identities and preserve the declared replication; no project pooling or implicit independent-row assumption is permitted. Supply a stable observation identifier where no natural row key exists; this is record identity only and never an independent experimental unit.

# 番号付きの原子的処理

## STAT-01 Run global Bray PERMANOVA

- 入力：analysis_ready_data composition matrix and aligned group
- 操作：Run vegan::adonis2(composition ~ group, method = "bray", permutations = 9999) with seed 123.
- 出力：global_permanova
- 実行条件：design_parameters.analysis_branch selects global_permanova.
- 停止条件：Stop for unresolved branch, exchangeability or group alignment.
- パラメータ：`parameters_by_step.STAT-01`

## STAT-02 Run pairwise permutation MANOVA

- 入力：supplied raw-composition Bray distance and aligned group
- 操作：Run pairwise.perm.manova on the declared groups with 9999 permutations, Bonferroni adjustment and seed 123.
- 出力：pairwise_manova
- 実行条件：design_parameters.analysis_branch selects pairwise_permutation_manova.
- 停止条件：Stop for unresolved comparison family or incompatible distance geometry.
- パラメータ：`parameters_by_step.STAT-02`

## STAT-03 Run the selected pairwise Adonis correction

- 入力：supplied raw-composition Bray distance and aligned group
- 操作：Run pairwise.adonis once for each explicitly requested correction among fdr and bonferroni, resetting seed 123 for each selected correction; do not execute other analysis branches.
- 出力：pairwise_adonis_results
- 実行条件：design_parameters.analysis_branch selects pairwise_adonis and the desired adjustment set is supplied.
- 停止条件：Stop if an adjustment outside the two supported source variants or an undefined comparison family is requested.
- パラメータ：`parameters_by_step.STAT-03`

## STAT-04 Annotate the pairwise correction results

- 入力：pairwise_adonis_results
- 操作：Attach Bray geometry and the correction identifier to each returned comparison row.
- 出力：labelled_adonis_rows
- 実行条件：Only the selected pairwise_adonis branch has produced results.
- 停止条件：Stop if a correction identifier is missing.
- パラメータ：`parameters_by_step.STAT-04`

## STAT-05 Normalize the pairwise result column names

- 入力：labelled_adonis_rows
- 操作：Apply janitor::clean_names to each labelled result table without changing values.
- 出力：normalized_adonis_tables
- 実行条件：The pairwise_adonis branch is selected.
- 停止条件：Stop if normalization creates ambiguous column-role mappings.
- パラメータ：`parameters_by_step.STAT-05`

## STAT-06 Combine the requested correction tables

- 入力：normalized_adonis_tables
- 操作：Concatenate only the explicitly requested correction results, retaining separate correction and contrast identities.
- 出力：pairwise_adonis_table
- 実行条件：The pairwise_adonis branch is selected.
- 停止条件：Stop if rows lose their correction-family identity.
- パラメータ：`parameters_by_step.STAT-06`

# 出力契約

Return global_permanova, pairwise_manova, pairwise_adonis_table. Required result columns distinguish source-retained fields from requested extraction metadata; unavailable inferential columns block the relevant extraction rather than being invented.

# 完了条件

Complete this static specification when each active source stage has coverage. Statistical execution remains blocked until every listed design decision is supplied; successful syntax validation does not establish scientific validity.

# 対象外

Distance computation, transformed geometries, ordination and dispersion tests are excluded; alternatives are not a serial testing pipeline.

# AUTHOR_INPUT_NEEDED

Resolve each author-input path exactly once before statistical execution. Do not choose the design from diagnostic p-values, convergence or significance.
