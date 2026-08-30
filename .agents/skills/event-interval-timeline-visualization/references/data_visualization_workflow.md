# 対象範囲

Draw prepared event spans, start points and time bands in series facets. Use when event grouping, timestamps and band meanings are already established.

# 入力契約

Supply event_data, interval_events, time_bands. The input is already limited to one analysis; mixed project inputs must be separated upstream. interval_events must be a separately prepared subset with photo_count > 1. Event type roles, category/facet ordering and band boundaries are prepared upstream. Timestamp origin and timezone must be coherent across all three roles.

# 番号付きの原子的処理

## VIZ-01 Initialize the event timeline

- 入力：event_data
- 操作：Start the plot with all prepared events and no base aesthetic mapping.
- 出力：timeline_base
- 実行条件：Required prepared data roles and applicable author decisions are resolved.
- 停止条件：Pause if an applicable author decision, prepared-role requirement or finite-value admission policy is unresolved; these are input obligations, not source-implemented validation.
- パラメータ：`parameters_by_step.VIZ-01`

## VIZ-02 Draw prepared time bands

- 入力：timeline_base; time_bands
- 操作：Draw full-height rectangles from the prepared bounds without inheriting base aesthetics.
- 出力：banded_timeline
- 実行条件：Required prepared data roles and applicable author decisions are resolved.
- 停止条件：Pause if an applicable author decision, prepared-role requirement or finite-value admission policy is unresolved; these are input obligations, not source-implemented validation.
- パラメータ：`parameters_by_step.VIZ-02`

## VIZ-03 Draw eligible interval spans

- 入力：banded_timeline; interval_events
- 操作：Draw prepared multiple-photo event spans at their category with linewidth mapped to photo_count.
- 出力：interval_timeline
- 実行条件：Required prepared data roles and applicable author decisions are resolved.
- 停止条件：Pause if an applicable author decision, prepared-role requirement or finite-value admission policy is unresolved; these are input obligations, not source-implemented validation.
- パラメータ：`parameters_by_step.VIZ-03`

## VIZ-04 Draw event start points

- 入力：interval_timeline; event_data
- 操作：Draw starts using photo_count for point size and the prepared event type for fill.
- 出力：event_timeline
- 実行条件：Required prepared data roles and applicable author decisions are resolved.
- 停止条件：Pause if an applicable author decision, prepared-role requirement or finite-value admission policy is unresolved; these are input obligations, not source-implemented validation.
- パラメータ：`parameters_by_step.VIZ-04`

## VIZ-05 Facet the semantic event series

- 入力：event_timeline
- 操作：Arrange series_id facets in one column with free scales. The series role is not a filesystem or project partition.
- 出力：faceted_timeline
- 実行条件：Required prepared data roles and applicable author decisions are resolved.
- 停止条件：Pause if an applicable author decision, prepared-role requirement or finite-value admission policy is unresolved; these are input obligations, not source-implemented validation.
- パラメータ：`parameters_by_step.VIZ-05`

## VIZ-06 Configure the datetime axis

- 入力：faceted_timeline
- 操作：Use month/day and hour/minute labels, four-hour breaks and the explicit asymmetric expansion.
- 出力：time_scaled_timeline
- 実行条件：Required prepared data roles and applicable author decisions are resolved.
- 停止条件：Pause if an applicable author decision, prepared-role requirement or finite-value admission policy is unresolved; these are input obligations, not source-implemented validation.
- パラメータ：`parameters_by_step.VIZ-06`

## VIZ-07 Configure photo-count point sizes

- 入力：time_scaled_timeline
- 操作：Use the explicit photo-count legend, size range and breaks.
- 出力：point_scaled_timeline
- 実行条件：Required prepared data roles and applicable author decisions are resolved.
- 停止条件：Pause if an applicable author decision, prepared-role requirement or finite-value admission policy is unresolved; these are input obligations, not source-implemented validation.
- パラメータ：`parameters_by_step.VIZ-07`

## VIZ-08 Configure interval linewidths

- 入力：point_scaled_timeline
- 操作：Apply the explicit linewidth range and suppress its guide.
- 出力：span_scaled_timeline
- 実行条件：Required prepared data roles and applicable author decisions are resolved.
- 停止条件：Pause if an applicable author decision, prepared-role requirement or finite-value admission policy is unresolved; these are input obligations, not source-implemented validation.
- パラメータ：`parameters_by_step.VIZ-08`

## VIZ-09 Map semantic event-type fills

- 入力：span_scaled_timeline
- 操作：Map the supplied single-event and repeated-event roles to the two source colours.
- 出力：filled_timeline
- 実行条件：Required prepared data roles and applicable author decisions are resolved.
- 停止条件：Pause if an applicable author decision, prepared-role requirement or finite-value admission policy is unresolved; these are input obligations, not source-implemented validation.
- パラメータ：`parameters_by_step.VIZ-09`

## VIZ-10 Order the size and fill guides

- 入力：filled_timeline
- 操作：Put size first and fill second, using size three for the fill-legend glyphs.
- 出力：guided_timeline
- 実行条件：Required prepared data roles and applicable author decisions are resolved.
- 停止条件：Pause if an applicable author decision, prepared-role requirement or finite-value admission policy is unresolved; these are input obligations, not source-implemented validation.
- パラメータ：`parameters_by_step.VIZ-10`

## VIZ-11 Label the timeline

- 入力：guided_timeline
- 操作：Use supplied title and interval/band explanation; label the time axis and remove the y-axis title. Do not infer interval spacing or band meaning.
- 出力：labeled_timeline
- 実行条件：Required prepared data roles and applicable author decisions are resolved.
- 停止条件：Pause if an applicable author decision, prepared-role requirement or finite-value admission policy is unresolved; these are input obligations, not source-implemented validation.
- パラメータ：`parameters_by_step.VIZ-11`

## VIZ-12 Apply the classic timeline theme

- 入力：labeled_timeline
- 操作：Apply the classic theme with base size ten.
- 出力：classic_timeline
- 実行条件：Required prepared data roles and applicable author decisions are resolved.
- 停止条件：Pause if an applicable author decision, prepared-role requirement or finite-value admission policy is unresolved; these are input obligations, not source-implemented validation.
- パラメータ：`parameters_by_step.VIZ-12`

## VIZ-13 Style timeline strips and legends

- 入力：classic_timeline
- 操作：Apply the explicit strip, axis, bottom-legend and title styling.
- 出力：timeline_plot
- 実行条件：Required prepared data roles and applicable author decisions are resolved.
- 停止条件：Pause if an applicable author decision, prepared-role requirement or finite-value admission policy is unresolved; these are input obligations, not source-implemented validation.
- パラメータ：`parameters_by_step.VIZ-13`

# 出力契約

Return one drawing object for the requested source-supported display. The data and scientific results are unchanged.

# 完了条件

The selected layer sequence and explicit arguments match the specification. Check omissions, clipping and label collisions without silently modifying limits, nudges or label policy. Rendering itself was not executed during authoring.

# 対象外

Upstream category assignment, filtering, ordering, derived values, fitting, hypothesis tests, persistence and environment setup are excluded. Named drawing-helper internals are not expanded.

# AUTHOR_INPUT_NEEDED

Resolve each applicable null decision before drawing. Input safety and semantic preparation are preconditions, not extra source-implemented audits. No unobserved package defaults may be supplied.
