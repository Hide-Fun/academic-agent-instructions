isotope_plot_delta_require_packages <- function() {
  packages <- c("ggplot2", "ggbothbar", "patchwork")
  missing <- packages[!vapply(packages, requireNamespace, logical(1), quietly = TRUE)]
  if (length(missing) > 0L) {
    stop("Missing required R package(s): ", paste(missing, collapse = ", "), call. = FALSE)
  }
}

isotope_plot_delta_validate_frame <- function(data, role, columns, numeric_columns,
                                              required_projects = integer()) {
  if (!is.data.frame(data)) {
    stop("`", role, "` must be a data frame.", call. = FALSE)
  }

  missing_columns <- setdiff(columns, names(data))
  if (length(missing_columns) > 0L) {
    stop(
      "`", role, "` is missing required column(s): ",
      paste(missing_columns, collapse = ", "),
      call. = FALSE
    )
  }

  invalid_numeric <- numeric_columns[!vapply(data[numeric_columns], is.numeric, logical(1))]
  if (length(invalid_numeric) > 0L) {
    stop(
      "`", role, "` column(s) must be numeric: ",
      paste(invalid_numeric, collapse = ", "),
      call. = FALSE
    )
  }

  non_finite <- numeric_columns[vapply(
    data[numeric_columns],
    function(x) any(!is.finite(x)),
    logical(1)
  )]
  if (length(non_finite) > 0L) {
    stop(
      "`", role, "` column(s) contain missing or non-finite values: ",
      paste(non_finite, collapse = ", "),
      call. = FALSE
    )
  }

  if ("project" %in% columns && any(is.na(data$project))) {
    stop("`", role, "$project` contains missing values.", call. = FALSE)
  }

  if ("label" %in% columns) {
    labels <- as.character(data$label)
    if (any(is.na(labels) | !nzchar(trimws(labels)))) {
      stop("`", role, "$label` contains missing or empty labels.", call. = FALSE)
    }
  }

  available_projects <- unique(as.character(data$project))
  missing_projects <- required_projects[
    !as.character(required_projects) %in% available_projects
  ]
  if (length(missing_projects) > 0L) {
    stop(
      "`", role, "` has no rows for project(s): ",
      paste(missing_projects, collapse = ", "),
      call. = FALSE
    )
  }

  invisible(data)
}

isotope_plot_delta_validate <- function(data) {
  if (!is.list(data) || is.null(names(data))) {
    stop("`data` must be a named list of prepared data frames.", call. = FALSE)
  }

  roles <- c("multiple_groups", "singleton_groups", "label_positions")
  missing_roles <- setdiff(roles, names(data))
  if (length(missing_roles) > 0L) {
    stop("Missing data role(s): ", paste(missing_roles, collapse = ", "), call. = FALSE)
  }

  isotope_plot_delta_validate_frame(
    data$multiple_groups,
    "multiple_groups",
    c("project", "d13c", "d15n", "label"),
    c("d13c", "d15n"),
    required_projects = c(4L, 5L)
  )
  isotope_plot_delta_validate_frame(
    data$singleton_groups,
    "singleton_groups",
    c("project", "d13c", "d15n"),
    c("d13c", "d15n")
  )
  isotope_plot_delta_validate_frame(
    data$label_positions,
    "label_positions",
    c("project", "mean_d13c", "mean_d15n", "label"),
    c("mean_d13c", "mean_d15n"),
    required_projects = c(4L, 5L)
  )

  invisible(data)
}

isotope_plot_delta_panel <- function(data, project_id, isotope_theme) {
  multiple <- data$multiple_groups[data$multiple_groups$project == project_id, , drop = FALSE]
  singleton <- data$singleton_groups[data$singleton_groups$project == project_id, , drop = FALSE]
  labels <- data$label_positions[data$label_positions$project == project_id, , drop = FALSE]

  panel <- ggplot2::ggplot(
    multiple,
    ggplot2::aes(x = .data$d13c, y = .data$d15n, group = .data$label)
  ) +
    ggbothbar::geom_errorbarb(errorbar_tip_size = 2, linewidth = 0.6) +
    ggbothbar::stat_mean_point(size = 3.7)

  if (nrow(singleton) > 0L) {
    panel <- panel + ggplot2::geom_point(
      data = singleton,
      mapping = ggplot2::aes(x = .data$d13c, y = .data$d15n),
      size = 3.7,
      inherit.aes = FALSE
    )
  }

  panel +
    ggplot2::geom_text(
      data = labels,
      mapping = ggplot2::aes(
        x = .data$mean_d13c,
        y = .data$mean_d15n,
        label = .data$label
      ),
      size = 18 / ggplot2::.pt,
      nudge_x = 0.5,
      nudge_y = 0.5,
      inherit.aes = FALSE
    ) +
    ggplot2::labs(
      x = ggbothbar::label_isotope(13, "C", "delta"),
      y = ggbothbar::label_isotope(15, "N", "delta")
    ) +
    ggplot2::scale_x_continuous(breaks = c(-37, -34, -31, -28, -25)) +
    ggplot2::scale_y_continuous(breaks = c(-7, -4, -1, 2, 5)) +
    ggplot2::coord_fixed(
      ratio = 0.6,
      xlim = c(-37, -24),
      ylim = c(-7, 6),
      clip = "off"
    ) +
    isotope_theme
}

isotope_plot_delta <- function(data) {
  isotope_plot_delta_require_packages()
  isotope_plot_delta_validate(data)

  isotope_theme <- ggbothbar::theme_isotope(
    base_size = 20,
    base_family = "Arial",
    base_face = "bold",
    text_color = "black"
  )
  previous_theme <- ggplot2::set_theme(isotope_theme)
  on.exit(ggplot2::set_theme(previous_theme), add = TRUE)

  project4_plot <- isotope_plot_delta_panel(data, 4L, isotope_theme)
  project5_plot <- isotope_plot_delta_panel(data, 5L, isotope_theme)

  project4_plot / project5_plot +
    patchwork::plot_annotation(
      tag_levels = "a",
      tag_prefix = "(",
      tag_suffix = ")"
    ) &
    ggplot2::theme(plot.tag.location = "margin")
}
