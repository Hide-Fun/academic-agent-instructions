# Shared-layout abundance or binary figures

Use this route unless original branch-length units are explicitly required.
For network-only figures, use the composer directly; the inward-label spacing
recipe below is for compositions with one or two trees.

## Input and initial composition

Load `ggplot2`, `ggtree`, and `ggbipartite`; source `scripts/cophylo_helpers.R`
from the resolved skill directory. The code below expects `interaction_matrix`,
`row_tree`, and `column_tree`; absent trees are `NULL`. It creates `figure`.
Choose `interaction_mode`, font, text size, and gap for the actual task.
Do not assume that example entity names or colours apply to the user's data.

```r
validate_cophylo_matrix(
  interaction_matrix, row_tree, column_tree
)
interaction_mode <- "abundance"
label_family <- "sans"
tip_text_size <- 3.5
gap_mm <- 3

network_layout <- layout_bipartite(
  interaction_matrix,
  interaction = interaction_mode,
  row_tree = row_tree,
  column_tree = column_tree
)
composed <- plot_bipartite(network_layout)

for (side in c("row", "column")) {
  component_name <- paste0(side, "_tree")
  tree_plot <- composed$components[[component_name]]
  if (is.null(tree_plot)) {
    next
  }
  # v0.10.0 uses GeomBlank to reserve coordinate-based tree padding.
  tree_plot$layers <- Filter(
    function(layer) !inherits(layer$geom, "GeomBlank"), tree_plot$layers
  )
  is_row <- side == "row"
  inward <- if (is_row) 2L else 4L
  plot_margin <- tree_plot$theme$plot.margin
  label_width <- measure_cophylo_labels_mm(
    tree_plot$data$label[tree_plot$data$isTip],
    family = label_family,
    size = tip_text_size
  )
  # Binary compositions do not contain separate connector panels.
  tree_gap <- if (interaction_mode == "binary") gap_mm else 0
  plot_margin[inward] <- grid::unit(label_width + tree_gap, "mm")
  tree_scale <- if (is_row) {
    scale_x_continuous(expand = expansion(mult = c(0.05, 0)))
  } else {
    scale_x_reverse(expand = expansion(mult = c(0, 0.05)))
  }
  composed$components[[component_name]] <- tree_plot +
    geom_tipmarquee(
      align = TRUE,
      hjust = if (is_row) 0 else 1,
      linetype = "dotted",
      family = label_family,
      size = tip_text_size
    ) +
    tree_scale +
    theme(plot.margin = plot_margin)
}

for (component_name in c("row_link", "column_link")) {
  link_plot <- composed$components[[component_name]]
  if (is.null(link_plot)) {
    next
  }
  link_margin <- link_plot$theme$plot.margin
  link_margin[c(2, 4)] <- grid::unit(gap_mm, "mm")
  composed$components[[component_name]] <- link_plot +
    theme(plot.margin = link_margin)
}

if (interaction_mode == "binary") {
  network_plot <- composed$components$network
  link_data <- ggplot2::layer_data(network_plot, i = 1L)
  endpoint_range <- range(c(link_data$x, link_data$xend))
  composed$components$network <- network_plot +
    scale_x_continuous(expand = expansion(mult = 0)) +
    coord_cartesian(xlim = endpoint_range, clip = "off")
}

figure <- as_patchwork(composed) +
  patchwork::plot_layout(guides = "collect") &
  theme(legend.position = "bottom")
```

Inspect the existing layers before removing `GeomBlank` in a different version
or a user-edited plot. Remove only known automatic padding, not user geometry.
The common y scales and top/bottom margins come from the composer. Retain them
when replacing layers. Zero-weight cells represent absent links, but zero-total
rows or columns are rejected. Report their IDs and obtain a filtering policy;
do not silently prune tree tips or introduce pseudocounts to hide the problem.

In abundance mode, each connector has `gap_mm` outside both ends: measured
label outer edge on the tree side, box outer edge on the network side. The
network itself uses zero x expansion. Use named `widths` with `as_patchwork()`
or `plot_bipartite()` to control connector length independently of these gaps.
When changing widths, recheck physical y alignment and clipping.

## Metadata and box labels

Pass metadata when constructing the layout, not later through the composer:

- Matrix keys default to `row` / `column`. For other keys use
  `metadata_row_key = "host"` and `metadata_column_key = "symbiont"`.
- Long-table keys default to the selected ID columns. Duplicate cells need an
  explicitly chosen aggregation function; absence versus missingness must be
  settled before the conversion to a matrix fills unobserved cells with zero.
- Metadata keys must be unique. Missing metadata matches can yield `NA` rather
  than an error; check coverage before plotting a required category.
- Values become `row_...` / `column_...`, e.g. `row_host_lineage`.
  Replace the network's layers while retaining its scales, data, and geometry.
  Use `geom_bipnet_box(aes(fill = row_host_lineage), layout = network_layout,
  type = "row")`; no `after_stat()` in this route.
- Obtain label centres from `network_layout$nodes` or the corresponding built
  box layer, and join by side and ID. Do not mix coordinates from a separately
  recomputed `construct_bn_coordination()` call, original row positions, or a
  hand-reversed order. Check names in the actual object before selecting fields.

No raw `geom_treescale()` on these adjusted trees: it would label display
coordinates as though they were original branch-length units.
