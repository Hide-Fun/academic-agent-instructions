isotope_data_processing_require_packages <- function() {
  packages <- c("dplyr", "janitor", "stringi", "stringr")
  missing <- packages[!vapply(packages, requireNamespace, logical(1), quietly = TRUE)]
  if (length(missing) > 0L) {
    stop("Missing required R package(s): ", paste(missing, collapse = ", "), call. = FALSE)
  }
}

isotope_data_processing_require_columns <- function(data, columns, context) {
  missing <- setdiff(columns, names(data))
  if (length(missing) > 0L) {
    stop(
      context, " is missing required column(s): ",
      paste(missing, collapse = ", "),
      call. = FALSE
    )
  }
}

isotope_data_processing_format_groups <- function(data) {
  paste0("project=", data$project, ", plot=", data$plot, collapse = "; ")
}

isotope_data_processing <- function(
    input_data,
    reference_profile = c("autotrophic_reference", "peloton_reference"),
    create_summary = TRUE) {
  isotope_data_processing_require_packages()
  reference_profile <- match.arg(reference_profile)

  if (!is.data.frame(input_data)) {
    stop("`input_data` must be a data frame.", call. = FALSE)
  }
  if (!is.logical(create_summary) || length(create_summary) != 1L || is.na(create_summary)) {
    stop("`create_summary` must be one TRUE or FALSE value.", call. = FALSE)
  }

  normalized <- input_data |>
    janitor::clean_names() |>
    dplyr::mutate(
      dplyr::across(tidyselect::where(is.character), stringi::stri_trans_nfkc),
      dplyr::across(tidyselect::where(is.character), stringr::str_squish)
    )

  required <- c("project", "plot", "label", "d13c", "d15n")
  isotope_data_processing_require_columns(normalized, required, "Input data")
  if (create_summary) {
    isotope_data_processing_require_columns(
      normalized,
      c("c_concentration_mmol_g", "n_concentration_mmol_g"),
      "Input data for group summary"
    )
  }

  if (!is.numeric(normalized$d13c) || !is.numeric(normalized$d15n)) {
    stop("`d13c` and `d15n` must be numeric.", call. = FALSE)
  }
  if (create_summary) {
    concentration_columns <- c("c_concentration_mmol_g", "n_concentration_mmol_g")
    non_numeric <- concentration_columns[
      !vapply(normalized[concentration_columns], is.numeric, logical(1))
    ]
    if (length(non_numeric) > 0L) {
      stop(
        "Group-summary column(s) must be numeric: ",
        paste(non_numeric, collapse = ", "),
        call. = FALSE
      )
    }
  }
  if (any(is.na(normalized$project)) || any(is.na(normalized$plot))) {
    stop("`project` and `plot` cannot contain missing values.", call. = FALSE)
  }
  labels <- as.character(normalized$label)
  if (any(is.na(labels) | !nzchar(labels))) {
    stop("`label` cannot contain missing or empty values after normalization.", call. = FALSE)
  }

  reserved <- ".isotope_input_row"
  if (reserved %in% names(normalized)) {
    stop("Input data uses reserved column `.isotope_input_row`.", call. = FALSE)
  }
  normalized[[reserved]] <- seq_len(nrow(normalized))

  typed <- if (identical(reference_profile, "autotrophic_reference")) {
    normalized |>
      dplyr::mutate(
        type = dplyr::if_else(
          .data$label == "Autotrophic plants",
          "reference",
          "target"
        )
      )
  } else {
    normalized |>
      dplyr::filter(as.character(.data$project) %in% c("1", "2")) |>
      dplyr::mutate(
        type = dplyr::if_else(
          stringr::str_detect(.data$label, "peloton"),
          "reference",
          "target"
        )
      )
  }

  if (nrow(typed) == 0L) {
    stop("The selected reference profile retained no rows.", call. = FALSE)
  }

  reference_check <- typed |>
    dplyr::group_by(.data$project, .data$plot) |>
    dplyr::summarise(
      reference_n = sum(.data$type == "reference"),
      reference_d13c_finite = all(is.finite(.data$d13c[.data$type == "reference"])),
      reference_d15n_finite = all(is.finite(.data$d15n[.data$type == "reference"])),
      .groups = "drop"
    )

  missing_reference <- reference_check[reference_check$reference_n == 0L, , drop = FALSE]
  if (nrow(missing_reference) > 0L) {
    stop(
      "No reference rows for group(s): ",
      isotope_data_processing_format_groups(missing_reference),
      call. = FALSE
    )
  }
  invalid_reference <- reference_check[
    !reference_check$reference_d13c_finite | !reference_check$reference_d15n_finite,
    ,
    drop = FALSE
  ]
  if (nrow(invalid_reference) > 0L) {
    stop(
      "Reference isotope values are missing or non-finite for group(s): ",
      isotope_data_processing_format_groups(invalid_reference),
      call. = FALSE
    )
  }

  selected_rows <- typed[[reserved]]
  enriched <- typed |>
    dplyr::group_by(.data$project, .data$plot) |>
    dplyr::mutate(
      reference_d13c = mean(.data$d13c[.data$type == "reference"], na.rm = FALSE),
      reference_d15n = mean(.data$d15n[.data$type == "reference"], na.rm = FALSE),
      e13c = .data$d13c - .data$reference_d13c,
      e15n = .data$d15n - .data$reference_d15n
    ) |>
    dplyr::ungroup() |>
    dplyr::select(-dplyr::all_of(c("reference_d13c", "reference_d15n")))

  if (nrow(enriched) != length(selected_rows) ||
      anyDuplicated(enriched[[reserved]]) ||
      !setequal(enriched[[reserved]], selected_rows)) {
    stop("Row identity changed during enrichment.", call. = FALSE)
  }
  if (any(is.nan(enriched$e13c)) || any(is.nan(enriched$e15n))) {
    stop("Enrichment produced NaN values.", call. = FALSE)
  }

  tolerance <- 1e-10
  epsilon_check <- enriched |>
    dplyr::filter(.data$type == "reference") |>
    dplyr::summarise(
      mean_e13c = mean(.data$e13c, na.rm = FALSE),
      mean_e15n = mean(.data$e15n, na.rm = FALSE),
      .by = c("project", "plot")
    )
  invalid_epsilon <- epsilon_check[
    !is.finite(epsilon_check$mean_e13c) |
      !is.finite(epsilon_check$mean_e15n) |
      abs(epsilon_check$mean_e13c) > tolerance |
      abs(epsilon_check$mean_e15n) > tolerance,
    ,
    drop = FALSE
  ]
  if (nrow(invalid_epsilon) > 0L) {
    stop(
      "Reference mean epsilon exceeds tolerance for group(s): ",
      isotope_data_processing_format_groups(invalid_epsilon),
      call. = FALSE
    )
  }

  enriched <- enriched |>
    dplyr::select(-dplyr::all_of(reserved))

  summary <- NULL
  if (create_summary) {
    summary_variables <- c(
      "c_concentration_mmol_g",
      "n_concentration_mmol_g",
      "d13c", "d15n", "e13c", "e15n"
    )
    summary <- enriched |>
      dplyr::summarise(
        dplyr::across(
          dplyr::all_of(summary_variables),
          list(mean = mean, sd = stats::sd),
          .names = "{.fn}_{.col}"
        ),
        .by = c("project", "label", "type")
      )

    summary_keys <- summary[c("project", "label", "type")]
    if (anyDuplicated(summary_keys)) {
      stop("Group summary keys are not unique.", call. = FALSE)
    }

    group_sizes <- enriched |>
      dplyr::summarise(n = dplyr::n(), .by = c("project", "label", "type"))
    singleton_summary <- dplyr::left_join(
      summary,
      group_sizes,
      by = c("project", "label", "type"),
      relationship = "one-to-one"
    ) |>
      dplyr::filter(.data$n == 1L)
    sd_columns <- grep("^sd_", names(singleton_summary), value = TRUE)
    if (nrow(singleton_summary) > 0L &&
        any(!vapply(singleton_summary[sd_columns], function(x) all(is.na(x)), logical(1)))) {
      stop("A singleton group has a non-missing standard deviation.", call. = FALSE)
    }
  }

  list(
    enriched = enriched,
    summary = summary,
    reference_profile = reference_profile
  )
}
