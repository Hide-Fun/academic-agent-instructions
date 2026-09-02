# Annotation and export checks

## Labels and node results

- Use `geom_tipmarquee(align = TRUE)` for aligned, Markdown-aware labels;
  `geom_nodemarquee(node = "internal")` for internal support labels.
  Keep the right tree reversed with inward-facing `hjust = 1`.
- Preserve tip IDs when italicizing scientific names or changing displayed
  labels. Inspect `style_sciname()` / `style_tree_label()` help if needed.
  Measure the actual rendered labels after applying style, including bold,
  italics, line breaks, and font changes. Do not measure undecorated IDs instead.
- A numeric node label is not automatically bootstrap support. Establish
  whether it is bootstrap, posterior probability, another statistic, or a
  synthetic demonstration before formatting or naming it.
- Existing RPANDA-like tables can be joined by `node` with `%<+%` and drawn
  using `ggtree::geom_nodepoint()`. They do not require installing or running
  RPANDA merely to plot. Do not pass `node = "internal"` to `geom_nodepoint()`.
- Verify unique integer node IDs within the selected dataset and confirm they
  refer to the exact plotted tree, not a pruned, rerooted, or re-estimated tree.
  Check membership in the internal node set and preserve pre-join x/y data.
- Preserve the user's tested hypothesis, correction method, and significance
  threshold. The source document's `pvalue_upper_corrected < 0.05` and dataset
  filter are examples, not default analyses for new data.
- For signed effects such as Mantel correlations, use a diverging colour scale
  centred at zero and consistent limits across both trees. If also encoding
  point size, state whether size represents signed value or absolute magnitude;
  do not imply strong negative effects are weak simply because points are small.
  Handle zero significant nodes and constant effect values explicitly rather
  than building scales from an empty `range()`.
- Preserve both trees' physical inward margins and connector gaps when adding
  node points and legends. Collect only compatible guides. Recheck panel
  heights after guide changes.

## Output and regression checks

For ordinary output, adapt dimensions to label count and requested format.
Prefer vector PDF/SVG for line work when supported by the required renderer;
use a high-resolution PNG for HTML/raster use. A 300–350 dpi PNG is a reasonable
starting point, not a journal-wide rule. Retina output can double pixel
dimensions; inspect the generated image rather than inferring quality from a
YAML number alone. The source site uses `fig-format: retina`, `fig-dpi: 350`.

Pass the composed `figure` to `ggsave()`. Do not export `network_plot` alone.
Use the project's output directory and avoid overwriting unrelated files.
Check that the requested font and device are available. For a PDF, use
`device = grDevices::cairo_pdf` when Cairo is available; otherwise explain the
chosen alternative. DPI does not increase vector line resolution.

For layout changes, verify these observable properties:

1. Built endpoint IDs match the intended tree labels/boxes, including shuffled
   input order and unequal numbers of tips. Do not compare y vectors without IDs.
2. All tree/network/link panels share y range, expansion, actual drawing height,
   and top/bottom margins. When needed, inspect `patchwork::patchworkGrob()` and
   `grid::deviceLoc()` on the drawn device, not just data-space coordinates.
3. Connector-to-label and connector-to-box gaps are positive and as requested.
   Measure label *outer edge* to endpoint centre, not label anchor to endpoint.
   The source recipes use the widest label per side, so shorter labels may have
   larger clearances. Check glyphs, endpoints, line strokes, and clipping visually.
4. In the original-scale route, tree x/y remain equal to the baseline by node ID,
   and each built scale-bar segment has the stated width in original units.
5. Inspect at the actual output dimensions and at a second width if resize
   stability matters. Keep legend and node-overlay variants in this check.
6. For Quarto, render only the changed chapter/output unless the task needs a
   full rebuild. Check local image references and anchors, and report PDF or
   other formats left stale. Do not publish as a side effect of local rendering.

Record relevant `packageVersion()` values or `sessionInfo()` with the project
output. Keep synthetic data and mock test results clearly labelled; a successful
render is not evidence of a biological association or statistical significance.
