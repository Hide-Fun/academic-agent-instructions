# 対象範囲

Extract and combine Tukey contrasts from a declared set of compatible fitted isotope models.

# 入力契約

Consume only the declared prepared data or supplied model roles. Match response/model/group identities and preserve the declared replication; no project pooling or implicit independent-row assumption is permitted.

# 番号付きの原子的処理

## STAT-01 Construct all-pairs group contrasts

- 入力：fitted_model
- 操作：Construct multcomp::glht contrasts with multcomp::mcp(group = "Tukey") for the declared group comparison family; Tukey specifies the contrast matrix, not an assumed summary adjustment.
- 出力：contrast_object
- 実行条件：A compatible fitted model and an explicitly declared all-pairs group family are available.
- 停止条件：Stop for unresolved comparison family, non-estimable contrasts, or a requested conditional/interaction contrast not represented by this group-only model.
- パラメータ：`parameters_by_step.STAT-01`

## STAT-02 Tidy each supplied-model contrast

- 入力：response-indexed contrast objects
- 操作：Apply broom::tidy to each glht object, preserving the response/model identity and confirming the adjustment and extraction policy.
- 出力：response_contrast_tables
- 実行条件：The declared design is resolved and the required input is present.
- 停止条件：Stop if model identities, multiplicity correction or required interval/raw-p extraction remain unresolved.
- パラメータ：`parameters_by_step.STAT-02`

## STAT-03 Flatten the supplied-model contrast tables

- 入力：response_contrast_tables
- 操作：Omit the model-object column and unnest each model’s contrast table into rows while retaining response identity.
- 出力：flattened_contrast_table
- 実行条件：The declared design is resolved and the required input is present.
- 停止条件：Stop if flattening duplicates or loses model-response identities.
- パラメータ：`parameters_by_step.STAT-03`

## STAT-04 Normalize the combined contrast columns

- 入力：flattened_contrast_table
- 操作：Apply janitor::clean_names to the flattened result table without changing estimates or comparison identities.
- 出力：contrast_table
- 実行条件：The declared design is resolved and the required input is present.
- 停止条件：Stop if table concatenation obscures which fitted response model generated a contrast.
- パラメータ：`parameters_by_step.STAT-04`

# 出力契約

Return contrast_table. Required result columns distinguish source-retained fields from requested extraction metadata; unavailable inferential columns block the relevant extraction rather than being invented.

# 完了条件

Complete this static specification when each active source stage has coverage. Statistical execution remains blocked until every listed design decision is supplied; successful syntax validation does not establish scientific validity.

# 対象外

No model fitting, diagnostic stage, EMM computation or CLD. This supplied-model contract does not require all four isotope responses.

# AUTHOR_INPUT_NEEDED

Resolve each author-input path exactly once before statistical execution. Do not choose the design from diagnostic p-values, convergence or significance.
