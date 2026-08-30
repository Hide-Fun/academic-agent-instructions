suppressPackageStartupMessages({
  library(stats)
  library(utils)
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
  ".agents", "skills", "isotope-data-processing", "scripts",
  "isotope_data_processing.R"
))
source(file.path(
  repo_root,
  ".agents", "skills", "isotope-statistical-processing", "scripts",
  "isotope_statistical_processing.R"
))

fixture_path <- file.path(test_dir, "mock_isotope_project4.csv")
mock <- read.csv(fixture_path, stringsAsFactors = FALSE)
stopifnot(
  identical(unique(mock$project), 4L),
  nrow(mock) == 27L,
  length(unique(mock$plot)) == 3L
)

# Exercise Unicode NFKC and whitespace normalization without making the fixture
# itself difficult to inspect.
mock$label[[1L]] <- "  Autotrophic\u3000plants  "
mock$type <- "stale"
mock$e13c <- 999
mock$e15n <- 999

processed <- isotope_data_processing(
  mock,
  reference_profile = "autotrophic_reference",
  create_summary = TRUE
)
reference_rows <- processed$enriched$type == "reference"
epsilon_check <- aggregate(
  cbind(e13c, e15n) ~ project + plot,
  data = processed$enriched[reference_rows, , drop = FALSE],
  FUN = mean
)

stopifnot(
  nrow(processed$enriched) == nrow(mock),
  all(processed$enriched$type[processed$enriched$label == "Autotrophic plants"] == "reference"),
  all(processed$enriched$type[processed$enriched$label != "Autotrophic plants"] == "target"),
  max(abs(epsilon_check$e13c)) < 1e-10,
  max(abs(epsilon_check$e15n)) < 1e-10,
  !any(is.nan(processed$enriched$e13c)),
  !any(is.nan(processed$enriched$e15n)),
  !anyDuplicated(processed$summary[c("project", "label", "type")])
)

missing_reference <- mock[
  mock$plot != "P3" | trimws(mock$label) != "Autotrophic plants",
  ,
  drop = FALSE
]
missing_reference_error <- tryCatch(
  isotope_data_processing(missing_reference),
  error = conditionMessage
)
stopifnot(grepl("No reference rows", missing_reference_error, fixed = TRUE))

peloton_mock <- data.frame(
  project = c(1, 1, 2, 2, 3),
  plot = c("A", "A", "B", "B", "C"),
  label = c("peloton ref", "target", "peloton ref", "target", "peloton ref"),
  d13c = c(-30, -25, -31, -26, -29),
  d15n = c(1, 5, 2, 7, 3),
  stringsAsFactors = FALSE
)
peloton_result <- isotope_data_processing(
  peloton_mock,
  reference_profile = "peloton_reference",
  create_summary = FALSE
)
stopifnot(
  nrow(peloton_result$enriched) == 4L,
  setequal(peloton_result$enriched$project, c(1, 2))
)

design <- list(
  model_choice_confirmed = TRUE,
  model_choice_reason = "Synthetic regression: the fixed-block branch is explicitly selected by the test.",
  experimental_unit = "biological sample",
  technical_replicate_policy = "none",
  plot_role = "fixed_block",
  singleton_policy = "include",
  exclusion_policy = "none",
  selected_branch = "fixed_plot_block",
  within_plot_independence_confirmed = FALSE,
  interaction_terms = character(),
  covariates = character()
)
label_levels <- c(
  "Autotrophic plants",
  "Mixotrophic orchid",
  "Mycoheterotrophic orchid"
)
statistical <- isotope_statistical_processing(
  processed$enriched,
  design,
  label_levels
)

stopifnot(
  statistical$status %in% c("ok", "review_required"),
  identical(names(statistical$results), c("d13c", "d15n", "e13c", "e15n")),
  all(vapply(statistical$results, function(result) !is.null(result$model), logical(1))),
  all(vapply(statistical$results, function(result) !is.null(result$diagnostics), logical(1))),
  all(vapply(statistical$results, function(result) !is.null(result$emmeans), logical(1))),
  identical(
    unname(vapply(statistical$results, function(result) result$diagnostics$seed, integer(1))),
    124:127
  ),
  all(vapply(
    statistical$results,
    function(result) {
      !anyDuplicated(result$emmeans$result_table[c("analysis_id", "response", "label")])
    },
    logical(1)
  ))
)

unresolved_design <- design
unresolved_design$experimental_unit <- "AUTHOR_INPUT_NEEDED"
unresolved_error <- tryCatch(
  isotope_statistical_processing(
    processed$enriched,
    unresolved_design,
    label_levels,
    responses = "d13c"
  ),
  error = conditionMessage
)
stopifnot(grepl("resolved non-empty string", unresolved_error, fixed = TRUE))

multiple_projects <- rbind(
  processed$enriched,
  transform(processed$enriched, project = 5L)
)
multiple_projects_error <- tryCatch(
  isotope_statistical_processing(
    multiple_projects,
    design,
    label_levels,
    responses = "d13c"
  ),
  error = conditionMessage
)
stopifnot(grepl("exactly one", multiple_projects_error, fixed = TRUE))

independent_design <- design
independent_design$model_choice_reason <- "Synthetic regression: independent LM is explicitly selected by the test."
independent_design$plot_role <- "independent_confirmed"
independent_design$selected_branch <- "independent_lm"
independent_design$within_plot_independence_confirmed <- TRUE
independent <- isotope_statistical_processing(
  processed$enriched,
  independent_design,
  label_levels,
  responses = "d13c"
)
stopifnot(!is.null(independent$results$d13c$model))

mixed_design <- design
mixed_design$model_choice_reason <- "Synthetic regression: random-intercept LMM is explicitly selected by the test."
mixed_design$plot_role <- "random_intercept"
mixed_design$selected_branch <- "mixed_random_plot"
mixed <- isotope_statistical_processing(
  processed$enriched,
  mixed_design,
  label_levels,
  responses = "d13c"
)
stopifnot(
  !is.null(mixed$results$d13c$model) ||
    !is.null(mixed$results$d13c$fit_error)
)

normalized_results <- do.call(
  rbind,
  lapply(statistical$results, function(result) result$emmeans$result_table)
)
diagnostic_results <- do.call(
  rbind,
  lapply(statistical$results, function(result) {
    data.frame(
      analysis_id = result$analysis_id,
      response = result$response,
      seed = result$diagnostics$seed,
      test = names(result$diagnostics$tests),
      statistic = vapply(
        result$diagnostics$tests,
        function(test) test$statistic[[1L]],
        numeric(1)
      ),
      p_value = vapply(
        result$diagnostics$tests,
        function(test) test$p_value[[1L]],
        numeric(1)
      ),
      messages = vapply(
        result$diagnostics$tests,
        function(test) paste(test$messages, collapse = " | "),
        character(1)
      ),
      stringsAsFactors = FALSE
    )
  })
)

write.csv(
  processed$enriched,
  file.path(output_dir, "mock_project4_enriched.csv"),
  row.names = FALSE,
  na = ""
)
write.csv(
  processed$summary,
  file.path(output_dir, "mock_project4_group_summary.csv"),
  row.names = FALSE,
  na = ""
)
write.csv(
  normalized_results,
  file.path(output_dir, "mock_project4_statistical_results.csv"),
  row.names = FALSE,
  na = ""
)
write.csv(
  diagnostic_results,
  file.path(output_dir, "mock_project4_diagnostics.csv"),
  row.names = FALSE,
  na = ""
)

results <- c(
  "status=passed",
  "fixture=mock_isotope_project4.csv",
  paste0("project=", unique(processed$enriched$project)),
  paste0("rows=", nrow(processed$enriched)),
  "unicode_and_whitespace_normalization=true",
  "autotrophic_reference_profile=true",
  "peloton_reference_profile=true",
  "missing_reference_rejected=true",
  "reference_mean_epsilon_within_tolerance=true",
  paste0("statistical_status=", statistical$status),
  "fixed_plot_block_all_responses=true",
  "independent_lm_branch_exercised=true",
  "mixed_random_plot_branch_exercised=true",
  "unresolved_design_rejected=true",
  "multiple_projects_rejected=true",
  "deterministic_dharma_seeds=124,125,126,127"
)
writeLines(results, file.path(output_dir, "test-results.txt"), useBytes = TRUE)

cat(paste(results, collapse = "\n"), "\n", sep = "")
cat("output_dir=", output_dir, "\n", sep = "")
