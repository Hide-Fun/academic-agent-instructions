suppressPackageStartupMessages({
  library(stats)
  library(utils)
  library(ggplot2)
  library(ragg)
})

command <- commandArgs(trailingOnly = FALSE)
script_argument <- grep("^--file=", command, value = TRUE)
if (length(script_argument) != 1L) {
  stop("Run this test with Rscript.", call. = FALSE)
}

script_path <- normalizePath(sub("^--file=", "", script_argument))
test_dir <- dirname(script_path)
repo_root <- normalizePath(file.path(test_dir, "..", ".."))
arguments <- commandArgs(trailingOnly = TRUE)
if (length(arguments) > 1L) {
  stop("Usage: Rscript run-mock-test.R [output-directory]", call. = FALSE)
}

output_dir <- if (length(arguments) == 1L) {
  normalizePath(arguments[[1L]], mustWork = FALSE)
} else {
  file.path(test_dir, "results")
}
dir.create(output_dir, recursive = TRUE, showWarnings = FALSE)

source(file.path(
  repo_root,
  ".agents",
  "skills",
  "isotope-plot-delta",
  "scripts",
  "isotope_plot_delta.R"
))
source(file.path(
  repo_root,
  ".agents",
  "skills",
  "isotope-plot-epsilon",
  "scripts",
  "isotope_plot_epsilon.R"
))

fixture_path <- file.path(test_dir, "mock_isotope_project4.csv")
mock <- read.csv(fixture_path, stringsAsFactors = FALSE)
if (!identical(unique(mock$project), 4L)) {
  stop("The fixture must contain exactly project 4.", call. = FALSE)
}

group_counts <- table(mock$label)
single_group <- mock$label %in% names(group_counts[group_counts == 1L])

delta_labels <- aggregate(
  cbind(d13c, d15n) ~ project + label,
  data = mock,
  FUN = mean
)
names(delta_labels)[names(delta_labels) == "d13c"] <- "mean_d13c"
names(delta_labels)[names(delta_labels) == "d15n"] <- "mean_d15n"

epsilon_labels <- aggregate(
  cbind(e13c, e15n) ~ project + label,
  data = mock,
  FUN = mean
)
names(epsilon_labels)[names(epsilon_labels) == "e13c"] <- "mean_e13c"
names(epsilon_labels)[names(epsilon_labels) == "e15n"] <- "mean_e15n"

delta_data <- list(
  multiple_groups = mock[
    !single_group,
    c("project", "d13c", "d15n", "label"),
    drop = FALSE
  ],
  singleton_groups = mock[
    single_group,
    c("project", "d13c", "d15n"),
    drop = FALSE
  ],
  label_positions = delta_labels[,
    c("project", "mean_d13c", "mean_d15n", "label"),
    drop = FALSE
  ]
)

epsilon_data <- list(
  target_multiple_groups = mock[
    !single_group & mock$type == "target",
    c("project", "e13c", "e15n", "label"),
    drop = FALSE
  ],
  reference_multiple_groups = mock[
    !single_group & mock$type == "reference",
    c("project", "e13c", "e15n"),
    drop = FALSE
  ],
  singleton_groups = mock[
    single_group,
    c("project", "e13c", "e15n"),
    drop = FALSE
  ],
  label_positions = epsilon_labels[,
    c("project", "mean_e13c", "mean_e15n", "label"),
    drop = FALSE
  ]
)

previous_theme <- theme_get()
delta_plot <- isotope_plot_delta(delta_data)
epsilon_plot <- isotope_plot_epsilon(epsilon_data)

delta_wide_data <- delta_data
delta_wide_data$multiple_groups$d13c <- 2 * delta_wide_data$multiple_groups$d13c
delta_wide_data$singleton_groups$d13c <- 2 *
  delta_wide_data$singleton_groups$d13c
delta_wide_data$label_positions$mean_d13c <- 2 *
  delta_wide_data$label_positions$mean_d13c
delta_wide_plot <- isotope_plot_delta(delta_wide_data)

epsilon_wide_data <- epsilon_data
epsilon_wide_data$target_multiple_groups$e13c <- 2 *
  epsilon_wide_data$target_multiple_groups$e13c
epsilon_wide_data$reference_multiple_groups$e13c <- 2 *
  epsilon_wide_data$reference_multiple_groups$e13c
epsilon_wide_data$singleton_groups$e13c <- 2 *
  epsilon_wide_data$singleton_groups$e13c
epsilon_wide_data$label_positions$mean_e13c <- 2 *
  epsilon_wide_data$label_positions$mean_e13c
epsilon_wide_plot <- isotope_plot_epsilon(epsilon_wide_data)

stopifnot(
  inherits(delta_plot, "ggplot"),
  !inherits(delta_plot, "patchwork"),
  inherits(epsilon_plot, "ggplot"),
  !inherits(epsilon_plot, "patchwork"),
  identical(theme_get(), previous_theme),
  length(delta_plot$layers) == 4L,
  length(epsilon_plot$layers) == 7L,
  !"Autotrophic plants" %in% epsilon_plot$layers[[4L]]$data$label,
  inherits(epsilon_plot$layers[[6L]]$geom, "GeomHline"),
  inherits(epsilon_plot$layers[[7L]]$geom, "GeomVline"),
  is.null(delta_plot$coordinates$limits$x),
  is.null(delta_plot$coordinates$limits$y),
  is.null(epsilon_plot$coordinates$limits$x),
  is.null(epsilon_plot$coordinates$limits$y),
  is.finite(delta_plot$coordinates$ratio),
  is.finite(epsilon_plot$coordinates$ratio),
  delta_wide_plot$coordinates$ratio > delta_plot$coordinates$ratio,
  epsilon_wide_plot$coordinates$ratio > epsilon_plot$coordinates$ratio
)

remove_project <- function(frame) {
  frame[, setdiff(names(frame), "project"), drop = FALSE]
}
stopifnot(
  inherits(isotope_plot_delta(lapply(delta_data, remove_project)), "ggplot"),
  inherits(isotope_plot_epsilon(lapply(epsilon_data, remove_project)), "ggplot")
)

mixed_delta <- delta_data
mixed_delta$label_positions$project[[1L]] <- 5L
mixed_delta_error <- tryCatch(
  isotope_plot_delta(mixed_delta),
  error = function(error) conditionMessage(error)
)

mixed_epsilon <- epsilon_data
mixed_epsilon$label_positions$project[[1L]] <- 5L
mixed_epsilon_error <- tryCatch(
  isotope_plot_epsilon(mixed_epsilon),
  error = function(error) conditionMessage(error)
)

stopifnot(
  grepl("multiple projects", mixed_delta_error, fixed = TRUE),
  grepl("multiple projects", mixed_epsilon_error, fixed = TRUE)
)

delta_output <- file.path(output_dir, "mock_project4_delta.png")
epsilon_output <- file.path(output_dir, "mock_project4_epsilon.png")
results_output <- file.path(output_dir, "test-results.txt")

ggsave(
  delta_output,
  plot = delta_plot,
  device = agg_png,
  width = 240,
  height = 160,
  units = "mm",
  dpi = 150,
  bg = "white"
)
ggsave(
  epsilon_output,
  plot = epsilon_plot,
  device = agg_png,
  width = 240,
  height = 160,
  units = "mm",
  dpi = 150,
  bg = "white"
)

results <- c(
  "status=passed",
  "fixture=mock_isotope_project4.csv",
  paste0("project=", unique(mock$project)),
  paste0("rows=", nrow(mock)),
  paste0("singleton_label=", mock$label[single_group]),
  "single_panel_delta=true",
  "single_panel_epsilon=true",
  "project_column_optional=true",
  "multiple_projects_rejected_delta=true",
  "multiple_projects_rejected_epsilon=true",
  "epsilon_autotrophic_label_hidden=true",
  "epsilon_zero_lines_last=true",
  "dynamic_axis_limits_delta=true",
  "dynamic_axis_limits_epsilon=true",
  "render_width_mm=240",
  "render_height_mm=160",
  "render_dpi=150"
)
writeLines(results, results_output, useBytes = TRUE)

cat(paste(results, collapse = "\n"), "\n", sep = "")
cat("output_dir=", output_dir, "\n", sep = "")
