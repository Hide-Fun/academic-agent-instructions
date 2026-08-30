# Synthetic subprocess checks of the generated, standalone analysis scripts.
entry <- sub("^--file=", "", grep("^--file=", commandArgs(), value = TRUE)[[1L]])
skill <- dirname(dirname(normalizePath(entry)))
args <- commandArgs(trailingOnly = TRUE)
test_root <- if (length(args)) args[[1L]] else tempfile("glm-template-tests-")
stopifnot(dir.create(test_root))
project <- file.path(test_root, "analysis with spaces")
rscript <- file.path(R.home("bin"), "Rscript")
run <- function(script, arguments = character(), status = 0L, pattern = NULL) {
  result <- suppressWarnings(system2(rscript, c("--vanilla", shQuote(script), shQuote(arguments)),
                                     stdout = TRUE, stderr = TRUE))
  actual <- attr(result, "status")
  if (is.null(actual)) actual <- 0L
  if (actual != status || (!is.null(pattern) && !any(grepl(pattern, result, fixed = TRUE))))
    stop("Unexpected script outcome: ", script, "\n", paste(result, collapse = "\n"))
  invisible(result)
}
run(file.path(skill, "scripts", "init_glm_glmm_analysis.R"), project)
scripts <- file.path(project, "scripts")
settings_path <- file.path(scripts, "00_settings.R")
settings <- new.env(parent = .GlobalEnv)
sys.source(settings_path, settings)
write_settings <- function() dump(c("analysis", "prepare_data", "step1", "step2", "step3"),
                                  file = settings_path, envir = settings)
run_stage <- function(name, ...) run(file.path(scripts, name), ...)
for (name in c("01_fit_base.R", "02_update_model.R", "03_compare_export.R"))
  run_stage(name, status = 1L, pattern = "confirmation is required")
stopifnot(length(list.files(file.path(project, "results"), all.files = TRUE, no.. = TRUE)) == 0L)

stopifnot(file.copy(file.path(skill, "assets", "mock-binomial.csv"), file.path(project, "data.csv")))
settings$analysis <- list(input_csv = "data.csv", preparation_answer = "SYNTHETIC TEST ONLY: known trials and factor levels")
settings$prepare_data <- function(data) {
  data$treatment <- factor(data$treatment, levels = c("control", "low", "high"))
  data$block <- factor(data$block)
  prep_binomial_counts(data, "successes", "trials")
}
settings$step1$confirmed <- TRUE
settings$step1$user_answer <- "SYNTHETIC TEST ONLY: agree binomial/block model and preparation"
settings$step1$model <- list(formula = "cbind(successes, failures) ~ treatment + (1 | block)",
                            family = "binomial", link = "logit", ziformula = "~0", dispformula = "~1", priors = NULL)
settings$step1$n_sim <- 30L
write_settings()
stage1_log <- run_stage("01_fit_base.R", pattern = "STOP: show model-review.txt")
first_dir <- file.path(project, "results", "step1-v1")
expected_review <- c("candidate.rds", "prepared-data.csv", "model-review.txt", "revision.txt",
                     "dharma-tests.csv", "settings-used.R", "dharma.png")
stopifnot(setequal(list.files(first_dir), expected_review), !dir.exists(file.path(project, "results", "step2-v1")))
first <- readRDS(file.path(first_dir, "candidate.rds"))
stopifnot(first$step == 1L, first$convergence$success, first$diagnostics$success, nrow(first$data) == 216L)
unchanged_files <- list.files(first_dir, full.names = TRUE)
before <- tools::md5sum(unchanged_files)
run_stage("01_fit_base.R", status = 1L, pattern = "Output path already exists")
stopifnot(identical(before, tools::md5sum(unchanged_files)))

# A changed input CSV is not reread during model-only revisions.
changed <- utils::read.csv(file.path(project, "data.csv"))
changed$successes <- 0L
utils::write.csv(changed, file.path(project, "data.csv"), row.names = FALSE)
settings$step2$confirmed <- TRUE
settings$step2$user_answer <- "SYNTHETIC TEST ONLY: use beta-binomial, retain observations/block, no ZI/prior"
settings$step2$model <- settings$step1$model
settings$step2$model$family <- "betabinomial"
settings$step2$n_sim <- 30L
settings$step2$reviewed_revision <- "stale-revision"
write_settings()
run_stage("02_update_model.R", status = 1L, pattern = "exact current revision")
stopifnot(!dir.exists(file.path(project, "results", "step2-v1")))
settings$step2$reviewed_revision <- readLines(file.path(first_dir, "revision.txt"))
write_settings()
stage2_log <- run_stage("02_update_model.R", pattern = "STOP: show model-review.txt")
second_dir <- file.path(project, "results", "step2-v1")
second <- readRDS(file.path(second_dir, "candidate.rds"))
stopifnot(second$step == 2L, second$convergence$success, second$diagnostics$success,
          identical(first$data, second$data), setequal(list.files(second_dir), expected_review))
run_stage("03_compare_export.R", status = 1L, pattern = "Final model confirmation is required")
settings$step3$model_ok <- TRUE
settings$step3$model_ok_answer <- "SYNTHETIC TEST ONLY: approve the displayed second-stage model"
settings$step3$approved_revision <- second$revision
write_settings()
run_stage("03_compare_export.R", status = 1L, pattern = "Comparisons confirmation is required")
settings$step3$comparisons_confirmed <- TRUE
settings$step3$comparisons_answer <- "SYNTHETIC TEST ONLY: three treatments, conditional response scale, one Tukey family"
settings$step3$comparisons$specs <- "treatment"
settings$step3$comparisons$component <- "cond"
settings$step3$approved_revision <- first$revision
write_settings()
run_stage("03_compare_export.R", status = 1L, pattern = "exact current revision")
stopifnot(!dir.exists(file.path(project, "results", "approved-v1")))
settings$step3$approved_revision <- second$revision
write_settings()
stage3_log <- run_stage("03_compare_export.R", pattern = "Saved revision")
final <- file.path(project, "results", "approved-v1")
stopifnot(length(list.files(final)) == 13L, identical(readLines(file.path(final, "COMPLETE")), second$revision),
          nrow(utils::read.csv(file.path(final, "emmeans-pairs.csv"))) == 3L)
final_files <- list.files(final, full.names = TRUE)
before <- tools::md5sum(final_files)
run_stage("03_compare_export.R", status = 1L, pattern = "Output path already exists")
stopifnot(identical(before, tools::md5sum(final_files)))

# Repeat Step 2 from the selected previous revision without overwriting it.
settings$step2$previous_candidate <- "results/step2-v1/candidate.rds"
settings$step2$reviewed_revision <- second$revision
settings$step2$output_dir <- "results/step2-v2"
write_settings()
run_stage("02_update_model.R", pattern = "STOP: show model-review.txt")
third <- readRDS(file.path(project, "results", "step2-v2", "candidate.rds"))
stopifnot(third$parent_revision == second$revision, third$revision != second$revision)
settings$step3$candidate <- "results/step2-v2/candidate.rds"
settings$step3$output_dir <- "results/approved-v2"
write_settings()
run_stage("03_compare_export.R", status = 1L, pattern = "exact current revision")
stopifnot(!dir.exists(file.path(project, "results", "approved-v2")))

writeLines(c("SYNTHETIC TEST ONLY; not actual user consent.",
             "PASS: untouched templates refuse all stages without creating results.",
             "PASS: separate R processes fit/review/update/compare and export 13 files.",
             "PASS: copied helpers work independently of the Skill source path.",
             "PASS: changed input is not reread by Step 2; prepared observations are retained.",
             "PASS: stale revisions and output collisions are rejected without overwrites.",
             "PASS: repeated Step 2 requires fresh final approval."), file.path(test_root, "verification.txt"))
writeLines(trimws(c(stage1_log, stage2_log, stage3_log), which = "right"), file.path(test_root, "stage-output.txt"))
cat("Project template end-to-end checks: PASS\nTest artifacts: ", test_root, "\n", sep = "")
