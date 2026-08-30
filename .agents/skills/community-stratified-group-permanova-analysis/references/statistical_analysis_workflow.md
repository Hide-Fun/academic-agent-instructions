# 対象範囲

Run an overall group PERMANOVA test with blocked permutations under one explicit design.

# 入力契約

Consume only the declared prepared data or supplied model roles. Match response/model/group identities and preserve the declared replication; no project pooling or implicit independent-row assumption is permitted. Supply a stable observation identifier where no natural row key exists; this is record identity only and never an independent experimental unit.

# 番号付きの原子的処理

## STAT-01 Run blocked overall PERMANOVA

- 入力：distance_object and aligned analysis_ready_data
- 操作：Run vegan::adonis2(distance_object ~ group) with 9999 permutations restricted within the supplied block role and the declared seed.
- 出力：permanova_fit
- 実行条件：The declared design is resolved and the required input is present.
- 停止条件：Stop for unresolved block exchangeability, seed, distance identity or metadata alignment.
- パラメータ：`parameters_by_step.STAT-01`

## STAT-02 Extract the overall permutation terms

- 入力：permanova_fit
- 操作：Convert the adonis2 result to a table with row names retained as the term column.
- 出力：permanova_term_table
- 実行条件：The declared design is resolved and the required input is present.
- 停止条件：Stop if result terms cannot be preserved unambiguously.
- パラメータ：`parameters_by_step.STAT-02`

## STAT-03 Annotate the overall permutation table

- 入力：permanova_term_table
- 操作：Attach the declared distance identity, experimental-unit metadata, within-block permutation scheme, count and seed to the retained test rows.
- 出力：permanova_table
- 実行条件：The declared design is resolved and the required input is present.
- 停止条件：Stop if unit metadata would falsely assert that every input row is an independent replicate.
- パラメータ：`parameters_by_step.STAT-03`

# 出力契約

Return permanova_table. Required result columns distinguish source-retained fields from requested extraction metadata; unavailable inferential columns block the relevant extraction rather than being invented.

# 完了条件

Complete this static specification when each active source stage has coverage. Statistical execution remains blocked until every listed design decision is supplied; successful syntax validation does not establish scientific validity.

# 対象外

Distance preparation, pairwise testing and ordination are excluded; source-specific unit and site labels are replaced by declared design roles.

# AUTHOR_INPUT_NEEDED

Resolve each author-input path exactly once before statistical execution. Do not choose the design from diagnostic p-values, convergence or significance.
