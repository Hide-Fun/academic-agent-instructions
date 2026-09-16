# 対象範囲

Draw coloured, labelled or highlighted views of supplied UMAP coordinates. Use after embedding and metadata preparation; choose exactly one source-supported display branch.

# 入力契約

Supply embedding_data. The input is already limited to one analysis; mixed project inputs must be separated upstream. Coordinates, labels, colour-group order and highlight_role are supplied. The source highlight was group membership; upstream must encode the intended membership as a logical role. No UMAP computation, metadata join, target classification or label filtering occurs here.

# 番号付きの原子的処理

## VIZ-01 Initialize the selected embedding view

- 入力：embedding_data
- 操作：Initialize one plot for the explicitly selected view; do not append separate source plots together.
- 出力：embedding_base
- 実行条件：Required prepared data roles and applicable author decisions are resolved.
- 停止条件：Pause if an applicable author decision, prepared-role requirement or finite-value admission policy is unresolved; these are input obligations, not source-implemented validation.
- パラメータ：`parameters_by_step.VIZ-01`

## VIZ-02 Draw labels for labelled views

- 入力：embedding_base
- 操作：Add the text layer before points only for labelled_points or highlighted_labeled_points.
- 出力：embedding_label_layer
- 実行条件：selected_view is labeled_points or highlighted_labeled_points; skip for colored_points.
- 停止条件：Pause if an applicable author decision, prepared-role requirement or finite-value admission policy is unresolved; these are input obligations, not source-implemented validation.
- パラメータ：`parameters_by_step.VIZ-02`

## VIZ-03 Draw coloured embedding points

- 入力：embedding_base or embedding_label_layer
- 操作：Add points with embedding coordinates and colour_group mapping; this point layer follows text when text is present.
- 出力：embedding_points
- 実行条件：Required prepared data roles and applicable author decisions are resolved.
- 停止条件：Pause if an applicable author decision, prepared-role requirement or finite-value admission policy is unresolved; these are input obligations, not source-implemented validation.
- パラメータ：`parameters_by_step.VIZ-03`

## VIZ-04 Apply the prepared highlight role

- 入力：embedding_points
- 操作：Call gghighlight with the upstream semantic highlight flag as its positional predicate only in the highlighted view; do not identify a target taxon here.
- 出力：embedding_view
- 実行条件：selected_view is highlighted_labeled_points; other views finish after points.
- 停止条件：Pause if an applicable author decision, prepared-role requirement or finite-value admission policy is unresolved; these are input obligations, not source-implemented validation.
- パラメータ：`parameters_by_step.VIZ-04`

# 出力契約

Return one drawing object for the requested source-supported display. The data and scientific results are unchanged.

# 完了条件

The selected layer sequence and explicit arguments match the specification. Check omissions, clipping and label collisions without silently modifying limits, nudges or label policy. Rendering itself was not executed during authoring.

# 対象外

Upstream category assignment, filtering, ordering, derived values, fitting, hypothesis tests, persistence and environment setup are excluded. Named drawing-helper internals are not expanded.

# AUTHOR_INPUT_NEEDED

Resolve each applicable null decision before drawing. Input safety and semantic preparation are preconditions, not extra source-implemented audits. No unobserved package defaults may be supplied.
