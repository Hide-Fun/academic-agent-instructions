# 対象範囲

Compose supplied upper and lower plots with separate tag columns using one explicit layout branch. Use for two-row tagged composition without altering upstream data, scales or inference.

# 入力契約

Supply upper_plot, lower_plot, tag_helper. The input is already limited to one analysis; mixed project inputs must be separated upstream. Both source helpers share a name but have distinct rendering contracts. Supply the branch-matched helper and its font dependency; do not expand its internals. Upper and lower plots must already contain all data mappings, scales, annotations and legends. Relative-weight arithmetic belongs to layout only.

# 番号付きの原子的処理

## VIZ-01 Set upper-plot margins for the canvas branch

- 入力：upper_plot
- 操作：Add the canvas-branch upper margins in millimetres.
- 出力：canvas_upper_plot
- 実行条件：Selected branch is canvas_tag; do not execute axis_shift_tag operations.
- 停止条件：Pause if an applicable author decision, prepared-role requirement or finite-value admission policy is unresolved; these are input obligations, not source-implemented validation.
- パラメータ：`parameters_by_step.VIZ-01`

## VIZ-02 Create the canvas-branch upper tag

- 入力：tag_helper
- 操作：Call the marquee-style make_panel_tag with the supplied upper label only; do not expand the helper internals or add omitted arguments.
- 出力：canvas_upper_tag
- 実行条件：Selected branch is canvas_tag; do not execute axis_shift_tag operations.
- 停止条件：Pause if an applicable author decision, prepared-role requirement or finite-value admission policy is unresolved; these are input obligations, not source-implemented validation.
- パラメータ：`parameters_by_step.VIZ-02`

## VIZ-03 Compose the canvas-branch upper row

- 入力：canvas_upper_tag; canvas_upper_plot
- 操作：Place the upper tag to the left of the upper plot using the source horizontal composition operator.
- 出力：canvas_upper_row
- 実行条件：Selected branch is canvas_tag; do not execute axis_shift_tag operations.
- 停止条件：Pause if an applicable author decision, prepared-role requirement or finite-value admission policy is unresolved; these are input obligations, not source-implemented validation.
- パラメータ：`parameters_by_step.VIZ-03`

## VIZ-04 Size the canvas-branch upper columns

- 入力：canvas_upper_row
- 操作：Apply tag and main-column relative weights 0.45 and 9.15.
- 出力：sized_canvas_upper_row
- 実行条件：Selected branch is canvas_tag; do not execute axis_shift_tag operations.
- 停止条件：Pause if an applicable author decision, prepared-role requirement or finite-value admission policy is unresolved; these are input obligations, not source-implemented validation.
- パラメータ：`parameters_by_step.VIZ-04`

## VIZ-05 Initialize the lower drawing canvas

- 入力：lower_plot
- 操作：Initialize a cowplot drawing canvas.
- 出力：lower_canvas
- 実行条件：Selected branch is canvas_tag; do not execute axis_shift_tag operations.
- 停止条件：Pause if an applicable author decision, prepared-role requirement or finite-value admission policy is unresolved; these are input obligations, not source-implemented validation.
- パラメータ：`parameters_by_step.VIZ-05`

## VIZ-06 Place the lower plot on the canvas

- 入力：lower_canvas; lower_plot
- 操作：Draw lower_plot at the explicit normalized drawing position and extent; these are not output-image dimensions.
- 出力：positioned_lower_canvas
- 実行条件：Selected branch is canvas_tag; do not execute axis_shift_tag operations.
- 停止条件：Pause if an applicable author decision, prepared-role requirement or finite-value admission policy is unresolved; these are input obligations, not source-implemented validation.
- パラメータ：`parameters_by_step.VIZ-06`

## VIZ-07 Create the canvas-branch lower tag

- 入力：tag_helper
- 操作：Call the same branch-matched tag helper with supplied lower label and offset six millimetres.
- 出力：canvas_lower_tag
- 実行条件：Selected branch is canvas_tag; do not execute axis_shift_tag operations.
- 停止条件：Pause if an applicable author decision, prepared-role requirement or finite-value admission policy is unresolved; these are input obligations, not source-implemented validation.
- パラメータ：`parameters_by_step.VIZ-07`

## VIZ-08 Wrap the lower canvas

- 入力：positioned_lower_canvas
- 操作：Wrap the complete lower canvas and ignore automatic tags.
- 出力：wrapped_lower_canvas
- 実行条件：Selected branch is canvas_tag; do not execute axis_shift_tag operations.
- 停止条件：Pause if an applicable author decision, prepared-role requirement or finite-value admission policy is unresolved; these are input obligations, not source-implemented validation.
- パラメータ：`parameters_by_step.VIZ-08`

## VIZ-09 Compose the canvas-branch lower row

- 入力：canvas_lower_tag; wrapped_lower_canvas
- 操作：Place the lower tag to the left of the wrapped lower drawing.
- 出力：canvas_lower_row
- 実行条件：Selected branch is canvas_tag; do not execute axis_shift_tag operations.
- 停止条件：Pause if an applicable author decision, prepared-role requirement or finite-value admission policy is unresolved; these are input obligations, not source-implemented validation.
- パラメータ：`parameters_by_step.VIZ-09`

## VIZ-10 Size the canvas-branch lower columns

- 入力：canvas_lower_row
- 操作：Apply the same relative tag and main-column weights to the lower row.
- 出力：sized_canvas_lower_row
- 実行条件：Selected branch is canvas_tag; do not execute axis_shift_tag operations.
- 停止条件：Pause if an applicable author decision, prepared-role requirement or finite-value admission policy is unresolved; these are input obligations, not source-implemented validation.
- パラメータ：`parameters_by_step.VIZ-10`

## VIZ-11 Stack the canvas-branch rows

- 入力：sized_canvas_upper_row; sized_canvas_lower_row
- 操作：Stack the upper row over the lower row using the source vertical composition operator.
- 出力：canvas_rows
- 実行条件：Selected branch is canvas_tag; do not execute axis_shift_tag operations.
- 停止条件：Pause if an applicable author decision, prepared-role requirement or finite-value admission policy is unresolved; these are input obligations, not source-implemented validation.
- パラメータ：`parameters_by_step.VIZ-11`

## VIZ-12 Size the canvas-branch rows

- 入力：canvas_rows
- 操作：Apply relative row weights 3.35 and 4.8.
- 出力：composed_plot
- 実行条件：Selected branch is canvas_tag; do not execute axis_shift_tag operations.
- 停止条件：Pause if an applicable author decision, prepared-role requirement or finite-value admission policy is unresolved; these are input obligations, not source-implemented validation.
- パラメータ：`parameters_by_step.VIZ-12`

## VIZ-13 Set upper-plot margins for the axis-shift branch

- 入力：upper_plot
- 操作：Add the axis-shift-branch upper margins in millimetres.
- 出力：axis_upper_plot
- 実行条件：Selected branch is axis_shift_tag; do not execute canvas_tag operations.
- 停止条件：Pause if an applicable author decision, prepared-role requirement or finite-value admission policy is unresolved; these are input obligations, not source-implemented validation.
- パラメータ：`parameters_by_step.VIZ-13`

## VIZ-14 Create the axis-shift-branch upper tag

- 入力：tag_helper
- 操作：Call the grid-text make_panel_tag helper with supplied upper label only; do not expand helper internals or add omitted arguments.
- 出力：axis_upper_tag
- 実行条件：Selected branch is axis_shift_tag; do not execute canvas_tag operations.
- 停止条件：Pause if an applicable author decision, prepared-role requirement or finite-value admission policy is unresolved; these are input obligations, not source-implemented validation.
- パラメータ：`parameters_by_step.VIZ-14`

## VIZ-15 Compose the axis-shift-branch upper row

- 入力：axis_upper_tag; axis_upper_plot
- 操作：Place the upper tag beside the margin-adjusted upper plot.
- 出力：axis_upper_row
- 実行条件：Selected branch is axis_shift_tag; do not execute canvas_tag operations.
- 停止条件：Pause if an applicable author decision, prepared-role requirement or finite-value admission policy is unresolved; these are input obligations, not source-implemented validation.
- パラメータ：`parameters_by_step.VIZ-15`

## VIZ-16 Size the axis-shift-branch upper columns

- 入力：axis_upper_row
- 操作：Use the source upper-column relative weights.
- 出力：sized_axis_upper_row
- 実行条件：Selected branch is axis_shift_tag; do not execute canvas_tag operations.
- 停止条件：Pause if an applicable author decision, prepared-role requirement or finite-value admission policy is unresolved; these are input obligations, not source-implemented validation.
- パラメータ：`parameters_by_step.VIZ-16`

## VIZ-17 Set the lower plot margins recursively

- 入力：lower_plot
- 操作：Apply the lower margin theme to the supplied lower plot with the source recursive theme operator.
- 出力：axis_lower_plot
- 実行条件：Selected branch is axis_shift_tag; do not execute canvas_tag operations.
- 停止条件：Pause if an applicable author decision, prepared-role requirement or finite-value admission policy is unresolved; these are input obligations, not source-implemented validation.
- パラメータ：`parameters_by_step.VIZ-17`

## VIZ-18 Create the axis-shift-branch lower tag

- 入力：tag_helper
- 操作：Call the grid-text tag helper with the lower label and offset nineteen millimetres.
- 出力：axis_lower_tag
- 実行条件：Selected branch is axis_shift_tag; do not execute canvas_tag operations.
- 停止条件：Pause if an applicable author decision, prepared-role requirement or finite-value admission policy is unresolved; these are input obligations, not source-implemented validation.
- パラメータ：`parameters_by_step.VIZ-18`

## VIZ-19 Wrap the axis-shift lower plot

- 入力：axis_lower_plot
- 操作：Wrap the complete lower plot without adding an ignore_tag argument absent from this branch.
- 出力：wrapped_axis_lower
- 実行条件：Selected branch is axis_shift_tag; do not execute canvas_tag operations.
- 停止条件：Pause if an applicable author decision, prepared-role requirement or finite-value admission policy is unresolved; these are input obligations, not source-implemented validation.
- パラメータ：`parameters_by_step.VIZ-19`

## VIZ-20 Compose the axis-shift-branch lower row

- 入力：axis_lower_tag; wrapped_axis_lower
- 操作：Place the lower tag beside the wrapped lower plot.
- 出力：axis_lower_row
- 実行条件：Selected branch is axis_shift_tag; do not execute canvas_tag operations.
- 停止条件：Pause if an applicable author decision, prepared-role requirement or finite-value admission policy is unresolved; these are input obligations, not source-implemented validation.
- パラメータ：`parameters_by_step.VIZ-20`

## VIZ-21 Apply the axis-shift lower-column weights

- 入力：axis_lower_row
- 操作：Use the source relative-column arithmetic without rounding the resulting weights.
- 出力：sized_axis_lower_row
- 実行条件：Selected branch is axis_shift_tag; do not execute canvas_tag operations.
- 停止条件：Pause if an applicable author decision, prepared-role requirement or finite-value admission policy is unresolved; these are input obligations, not source-implemented validation.
- パラメータ：`parameters_by_step.VIZ-21`

## VIZ-22 Stack the axis-shift-branch rows

- 入力：sized_axis_upper_row; sized_axis_lower_row
- 操作：Stack the upper row over the lower row with the source vertical composition operator.
- 出力：axis_rows
- 実行条件：Selected branch is axis_shift_tag; do not execute canvas_tag operations.
- 停止条件：Pause if an applicable author decision, prepared-role requirement or finite-value admission policy is unresolved; these are input obligations, not source-implemented validation.
- パラメータ：`parameters_by_step.VIZ-22`

## VIZ-23 Size the axis-shift-branch rows

- 入力：axis_rows
- 操作：Apply relative row weights 2.65 and 4.8.
- 出力：composed_plot
- 実行条件：Selected branch is axis_shift_tag; do not execute canvas_tag operations.
- 停止条件：Pause if an applicable author decision, prepared-role requirement or finite-value admission policy is unresolved; these are input obligations, not source-implemented validation.
- パラメータ：`parameters_by_step.VIZ-23`

# 出力契約

Return one drawing object for the requested source-supported display. The data and scientific results are unchanged.

# 完了条件

The selected layer sequence and explicit arguments match the specification. Check omissions, clipping and label collisions without silently modifying limits, nudges or label policy. Rendering itself was not executed during authoring.

# 対象外

Upstream category assignment, filtering, ordering, derived values, fitting, hypothesis tests, persistence and environment setup are excluded. Named drawing-helper internals are not expanded.

# AUTHOR_INPUT_NEEDED

Resolve each applicable null decision before drawing. Input safety and semantic preparation are preconditions, not extra source-implemented audits. No unobserved package defaults may be supplied.
