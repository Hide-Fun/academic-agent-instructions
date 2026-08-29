isotope_plot_epsilon_require_packages <- function() {
  packages <- c("ggplot2", "ggbothbar")
  missing <- packages[!vapply(packages, requireNamespace, logical(1), quietly = TRUE)]
  if (length(missing) > 0L) {
    stop("Missing required R package(s): ", paste(missing, collapse = ", "), call. = FALSE)
  }
}

isotope_plot_epsilon_validate_frame <- function(data, role, columns, numeric_columns) {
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

  if ("label" %in% columns) {
    labels <- as.character(data$label)
    if (any(is.na(labels) | !nzchar(trimws(labels)))) {
      stop("`", role, "$label` contains missing or empty labels.", call. = FALSE)
    }
  }

  invisible(data)
}

isotope_plot_epsilon_validate_project_scope <- function(data, roles) {
  project_ids <- character()

  for (role in roles) {
    frame <- data[[role]]
    if (!"project" %in% names(frame) || nrow(frame) == 0L) {
      next
    }
    if (any(is.na(frame$project))) {
      stop("`", role, "$project` contains missing values.", call. = FALSE)
    }
    project_ids <- c(project_ids, unique(as.character(frame$project)))
  }

  project_ids <- unique(project_ids)
  if (length(project_ids) > 1L) {
    stop(
      "Input roles contain multiple projects: ",
      paste(project_ids, collapse = ", "),
      ". Select one project before plotting.",
      call. = FALSE
    )
  }

  invisible(project_ids)
}

isotope_plot_epsilon_validate <- function(data) {
  if (!is.list(data) || is.null(names(data))) {
    stop("`data` must be a named list of prepared data frames.", call. = FALSE)
  }

  roles <- c(
    "target_multiple_groups",
    "reference_multiple_groups",
    "singleton_groups",
    "label_positions"
  )
  missing_roles <- setdiff(roles, names(data))
  if (length(missing_roles) > 0L) {
    stop("Missing data role(s): ", paste(missing_roles, collapse = ", "), call. = FALSE)
  }

  isotope_plot_epsilon_validate_frame(
    data$target_multiple_groups,
    "target_multiple_groups",
    c("e13c", "e15n", "label"),
    c("e13c", "e15n")
  )
  isotope_plot_epsilon_validate_frame(
    data$reference_multiple_groups,
    "reference_multiple_groups",
    c("e13c", "e15n"),
    c("e13c", "e15n")
  )
  isotope_plot_epsilon_validate_frame(
    data$singleton_groups,
    "singleton_groups",
    c("e13c", "e15n"),
    c("e13c", "e15n")
  )
  isotope_plot_epsilon_validate_frame(
    data$label_positions,
    "label_positions",
    c("mean_e13c", "mean_e15n", "label"),
    c("mean_e13c", "mean_e15n")
  )
  isotope_plot_epsilon_validate_project_scope(data, roles)

  invisible(data)
}

isotope_plot_epsilon_panel <- function(data, isotope_theme) {
  target <- data$target_multiple_groups
  reference <- data$reference_multiple_groups
  singleton <- data$singleton_groups
  labels <- data$label_positions[
    as.character(data$label_positions$label) != "Autotrophic plants",
    ,
    drop = FALSE
  ]

  panel <- ggplot2::ggplot() +
    ggbothbar::geom_errorbox(
      data = reference,
      mapping = ggplot2::aes(x = .data$e13c, y = .data$e15n),
      colour = "#028760",
      fill = NA
    ) +
    ggbothbar::geom_errorbarb(
      data = target,
      mapping = ggplot2::aes(x = .data$e13c, y = .data$e15n, group = .data$label),
      errorbar_tip_size = 2,
      linewidth = 0.6
    ) +
    ggbothbar::stat_mean_point(
      data = target,
      mapping = ggplot2::aes(x = .data$e13c, y = .data$e15n, group = .data$label),
      fill = "white",
      size = 3.7,
      stroke = 1
    ) +
    ggplot2::geom_text(
      data = labels,
      mapping = ggplot2::aes(
        x = .data$mean_e13c,
        y = .data$mean_e15n,
        label = .data$label
      ),
      size = 18 / ggplot2::.pt,
      nudge_x = 0.5,
      nudge_y = 0.5
    )

  if (nrow(singleton) > 0L) {
    panel <- panel + ggplot2::geom_point(
      data = singleton,
      mapping = ggplot2::aes(x = .data$e13c, y = .data$e15n),
      size = 3.7
    )
  }

  panel +
    ggplot2::geom_hline(yintercept = 0, linetype = "dashed", colour = "grey") +
    ggplot2::geom_vline(xintercept = 0, linetype = "dashed", colour = "grey") +
    ggplot2::labs(
      x = ggbothbar::label_isotope(13, "C", "epsilon"),
      y = ggbothbar::label_isotope(15, "N", "epsilon")
    ) +
    ggplot2::scale_x_continuous(breaks = c(-1, 2, 5, 8, 11)) +
    ggplot2::scale_y_continuous(breaks = c(-1, 1, 3, 5, 7, 9, 11)) +
    ggplot2::coord_fixed(
      ratio = 0.6,
      xlim = c(-1, 11),
      ylim = c(-1, 11),
      clip = "off"
    ) +
    isotope_theme
}

isotope_plot_epsilon <- function(data) {
  isotope_plot_epsilon_require_packages()
  isotope_plot_epsilon_validate(data)

  isotope_theme <- ggbothbar::theme_isotope(
    base_size = 20,
    base_family = "Arial",
    base_face = "bold",
    text_color = "black"
  )
  previous_theme <- ggplot2::set_theme(isotope_theme)
  on.exit(ggplot2::set_theme(previous_theme), add = TRUE)

  isotope_plot_epsilon_panel(data, isotope_theme)
}
