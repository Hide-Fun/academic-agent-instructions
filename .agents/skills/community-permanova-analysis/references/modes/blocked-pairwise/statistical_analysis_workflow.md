# 対象範囲

Run explicitly scoped pairwise group PERMANOVA tests with blocked permutations and declared multiplicity correction.

# 入力契約

Consume only the declared prepared data or supplied model roles. Match response/model/group identities and preserve the declared replication; no project pooling or implicit independent-row assumption is permitted. Supply a stable observation identifier where no natural row key exists; this is record identity only and never an independent experimental unit.

# 番号付きの原子的処理

## STAT-01 Derive the distance-specific permutation seed

- 入力：declared base seed and ordered distance identities
- 操作：Derive method_seed = seed + distance_order_index + 1000; the ordered distance identity is part of the reproducibility contract, not inferred from discovery order.
- 出力：method_seed
- 実行条件：The declared design is resolved and the required input is present.
- 停止条件：Stop if the base seed or stable distance ordering is unresolved.
- パラメータ：`parameters_by_step.STAT-01`

## STAT-02 Run blocked pairwise PERMANOVA

- 入力：distance_object, aligned metadata and method_seed
- 操作：Run pairwiseAdonis::pairwise.adonis2(distance_object ~ group, strata = "block", nperm = 9999) for the declared pairwise group family.
- 出力：pairwise_fits
- 実行条件：The declared design is resolved and the required input is present.
- 停止条件：Stop if pairwise subsets cannot preserve the declared block restriction or the comparison family is unresolved.
- パラメータ：`parameters_by_step.STAT-02`

## STAT-03 Extract pairwise test tables

- 入力：pairwise_fits
- 操作：Exclude the parent_call metadata entry and convert each actual fit to a table retaining its row name as term and its pair identifier.
- 出力：pairwise_term_tables
- 実行条件：The declared design is resolved and the required input is present.
- 停止条件：Stop if result entries cannot be distinguished from call metadata.
- パラメータ：`parameters_by_step.STAT-03`

## STAT-04 Retain only pairwise Model terms

- 入力：pairwise_term_tables
- 操作：Filter each test table to term == "Model" without retaining residual or total terms.
- 出力：pairwise_model_rows
- 実行条件：The declared design is resolved and the required input is present.
- 停止条件：Stop if a pair has no unique Model term.
- パラメータ：`parameters_by_step.STAT-04`

## STAT-05 Decode semantic group pairs

- 入力：pairwise_model_rows
- 操作：Decode each comparison identifier into group_a and group_b using the declared collision-free mapping.
- 出力：decoded_pairwise_rows
- 実行条件：The declared design is resolved and the required input is present.
- 停止条件：Stop if group identifiers contain ambiguous comparison separators.
- パラメータ：`parameters_by_step.STAT-05`

## STAT-06 Select and annotate pairwise test statistics

- 入力：decoded_pairwise_rows
- 操作：Retain group identities, Model term, Df, SumOfSqs, R2, F and p-value, and attach distance/permutation metadata without recalculating the test.
- 出力：pairwise_model_table
- 実行条件：The declared design is resolved and the required input is present.
- 停止条件：Stop when pair names cannot be decoded without ambiguity or Model rows are absent.
- パラメータ：`parameters_by_step.STAT-06`

## STAT-07 Adjust pairwise p-values within distance

- 入力：pairwise_model_table
- 操作：Apply stats::p.adjust(method = "BH") to all retained pairwise Model p-values within the declared single-distance comparison family.
- 出力：pairwise_permanova_table
- 実行条件：The declared design is resolved and the required input is present.
- 停止条件：Stop if omitted comparisons or distance mixing would change the correction family.
- パラメータ：`parameters_by_step.STAT-07`

# 出力契約

Return pairwise_permanova_table. Required result columns distinguish source-retained fields from requested extraction metadata; unavailable inferential columns block the relevant extraction rather than being invented.

# 完了条件

Complete this static specification when each active source stage has coverage. Statistical execution remains blocked until every listed design decision is supplied; successful syntax validation does not establish scientific validity.

# 対象外

No overall PERMANOVA, distance generation, ordination or cross-distance p-value pooling.

# AUTHOR_INPUT_NEEDED

Resolve each author-input path exactly once before statistical execution. Do not choose the design from diagnostic p-values, convergence or significance.
