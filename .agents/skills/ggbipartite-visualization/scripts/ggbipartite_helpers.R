# Validate a matrix contract without modifying or filtering the input.
validate_bipartite_matrix <- function(
  interaction_matrix,
  row_tree = NULL,
  column_tree = NULL
) {
  if (
    !is.matrix(interaction_matrix) ||
      !typeof(interaction_matrix) %in% c("integer", "double") ||
      any(dim(interaction_matrix) == 0L)
  ) {
    stop("`interaction_matrix` must be a nonempty numeric matrix.")
  }
  if (
    anyNA(interaction_matrix) || any(!is.finite(interaction_matrix)) ||
      any(interaction_matrix < 0) || !is.finite(sum(interaction_matrix)) ||
      sum(interaction_matrix) <= 0
  ) {
    stop("Weights must be finite, nonnegative, and have a positive total.")
  }

  ids <- list(
    row = rownames(interaction_matrix),
    column = colnames(interaction_matrix)
  )
  trees <- list(row = row_tree, column = column_tree)
  for (side in names(ids)) {
    .validate_bipartite_ids(ids[[side]], paste0("Matrix ", side, " IDs"))
    .validate_bipartite_tree(trees[[side]], ids[[side]], side)
  }

  .stop_for_zero_totals(
    row_ids = ids$row,
    row_totals = rowSums(interaction_matrix),
    column_ids = ids$column,
    column_totals = colSums(interaction_matrix)
  )
  invisible(TRUE)
}

# Validate explicit long-format selectors without filling or aggregating cells.
validate_bipartite_long <- function(
  interaction_data,
  row,
  column,
  weight,
  row_tree = NULL,
  column_tree = NULL
) {
  if (!is.data.frame(interaction_data) || nrow(interaction_data) == 0L) {
    stop("`interaction_data` must be a nonempty data frame.")
  }
  selectors <- c(row = row, column = column, weight = weight)
  if (
    !is.character(selectors) || length(selectors) != 3L ||
      anyNA(selectors) || any(!nzchar(selectors)) || anyDuplicated(selectors)
  ) {
    stop("`row`, `column`, and `weight` must be distinct column-name strings.")
  }
  missing_columns <- setdiff(unname(selectors), names(interaction_data))
  if (length(missing_columns) > 0L) {
    stop(
      "Missing long-data columns: ",
      paste(missing_columns, collapse = ", "),
      "."
    )
  }

  row_ids <- interaction_data[[row]]
  column_ids <- interaction_data[[column]]
  weights <- interaction_data[[weight]]
  .validate_bipartite_ids(
    row_ids,
    paste0("Long-data `", row, "` IDs"),
    require_unique = FALSE
  )
  .validate_bipartite_ids(
    column_ids,
    paste0("Long-data `", column, "` IDs"),
    require_unique = FALSE
  )
  if (
    !typeof(weights) %in% c("integer", "double") || anyNA(weights) ||
      any(!is.finite(weights)) || any(weights < 0) ||
      !is.finite(sum(weights)) || sum(weights) <= 0
  ) {
    stop("Long-data weights must be finite, nonnegative, and have a positive total.")
  }

  pairs <- data.frame(
    row = as.character(row_ids),
    column = as.character(column_ids),
    stringsAsFactors = FALSE
  )
  duplicated_pairs <- duplicated(pairs) | duplicated(pairs, fromLast = TRUE)
  if (any(duplicated_pairs)) {
    labels <- unique(paste0(
      pairs$row[duplicated_pairs],
      " / ",
      pairs$column[duplicated_pairs]
    ))
    stop(
      "Duplicate row-column pairs need an explicit aggregation policy: ",
      paste(labels, collapse = ", "),
      "."
    )
  }

  row_totals <- tapply(weights, as.character(row_ids), sum)
  column_totals <- tapply(weights, as.character(column_ids), sum)
  .stop_for_zero_totals(
    row_ids = names(row_totals),
    row_totals = unname(row_totals),
    column_ids = names(column_totals),
    column_totals = unname(column_totals)
  )
  .validate_bipartite_tree(row_tree, unique(as.character(row_ids)), "row")
  .validate_bipartite_tree(
    column_tree,
    unique(as.character(column_ids)),
    "column"
  )
  invisible(TRUE)
}

# Extract finite, unique tip positions and verify coverage by identifier.
get_bipartite_tip_positions <- function(tree_plot, expected_ids) {
  tree_data <- tree_plot$data
  if (!all(c("isTip", "label", "y") %in% names(tree_data))) {
    stop("The tree plot must contain isTip, label, and y columns.")
  }
  tips <- tree_data[!is.na(tree_data$isTip) & tree_data$isTip, ]
  positions <- tibble::tibble(
    label = as.character(tips$label),
    y = as.numeric(tips$y)
  )
  .validate_bipartite_ids(expected_ids, "Expected tip IDs")
  if (
    nrow(positions) == 0L || anyNA(positions$label) ||
      any(!nzchar(trimws(positions$label))) ||
      anyDuplicated(positions$label) || any(!is.finite(positions$y)) ||
      !setequal(positions$label, expected_ids)
  ) {
    stop("Tip positions must uniquely cover the IDs with finite y values.")
  }
  positions
}

# Return observable ranges used to coordinate separately editable panels.
get_bipartite_panel_ranges <- function(layout) {
  required <- c("nodes", "interactions", "tree_links", "params", "trees")
  if (!is.list(layout) || !all(required %in% names(layout))) {
    stop("`layout` must contain nodes, interactions, tree_links, params, and trees.")
  }
  if (
    !is.data.frame(layout$nodes) ||
      !all(c("side", "id", "xmin", "xmax", "ymin", "ymax") %in%
        names(layout$nodes)) ||
      nrow(layout$nodes) == 0L
  ) {
    stop("`layout$nodes` does not contain the required finite coordinates.")
  }
  node_values <- unlist(
    layout$nodes[c("xmin", "xmax", "ymin", "ymax")],
    use.names = FALSE
  )
  if (anyNA(node_values) || any(!is.finite(node_values))) {
    stop("`layout$nodes` coordinates must be finite.")
  }

  if (
    !is.list(layout$params) ||
      !layout$params$interaction %in% c("abundance", "binary") ||
      !is.data.frame(layout$interactions)
  ) {
    stop("`layout` must declare abundance or binary interactions.")
  }
  if (
    layout$params$interaction == "binary" &&
      all(c("x", "xend") %in% names(layout$interactions))
  ) {
    network_x <- range(c(
      layout$interactions$x,
      layout$interactions$xend
    ))
  } else {
    interaction_x <- unlist(
      layout$interactions[
        intersect(c("x", "xend"), names(layout$interactions))
      ],
      use.names = FALSE
    )
    network_x <- range(c(
      layout$nodes$xmin,
      layout$nodes$xmax,
      interaction_x
    ))
  }
  if (anyNA(network_x) || any(!is.finite(network_x))) {
    stop("Network x coordinates must be finite.")
  }
  link_range <- function(side) {
    links <- layout$tree_links
    if (
      !is.data.frame(links) ||
        !all(c("side", "x", "xend") %in% names(links))
    ) {
      stop("`layout$tree_links` lacks side, x, or xend columns.")
    }
    side_links <- links[links$side == side, , drop = FALSE]
    if (nrow(side_links) == 0L) {
      return(NULL)
    }
    values <- c(side_links$x, side_links$xend)
    if (anyNA(values) || any(!is.finite(values))) {
      stop("Tree-link coordinates must be finite.")
    }
    range(values)
  }

  list(
    y = range(c(layout$nodes$ymin, layout$nodes$ymax)),
    network_x = network_x,
    row_link_x = link_range("row"),
    column_link_x = link_range("column")
  )
}

# Match geom_tipmarquee glyph metrics rather than plain-text approximations.
measure_bipartite_labels_mm <- function(labels, family = "sans", size = 3.5) {
  if (
    !is.character(labels) || length(labels) == 0L || anyNA(labels) ||
      any(!nzchar(labels)) || !is.character(family) ||
      length(family) != 1L || is.na(family) || !nzchar(family) ||
      !is.numeric(size) || length(size) != 1L || !is.finite(size) || size <= 0
  ) {
    stop("Labels, one font family, and a positive finite size are required.")
  }
  label_plot <- ggplot2::ggplot(
    tibble::tibble(label = labels),
    ggplot2::aes(x = 0, y = 0, label = .data$label)
  ) +
    marquee::geom_marquee(family = family, size = size)
  label_grob <- ggplot2::layer_grob(label_plot)[[1L]]
  grid::convertWidth(grid::grobWidth(label_grob), "mm", valueOnly = TRUE)
}

.validate_bipartite_ids <- function(ids, arg_name, require_unique = TRUE) {
  if (
    length(ids) == 0L || anyNA(ids) || any(!nzchar(trimws(as.character(ids)))) ||
      (require_unique && anyDuplicated(as.character(ids)))
  ) {
    requirement <- if (require_unique) "nonblank and unique" else "nonblank"
    stop(arg_name, " must be ", requirement, ".")
  }
  invisible(TRUE)
}

.validate_bipartite_tree <- function(tree, ids, side) {
  if (is.null(tree)) {
    return(invisible(TRUE))
  }
  if (!inherits(tree, "phylo")) {
    stop("The ", side, " tree must be a phylo object.")
  }
  tree_ids <- tree$tip.label
  .validate_bipartite_ids(tree_ids, paste0("The ", side, " tree tip IDs"))
  if (!setequal(as.character(ids), as.character(tree_ids))) {
    stop("The ", side, " tree tips must uniquely match the data IDs.")
  }
  invisible(TRUE)
}

.stop_for_zero_totals <- function(
  row_ids,
  row_totals,
  column_ids,
  column_totals
) {
  zero_rows <- as.character(row_ids[row_totals == 0])
  zero_columns <- as.character(column_ids[column_totals == 0])
  if (length(zero_rows) || length(zero_columns)) {
    stop(
      "Zero-total nodes need an explicit filtering policy. Row IDs: ",
      paste(zero_rows, collapse = ", "),
      "; column IDs: ",
      paste(zero_columns, collapse = ", "),
      "."
    )
  }
  invisible(TRUE)
}
