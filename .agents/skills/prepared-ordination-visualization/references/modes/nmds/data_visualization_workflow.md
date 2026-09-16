# 対象範囲

Render supplied NMDS coordinates with declared group hulls, labels, point roles, and legends; leader lines are variant-dependent. This is a drawing specification for one analysis target, not evidence of a reproduced plot.

# 入力契約

Supply NMDS1 x and NMDS2 y scores, polygon-only hull vertices, the prepared polygon-or-line outlines, labels with their explicit justification, and optional leader endpoints. Hull computation, label nudges, category factors, colour palettes and shape assignment are upstream inputs, not drawing transformations. Required semantic columns and per-object keys are declared in input_contract and column_roles. Nullable bindings must be supplied before their branch is used. Input safety conditions are contract preconditions, not claims that the source implemented audits. The upstream_rules record already-completed preparation, not instructions to calculate within this module. author_input_ref objects address the named null decision; resolve them before passing their value to a drawing call.

# 番号付きの原子的処理

## VIZ-01 Select the hull drawing alternative

- 入力：Prepared score and annotation roles
- 操作：Choose one source-supported leader-line alternative without recalculating scores or annotation geometry.
- 出力：Selected NMDS drawing branch
- 実行条件：The selected drawing branch applies and all referenced roles and author decisions are resolved.
- 停止条件：A required role, coordinate policy, or referenced author decision is unresolved; stop before adding this component.
- パラメータ：`parameters_by_step.VIZ-01`

## VIZ-02 Initialize NMDS coordinate mapping

- 入力：scores
- 操作：Create the plot base from supplied scores and map the two ordination coordinates.
- 出力：Base NMDS plot
- 実行条件：The selected drawing branch applies and all referenced roles and author decisions are resolved.
- 停止条件：A required role, coordinate policy, or referenced author decision is unresolved; stop before adding this component.
- パラメータ：`parameters_by_step.VIZ-02`

## VIZ-03 Add filled group hull polygons

- 入力：Current plot and polygon_hulls
- 操作：Add the prepared polygon hull layer with fixed neutral styling and independent mapping.
- 出力：Plot after add filled group hull polygons
- 実行条件：The selected drawing branch applies and all referenced roles and author decisions are resolved.
- 停止条件：A required role, coordinate policy, or referenced author decision is unresolved; stop before adding this component.
- パラメータ：`parameters_by_step.VIZ-03`

## VIZ-04 Add group hull outlines

- 入力：Current plot and outline_hulls
- 操作：Add the prepared polygon-or-line hull paths in their supplied vertex order.
- 出力：Plot after add group hull outlines
- 実行条件：The selected drawing branch applies and all referenced roles and author decisions are resolved.
- 停止条件：A required role, coordinate policy, or referenced author decision is unresolved; stop before adding this component.
- パラメータ：`parameters_by_step.VIZ-04`

## VIZ-05 Add the optional leader segments

- 入力：Current plot and leaders
- 操作：Add supplied label-to-anchor segments only in the leader-line alternative.
- 出力：Plot after add the optional leader segments
- 実行条件：selected_drawing_variant is with_leaders; skip for without_leaders.
- 停止条件：A required role, coordinate policy, or referenced author decision is unresolved; stop before adding this component.
- パラメータ：`parameters_by_step.VIZ-05`

## VIZ-06 Add semantic colour and shape points

- 入力：current plot
- 操作：Add score points using the two distinct semantic grouping aesthetics.
- 出力：Plot after add semantic colour and shape points
- 実行条件：The selected drawing branch applies and all referenced roles and author decisions are resolved.
- 停止条件：A required role, coordinate policy, or referenced author decision is unresolved; stop before adding this component.
- パラメータ：`parameters_by_step.VIZ-06`

## VIZ-07 Add prepared NMDS labels

- 入力：Current plot and labels
- 操作：Draw prepared markup text at supplied coordinates and horizontal justifications with explicit point units.
- 出力：Plot after add prepared nmds labels
- 実行条件：The selected drawing branch applies and all referenced roles and author decisions are resolved.
- 停止条件：A required role, coordinate policy, or referenced author decision is unresolved; stop before adding this component.
- パラメータ：`parameters_by_step.VIZ-07`

## VIZ-08 Set the semantic colour scale

- 入力：current plot
- 操作：Apply the declared colour palette and colour-role legend title.
- 出力：Plot after set the semantic colour scale
- 実行条件：The selected drawing branch applies and all referenced roles and author decisions are resolved.
- 停止条件：A required role, coordinate policy, or referenced author decision is unresolved; stop before adding this component.
- パラメータ：`parameters_by_step.VIZ-08`

## VIZ-09 Set the semantic shape scale

- 入力：current plot
- 操作：Apply the declared shapes, legend title and supplied label formatter.
- 出力：Plot after set the semantic shape scale
- 実行条件：The selected drawing branch applies and all referenced roles and author decisions are resolved.
- 停止条件：A required role, coordinate policy, or referenced author decision is unresolved; stop before adding this component.
- パラメータ：`parameters_by_step.VIZ-09`

## VIZ-10 Order and style the two guides

- 入力：current plot
- 操作：Apply explicit shape-first and colour-second legend overrides and column counts.
- 出力：Plot after order and style the two guides
- 実行条件：The selected drawing branch applies and all referenced roles and author decisions are resolved.
- 停止条件：A required role, coordinate policy, or referenced author decision is unresolved; stop before adding this component.
- パラメータ：`parameters_by_step.VIZ-10`

## VIZ-11 Set ordination axis labels

- 入力：current plot
- 操作：Label the supplied coordinates with their NMDS component meanings.
- 出力：Plot after set ordination axis labels
- 実行条件：The selected drawing branch applies and all referenced roles and author decisions are resolved.
- 停止条件：A required role, coordinate policy, or referenced author decision is unresolved; stop before adding this component.
- パラメータ：`parameters_by_step.VIZ-11`

## VIZ-12 Use equal-coordinate geometry

- 入力：current plot
- 操作：Apply equal axis geometry with the explicit clipping setting.
- 出力：Plot after use equal-coordinate geometry
- 実行条件：The selected drawing branch applies and all referenced roles and author decisions are resolved.
- 停止条件：A required role, coordinate policy, or referenced author decision is unresolved; stop before adding this component.
- パラメータ：`parameters_by_step.VIZ-12`

## VIZ-13 Apply the classic base theme

- 入力：current plot
- 操作：Set the classic theme with explicit base text size and supplied font.
- 出力：Plot after apply the classic base theme
- 実行条件：The selected drawing branch applies and all referenced roles and author decisions are resolved.
- 停止条件：A required role, coordinate policy, or referenced author decision is unresolved; stop before adding this component.
- パラメータ：`parameters_by_step.VIZ-13`

## VIZ-14 Apply the NMDS text and legend theme

- 入力：current plot
- 操作：Add the explicit text elements, line widths, legend placement and spacing as one theme component; do not invent a margin unit.
- 出力：Plot after apply the nmds text and legend theme
- 実行条件：The selected drawing branch applies and all referenced roles and author decisions are resolved.
- 停止条件：A required role, coordinate policy, or referenced author decision is unresolved; stop before adding this component.
- パラメータ：`parameters_by_step.VIZ-14`

# 出力契約

Return plot_object with only the selected branch's ordered layers and explicit components; retain the prepared input objects unchanged. The drawing does not validate ordination adequacy, group separation or uncertainty; hulls and leaders are visual annotations over supplied coordinates.

# 完了条件

All branch-relevant author questions, column bindings, and input keys are resolved; coordinates obey the declared missingness policy; layer order matches the selected branch. Check for unexpected omissions, label overlap and clipping when an authorized rendering is available. No new plot was rendered during specification, so those visual checks remain unverified. Do not alter limits, nudges, or label inclusion without approval.

# 対象外

Upstream role assignment, row selection, summaries, uncertainty calculation outside named drawing helpers, label coordinates, inference, file I/O, environment setup and cross-target combination are outside this family. Package helper internals and unspecified defaults are not expanded.

# AUTHOR_INPUT_NEEDED

Resolve the following branch-relevant decisions; a null is an unresolved requirement, not a default.

- `column_roles.labels.label_hjust`: Bind the label_hjust column in the prepared labels object.
- `column_roles.labels.label_text`: Bind the label_text column in the prepared labels object.
- `column_roles.labels.label_x`: Bind the label_x column in the prepared labels object.
- `column_roles.labels.label_y`: Bind the label_y column in the prepared labels object.
- `column_roles.leaders.anchor_x`: Bind the anchor_x column in the prepared leaders object.
- `column_roles.leaders.anchor_y`: Bind the anchor_y column in the prepared leaders object.
- `column_roles.leaders.leader_x`: Bind the leader_x column in the prepared leaders object.
- `column_roles.leaders.leader_y`: Bind the leader_y column in the prepared leaders object.
- `column_roles.outline_hulls.hull_group`: Bind the hull_group column in the prepared outline_hulls object.
- `column_roles.outline_hulls.x`: Bind the x column in the prepared outline_hulls object.
- `column_roles.outline_hulls.y`: Bind the y column in the prepared outline_hulls object.
- `column_roles.polygon_hulls.hull_group`: Bind the hull_group column in the prepared polygon_hulls object.
- `column_roles.polygon_hulls.x`: Bind the x column in the prepared polygon_hulls object.
- `column_roles.polygon_hulls.y`: Bind the y column in the prepared polygon_hulls object.
- `column_roles.scores.colour_group`: Bind the colour_group column in the prepared scores object.
- `column_roles.scores.shape_group`: Bind the shape_group column in the prepared scores object.
- `column_roles.scores.x`: Bind the x column in the prepared scores object.
- `column_roles.scores.y`: Bind the y column in the prepared scores object.
- `input_contract.roles.labels.unique_key`: Declare the traceable row key or explicit non-keyed policy for labels; do not remove duplicate observations implicitly.
- `input_contract.roles.leaders.unique_key`: Declare the traceable row key or explicit non-keyed policy for leaders; do not remove duplicate observations implicitly.
- `input_contract.roles.outline_hulls.unique_key`: Declare the traceable row key or explicit non-keyed policy for outline_hulls; do not remove duplicate observations implicitly.
- `input_contract.roles.polygon_hulls.unique_key`: Declare the traceable row key or explicit non-keyed policy for polygon_hulls; do not remove duplicate observations implicitly.
- `input_contract.roles.scores.unique_key`: Declare the traceable row key or explicit non-keyed policy for scores; do not remove duplicate observations implicitly.
- `validation_parameters.author_decisions.annotation_or_scale_policy`: Define annotation or scale policy.
- `validation_parameters.author_decisions.annotation_overlap_policy`: Decide how label overlap and clipping are checked without changing coordinates automatically.
- `validation_parameters.author_decisions.colour_legend_title`: Supply the colour-role legend title.
- `validation_parameters.author_decisions.colour_palette`: Supply the semantic colour-group palette.
- `validation_parameters.author_decisions.display_order_policy`: Define display order policy.
- `validation_parameters.author_decisions.font_family`: Choose the font family for labels and text elements.
- `validation_parameters.author_decisions.hull_input_contract`: Confirm the vertex order and polygon-versus-line membership of the prepared hull objects.
- `validation_parameters.author_decisions.missing_coordinate_policy`: Declare the prepared-input policy for missing or non-finite coordinates and any permitted omitted rows.
- `validation_parameters.author_decisions.missing_value_policy`: Define missing value policy.
- `validation_parameters.author_decisions.prepared_role_identity`: Confirm each prepared object represents the declared role for one analysis target.
- `validation_parameters.author_decisions.selected_drawing_variant`: Select with_leaders or without_leaders; never apply both alternatives sequentially.
- `validation_parameters.author_decisions.shape_label_formatter`: Supply an appropriate public shape-label formatter or prepared label specification without copying a contextual helper.
- `validation_parameters.author_decisions.shape_legend_title`: Supply the shape-role legend title.
- `validation_parameters.author_decisions.shape_values`: Supply the semantic shape-group marker mapping.
