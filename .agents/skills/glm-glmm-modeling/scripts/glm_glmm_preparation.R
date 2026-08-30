# Explicit binomial preparation; no fitting, file I/O, row deletion, or guessed denominators.

.ggm_prep_data <- function(data) {
  if (!is.data.frame(data) || nrow(data) == 0L ||
      anyDuplicated(names(data)) || anyNA(names(data)) ||
      any(!nzchar(names(data)))) {
    stop("data must be a nonempty data.frame with unique, nonempty column names")
  }
  invisible(data)
}

.ggm_prep_column <- function(data, name) {
  if (!is.character(name) || length(name) != 1L || is.na(name) ||
      !nzchar(name) || !name %in% names(data)) {
    stop("supply exactly one existing column name")
  }
  value <- data[[name]]
  if (!is.numeric(value) || anyNA(value) || any(!is.finite(value))) {
    stop(paste(name, "must contain finite numeric values without missing data"))
  }
  value
}

.ggm_prep_integer <- function(value, name) {
  # Normalize representation error only after rejecting genuinely fractional counts.
  if (any(abs(value - round(value)) > 1e-8) || any(value < 0)) {
    stop(paste(name, "must be nonnegative integer counts; do not round observations"))
  }
  round(value)
}

.ggm_prep_add <- function(data, name, value) {
  if (!is.character(name) || length(name) != 1L || is.na(name) || !nzchar(name)) {
    stop("an output column name must be a nonempty string")
  }
  if (name %in% names(data) && !isTRUE(all.equal(data[[name]], value, check.attributes = FALSE))) {
    stop(paste("output column already contains different values:", name))
  }
  data[[name]] <- value
  data
}

prep_binomial_counts <- function(data, successes, trials, failure_name = "failures") {
  .ggm_prep_data(data)
  if (identical(successes, trials) || failure_name %in% c(successes, trials)) {
    stop("successes, trials and failure output must be distinct columns")
  }
  success <- .ggm_prep_integer(.ggm_prep_column(data, successes), successes)
  denominator <- .ggm_prep_integer(.ggm_prep_column(data, trials), trials)
  if (any(denominator <= 0) || any(success > denominator)) {
    stop("trials must be positive and successes cannot exceed trials")
  }
  .ggm_prep_add(data, failure_name, denominator - success)
}

prep_binomial_proportions <- function(data, proportion, trials, scale,
                                     conversion_confirmed = FALSE, decision_note = NULL,
                                     success_name = "successes", failure_name = "failures") {
  .ggm_prep_data(data)
  if (!isTRUE(conversion_confirmed) || !is.character(decision_note) ||
      length(decision_note) != 1L || is.na(decision_note) || !nzchar(trimws(decision_note))) {
    stop("confirm the actual denominator and conversion rationale before converting proportions")
  }
  if (missing(scale) || length(scale) != 1L || !scale %in% c("fraction", "percent")) {
    stop("scale must be explicitly supplied as fraction or percent")
  }
  if (success_name %in% c(proportion, trials) ||
      failure_name %in% c(proportion, trials, success_name)) {
    stop("source and output roles must use distinct columns")
  }
  value <- .ggm_prep_column(data, proportion)
  denominator <- .ggm_prep_integer(.ggm_prep_column(data, trials), trials)
  upper <- if (scale == "percent") 100 else 1
  if (any(value < 0 | value > upper) || any(denominator <= 0)) {
    stop("proportion is outside its declared scale, or trials are not positive")
  }
  success <- .ggm_prep_integer(value / upper * denominator, "derived successes")
  result <- .ggm_prep_add(data, success_name, success)
  result <- .ggm_prep_add(result, failure_name, denominator - success)
  attr(result, "binomial_preparation") <- list(
    proportion = proportion, trials = trials, scale = scale, decision_note = decision_note
  )
  result
}

aggregate_binomial_trials <- function(data, outcome, by,
                                      aggregation_confirmed = FALSE, decision_note = NULL) {
  .ggm_prep_data(data)
  if (!isTRUE(aggregation_confirmed) || !is.character(decision_note) ||
      length(decision_note) != 1L || is.na(decision_note) || !nzchar(trimws(decision_note))) {
    stop("confirm the trial unit and grouping before aggregation")
  }
  if (!is.character(by) || !length(by) || anyNA(by) || anyDuplicated(by) ||
      !all(by %in% names(data)) || any(by %in% c("successes", "trials", "failures", outcome))) {
    stop("by must name distinct existing grouping columns, separate from input/output count roles")
  }
  if (!is.character(outcome) || length(outcome) != 1L || is.na(outcome) || !outcome %in% names(data)) {
    stop("outcome must name one existing binary column")
  }
  value <- data[[outcome]]
  if (!(is.numeric(value) || is.logical(value)) || anyNA(value) || !all(value %in% c(0, 1))) {
    stop("outcome must contain only observed 0/1 values without missing data")
  }
  if (anyNA(data[by]) || any(vapply(data[by], function(x) {
    any(!nzchar(trimws(as.character(x)))) || (is.numeric(x) && any(!is.finite(x)))
  }, logical(1)))) {
    stop("grouping columns cannot be missing, blank or nonfinite")
  }
  result <- stats::aggregate(
    list(successes = as.numeric(value), trials = rep(1L, nrow(data))),
    by = data[by], FUN = sum, drop = TRUE
  )
  result$failures <- result$trials - result$successes
  attr(result, "binomial_preparation") <- list(
    outcome = outcome, by = by, decision_note = decision_note
  )
  result
}
