script <- sub("^--file=", "", grep("^--file=", commandArgs(), value = TRUE)[[1L]])
root <- dirname(dirname(normalizePath(script)))
source(file.path(root, "scripts", "glm_glmm_modeling.R"))
set.seed(513)
data <- data.frame(group = factor(rep(c("a", "b", "c"), each = 60L)))
data$count <- stats::rpois(nrow(data), lambda = rep(c(2, 3, 4), each = 60L))
spec <- glm_glmm_spec("count ~ group", "poisson", "log")
confirmation <- glm_glmm_confirm(list(spec = spec, data = data), "SYNTHETIC test only", TRUE)
candidate <- glm_glmm_step1(data, spec, confirmation, n_sim = 60L, seed = 17L,
                            display = FALSE, plot = FALSE)
stopifnot(candidate$diagnostics$success)
set.seed(991)
prior_rng <- .Random.seed
again <- .glm_glmm_diagnostics(candidate$model, 17L, 60L)
stopifnot(identical(.Random.seed, prior_rng),
          identical(candidate$diagnostics$table, again$table),
          identical(candidate$diagnostics$residuals$scaledResiduals, again$residuals$scaledResiduals))
path <- tempfile("diagnostic-plot-", fileext = ".pdf")
grDevices::pdf(path)
before <- candidate$revision
shown <- plot_glm_glmm_diagnostics(candidate)
grDevices::dev.off()
stopifnot(identical(shown, candidate$diagnostics$table), identical(candidate$revision, before),
          identical(.Random.seed, prior_rng), file.info(path)$size > 1000)
.glm_glmm_check_candidate(candidate)
mock <- utils::read.csv(file.path(root, "assets", "mock-binomial.csv"))
mock$block <- factor(mock$block)
mock$treatment <- factor(mock$treatment, levels = c("control", "low", "high"))
mock$failures <- mock$trials - mock$successes
mixed_spec <- glm_glmm_spec("cbind(successes, failures) ~ treatment + (1 | block)", "binomial", "logit")
mixed_confirmation <- glm_glmm_confirm(list(spec = mixed_spec, data = mock), "SYNTHETIC test only", TRUE)
mixed <- glm_glmm_step1(mock, mixed_spec, mixed_confirmation, n_sim = 60L, seed = 17L,
                        display = FALSE, plot = FALSE)
set.seed(773)
prior_rng <- .Random.seed
mixed_again <- .glm_glmm_diagnostics(mixed$model, 17L, 60L)
stopifnot(identical(.Random.seed, prior_rng), mixed_again$success,
          identical(mixed$diagnostics$table, mixed_again$table),
          identical(mixed$diagnostics$residuals$scaledResiduals, mixed_again$residuals$scaledResiduals))
cat("Diagnostic reproducibility: PASS (same seed/table/residuals, RNG restored, plotted p-values reuse saved tests)\n")
