# Original branch-length units with binary interactions

Use original `ggtree()` data on both sides and raw-data network layers. This
preserves each tree's input branch-length units, not necessarily the same
millimetres per unit across the two panels. Use a scale bar on each side.

Load `ggplot2`, `ggtree`, and `ggbipartite`; source the skill's
`scripts/ggbipartite_helpers.R`. The following recipe expects `interaction_matrix`,
`row_tree`, and `column_tree` (both trees present). It creates `figure` and keeps
the component plots for overlays. The explicit binarization is essential:
raw `interaction_type = "binary"` changes link geometry but does not itself
convert weights to 0/1.

```r
validate_bipartite_matrix(
  interaction_matrix, row_tree, column_tree
)
for (tree in list(row_tree, column_tree)) {
  if (
    is.null(tree) || is.null(tree$edge.length) ||
      any(!is.finite(tree$edge.length)) || any(tree$edge.length < 0)
  ) {
    stop("Original-scale figures require finite nonnegative branch lengths.")
  }
}

label_family <- "sans"
tip_text_size <- 3.5
gap_mm <- 3
binary_matrix <- (interaction_matrix > 0) * 1L
row_base <- ggtree(row_tree)
column_base <- ggtree(column_tree)
row_positions <- get_bipartite_tip_positions(row_base, rownames(binary_matrix))
column_positions <- get_bipartite_tip_positions(
  column_base, colnames(binary_matrix)
)
binary_data <- to_longer(binary_matrix, .rowname = "row") |>
  dplyr::rename(count = interaction) |>
  dplyr::mutate(
    row = factor(row, levels = rownames(binary_matrix)),
    column = factor(column, levels = colnames(binary_matrix))
  )

network_margin <- margin(t = 5.5, b = 5.5)
network_margin[c(2, 4)] <- grid::unit(gap_mm, "mm")
network_plot <- ggplot(
  binary_data, aes(row = row, column = column, count = count)
) +
  geom_bipnet_interaction(
    interaction_type = "binary",
    tip_positions_row = row_positions,
    tip_positions_column = column_positions,
    linewidth = 0.4,
    alpha = 0.6
  ) +
  geom_bipnet_point(
    type = "row",
    tip_positions_row = row_positions,
    tip_positions_column = column_positions,
    size = 2.5
  ) +
  geom_bipnet_point(
    type = "column",
    tip_positions_row = row_positions,
    tip_positions_column = column_positions,
    size = 2.5
  ) +
  scale_x_continuous(expand = expansion(mult = 0)) +
  theme_void() +
  theme(plot.margin = network_margin)

# Point stats retain invisible box extents; zoom to the actual link endpoints.
link_data <- ggplot2::layer_data(network_plot, i = 1L)
endpoint_range <- range(c(link_data$x, link_data$xend))
network_plot <- network_plot +
  coord_cartesian(xlim = endpoint_range, clip = "off")

row_margin <- margin(t = 5.5, b = 5.5, l = 15)
row_margin[2] <- grid::unit(
  measure_bipartite_labels_mm(
    row_positions$label,
    label_family,
    tip_text_size
  ),
  "mm"
)
column_margin <- margin(t = 5.5, b = 5.5, r = 15)
column_margin[4] <- grid::unit(
  measure_bipartite_labels_mm(
    column_positions$label, label_family, tip_text_size
  ),
  "mm"
)

# Derive compact scale bars from the actual spans, not the tutorial's constants.
row_span <- diff(range(row_base$data$x))
column_span <- diff(range(column_base$data$x))
if (row_span <= 0 || column_span <= 0) {
  stop("A nonzero branch-length span is needed to display a scale bar.")
}
scale_y <- min(c(row_positions$y, column_positions$y)) - 0.8
row_scale_start <- min(row_base$data$x) + 0.1 * row_span
column_scale_start <- -min(column_base$data$x) - 0.3 * column_span

row_plot <- row_base +
  geom_tipmarquee(
    align = TRUE, hjust = 0, linetype = "dotted",
    family = label_family, size = tip_text_size
  ) +
  geom_treescale(
    x = row_scale_start, y = scale_y, width = 0.2 * row_span,
    fontsize = tip_text_size, family = label_family
  ) +
  scale_x_continuous(expand = expansion(mult = c(0.05, 0))) +
  coord_cartesian(clip = "off") +
  theme(plot.margin = row_margin)
column_plot <- column_base +
  geom_tipmarquee(
    align = TRUE, hjust = 1, linetype = "dotted",
    family = label_family, size = tip_text_size
  ) +
  geom_treescale(
    x = column_scale_start, y = scale_y, width = 0.2 * column_span,
    fontsize = tip_text_size, family = label_family
  ) +
  scale_x_reverse(expand = expansion(mult = c(0, 0.05))) +
  coord_cartesian(clip = "off") +
  theme(plot.margin = column_margin)

y_limits <- range(c(
  get_yrange(row_plot), get_yrange(network_plot), get_yrange(column_plot)
))
common_y <- scale_y_continuous(
  limits = y_limits, expand = expansion(mult = 0)
)
row_plot <- row_plot + common_y
network_plot <- network_plot + common_y
column_plot <- column_plot + common_y
figure <- row_plot + network_plot + column_plot +
  patchwork::plot_layout(nrow = 1, widths = c(1, 1.2, 1), guides = "collect") &
  theme(legend.position = "bottom")
```

Choose human-readable bar widths in the actual project and verify the built
segment length against the label. `geom_treescale()` uses annotation layers;
its coordinates with a reversed x scale must be checked after building.
Label units as time or substitutions only when the input tree supports it.

For raw metadata colours, pass `row_nm` / `column_nm` and the corresponding
metadata into each relevant layer, then use `after_stat(value_column)`.
Keep the explicit tip positions identical in every network layer. They map by
ID, not current table order. Check finite y values and uniqueness before the
raw stat can silently average duplicates.

Changing the font or output device may change label widths. Measure on a device
matching the final export when those metrics differ; rebuild after the change.
The bundled input check rejects zero-total nodes for this route too. Resolve
their role before plotting rather than relying on undocumented raw-stat
behaviour for isolates.
