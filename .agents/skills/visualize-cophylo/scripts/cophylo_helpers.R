# Validate the example's matrix contract without modifying the input.
validate_cophylo_matrix <- function(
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

  trees <- list(row = row_tree, column = column_tree)
  ids <- list(
    row = rownames(interaction_matrix),
    column = colnames(interaction_matrix)
  )
  for (side in names(ids)) {
    side_ids <- ids[[side]]
    if (
      is.null(side_ids) || anyNA(side_ids) ||
        any(!nzchar(trimws(side_ids))) || anyDuplicated(side_ids)
    ) {
      stop("Matrix ", side, " IDs must be nonblank and unique.")
    }
    tree <- trees[[side]]
    if (is.null(tree)) {
      next
    }
    if (!inherits(tree, "phylo")) {
      stop("The ", side, " tree must be a phylo object.")
    }
    tree_ids <- tree$tip.label
    if (
      anyNA(tree_ids) || any(!nzchar(trimws(tree_ids))) ||
        anyDuplicated(tree_ids) || !setequal(side_ids, tree_ids)
    ) {
      stop("The ", side, " tree tips must uniquely match the matrix IDs.")
    }
  }

  zero_rows <- rownames(interaction_matrix)[rowSums(interaction_matrix) == 0]
  zero_columns <- colnames(interaction_matrix)[
    colSums(interaction_matrix) == 0
  ]
  if (length(zero_rows) || length(zero_columns)) {
    stop(
      "Zero-total nodes need an explicit filtering policy. Row IDs: ",
      paste(zero_rows, collapse = ", "), "; column IDs: ",
      paste(zero_columns, collapse = ", "), "."
    )
  }
  invisible(TRUE)
}

# Raw layers otherwise average duplicate labels and discard invalid y values.
get_cophylo_tip_positions <- function(tree_plot, expected_ids) {
  tree_data <- tree_plot$data
  if (!all(c("isTip", "label", "y") %in% names(tree_data))) {
    stop("The tree plot must contain isTip, label, and y columns.")
  }
  tips <- tree_data[!is.na(tree_data$isTip) & tree_data$isTip, ]
  positions <- tibble::tibble(
    label = as.character(tips$label),
    y = as.numeric(tips$y)
  )
  if (
    nrow(positions) == 0L || anyNA(positions$label) ||
      any(!nzchar(trimws(positions$label))) ||
      anyDuplicated(positions$label) || any(!is.finite(positions$y)) ||
      anyNA(expected_ids) || anyDuplicated(expected_ids) ||
      !setequal(positions$label, expected_ids)
  ) {
    stop("Tip positions must uniquely cover the IDs with finite y values.")
  }
  positions
}

# Match geom_tipmarquee's glyph metrics rather than plain-text approximations.
measure_cophylo_labels_mm <- function(labels, family = "sans", size = 3.5) {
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
