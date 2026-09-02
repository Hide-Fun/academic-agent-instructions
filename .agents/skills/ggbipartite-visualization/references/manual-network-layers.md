# Direct shared-layout network layers

Use this route for an abundance or binary network without trees, and as the
network-panel starting point for a manual tree composition. Compute one layout,
retain the named plot object, and add every layer explicitly.

## Validate and compute once

Load `ggplot2` and `ggbipartite`; load `ggnewscale` only when independent
metadata scales are needed. Source `scripts/ggbipartite_helpers.R` from the
resolved skill directory. For a matrix:

```r
validate_bipartite_matrix(
  interaction_matrix,
  row_tree = row_tree,
  column_tree = column_tree
)

interaction_mode <- "abundance"
network_layout <- layout_bipartite(
  interaction_matrix,
  interaction = interaction_mode,
  row_tree = row_tree,
  column_tree = column_tree,
  metadata_row = metadata_row,
  metadata_column = metadata_column,
  metadata_row_key = "row_id",
  metadata_column_key = "column_id"
)
```

Pass `NULL` for absent trees or metadata and omit unused key arguments. Matrix
row names and column names are identifiers, not display labels. Choose
`interaction_mode` from the scientific meaning; values containing only zero
and one do not select binary mode automatically.

For long data, use literal column-name strings in the helper and the actual
columns in `layout_bipartite()`:

```r
validate_bipartite_long(
  interaction_data,
  row = "host",
  column = "symbiont",
  weight = "abundance",
  row_tree = row_tree,
  column_tree = column_tree
)

network_layout <- layout_bipartite(
  interaction_data,
  row = host,
  column = symbiont,
  weight = abundance,
  interaction = interaction_mode,
  row_tree = row_tree,
  column_tree = column_tree
)
```

Unlisted long-format pairs are converted to zero by the package. Confirm that
this represents absence rather than missing sampling before construction. The
helper rejects duplicate pairs; if aggregation is scientifically justified,
aggregate visibly before validation or pass the explicitly chosen function to
the package and record that choice.

## Build abundance layers directly

Abundance uses ribbon width for cell weight and box height for row or column
total. Set the layer order deliberately so ribbons sit behind node boxes.

```r
network_plot <- ggplot() +
  geom_bipnet_interaction(
    layout = network_layout,
    alpha = 0.45,
    linewidth = 0.15,
    show.legend = FALSE
  ) +
  geom_bipnet_box(
    layout = network_layout,
    type = "row",
    fill = "grey85",
    colour = "grey25",
    linewidth = 0.2
  ) +
  geom_bipnet_box(
    layout = network_layout,
    type = "column",
    fill = "grey35",
    colour = "grey15",
    linewidth = 0.2
  ) +
  scale_x_continuous(expand = expansion(mult = 0)) +
  coord_equal(clip = "off") +
  theme_void()
```

`coord_equal()` is suitable for a network-only figure. Remove it before a
multipanel tree composition and follow `manual-tree-composition.md`; otherwise
the network panel can have a different physical drawing height from the trees.

## Build binary layers directly

Binary mode converts every positive layout weight to presence. Use lines and
points, not abundance ribbons and boxes.

```r
network_plot <- ggplot() +
  geom_bipnet_interaction(
    layout = network_layout,
    colour = "grey65",
    linewidth = 0.45,
    alpha = 0.7,
    show.legend = FALSE
  ) +
  geom_bipnet_point(
    layout = network_layout,
    type = "row",
    fill = "steelblue",
    size = 2.4
  ) +
  geom_bipnet_point(
    layout = network_layout,
    type = "column",
    fill = "navy",
    size = 2.4
  ) +
  scale_x_continuous(expand = expansion(mult = 0)) +
  coord_equal(clip = "off") +
  theme_void()
```

Do not restate a raw-layer interaction mode on these layers: the shared layout
already stores it. Abundance and binary layouts have different weights and can
have different coordinates, so do not reuse one mode's coordinates for the
other.

## Metadata and independent scales

Metadata are joined while constructing the layout. Their columns are prefixed
with `row_` or `column_` and are mapped directly, without `after_stat()`.
Check coverage in `network_layout$nodes` before defining a required palette.

```r
stopifnot(!anyNA(network_layout$nodes$row_group[
  network_layout$nodes$side == "row"
]))
stopifnot(!anyNA(network_layout$nodes$column_group[
  network_layout$nodes$side == "column"
]))

network_plot <- ggplot() +
  geom_bipnet_interaction(
    aes(fill = column_group),
    layout = network_layout,
    alpha = 0.35,
    colour = NA,
    show.legend = FALSE
  ) +
  geom_bipnet_box(
    aes(fill = column_group),
    layout = network_layout,
    type = "column"
  ) +
  scale_fill_manual(name = "Column group", values = column_palette) +
  ggnewscale::new_scale_fill() +
  geom_bipnet_box(
    aes(fill = row_group),
    layout = network_layout,
    type = "row"
  ) +
  scale_fill_manual(name = "Row group", values = row_palette) +
  scale_x_continuous(expand = expansion(mult = 0)) +
  coord_equal(clip = "off") +
  theme_void()
```

Apply the same pattern to binary points. Decide whether link colour encodes the
row or column entity, then place that link layer on the corresponding side of
`new_scale_fill()`. Do not assume that an example category or palette has
meaning for the user's data.

## Labels and layout parameters

Use `network_layout$nodes`, which records `side`, `id`, `x`, `y`, `xmin`, and
`xmax`, instead of recomputing coordinates:

```r
label_offset <- network_layout$params$width * 0.03
node_labels <- network_layout$nodes |>
  dplyr::mutate(
    label_x = dplyr::if_else(
      side == "row",
      xmin - label_offset,
      xmax + label_offset
    ),
    label_hjust = dplyr::if_else(side == "row", 1, 0)
  )

network_plot <- network_plot +
  geom_text(
    data = node_labels,
    aes(x = label_x, y = y, label = id, hjust = label_hjust),
    inherit.aes = FALSE,
    size = 3
  )
```

For display labels, join a separate label column by `side` and `id`; never
replace the layout identifiers. Reserve x space with scale expansion or
coordinate limits after measuring the actual labels.

Change coordinate-generating controls only in `layout_bipartite()` and rebuild
the single layout used by every layer:

- `gap` changes vertical space between nodes.
- `box_ratio` changes box width.
- `ratio` changes total network width.
- `adjust_box_height = TRUE` balances the total height of both sides.

After any change, verify the plotted endpoint IDs and inspect the rendered
figure. A syntactically valid ggplot does not establish correct entity matching.
