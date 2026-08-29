isotope_statistical_processing_require_packages <- function(branches) {
  packages <- c("DHARMa", "emmeans", "multcomp", "multcompView")
  if ("mixed_random_plot" %in% branches) {
    packages <- c(packages, "glmmTMB")
  }
  missing <- unique(packages[!vapply(packages, requireNamespace, logical(1), quietly = TRUE)])
  if (length(missing) > 0L) {
    stop("Missing required R package(s): ", paste(missing, collapse = ", "), call. = FALSE)
  }
}

isotope_statistical_processing_scalar_text <- function(value, name) {
  if (!is.character(value) || length(value) != 1L || is.na(value) ||
      !nzchar(trimws(value)) || grepl("AUTHOR_INPUT_NEEDED", value, fixed = TRUE)) {
    stop("Design entry `", name, "` must be one resolved non-empty string.", call. = FALSE)
  }
  value
}

isotope_statistical_processing_branches <- function(selected, responses) {
  allowed <- c("mixed_random_plot", "fixed_plot_block", "independent_lm")
  if (!is.character(selected) || anyNA(selected)) {
    stop("`design$selected_branch` must be character.", call. = FALSE)
  }
  if (length(selected) == 1L) {
    selected <- stats::setNames(rep(selected, length(responses)), responses)
  } else {
    if (is.null(names(selected)) || !setequal(names(selected), responses)) {
      stop(
        "A response-specific `selected_branch` must be named for: ",
        paste(responses, collapse = ", "),
        call. = FALSE
      )
    }
    selected <- selected[responses]
  }
  invalid <- setdiff(unique(selected), allowed)
  if (length(invalid) > 0L) {
    stop("Unknown model branch(es): ", paste(invalid, collapse = ", "), call. = FALSE)
  }
  selected
}

isotope_statistical_processing_validate_design <- function(design, responses) {
  if (!is.list(design) || is.null(names(design))) {
    stop("`design` must be a named list.", call. = FALSE)
  }
  required <- c(
    "experimental_unit",
    "technical_replicate_policy",
    "plot_role",
    "singleton_policy",
    "exclusion_policy",
    "selected_branch"
  )
  missing <- setdiff(required, names(design))
  if (length(missing) > 0L) {
    stop("Missing design entry or entries: ", paste(missing, collapse = ", "), call. = FALSE)
  }

  for (name in required[required != "selected_branch"]) {
    isotope_statistical_processing_scalar_text(design[[name]], name)
  }

  plot_role <- match.arg(
    design$plot_role,
    c("random_intercept", "fixed_block", "independent_confirmed")
  )
  singleton_policy <- match.arg(
    design$singleton_policy,
    c("include", "exclude_with_justification")
  )
  branches <- isotope_statistical_processing_branches(design$selected_branch, responses)
  expected_branch <- c(
    random_intercept = "mixed_random_plot",
    fixed_block = "fixed_plot_block",
    independent_confirmed = "independent_lm"
  )[[plot_role]]
  if (any(branches != expected_branch)) {
    stop(
      "`plot_role = ", plot_role, "` permits only branch `", expected_branch, "`.",
      call. = FALSE
    )
  }

  independence_confirmed <- isTRUE(design$within_plot_independence_confirmed)
  if (identical(expected_branch, "independent_lm") && !independence_confirmed) {
    stop(
      "`independent_lm` requires `within_plot_independence_confirmed = TRUE`.",
      call. = FALSE
    )
  }
  if (length(design$interaction_terms %||% character()) > 0L ||
      length(design$covariates %||% character()) > 0L) {
    stop(
      "This fixed runner does not accept interactions or covariates; update the model and EMM specification first.",
      call. = FALSE
    )
  }

  list(
    branches = branches,
    plot_role = plot_role,
    singleton_policy = singleton_policy
  )
}

`%||%` <- function(left, right) {
  if (is.null(left)) right else left
}

isotope_statistical_processing_capture_warnings <- function(expression) {
  warnings <- character()
  messages <- character()
  value <- withCallingHandlers(
    expression,
    warning = function(warning) {
      warnings <<- c(warnings, conditionMessage(warning))
      invokeRestart("muffleWarning")
    },
    message = function(message) {
      messages <<- c(messages, conditionMessage(message))
      invokeRestart("muffleMessage")
    }
  )
  list(
    value = value,
    warnings = unique(warnings),
    messages = unique(trimws(messages[nzchar(trimws(messages))]))
  )
}

isotope_statistical_processing_formula <- function(response, branch) {
  switch(
    branch,
    mixed_random_plot = stats::as.formula(paste(response, "~ label + (1 | plot)")),
    fixed_plot_block = stats::as.formula(paste(response, "~ plot + label")),
    independent_lm = stats::as.formula(paste(response, "~ label"))
  )
}

isotope_statistical_processing_fit <- function(data, response, branch) {
  formula <- isotope_statistical_processing_formula(response, branch)
  if (identical(branch, "mixed_random_plot")) {
    isotope_statistical_processing_capture_warnings(
      glmmTMB::glmmTMB(
        formula,
        data = data,
        family = stats::gaussian(link = "identity"),
        dispformula = ~ 1,
        REML = FALSE,
        na.action = stats::na.fail
      )
    )
  } else {
    isotope_statistical_processing_capture_warnings(
      stats::lm(formula, data = data, na.action = stats::na.fail)
    )
  }
}

isotope_statistical_processing_fit_checks <- function(model, branch, warnings, messages) {
  if (identical(branch, "mixed_random_plot")) {
    variance <- tryCatch({
      standard_deviation <- attr(glmmTMB::VarCorr(model)$cond$plot, "stddev")
      as.numeric(standard_deviation[[1L]])^2
    }, error = function(error) NA_real_)
    checks <- list(
      convergence_code = model$fit$convergence,
      positive_definite_hessian = isTRUE(model$sdr$pdHess),
      fit_warnings = warnings,
      fit_messages = messages,
      random_plot_variance = variance,
      random_variance_boundary = is.finite(variance) && variance <= 1e-8
    )
    review <- !identical(checks$convergence_code, 0L) ||
      !checks$positive_definite_hessian ||
      length(warnings) > 0L ||
      length(messages) > 0L ||
      isTRUE(checks$random_variance_boundary) ||
      !is.finite(variance)
  } else {
    matrix <- stats::model.matrix(model)
    aliased <- names(stats::coef(model))[is.na(stats::coef(model))]
    checks <- list(
      model_matrix_rank = model$rank,
      model_matrix_columns = ncol(matrix),
      full_rank = identical(model$rank, ncol(matrix)),
      aliased_coefficients = aliased,
      fit_warnings = warnings,
      fit_messages = messages
    )
    review <- !checks$full_rank || length(aliased) > 0L ||
      length(warnings) > 0L || length(messages) > 0L
  }
  list(checks = checks, review_required = review)
}

isotope_statistical_processing_dharma_test <- function(expression) {
  captured <- isotope_statistical_processing_capture_warnings(expression)
  object <- captured$value
  list(
    statistic = unname(object$statistic %||% NA_real_),
    p_value = unname(object$p.value %||% NA_real_),
    warnings = captured$warnings,
    messages = captured$messages,
    object = object
  )
}

isotope_statistical_processing_diagnostics <- function(model, analysis_index) {
  seed <- 123L + analysis_index
  simulation_capture <- isotope_statistical_processing_capture_warnings(
    DHARMa::simulateResiduals(
      fittedModel = model,
      n = 1000,
      refit = FALSE,
      plot = FALSE,
      seed = seed
    )
  )
  simulation <- simulation_capture$value
  tests <- list(
    uniformity = isotope_statistical_processing_dharma_test(
      DHARMa::testUniformity(simulation, plot = FALSE)
    ),
    dispersion = isotope_statistical_processing_dharma_test(
      DHARMa::testDispersion(simulation, plot = FALSE)
    ),
    outliers = isotope_statistical_processing_dharma_test(
      DHARMa::testOutliers(simulation, plot = FALSE)
    ),
    quantiles = isotope_statistical_processing_dharma_test(
      DHARMa::testQuantiles(simulation, plot = FALSE)
    )
  )
  p_values <- vapply(tests, function(test) test$p_value[[1L]], numeric(1))
  list(
    seed = seed,
    simulation = simulation,
    simulation_warnings = simulation_capture$warnings,
    simulation_messages = simulation_capture$messages,
    tests = tests,
    review_required = length(simulation_capture$warnings) > 0L ||
      length(simulation_capture$messages) > 0L ||
      any(vapply(tests, function(test) length(test$warnings) > 0L, logical(1))) ||
      any(vapply(tests, function(test) length(test$messages) > 0L, logical(1))) ||
      any(!is.finite(p_values)) || any(p_values < 0.05)
  )
}

isotope_statistical_processing_normalize_emm <- function(table) {
  find_column <- function(candidates, required = TRUE) {
    found <- intersect(candidates, names(table))
    if (length(found) == 0L) {
      if (required) {
        stop("Could not normalize EMM column from: ", paste(candidates, collapse = ", "))
      }
      return(NULL)
    }
    found[[1L]]
  }

  estimate_column <- find_column(c("emmean", "response", "prob", "rate"))
  se_column <- find_column(c("SE", "se"))
  df_column <- find_column(c("df"), required = FALSE)
  lower_column <- find_column(c("lower.CL", "asymp.LCL", "lower.HPD"))
  upper_column <- find_column(c("upper.CL", "asymp.UCL", "upper.HPD"))

  data.frame(
    label = as.character(table$label),
    estimate = table[[estimate_column]],
    se = table[[se_column]],
    df = if (is.null(df_column)) Inf else table[[df_column]],
    lower_ci = table[[lower_column]],
    upper_ci = table[[upper_column]],
    stringsAsFactors = FALSE
  )
}

isotope_statistical_processing_emmeans <- function(model, analysis_id, response) {
  emm <- emmeans::emmeans(
    model,
    specs = ~ label,
    type = "response",
    weights = "equal"
  )
  emm_raw <- as.data.frame(summary(emm, infer = c(TRUE, TRUE), level = 0.95))
  emm_table <- isotope_statistical_processing_normalize_emm(emm_raw)
  pairwise_table <- as.data.frame(summary(
    emmeans::contrast(emm, method = "pairwise", adjust = "tukey"),
    infer = c(TRUE, TRUE),
    level = 0.95
  ))
  cld_raw <- suppressMessages(as.data.frame(multcomp::cld(
      emm,
      adjust = "tukey",
      alpha = 0.05,
      Letters = letters,
      sort = FALSE
    )))
  cld_table <- data.frame(
    label = as.character(cld_raw$label),
    cld = trimws(cld_raw$.group),
    stringsAsFactors = FALSE
  )
  if (anyDuplicated(emm_table$label) || anyDuplicated(cld_table$label)) {
    stop("EMM or CLD labels are not unique.", call. = FALSE)
  }
  if (!setequal(emm_table$label, cld_table$label)) {
    stop("EMM and CLD labels do not match.", call. = FALSE)
  }
  result_table <- merge(
    emm_table,
    cld_table,
    by = "label",
    all = FALSE,
    sort = FALSE
  )
  result_table <- result_table[match(emm_table$label, result_table$label), , drop = FALSE]
  result_table <- data.frame(
    analysis_id = analysis_id,
    response = response,
    result_table,
    stringsAsFactors = FALSE
  )
  if (anyDuplicated(result_table[c("analysis_id", "response", "label")])) {
    stop("Normalized result keys are not one-to-one.", call. = FALSE)
  }
  list(
    emm = emm,
    emm_table = emm_table,
    pairwise_table = pairwise_table,
    cld_table = cld_table,
    result_table = result_table
  )
}

isotope_statistical_processing <- function(
    data,
    design,
    label_levels,
    responses = c("d13c", "d15n", "e13c", "e15n")) {
  if (!is.data.frame(data)) {
    stop("`data` must be a data frame.", call. = FALSE)
  }
  allowed_responses <- c("d13c", "d15n", "e13c", "e15n")
  if (!is.character(responses) || length(responses) == 0L || anyNA(responses) ||
      anyDuplicated(responses) || length(setdiff(responses, allowed_responses)) > 0L) {
    stop(
      "`responses` must be a non-empty unique subset of: ",
      paste(allowed_responses, collapse = ", "),
      call. = FALSE
    )
  }
  required_columns <- c("label", "plot", responses)
  missing_columns <- setdiff(required_columns, names(data))
  if (length(missing_columns) > 0L) {
    stop("Missing required column(s): ", paste(missing_columns, collapse = ", "), call. = FALSE)
  }
  if ("project" %in% names(data)) {
    if (any(is.na(data$project)) || length(unique(as.character(data$project))) != 1L) {
      stop("`data` must contain exactly one non-missing project.", call. = FALSE)
    }
  }
  if (any(is.na(data$label)) || any(!nzchar(trimws(as.character(data$label))))) {
    stop("`label` contains missing or empty values.", call. = FALSE)
  }
  if (any(is.na(data$plot))) {
    stop("`plot` contains missing values.", call. = FALSE)
  }
  non_numeric <- responses[!vapply(data[responses], is.numeric, logical(1))]
  if (length(non_numeric) > 0L) {
    stop("Response column(s) must be numeric: ", paste(non_numeric, collapse = ", "), call. = FALSE)
  }
  non_finite <- responses[vapply(data[responses], function(x) any(!is.finite(x)), logical(1))]
  if (length(non_finite) > 0L) {
    stop(
      "Response column(s) contain missing or non-finite values: ",
      paste(non_finite, collapse = ", "),
      call. = FALSE
    )
  }
  if (!is.character(label_levels) || anyNA(label_levels) || anyDuplicated(label_levels) ||
      !setequal(label_levels, unique(as.character(data$label)))) {
    stop("`label_levels` must uniquely contain exactly the observed labels.", call. = FALSE)
  }

  design_check <- isotope_statistical_processing_validate_design(design, responses)
  isotope_statistical_processing_require_packages(design_check$branches)

  analysis_data <- data
  analysis_data$label <- factor(as.character(analysis_data$label), levels = label_levels)
  analysis_data$plot <- factor(analysis_data$plot)
  label_counts <- as.data.frame(table(analysis_data$label), stringsAsFactors = FALSE)
  names(label_counts) <- c("label", "n")
  singleton_labels <- as.character(label_counts$label[label_counts$n == 1L])
  if (identical(design_check$singleton_policy, "exclude_with_justification") &&
      length(singleton_labels) > 0L) {
    stop(
      "Singleton groups remain in data despite `exclude_with_justification`: ",
      paste(singleton_labels, collapse = ", "),
      call. = FALSE
    )
  }

  plot_counts <- as.data.frame(table(analysis_data$plot), stringsAsFactors = FALSE)
  names(plot_counts) <- c("plot", "n")
  coverage <- as.data.frame(table(analysis_data$label, analysis_data$plot), stringsAsFactors = FALSE)
  names(coverage) <- c("label", "plot", "n")

  if (identical(design_check$plot_role, "random_intercept") && nlevels(analysis_data$plot) < 2L) {
    stop("A random plot intercept requires at least two observed plot levels.", call. = FALSE)
  }

  results <- vector("list", length(responses))
  names(results) <- responses
  for (index in seq_along(responses)) {
    response <- responses[[index]]
    branch <- unname(design_check$branches[[response]])
    analysis_id <- paste(response, branch, sep = "__")
    formula <- isotope_statistical_processing_formula(response, branch)

    fixed_formula <- switch(
      branch,
      mixed_random_plot = stats::as.formula("~ label"),
      fixed_plot_block = stats::as.formula("~ plot + label"),
      independent_lm = stats::as.formula("~ label")
    )
    matrix <- stats::model.matrix(fixed_formula, data = analysis_data)
    if (qr(matrix)$rank != ncol(matrix)) {
      stop("Model matrix is rank deficient for response `", response, "`.", call. = FALSE)
    }

    fit_attempt <- tryCatch(
      isotope_statistical_processing_fit(analysis_data, response, branch),
      error = function(error) error
    )
    if (inherits(fit_attempt, "error")) {
      results[[response]] <- list(
        analysis_id = analysis_id,
        response = response,
        model_branch = branch,
        formula = formula,
        status = "review_required",
        fit_error = conditionMessage(fit_attempt)
      )
      next
    }

    model <- fit_attempt$value
    fit_checks <- isotope_statistical_processing_fit_checks(
      model,
      branch,
      fit_attempt$warnings,
      fit_attempt$messages
    )
    diagnostics_attempt <- tryCatch(
      isotope_statistical_processing_diagnostics(model, index),
      error = function(error) error
    )
    emm_attempt <- tryCatch(
      isotope_statistical_processing_emmeans(model, analysis_id, response),
      error = function(error) error
    )

    review_required <- fit_checks$review_required ||
      inherits(diagnostics_attempt, "error") ||
      inherits(emm_attempt, "error") ||
      (!inherits(diagnostics_attempt, "error") && diagnostics_attempt$review_required)

    results[[response]] <- list(
      analysis_id = analysis_id,
      response = response,
      model_branch = branch,
      formula = formula,
      status = if (review_required) "review_required" else "ok",
      model = model,
      fit_checks = fit_checks$checks,
      diagnostics = if (inherits(diagnostics_attempt, "error")) NULL else diagnostics_attempt,
      diagnostics_error = if (inherits(diagnostics_attempt, "error")) {
        conditionMessage(diagnostics_attempt)
      } else NULL,
      emmeans = if (inherits(emm_attempt, "error")) NULL else emm_attempt,
      emmeans_error = if (inherits(emm_attempt, "error")) {
        conditionMessage(emm_attempt)
      } else NULL
    )
  }

  statuses <- vapply(results, function(result) result$status, character(1))
  prefit_review_required <- length(singleton_labels) > 0L
  list(
    status = if (all(statuses == "ok") && !prefit_review_required) {
      "ok"
    } else {
      "review_required"
    },
    design = design,
    prefit_audit = list(
      rows = nrow(analysis_data),
      missing_rows = 0L,
      label_count_basis = "analysis rows after the declared technical-replicate policy",
      label_counts = label_counts,
      plot_counts = plot_counts,
      label_by_plot_coverage = coverage,
      singleton_labels = singleton_labels,
      review_required = prefit_review_required
    ),
    results = results
  )
}
