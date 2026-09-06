# Offline synthetic integration tests. Run Rscript --vanilla tests/test_modeling.R [skill-root].
arguments <- commandArgs(trailingOnly = TRUE)
root <- if (length(arguments)) arguments[[1L]] else normalizePath(file.path(dirname(sub("^--file=", "", grep("^--file=", commandArgs(), value = TRUE)[1L])), ".."))
source(file.path(root, "scripts", "glm_glmm_modeling.R"))
graphics_before <- if (file.exists("Rplots.pdf")) unname(tools::md5sum("Rplots.pdf")) else NULL
.glm_glmm_require(c("glmmTMB", "DHARMa", "emmeans", "broom.mixed", "digest", "jsonlite"))
test_root <- if (length(arguments) > 1L) arguments[[2L]] else tempfile("glm-glmm-tests-")
stopifnot(dir.create(test_root))
expect_error <- function(expression, pattern) {
  error <- tryCatch({ force(expression); NULL }, error = identity)
  if (is.null(error) || !grepl(pattern, conditionMessage(error), fixed = TRUE))
    stop("Expected error containing: ", pattern, "; actual: ", if (is.null(error)) "no error" else conditionMessage(error))
}
confirm <- function(note = "Synthetic test only: explicitly confirmed", revision = NULL)
  list(confirmed = TRUE, note = note, revision = revision)
confirm_fit <- function(spec, data, revision = NULL)
  glm_glmm_confirm(list(spec = spec, data = data), "Synthetic test only: confirm these exact model choices and observations", TRUE, revision)
confirm_comparisons <- function(comparisons, revision)
  glm_glmm_confirm(comparisons, "Synthetic test only: confirm these exact comparisons", TRUE, revision)
quiet <- function(expression) { invisible(capture.output(value <- force(expression))); value }
set.seed(901)
n <- 240L
data <- data.frame(group = factor(rep(c("control", "low", "high"), each = n / 3)), x = rnorm(n))
data$stratum <- factor(rep(c("a", "b"), n / 2))
data$count <- rpois(n, exp(1 + c(0, .2, .5)[data$group] + .1 * data$x))
data$trials <- 20L
data$success <- rbinom(n, data$trials, plogis(-.5 + c(0, .3, .7)[data$group]))
data$failure <- data$trials - data$success
data$positive <- rgamma(n, shape = 5, scale = exp(.5 + c(0, .2, .4)[data$group]) / 5)
spec <- glm_glmm_spec("count ~ group + x + stratum", "poisson", "log")
expect_error(glm_glmm_step1(data, spec, NULL, plot = FALSE), "Explicit user confirmation")
expect_error(glm_glmm_spec("count ~ group", "poisson", "logit"), "Unsupported family/link")
expect_error(glm_glmm_spec("count ~ group", "poisson", "log", dispformula = "~group"), "do not estimate dispersion")
expect_error(glm_glmm_spec("success ~ group", "binomial", "logit", dispformula = "~0"), "do not estimate dispersion")
first <- glm_glmm_step1(data, spec, confirm_fit(spec, data), seed = 101, n_sim = 30, display = FALSE, plot = FALSE,
                         checkpoint_dir = file.path(test_root, "step1"))
stopifnot(first$step == 1L, first$convergence$success, first$diagnostics$success,
          nrow(first$diagnostics$table) == 4L, file.exists(file.path(test_root, "step1", "candidate.rds")))
roundtrip <- readRDS(file.path(test_root, "step1", "candidate.rds"))
.glm_glmm_check_candidate(roundtrip)
expect_error(glm_glmm_approve(first, confirm(revision = first$revision)), "Only the displayed step-2")
expect_error(glm_glmm_step2(first, confirmation = confirm(revision = "stale"), plot = FALSE), "exact current revision")
# A serialized valid candidate must reuse without entering either computation.
original_fit <- .glm_glmm_fit
original_diagnostics <- .glm_glmm_diagnostics
.glm_glmm_fit <- function(...) stop("unexpected refit")
.glm_glmm_diagnostics <- function(...) stop("unexpected diagnostics")
reused <- glm_glmm_step2(roundtrip, confirmation = confirm_fit(spec, data, first$revision),
                        display = FALSE, plot = FALSE, checkpoint_dir = file.path(test_root, "reused"))
stopifnot(reused$step == 2L, reused$revision != first$revision,
          reused$provenance$action == "reuse", reused$provenance$computation_revision == first$revision,
          identical(reused$diagnostics, roundtrip$diagnostics), identical(reused$model, roundtrip$model),
          identical(roundtrip$revision, first$revision))
.glm_glmm_check_candidate(readRDS(file.path(test_root, "reused", "candidate.rds")))
expect_error(glm_glmm_approve(reused, confirm(revision = first$revision)), "exact current revision")
glm_glmm_approve(reused, confirm(revision = reused$revision))
expect_error(glm_glmm_step2(first, confirmation = confirm_fit(spec, data, first$revision), seed = "101"), "seed must")
expect_error(glm_glmm_step2(first, confirmation = confirm_fit(spec, data, first$revision), refit_reason = ""), "nonempty")
expect_error(glm_glmm_step2(first, confirmation = confirm_fit(spec, data, first$revision), refit_reason = "diagnostic review"), "unexpected refit")
changed_data <- data
changed_data$count[1] <- changed_data$count[1] + 1
expect_error(glm_glmm_step2(first, data = changed_data, confirmation = confirm_fit(spec, changed_data, first$revision)), "unexpected refit")
old_contrasts <- getOption("contrasts")
options(contrasts = c("contr.sum", "contr.poly"))
expect_error(glm_glmm_step2(first, confirmation = confirm_fit(spec, data, first$revision)), "unexpected refit")
options(contrasts = old_contrasts)
legacy <- first
legacy$conditions <- NULL
legacy$revision <- .glm_glmm_revision(legacy)
expect_error(glm_glmm_step2(legacy, confirmation = confirm_fit(spec, data, legacy$revision)), "unexpected refit")
failed <- first
failed$diagnostics$success <- FALSE
failed$revision <- .glm_glmm_revision(failed)
expect_error(glm_glmm_step2(failed, confirmation = confirm_fit(spec, data, failed$revision)), "unexpected refit")
.glm_glmm_fit <- original_fit
.glm_glmm_diagnostics <- original_diagnostics
second <- glm_glmm_step2(roundtrip, confirmation = confirm_fit(first$spec, first$data, first$revision),
                          seed = 102, n_sim = 30, display = FALSE, plot = FALSE)
stopifnot(second$provenance$action == "refit", second$diagnostics$simulation$seed == 102L,
          second$step == 2L, second$parent_revision == first$revision, second$revision != first$revision)
second <- unserialize(serialize(second, NULL))
approval <- glm_glmm_approve(second, confirm(revision = second$revision))
comparison <- glm_glmm_comparisons("group", scale = "response", component = "cond", at = list(x = 0))
expect_error(glm_glmm_step3(first, approval, comparison, confirm(revision = first$revision), file.path(test_root, "bad")), "exact step-2")
expect_error(glm_glmm_step3(second, approval, comparison, confirm(revision = "stale"), file.path(test_root, "bad")), "exact current revision")
tampered <- second
tampered$data$count[1L] <- tampered$data$count[1L] + 1
expect_error(glm_glmm_approve(tampered, confirm(revision = second$revision)), "Candidate changed")
tampered <- second
tampered$spec$link <- "sqrt"
expect_error(glm_glmm_step3(tampered, approval, comparison, confirm(revision = second$revision), file.path(test_root, "bad")), "Candidate changed")
tampered <- second
tampered$model$fit$par[1L] <- tampered$model$fit$par[1L] + 1
expect_error(glm_glmm_approve(tampered, confirm(revision = second$revision)), "Candidate changed")
result <- quiet(glm_glmm_step3(second, approval, comparison, confirm_comparisons(comparison, second$revision), file.path(test_root, "final")))
direct_at_zero <- summary(emmeans::emmeans(second$model, "group", component = "cond", at = list(x = 0)),
                          type = "response", infer = c(TRUE, FALSE), level = .95, adjust = "none")
stopifnot(isTRUE(all.equal(as.data.frame(result$estimates), as.data.frame(direct_at_zero))),
          "x" %in% result$comparison_record$reference_grid_predictors)
typo_comparison <- glm_glmm_comparisons("group", at = list(x_typo = 0))
typo_output <- file.path(test_root, "refuse-unknown-at")
expect_error(glm_glmm_step3(second, approval, typo_comparison, confirm_comparisons(typo_comparison, second$revision), typo_output),
             "Unknown at variable(s) for the selected component reference grid: x_typo")
stopifnot(!file.exists(typo_output))
# A mutable formula environment is a runtime cache, not an alternative approved data source.
mean_comparison <- glm_glmm_comparisons("group")
snapshot_result <- quiet(glm_glmm_step3(second, approval, mean_comparison,
                                        confirm_comparisons(mean_comparison, second$revision),
                                        file.path(test_root, "bound-snapshot-before")))
recovery_environment <- environment(stats::terms(second$model))
stopifnot(exists("data", envir = recovery_environment, inherits = FALSE))
recovery_data <- get("data", envir = recovery_environment, inherits = FALSE)
changed_recovery_data <- recovery_data
changed_recovery_data$x <- changed_recovery_data$x + 10
mutated_environment_result <- tryCatch({
  assign("data", changed_recovery_data, envir = recovery_environment)
  .glm_glmm_check_candidate(second)
  quiet(glm_glmm_step3(second, approval, mean_comparison,
                        confirm_comparisons(mean_comparison, second$revision),
                        file.path(test_root, "bound-snapshot-after-env-mutation")))
}, finally = assign("data", recovery_data, envir = recovery_environment))
stopifnot(isTRUE(all.equal(as.data.frame(snapshot_result$estimates),
                          as.data.frame(mutated_environment_result$estimates))))
expected <- c("model.rds", "approved-candidate.rds", "decisions.rds", "model-tidy.csv", "emmeans-estimates.csv",
              "emmeans-pairs.csv", "dharma-tests.csv", "model-summary.txt", "emmeans-summary.txt", "session-info.txt",
              "dharma-diagnostics.pdf", "decision-record.json", "COMPLETE")
stopifnot(setequal(list.files(result$output_dir), expected), nrow(as.data.frame(result$pairs)) == 3L,
          identical(result$comparison_record$actual_pairwise_adjustment, "tukey"),
          identical(result$comparison_record$emm_interval_adjustment, "none"))
stopifnot(isTRUE(all.equal(stats::predict(readRDS(file.path(result$output_dir, "model.rds"))),
                          stats::predict(second$model))))
expect_error(glm_glmm_step3(second, approval, comparison, confirm_comparisons(comparison, second$revision), result$output_dir), "already exists")
expect_error(.glm_glmm_checkpoint(first, file.path(test_root, "step1")), "already exists")
stopifnot(identical(readLines(file.path(result$output_dir, "COMPLETE")), second$revision))
reused_approval <- glm_glmm_approve(reused, confirm(revision = reused$revision))
reused_result <- quiet(glm_glmm_step3(reused, reused_approval, comparison,
  confirm_comparisons(comparison, reused$revision), file.path(test_root, "reuse-export")))
reuse_record <- jsonlite::read_json(file.path(reused_result$output_dir, "decision-record.json"))
stopifnot(reuse_record$computation$action == "reuse",
          reuse_record$computation$computation_revision == first$revision,
          reuse_record$revision == reused$revision)
stopifnot(isTRUE(all.equal(utils::read.csv(file.path(reused_result$output_dir, "dharma-tests.csv"))$p_value,
                          first$diagnostics$table$p_value)))
by_comparison <- glm_glmm_comparisons("group", by = "stratum", scale = "response", at = list(x = 0))
by_result <- quiet(glm_glmm_step3(second, approval, by_comparison, confirm_comparisons(by_comparison, second$revision), file.path(test_root, "by-tukey")))
stopifnot(nrow(by_result$pairs) == 6L, identical(by_result$comparison_record$actual_pairwise_adjustment, "tukey"),
          by_result$comparison_record$multiplicity_scope == "within_by")
expect_error(glm_glmm_comparisons("group", by = "stratum", multiplicity_scope = "across_by"), "Tukey does not cover pooled")
pooled_comparison <- glm_glmm_comparisons("group", by = "stratum", scale = "response", at = list(x = 0),
                                          adjust = "holm", multiplicity_scope = "across_by")
pooled_result <- quiet(glm_glmm_step3(second, approval, pooled_comparison, confirm_comparisons(pooled_comparison, second$revision), file.path(test_root, "pooled-holm")))
stopifnot(nrow(pooled_result$pairs) == 6L, identical(pooled_result$comparison_record$actual_pairwise_adjustment, "holm"),
          pooled_result$comparison_record$multiplicity_scope == "across_by",
          identical(as.character(pooled_result$pairs$contrast), as.character(by_result$pairs$contrast)))
stopifnot(any(grepl("bonferroni", pooled_result$comparison_record$pairwise_interval_adjustment)))
changed_spec <- glm_glmm_spec("count ~ group", "poisson", "log")
changed <- glm_glmm_step2(second, changed_spec,
                           confirm_fit(changed_spec, second$data, second$revision), seed = 102, n_sim = 30, display = FALSE, plot = FALSE)
expect_error(glm_glmm_step3(changed, approval, comparison, confirm(revision = changed$revision), file.path(test_root, "bad")), "exact step-2")
missing_data <- data
missing_data$count[1L] <- NA
expect_error(glm_glmm_step1(missing_data, spec, confirm_fit(spec, missing_data), display = FALSE, plot = FALSE), "missing values")
expect_error(glm_glmm_step1(data, changed_spec, confirm_fit(spec, data), display = FALSE, plot = FALSE), "exact choices/data")
expect_error(glm_glmm_step3(second, approval, glm_glmm_comparisons("group", scale = "link"),
                            confirm_comparisons(comparison, second$revision), file.path(test_root, "bad")), "exact choices/data")
for (family in c("binomial", "Gamma")) {
  next_spec <- if (family == "binomial") glm_glmm_spec("cbind(success, failure) ~ group", family, "logit") else
    glm_glmm_spec("positive ~ group", family, "log")
  candidate <- glm_glmm_step1(data, next_spec, confirm_fit(next_spec, data), n_sim = 30, display = FALSE, plot = FALSE)
  stopifnot(candidate$convergence$success, candidate$diagnostics$success)
  if (family == "Gamma") stopifnot(candidate$diagnostics$table$status[candidate$diagnostics$table$test == "zero_inflation"] == "not_applicable")
}
bad <- data
bad$count[1L] <- .5
expect_error(glm_glmm_step1(bad, spec, confirm_fit(spec, bad), display = FALSE, plot = FALSE), "nonnegative integer")
gamma_spec <- glm_glmm_spec("positive ~ group", "Gamma", "log")
bad <- data
bad$positive[1L] <- 0
expect_error(glm_glmm_step1(bad, gamma_spec, confirm_fit(gamma_spec, bad), display = FALSE, plot = FALSE), "strictly positive")
proportion_spec <- glm_glmm_spec("success/trials ~ group", "binomial", "logit")
expect_error(glm_glmm_step1(data, proportion_spec, confirm_fit(proportion_spec, data), display = FALSE, plot = FALSE), "proportions need explicit trial counts")
offset_data <- data
offset_data$exposure <- rep(c(1, 2), n / 2)
offset_spec <- glm_glmm_spec("count ~ group + offset(log(exposure))", "poisson", "log")
offset_fit <- glm_glmm_step1(offset_data, offset_spec, confirm_fit(offset_spec, offset_data), n_sim = 30, display = FALSE, plot = FALSE)
stopifnot(offset_fit$convergence$success, offset_fit$diagnostics$success,
          identical(unname(stats::model.offset(offset_fit$model$frame)), log(offset_data$exposure)))
# A selected component has its own reference grid; frame presence alone is not enough.
set.seed(905)
zi_data <- data.frame(group = factor(rep(c("a", "b", "c"), each = 200L)),
                       x = runif(600L, 1, 5), z = rnorm(600L))
zi_data$count <- rpois(nrow(zi_data), exp(1.5 + .3 * log(zi_data$x) + c(0, .3, .5)[zi_data$group]))
zi_data$count[runif(nrow(zi_data)) < plogis(-1 + .4 * zi_data$z + c(0, .2, .4)[zi_data$group])] <- 0L
zi_spec <- glm_glmm_spec("count ~ group + log(x)", "poisson", "log", ziformula = "~group + z")
zi_first <- glm_glmm_step1(zi_data, zi_spec, confirm_fit(zi_spec, zi_data), n_sim = 30, display = FALSE, plot = FALSE)
zi_second <- glm_glmm_step2(zi_first, confirmation = confirm_fit(zi_spec, zi_data, zi_first$revision),
                            n_sim = 30, display = FALSE, plot = FALSE)
stopifnot(zi_second$convergence$success, zi_second$diagnostics$success,
          !"x" %in% names(zi_second$model$frame), "z" %in% names(zi_second$model$frame))
zi_approval <- glm_glmm_approve(zi_second, confirm(revision = zi_second$revision))
zi_results <- list()
for (component in c("cond", "zi", "response")) {
  selected_at <- switch(component, cond = list(x = 2), zi = list(z = 0), response = list(x = 2, z = 0))
  selected_comparison <- glm_glmm_comparisons("group", component = component, at = selected_at)
  zi_results[[component]] <- quiet(glm_glmm_step3(zi_second, zi_approval, selected_comparison,
                                                  confirm_comparisons(selected_comparison, zi_second$revision),
                                                  file.path(test_root, paste0("zi-component-", component))))
  direct <- summary(emmeans::emmeans(zi_second$model, "group", component = component, at = selected_at),
                     type = "response", infer = c(TRUE, FALSE), level = .95, adjust = "none")
  stopifnot(isTRUE(all.equal(as.data.frame(zi_results[[component]]$estimates), as.data.frame(direct))))
}
wrong_component_at <- glm_glmm_comparisons("group", component = "cond", at = list(z = 0))
wrong_component_output <- file.path(test_root, "refuse-zi-covariate-in-cond")
expect_error(glm_glmm_step3(zi_second, zi_approval, wrong_component_at,
                            confirm_comparisons(wrong_component_at, zi_second$revision), wrong_component_output),
             "Unknown at variable(s) for the selected component reference grid: z")
stopifnot(!file.exists(wrong_component_output),
          all(c("x", "z") %in% zi_results$response$comparison_record$reference_grid_predictors),
          !"z" %in% zi_results$cond$comparison_record$reference_grid_predictors,
          !"x" %in% zi_results$zi$comparison_record$reference_grid_predictors)
set.seed(902)
mixed <- data.frame(site = factor(rep(seq_len(30L), each = 12L)), group = factor(rep(c("a", "b", "c"), 120L)))
mixed$count <- rpois(nrow(mixed), exp(1 + rep(rnorm(30, sd = .6), each = 12L) + c(0, .3, .5)[mixed$group]))
mixed_spec <- glm_glmm_spec("count ~ group + (1|site)", "poisson", "log")
mixed_fit <- glm_glmm_step1(mixed, mixed_spec,
                            confirm_fit(mixed_spec, mixed), n_sim = 30, display = FALSE, plot = FALSE)
stopifnot(mixed_fit$convergence$success, mixed_fit$diagnostics$success)
# Explicit dispersion, zero inflation and regularizing priors are passed through unchanged.
set.seed(903)
extra <- data.frame(group = factor(rep(c("a", "b", "c"), each = 180L)))
extra$count <- rnbinom(nrow(extra), mu = exp(1.3 + c(0, .3, .6)[extra$group]), size = c(2, 3, 4)[extra$group])
extra$count[runif(nrow(extra)) < .25] <- 0L
extra_spec <- glm_glmm_spec("count ~ group", "nbinom2", "log", ziformula = "~1", dispformula = "~group",
                             priors = data.frame(prior = "normal(0, 5)", class = "fixef", coef = ""))
extra_fit <- glm_glmm_step1(extra, extra_spec, confirm_fit(extra_spec, extra), n_sim = 30, display = FALSE, plot = FALSE)
stopifnot(extra_fit$convergence$success, extra_fit$diagnostics$success,
          identical(extra_fit$spec$priors, extra_spec$priors), extra_fit$spec$dispformula == "~group",
          length(glmmTMB::fixef(extra_fit$model)$zi) == 1L)
extra_tidy <- .glm_glmm_tidy(extra_fit$model, .95)
stopifnot(all(c("cond", "zi", "disp") %in% extra_tidy$component),
          sum(extra_tidy$component == "disp" & extra_tidy$effect == "fixed") == 3L)
set.seed(904)
beta_data <- data
beta_data$success <- rbinom(nrow(beta_data), beta_data$trials, rbeta(nrow(beta_data), 4, 6))
beta_data$failure <- beta_data$trials - beta_data$success
beta_spec <- glm_glmm_spec("cbind(success,failure) ~ group", "betabinomial", "logit")
beta_fit <- glm_glmm_step1(beta_data, beta_spec, confirm_fit(beta_spec, beta_data), n_sim = 30, display = FALSE, plot = FALSE)
stopifnot(beta_fit$convergence$success, beta_fit$diagnostics$success,
          "disp" %in% .glm_glmm_tidy(beta_fit$model, .95)$component)
nb1_spec <- glm_glmm_spec("count ~ group", "nbinom1", "log")
nb1_fit <- glm_glmm_step1(extra, nb1_spec, confirm_fit(nb1_spec, extra), n_sim = 30, display = FALSE, plot = FALSE)
stopifnot(nb1_fit$convergence$success, nb1_fit$diagnostics$success)
# Regression: never place a beta-binomial dispersion interval on a random-effect SD.
mock <- utils::read.csv(file.path(root, "assets", "mock-binomial.csv"), stringsAsFactors = FALSE)
mock$block <- factor(mock$block)
mock$treatment <- factor(mock$treatment, levels = c("control", "low", "high"))
mock$failures <- mock$trials - mock$successes
mock_spec <- glm_glmm_spec("cbind(successes, failures) ~ treatment + (1|block)", "betabinomial", "logit")
mock_fit <- glm_glmm_step1(mock, mock_spec, confirm_fit(mock_spec, mock), n_sim = 30, display = FALSE, plot = FALSE)
stopifnot(mock_fit$convergence$success, mock_fit$diagnostics$success)
mock_tidy <- .glm_glmm_tidy(mock_fit$model, .95)
random_rows <- mock_tidy[mock_tidy$effect == "ran_pars", , drop = FALSE]
random_sd <- random_rows[!is.na(random_rows$group) & random_rows$group == "block" & random_rows$term == "sd__(Intercept)", , drop = FALSE]
expected_sd <- unname(attr(glmmTMB::VarCorr(mock_fit$model)$cond$block, "stddev"))
stopifnot(nrow(random_sd) == 1L, isTRUE(all.equal(random_sd$estimate, expected_sd)),
          all(is.na(random_rows$conf.low)), all(is.na(random_rows$conf.high)),
          all(grepl("CIs not computed", random_rows$source, fixed = TRUE)))
fixed_rows <- mock_tidy[mock_tidy$effect == "fixed" & mock_tidy$component == "cond", , drop = FALSE]
expected_fixed <- glmmTMB::fixef(mock_fit$model)$cond
expected_se <- sqrt(diag(stats::vcov(mock_fit$model)$cond))
fixed_rows <- fixed_rows[match(names(expected_fixed), fixed_rows$term), , drop = FALSE]
stopifnot(isTRUE(all.equal(fixed_rows$estimate, unname(expected_fixed))),
          isTRUE(all.equal(fixed_rows$std.error, unname(expected_se))),
          isTRUE(all.equal(fixed_rows$conf.low, unname(expected_fixed - stats::qnorm(.975) * expected_se))),
          isTRUE(all.equal(fixed_rows$conf.high, unname(expected_fixed + stats::qnorm(.975) * expected_se))))
dispersion_rows <- mock_tidy[mock_tidy$effect == "fixed" & mock_tidy$component == "disp", , drop = FALSE]
expected_dispersion <- glmmTMB::fixef(mock_fit$model)$disp
full_covariance <- stats::vcov(mock_fit$model, full = TRUE)
dispersion_se <- sqrt(diag(full_covariance)[grep("^disp~", colnames(full_covariance))])
stopifnot(nrow(dispersion_rows) == 1L, isTRUE(all.equal(dispersion_rows$estimate, unname(expected_dispersion))),
          isTRUE(all.equal(dispersion_rows$conf.low, unname(expected_dispersion - stats::qnorm(.975) * dispersion_se))),
          isTRUE(all.equal(dispersion_rows$conf.high, unname(expected_dispersion + stats::qnorm(.975) * dispersion_se))),
          grepl("log-dispersion", dispersion_rows$source, fixed = TRUE))
utils::write.csv(mock_tidy, file.path(test_root, "betabinomial-random-ci-regression.csv"), row.names = FALSE, na = "")
for (field in c("frame", "family", "covariance", "dispformula")) {
  tampered <- extra_fit
  if (field == "frame") tampered$model$frame$count[1] <- tampered$model$frame$count[1] + 1
  if (field == "family") tampered$model$modelInfo$family$link <- "identity"
  if (field == "covariance") tampered$model$sdr$cov.fixed[1, 1] <- tampered$model$sdr$cov.fixed[1, 1] + 1
  if (field == "dispformula") tampered$model$modelInfo$allForm$dispformula <- ~1
  expect_error(.glm_glmm_check_candidate(tampered), "Candidate changed")
}
# Hard failures cannot be approved, even if a valid revision was honestly produced with that status.
failed <- second
failed$convergence$success <- FALSE
failed$revision <- .glm_glmm_revision(failed)
expect_error(glm_glmm_approve(failed, confirm(revision = failed$revision)), "Nonconvergence or failed DHARMa")
failed <- second
failed$diagnostics$success <- FALSE
failed$revision <- .glm_glmm_revision(failed)
expect_error(glm_glmm_approve(failed, confirm(revision = failed$revision)), "Nonconvergence or failed DHARMa")
graphics_after <- if (file.exists("Rplots.pdf")) unname(tools::md5sum("Rplots.pdf")) else NULL
stopifnot(identical(graphics_before, graphics_after))
cat("PASS: synthetic GLM/GLMM lifecycle, bound consent, tampering, missing data, final export, overwrite safety, random effects, zi/disp/prior routes.\n")
cat("Test artifacts: ", test_root, "\n", sep = "")
