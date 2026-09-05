suppressPackageStartupMessages({
  library(ggplot2)
  library(ggbothbar)
})

isotope_plot_delta_validate_frame <- function(
  data,
  role,
  columns,
  numeric_columns
) {
  if (!is.data.frame(data)) {
    stop("`", role, "` must be a data frame.", call. = FALSE)
  }

  missing_columns <- setdiff(columns, names(data))
  if (length(missing_columns) > 0L) {
    stop(
      "`",
      role,
      "` is missing required column(s): ",
      paste(missing_columns, collapse = ", "),
      call. = FALSE
    )
  }

  invalid_numeric <- numeric_columns[
    !vapply(data[numeric_columns], is.numeric, logical(1))
  ]
  if (length(invalid_numeric) > 0L) {
    stop(
      "`",
      role,
      "` column(s) must be numeric: ",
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
      "`",
      role,
      "` column(s) contain missing or non-finite values: ",
      paste(non_finite, collapse = ", "),
      call. = FALSE
    )
  }

  if ("label" %in% columns) {
    labels <- as.character(data$label)
    if (any(is.na(labels) | !nzchar(trimws(labels)))) {
      stop(
        "`",
        role,
        "$label` contains missing or empty labels.",
        call. = FALSE
      )
    }
  }

  invisible(data)
}

isotope_plot_delta_validate_project_scope <- function(data, roles) {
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

isotope_plot_delta_validate <- function(data) {
  if (!is.list(data) || is.null(names(data))) {
    stop("`data` must be a named list of prepared data frames.", call. = FALSE)
  }

  roles <- c("multiple_groups", "singleton_groups", "label_positions")
  missing_roles <- setdiff(roles, names(data))
  if (length(missing_roles) > 0L) {
    stop(
      "Missing data role(s): ",
      paste(missing_roles, collapse = ", "),
      call. = FALSE
    )
  }

  isotope_plot_delta_validate_frame(
    data$multiple_groups,
    "multiple_groups",
    c("d13c", "d15n", "label"),
    c("d13c", "d15n")
  )
  isotope_plot_delta_validate_frame(
    data$singleton_groups,
    "singleton_groups",
    c("d13c", "d15n"),
    c("d13c", "d15n")
  )
  isotope_plot_delta_validate_frame(
    data$label_positions,
    "label_positions",
    c("mean_d13c", "mean_d15n", "label"),
    c("mean_d13c", "mean_d15n")
  )
  isotope_plot_delta_validate_project_scope(data, roles)

  invisible(data)
}

isotope_plot_delta_panel <- function(data, isotope_theme) {
  multiple <- data$multiple_groups
  singleton <- data$singleton_groups
  labels <- data$label_positions

  panel <- ggplot(
    multiple,
    aes(x = .data$d13c, y = .data$d15n, group = .data$label)
  ) +
    geom_errorbarb(errorbar_tip_size = 2, linewidth = 0.6) +
    stat_mean_point(size = 3.7)

  if (nrow(singleton) > 0L) {
    panel <- panel +
      geom_point(
        data = singleton,
        mapping = aes(x = .data$d13c, y = .data$d15n),
        size = 3.7,
        inherit.aes = FALSE
      )
  }

  panel <- panel +
    geom_text(
      data = labels,
      mapping = aes(
        x = .data$mean_d13c,
        y = .data$mean_d15n,
        label = .data$label
      ),
      size = 18 / .pt,
      nudge_x = 0.5,
      nudge_y = 0.5,
      inherit.aes = FALSE
    ) +
    labs(
      x = label_isotope(13, "C", "delta"),
      y = label_isotope(15, "N", "delta")
    ) +
    scale_x_continuous(expand = expansion(mult = c(0.05, 0.2))) +
    scale_y_continuous(expand = expansion(mult = c(0.05, 0.2))) +
    isotope_theme

  fix_limit(panel, .ratio = 0.65, .clip = "off")
}

isotope_plot_delta <- function(data) {
  isotope_plot_delta_validate(data)

  isotope_theme <- theme_isotope(
    base_size = 20,
    base_family = "Arial",
    base_face = "bold",
    text_color = "black"
  )
  previous_theme <- set_theme(isotope_theme)
  on.exit(set_theme(previous_theme), add = TRUE)

  isotope_plot_delta_panel(data, isotope_theme)
}
