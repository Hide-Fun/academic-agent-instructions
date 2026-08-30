args <- commandArgs(trailingOnly = FALSE)
script <- sub("^--file=", "", args[grepl("^--file=", args)][1])
skill_root <- dirname(dirname(normalizePath(script)))
source(file.path(skill_root, "scripts", "glm_glmm_preparation.R"))

expect_error <- function(expr, pattern) {
  msg <- tryCatch({ force(expr); NULL }, error = conditionMessage)
  stopifnot(is.character(msg), grepl(pattern, msg, fixed = TRUE))
}

data <- data.frame(id = c("a", "b", "c"), successes = c(2, 4, 0), trials = c(5, 10, 2))
original <- data
prepared <- prep_binomial_counts(data, "successes", "trials")
stopifnot(identical(data, original), identical(prepared$failures, c(3, 6, 2)), nrow(prepared) == 3L)
stopifnot(identical(prep_binomial_counts(prepared, "successes", "trials"), prepared))
expect_error(prep_binomial_counts(transform(data, trials = c(1, 10, 2)), "successes", "trials"), "cannot exceed")
expect_error(prep_binomial_counts(transform(data, successes = c(1.5, 4, 0)), "successes", "trials"), "integer counts")
expect_error(prep_binomial_counts(transform(data, trials = c(0, 10, 2)), "successes", "trials"), "positive")
expect_error(prep_binomial_counts(transform(data, successes = c(NA, 4, 0)), "successes", "trials"), "finite numeric")
expect_error(prep_binomial_counts(transform(data, failures = rep(99, 3)), "successes", "trials"), "different values")
expect_error(prep_binomial_counts(data, "successes", "trials", "successes"), "distinct")

ratios <- data.frame(percent = c(20, 40, 29), actual_trials = c(5, 10, 100))
expect_error(prep_binomial_proportions(ratios, "percent", "actual_trials", "percent"), "confirm")
converted <- prep_binomial_proportions(ratios, "percent", "actual_trials", "percent",
                                      TRUE, "Synthetic fixture: actual denominators supplied")
stopifnot(identical(converted$successes, c(1, 4, 29)), identical(converted$failures, c(4, 6, 71)))
expect_error(prep_binomial_proportions(transform(ratios, actual_trials = c(3, 10, 100)),
                                      "percent", "actual_trials", "percent", TRUE, "fixture"), "integer counts")
expect_error(prep_binomial_proportions(transform(ratios, percent = c(101, 40, 29)),
                                      "percent", "actual_trials", "percent", TRUE, "fixture"), "outside")
expect_error(prep_binomial_proportions(ratios, "percent", "actual_trials",
                                      conversion_confirmed = TRUE, decision_note = "fixture"), "explicitly")

trials <- data.frame(block = c("b1", "b1", "b2", "b2", "b2"), outcome = c(0, 1, 1, 1, 0))
expect_error(aggregate_binomial_trials(trials, "outcome", "block"), "confirm")
aggregated <- aggregate_binomial_trials(trials, "outcome", "block", TRUE, "Synthetic fixture: independent binary trials")
stopifnot(identical(aggregated$successes, c(1, 2)), sum(aggregated$trials) == nrow(trials),
          sum(aggregated$successes) == sum(trials$outcome), identical(aggregated$failures, c(1, 1)))
expect_error(aggregate_binomial_trials(transform(trials, outcome = c(0, 2, 1, 1, 0)),
                                      "outcome", "block", TRUE, "fixture"), "0/1")
expect_error(aggregate_binomial_trials(transform(trials, block = c(NA, "b1", "b2", "b2", "b2")),
                                      "outcome", "block", TRUE, "fixture"), "missing")
expect_error(aggregate_binomial_trials(trials, "outcome", c("block", "block"), TRUE, "fixture"), "distinct")
cat("Binomial preparation checks: PASS (counts, explicit denominators, aggregation, refusal cases)\n")
