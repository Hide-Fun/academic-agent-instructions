# Offline regression on synthetic data only; writes no files.
file_argument <- grep("^--file=", commandArgs(), value = TRUE)
stopifnot(length(file_argument) == 1L)
test_dir <- dirname(normalizePath(sub("^--file=", "", file_argument)))
repo <- normalizePath(file.path(test_dir, "..", ".."))
skill_scripts <- file.path(repo, ".agents", "skills", "isotope-statistical-processing", "scripts")
source(file.path(skill_scripts, "isotope_statistical_processing.R"))
source(file.path(skill_scripts, "example_isotope_statistical_processing.R"))

expect_error <- function(expression, pattern) {
  message <- tryCatch({ force(expression); NA_character_ }, error = conditionMessage)
  stopifnot(!is.na(message), grepl(pattern, message, fixed = TRUE))
}
checks <- character()
record <- function(name) checks <<- c(checks, name)

input <- data.frame(
  label = rep(c("a", "b"), each = 12),
  d13c = rep(c(-28, -25), each = 12) + sin(seq_len(24) * 1.73),
  observation_id = paste0("mock_", seq_len(24))
)
original_input <- input
levels <- c("a", "b")
proposal <- isotope_statistical_processing_design()
stopifnot(identical(proposal$selected_branch, "independent_lm"), identical(proposal$model_choice_confirmed, FALSE))
expect_error(isotope_statistical_processing(input, label_levels = levels, responses = "d13c"), "Confirm the LM/LMM choice")
expect_error(isotope_statistical_processing_example(), "Confirm the LM/LMM choice")
record("unconfirmed_default_and_example_stop")

design <- proposal
design$model_choice_confirmed <- TRUE
design$model_choice_reason <- "Explicit LM choice for synthetic regression"
design$experimental_unit <- "synthetic observation"
design$technical_replicate_policy <- "none"
design$singleton_policy <- "include"
design$exclusion_policy <- "none"
design$within_plot_independence_confirmed <- TRUE
bad <- design
bad$model_choice_reason <- "AUTHOR_INPUT_NEEDED"
expect_error(isotope_statistical_processing(input, bad, levels, "d13c"), "resolved non-empty string")
bad <- design
bad$model_choice_confirmed <- 1
expect_error(isotope_statistical_processing(input, bad, levels, "d13c"), "Confirm the LM/LMM choice")
bad <- design
bad$within_plot_independence_confirmed <- FALSE
expect_error(isotope_statistical_processing(input, bad, levels, "d13c"), "within_plot_independence_confirmed")
record("confirmation_reason_and_independence_enforced")

single <- isotope_statistical_processing(input, design, levels, "d13c")
stopifnot(inherits(single$results$d13c$model, "lm"), is.null(single$prefit_audit$plot_counts),
          identical(single$prefit_audit$observation_ids, input$observation_id),
          identical(single$model_selection$reason, design$model_choice_reason),
          !single$model_selection$automatic_switching, identical(input, original_input))
expected <- lm(d13c ~ label, input, na.action = na.fail)
stopifnot(isTRUE(all.equal(unname(coef(single$results$d13c$model)), unname(coef(expected)))))
record("single_delta_lm_without_plot_and_input_preserved")

default_choice <- design
default_choice$selected_branch <- NULL
default_result <- isotope_statistical_processing(input, default_choice, levels, "d13c")
stopifnot(identical(default_result$design$selected_branch, "independent_lm"))
record("confirmed_omitted_branch_resolves_to_recorded_lm")

custom <- input
names(custom)[names(custom) == "d13c"] <- "isotope value"
custom_result <- isotope_statistical_processing(custom, design, levels, "isotope value")
stopifnot(inherits(custom_result$results[["isotope value"]]$model, "lm"),
          isTRUE(all.equal(unname(coef(custom_result$results[["isotope value"]]$model)), unname(coef(expected)))))
record("explicit_custom_response_name")

bad_data <- input
bad_data$d13c[1] <- NA_real_
expect_error(isotope_statistical_processing(bad_data, design, levels, "d13c"), "missing or non-finite")
bad_data <- input
bad_data$observation_id[2] <- bad_data$observation_id[1]
expect_error(isotope_statistical_processing(bad_data, design, levels, "d13c"), "observation_id")
bad_data <- input
bad_data$project <- rep(c("one", "two"), each = 12)
expect_error(isotope_statistical_processing(bad_data, design, levels, "d13c"), "exactly one")
record("missing_values_duplicate_ids_and_project_pooling_rejected")

lmm_design <- design
lmm_design$selected_branch <- "mixed_random_plot"
lmm_design$plot_role <- "random_intercept"
lmm_design$within_plot_independence_confirmed <- FALSE
expect_error(isotope_statistical_processing(input, lmm_design, levels, "d13c"), "Missing required column(s): plot")
record("lmm_requires_actual_block")

for (model_choice in c("lm", "lmm")) {
  result <- isotope_statistical_processing_example(model_choice, confirmed = TRUE)
  expected_class <- if (model_choice == "lm") "lm" else "glmmTMB"
  stopifnot(length(result$results) == 2L,
            all(vapply(result$results, function(x) inherits(x$model, expected_class), logical(1))),
            nrow(result$model_summary_table) == 12L, nrow(result$contrast_table) == 6L,
            setequal(result$model_summary_table$result_type, c("fixed_effect", "emmean")),
            all(result$contrast_table$adjustment == "tukey"),
            !anyDuplicated(result$contrast_table[c("comparison_family_id", "contrast")]))
  for (response in names(result$results)) {
    item <- result$results[[response]]
    expected_emm <- emmeans::emmeans(item$model, ~ label, type = "response", weights = "equal")
    expected_pairs <- as.data.frame(summary(emmeans::contrast(expected_emm, "pairwise", adjust = "tukey"), infer = c(TRUE, TRUE), level = 0.95))
    expected_raw <- as.data.frame(summary(emmeans::contrast(expected_emm, "pairwise", adjust = "none"), infer = c(FALSE, TRUE)))
    stopifnot(!is.null(item$diagnostics), !is.null(item$emmeans$cld_table),
              isTRUE(all.equal(item$emmeans$pairwise_table$p.value, expected_pairs$p.value)),
              isTRUE(all.equal(item$emmeans$pairwise_table$unadjusted_p_value, expected_raw$p.value)))
  }
  cat("example_", model_choice, "_status=", result$status, "\n", sep = "")
  record(paste0("example_", model_choice, "_fits_diagnostics_emmeans_and_tukey"))
}

# Inject failures/flags into this process only, never modify the source file.
original_fit <- isotope_statistical_processing_fit
called_branches <- character()
isotope_statistical_processing_fit <- function(data, response, branch) {
  called_branches <<- c(called_branches, branch)
  stop("synthetic injected fit failure")
}
failed <- isotope_statistical_processing_example("lmm", confirmed = TRUE)
isotope_statistical_processing_fit <- original_fit
stopifnot(identical(called_branches, rep("mixed_random_plot", 2)),
          all(vapply(failed$results, function(x) !is.null(x$fit_error), logical(1))),
          identical(failed$status, "review_required"), is.null(failed$contrast_table))
record("fit_failure_never_switches_model")

original_checks <- isotope_statistical_processing_fit_checks
isotope_statistical_processing_fit_checks <- function(model, branch, warnings, messages) {
  checked <- original_checks(model, branch, warnings, messages)
  checked$checks$random_variance_boundary <- TRUE
  checked$checks$random_plot_variance <- 0
  checked$review_required <- TRUE
  checked
}
boundary <- isotope_statistical_processing_example("lmm", confirmed = TRUE)
isotope_statistical_processing_fit_checks <- original_checks
stopifnot(all(vapply(boundary$results, function(x) inherits(x$model, "glmmTMB"), logical(1))),
          identical(boundary$status, "review_required"))
record("injected_boundary_flag_never_switches_model")

cat(paste0(checks, "=passed"), sep = "\n")
cat("\nchecks=", length(checks), "\nstatus=passed\n", sep = "")
