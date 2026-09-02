# Manual tree and connector composition

Use this route when one or two phylogenetic trees accompany a shared-layout
network. Keep all panels as named ggplot objects, style them independently, and
assemble them only after their coordinates, margins, labels, and guides are
final.

## Build the shared layout and network panel

Source `scripts/ggbipartite_helpers.R`, validate the input, and compute one
layout with the actual trees. The example below expects a matrix and both
trees; adapt absent sides to `NULL`.

```r
validate_bipartite_matrix(interaction_matrix, row_tree, column_tree)

interaction_mode <- "abundance"
network_layout <- layout_bipartite(
  interaction_matrix,
  interaction = interaction_mode,
  row_tree = row_tree,
  column_tree = column_tree,
  metadata_row = metadata_row,
  metadata_column = metadata_column,
  metadata_row_key = "row_id",
  metadata_column_key = "column_id",
  adjust_box_height = TRUE
)
panel_ranges <- get_bipartite_panel_ranges(network_layout)
```

Construct the network directly. Do not add a fixed aspect coordinate to this
panel: the composition must give every panel the same physical drawing height.

```r
network_plot <- ggplot()
if (interaction_mode == "abundance") {
  network_plot <- network_plot +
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
      linewidth = 0.2
    ) +
    geom_bipnet_box(
      layout = network_layout,
      type = "column",
      fill = "grey35",
      linewidth = 0.2
    )
} else {
  network_plot <- network_plot +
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
    )
}

network_plot <- network_plot +
  scale_x_continuous(expand = expansion(mult = 0)) +
  theme_void()
```

Apply metadata scales and network annotations here, while the network remains
an ordinary named ggplot. Use the prefixed columns documented in
`manual-network-layers.md` and preserve layer order.

## Extract editable adjusted-tree geometry

For the 0.10.0 layout contract, each present side stores `original`,
`validated`, and `geometry` under `network_layout$trees`. Confirm this shape and
the ggplot class before using it. The geometry has already been adjusted to the
shared display coordinates; it does not retain original branch-length x units.

```r
extract_editable_tree <- function(layout, side) {
  tree_component <- layout$trees[[side]]
  if (is.null(tree_component)) {
    return(NULL)
  }
  if (
    !is.list(tree_component) ||
      !all(c("original", "validated", "geometry") %in%
        names(tree_component)) ||
      !inherits(tree_component$geometry, "ggplot")
  ) {
    stop("The installed ggbipartite tree layout contract has changed.")
  }
  tree_plot <- tree_component$geometry
  tree_plot$layers <- Filter(
    function(layer) !inherits(layer$geom, "GeomBlank"),
    tree_plot$layers
  )
  tree_plot + theme_void()
}

row_tree_plot <- extract_editable_tree(network_layout, "row")
column_tree_plot <- extract_editable_tree(network_layout, "column")
```

Removing only known blank padding exposes direct control of x expansion and
physical margins. Inspect layer classes before adapting a different package
version; do not remove user geometry or an unfamiliar layer merely because it
is invisible.

## Add labels and physical inward margins

Choose display labels, font, and size before measuring them. Preserve the tip
IDs used for layout matching. The following assumes both tree panels exist:

```r
label_family <- "sans"
tip_text_size <- 3.5
connector_gap_mm <- 3

row_tip_labels <- row_tree_plot$data$label[
  !is.na(row_tree_plot$data$isTip) & row_tree_plot$data$isTip
]
column_tip_labels <- column_tree_plot$data$label[
  !is.na(column_tree_plot$data$isTip) & column_tree_plot$data$isTip
]

row_margin <- margin(t = 5.5, r = 0, b = 5.5, l = 0)
row_margin[2] <- grid::unit(
  measure_bipartite_labels_mm(
    row_tip_labels,
    family = label_family,
    size = tip_text_size
  ),
  "mm"
)
column_margin <- margin(t = 5.5, r = 0, b = 5.5, l = 0)
column_margin[4] <- grid::unit(
  measure_bipartite_labels_mm(
    column_tip_labels,
    family = label_family,
    size = tip_text_size
  ),
  "mm"
)

row_tree_plot <- row_tree_plot +
  geom_tipmarquee(
    align = TRUE,
    hjust = 0,
    linetype = "dotted",
    family = label_family,
    size = tip_text_size
  ) +
  scale_x_continuous(expand = expansion(mult = c(0.05, 0))) +
  theme(plot.margin = row_margin)

column_tree_plot <- column_tree_plot +
  geom_tipmarquee(
    align = TRUE,
    hjust = 1,
    linetype = "dotted",
    family = label_family,
    size = tip_text_size
  ) +
  scale_x_reverse(expand = expansion(mult = c(0, 0.05))) +
  theme(plot.margin = column_margin)
```

Measure styled Markdown or scientific-name labels after styling, not the raw
IDs. If only one tree is present, create and measure only that side.

## Build abundance connector panels directly

Abundance tree tips and box centres can differ in y, so the layout records
connector segments in `network_layout$tree_links`. Binary mode aligns the tree
tips directly to node centres and has no separate connector data.

```r
build_connector_panel <- function(layout, side, gap_mm) {
  links <- layout$tree_links[
    layout$tree_links$side == side,
    ,
    drop = FALSE
  ]
  if (nrow(links) == 0L) {
    return(NULL)
  }
  link_margin <- margin(t = 5.5, b = 5.5)
  link_margin[c(2, 4)] <- grid::unit(gap_mm, "mm")
  ggplot(
    links,
    aes(x = x, xend = xend, y = y, yend = yend, group = id)
  ) +
    geom_segment(linewidth = 0.35, colour = "grey45") +
    scale_x_continuous(limits = c(0, 1), expand = expansion(mult = 0)) +
    theme_void() +
    theme(plot.margin = link_margin)
}

row_link_plot <- build_connector_panel(
  network_layout,
  "row",
  connector_gap_mm
)
column_link_plot <- build_connector_panel(
  network_layout,
  "column",
  connector_gap_mm
)
```

Keep connector styling independent on each side when the figure requires it.
Do not recompute endpoints from row order or from another layout.

## Synchronize y coordinates and assemble explicitly

Apply identical y limits, expansion, clipping, and top/bottom margins to every
active component. Component-specific left and right margins remain intact.

```r
common_y <- scale_y_continuous(
  limits = panel_ranges$y,
  expand = expansion(mult = 0.05)
)

add_common_y <- function(plot, x_limits = NULL) {
  if (is.null(plot)) {
    return(NULL)
  }
  plot + common_y + coord_cartesian(xlim = x_limits, clip = "off")
}

row_tree_plot <- add_common_y(row_tree_plot)
row_link_plot <- add_common_y(row_link_plot)
network_plot <- add_common_y(
  network_plot + theme(plot.margin = margin(t = 5.5, b = 5.5)),
  x_limits = panel_ranges$network_x
)
column_link_plot <- add_common_y(column_link_plot)
column_tree_plot <- add_common_y(column_tree_plot)

components <- list(
  row_tree = row_tree_plot,
  row_link = row_link_plot,
  network = network_plot,
  column_link = column_link_plot,
  column_tree = column_tree_plot
)
components <- components[!vapply(components, is.null, logical(1))]
component_widths <- c(
  row_tree = 1.5,
  row_link = 0.5,
  network = 4,
  column_link = 0.5,
  column_tree = 1.5
)

figure <- patchwork::wrap_plots(
  components,
  nrow = 1,
  widths = unname(component_widths[names(components)]),
  guides = "collect"
)
```

Set legend position on compatible component plots before guide collection, or
apply only a non-margin global theme after assembly. Never use a final `&
theme(plot.margin = ...)`, which would overwrite the physical alignment work.

## Verify the manual composition

At the requested output dimensions, verify all of the following:

1. Tree tips, connector IDs, and network nodes match by identifier.
2. Every active panel has the same built y limits, expansion, and drawing height.
3. Connectors terminate at the intended tip and box-centre y coordinates.
4. Inward labels and strokes are not clipped or touching connector segments.
5. Changing component widths does not change vertical endpoint alignment.
6. Binary compositions contain no unintended empty connector panels.

When data-space agreement does not establish physical alignment, inspect the
drawn patchwork grob and device coordinates. Do not call the figure verified
after object construction alone.
