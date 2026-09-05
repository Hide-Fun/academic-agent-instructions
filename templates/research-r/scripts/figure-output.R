required_packages <- c("ggplot2", "svglite")
missing_packages <- required_packages[
  !vapply(required_packages, requireNamespace, logical(1), quietly = TRUE)
]

if (length(missing_packages) > 0L) {
  stop(
    "Required package(s) not installed: ",
    paste(missing_packages, collapse = ", "),
    call. = FALSE
  )
}

library(ggplot2)
library(svglite)

assert_scalar_string <- function(x, name) {
  if (!is.character(x) || length(x) != 1L || is.na(x) || !nzchar(x)) {
    stop(name, " must be one non-empty string.", call. = FALSE)
  }
}

assert_positive_number <- function(x, name) {
  if (
    !is.numeric(x) || length(x) != 1L || is.na(x) || !is.finite(x) || x <= 0
  ) {
    stop(name, " must be one finite positive number.", call. = FALSE)
  }
}

check_output_arguments <- function(plot, stem, width_mm, height_mm) {
  if (missing(plot) || is.null(plot)) {
    stop("plot must be supplied explicitly.", call. = FALSE)
  }

  assert_scalar_string(stem, "stem")
  assert_positive_number(width_mm, "width_mm")
  assert_positive_number(height_mm, "height_mm")

  output_extensions <- c(
    "pdf",
    "svg",
    "png",
    "jpg",
    "jpeg",
    "tif",
    "tiff",
    "bmp",
    "eps",
    "ps"
  )
  if (tolower(tools::file_ext(basename(stem))) %in% output_extensions) {
    stop("stem must not include an output file extension.", call. = FALSE)
  }

  dir.create(dirname(stem), recursive = TRUE, showWarnings = FALSE)
}

# Save the same completed plot object as the canonical vector pair.
save_paper_figure <- function(plot, stem, width_mm, height_mm) {
  check_output_arguments(plot, stem, width_mm, height_mm)

  output_paths <- c(pdf = paste0(stem, ".pdf"), svg = paste0(stem, ".svg"))

  ggsave(
    filename = output_paths[["pdf"]],
    plot = plot,
    width = width_mm,
    height = height_mm,
    units = "mm",
    device = cairo_pdf,
    bg = "white"
  )
  ggsave(
    filename = output_paths[["svg"]],
    plot = plot,
    width = width_mm,
    height = height_mm,
    units = "mm",
    device = svglite,
    bg = "white"
  )

  invisible(output_paths)
}
