# 対象範囲

Draw grouped responses using a boxplot followed by jittered observations and explicit classic-theme typography. Use when grouping, response units and display order are already prepared.

# 入力契約

Supply response_observations. The input is already limited to one analysis; mixed project inputs must be separated upstream. 

# 番号付きの原子的処理

## VIZ-01 Initialize grouped response mapping

- 入力：response_observations
- 操作：Map the prepared group and response to x and y.
- 出力：response_base
- 実行条件：Required prepared data roles and applicable author decisions are resolved.
- 停止条件：Pause if an applicable author decision, prepared-role requirement or finite-value admission policy is unresolved; these are input obligations, not source-implemented validation.
- パラメータ：`parameters_by_step.VIZ-01`

## VIZ-02 Draw response boxplots

- 入力：response_base
- 操作：Add boxplots with explicit box width 0.5. Do not expand internal boxplot statistics.
- 出力：response_boxes
- 実行条件：Required prepared data roles and applicable author decisions are resolved.
- 停止条件：Pause if an applicable author decision, prepared-role requirement or finite-value admission policy is unresolved; these are input obligations, not source-implemented validation.
- パラメータ：`parameters_by_step.VIZ-02`

## VIZ-03 Overlay jittered observations

- 入力：response_boxes
- 操作：Add jittered observations with horizontal width 0.3; no vertical jitter or seed is explicitly specified.
- 出力：response_points
- 実行条件：Required prepared data roles and applicable author decisions are resolved.
- 停止条件：Pause if an applicable author decision, prepared-role requirement or finite-value admission policy is unresolved; these are input obligations, not source-implemented validation.
- パラメータ：`parameters_by_step.VIZ-03`

## VIZ-04 Apply classic Arial typography

- 入力：response_points
- 操作：Apply theme_classic with Arial as its base family.
- 出力：classic_response_plot
- 実行条件：Required prepared data roles and applicable author decisions are resolved.
- 停止条件：Pause if an applicable author decision, prepared-role requirement or finite-value admission policy is unresolved; these are input obligations, not source-implemented validation.
- パラメータ：`parameters_by_step.VIZ-04`

## VIZ-05 Set exact response-plot text margins

- 入力：classic_response_plot
- 操作：Apply the explicit title and axis text sizes, faces and millimetre margins.
- 出力：styled_response_plot
- 実行条件：Required prepared data roles and applicable author decisions are resolved.
- 停止条件：Pause if an applicable author decision, prepared-role requirement or finite-value admission policy is unresolved; these are input obligations, not source-implemented validation.
- パラメータ：`parameters_by_step.VIZ-05`

## VIZ-06 Attach semantic response labels

- 入力：styled_response_plot
- 操作：Attach the supplied title, group-axis label and response-axis label.
- 出力：response_plot
- 実行条件：Required prepared data roles and applicable author decisions are resolved.
- 停止条件：Pause if an applicable author decision, prepared-role requirement or finite-value admission policy is unresolved; these are input obligations, not source-implemented validation.
- パラメータ：`parameters_by_step.VIZ-06`

# 出力契約

Return one drawing object for the requested source-supported display. The data and scientific results are unchanged.

# 完了条件

The selected layer sequence and explicit arguments match the specification. Check omissions, clipping and label collisions without silently modifying limits, nudges or label policy. Rendering itself was not executed during authoring.

# 対象外

Upstream category assignment, filtering, ordering, derived values, fitting, hypothesis tests, persistence and environment setup are excluded. Named drawing-helper internals are not expanded.

# AUTHOR_INPUT_NEEDED

Resolve each applicable null decision before drawing. Input safety and semantic preparation are preconditions, not extra source-implemented audits. No unobserved package defaults may be supplied.
