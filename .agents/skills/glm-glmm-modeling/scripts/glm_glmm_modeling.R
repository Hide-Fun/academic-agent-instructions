# User-confirmed GLM/GLMM lifecycle. Sourcing this file does not fit or write anything.

.glm_glmm_require <- function(packages) {
  missing <- packages[!vapply(packages, requireNamespace, logical(1), quietly = TRUE)]
  if (length(missing)) stop("Install required packages separately: ", paste(missing, collapse = ", "), call. = FALSE)
}

.glm_glmm_text <- function(x, name) {
  if (!is.character(x) || length(x) != 1L || is.na(x) || !nzchar(trimws(x)))
    stop(name, " must be one nonempty string", call. = FALSE)
  x
}

.glm_glmm_confirm <- function(confirmation, revision = NULL, choices = NULL) {
  if (!is.list(confirmation) || !identical(confirmation$confirmed, TRUE))
    stop("Explicit user confirmation is required", call. = FALSE)
  .glm_glmm_text(confirmation$note, "confirmation$note")
  if (!is.null(revision) && !identical(confirmation$revision, revision))
    stop("Confirmation must name the exact current revision", call. = FALSE)
  if (!is.null(choices) && !identical(confirmation$choices_hash, .glm_glmm_hash(choices)))
    stop("Confirmation does not match these exact choices/data; ask the user again", call. = FALSE)
  confirmation
}

glm_glmm_confirm <- function(choices, note, confirmed = FALSE, revision = NULL) {
  .glm_glmm_require("digest")
  .glm_glmm_text(note, "note")
  if (!identical(confirmed, TRUE) && !identical(confirmed, FALSE)) stop("confirmed must be TRUE/FALSE", call. = FALSE)
  if (!is.null(revision)) .glm_glmm_text(revision, "revision")
  # This records a caller's statement of actual user consent, not human authentication.
  list(confirmed = confirmed, note = note, revision = revision, choices_hash = .glm_glmm_hash(choices))
}

glm_glmm_spec <- function(formula, family, link, ziformula = "~0", dispformula = "~1", priors = NULL) {
  links <- list(binomial = c("logit", "probit", "cloglog", "cauchit", "log"),
                betabinomial = c("logit", "probit", "cloglog", "cauchit", "log"),
                poisson = c("log", "identity", "sqrt"),
                nbinom1 = c("log", "identity", "sqrt"),
                nbinom2 = c("log", "identity", "sqrt"),
                Gamma = c("inverse", "identity", "log"))
  formula <- .glm_glmm_text(formula, "formula")
  family <- .glm_glmm_text(family, "family")
  link <- .glm_glmm_text(link, "link")
  if (!family %in% names(links) || !link %in% links[[family]])
    stop("Unsupported family/link; select an explicit supported combination", call. = FALSE)
  for (item in c("formula", "ziformula", "dispformula")) {
    value <- get(item)
    .glm_glmm_text(value, item)
    parsed <- tryCatch(stats::as.formula(value, env = asNamespace("stats")), error = function(e) NULL)
    expected <- if (item == "formula") 3L else 2L
    if (is.null(parsed) || length(parsed) != expected)
      stop(item, " must be a ", if (expected == 3L) "two" else "one", "-sided formula", call. = FALSE)
  }
  if (!is.null(priors)) {
    if (!is.data.frame(priors) || !all(c("prior", "class") %in% names(priors)) || !nrow(priors))
      stop("priors must be NULL or a nonempty glmmTMB prior data frame with prior/class columns", call. = FALSE)
    if (anyNA(priors)) stop("Prior specifications must not contain missing values", call. = FALSE)
  }
  if (family %in% c("binomial", "poisson") && !identical(gsub("\\s", "", dispformula), "~1"))
    stop("binomial/poisson do not estimate dispersion: use dispformula='~1'; discuss betabinomial/negative-binomial alternatives", call. = FALSE)
  structure(list(formula = formula, family = family, link = link, ziformula = ziformula,
                 dispformula = dispformula, priors = priors, engine = "glmmTMB"),
            class = "glm_glmm_spec")
}

.glm_glmm_family <- function(spec) {
  constructor <- switch(spec$family, binomial = stats::binomial, poisson = stats::poisson,
                        Gamma = stats::Gamma, betabinomial = glmmTMB::betabinomial,
                        nbinom1 = glmmTMB::nbinom1, nbinom2 = glmmTMB::nbinom2)
  constructor(link = spec$link)
}

.glm_glmm_hash <- function(x) digest::digest(x, algo = "sha256", serialize = TRUE)

.glm_glmm_response_domain <- function(data, spec) {
  formula <- stats::as.formula(spec$formula, env = asNamespace("stats"))
  response <- eval(formula[[2L]], envir = data, enclos = asNamespace("stats"))
  integral <- function(x) all(abs(x - round(x)) < 1e-8)
  if (!is.numeric(response) || anyNA(response) || any(!is.finite(response)))
    stop("Response must contain finite numeric observations without missing values", call. = FALSE)
  if (spec$family %in% c("binomial", "betabinomial")) {
    if (is.matrix(response)) {
      if (ncol(response) != 2L || any(response < 0) || !integral(response) || any(rowSums(response) <= 0))
        stop("Binomial cbind(success, failure) requires nonnegative integer counts and positive trial totals", call. = FALSE)
      if (spec$family == "betabinomial" && !any(rowSums(response) > 1))
        stop("Beta-binomial dispersion needs grouped trials with totals greater than one", call. = FALSE)
    } else if (spec$family == "betabinomial" || !is.null(dim(response)) || any(!response %in% c(0, 1))) {
      stop("Use binary 0/1 observations or cbind(success, failure); proportions need explicit trial counts", call. = FALSE)
    }
  } else if (!is.null(dim(response))) stop("This family needs one numeric response vector", call. = FALSE)
  else if (spec$family %in% c("poisson", "nbinom1", "nbinom2") && (any(response < 0) || !integral(response)))
    stop("Count families require nonnegative integer observations", call. = FALSE)
  else if (spec$family == "Gamma" && any(response <= 0))
    stop("Gamma requires strictly positive observations; do not add an unconfirmed constant", call. = FALSE)
  invisible(TRUE)
}

.glm_glmm_canonical <- function(x) {
  # Live TMB environments and external pointers cannot form a stable RDS fingerprint.
  # Their scientifically relevant inputs/results are separately retained below.
  if (is.environment(x) || typeof(x) %in% c("externalptr", "weakref")) return(list(runtime_type = typeof(x)))
  if (is.function(x)) return(list(formals = .glm_glmm_canonical(formals(x)), body = paste(deparse(body(x)), collapse = "\n")))
  if (is.language(x)) return(paste(deparse(x, width.cutoff = 500L), collapse = "\n"))
  attributes_x <- attributes(x)
  attributes_x$.Environment <- NULL
  if (is.pairlist(x)) x <- as.list(x)
  if (is.list(x)) content <- lapply(unclass(x), .glm_glmm_canonical)
  else { content <- x; attributes(content) <- NULL }
  list(type = typeof(x), content = content, attributes = lapply(attributes_x, .glm_glmm_canonical))
}

.glm_glmm_model_snapshot <- function(model) {
  fit <- model$fit
  attr(fit, "optTime") <- NULL
  .glm_glmm_canonical(list(fit = fit, sdr = model$sdr[setdiff(names(model$sdr), "env")],
                           frame = model$frame, modelInfo = model$modelInfo, call = model$call))
}

.glm_glmm_revision <- function(candidate) {
  payload <- unclass(candidate)[setdiff(names(candidate), "revision")]
  payload$model <- .glm_glmm_model_snapshot(candidate$model)
  if (!is.null(payload$diagnostics$residuals)) {
    residuals <- payload$diagnostics$residuals
    # fittedModel duplicates the bound model; randomState holds restoration closures.
    residuals[c("fittedModel", "randomState", "time")] <- NULL
    payload$diagnostics$residuals <- .glm_glmm_canonical(residuals)
  }
  .glm_glmm_hash(payload)
}

.glm_glmm_check_candidate <- function(candidate) {
  .glm_glmm_require("digest")
  if (!inherits(candidate, "glm_glmm_candidate") || !identical(candidate$revision, .glm_glmm_revision(candidate)))
    stop("Candidate changed or is invalid; fit and confirm a new revision", call. = FALSE)
  invisible(TRUE)
}

.glm_glmm_diagnostics <- function(model, seed, n_sim) {
  had_seed <- exists(".Random.seed", envir = .GlobalEnv, inherits = FALSE)
  previous_seed <- if (had_seed) get(".Random.seed", envir = .GlobalEnv) else NULL
  on.exit({
    if (had_seed) assign(".Random.seed", previous_seed, envir = .GlobalEnv)
    else if (exists(".Random.seed", envir = .GlobalEnv, inherits = FALSE))
      rm(list = ".Random.seed", envir = .GlobalEnv)
  }, add = TRUE)
  # simulateResiduals restores its own RNG state; seed the later bootstrap tests too.
  set.seed(seed)
  tryCatch({
    residuals <- DHARMa::simulateResiduals(fittedModel = model, n = n_sim, refit = FALSE,
                                         plot = FALSE, seed = seed)
    if (length(residuals$scaledResiduals) != stats::nobs(model) ||
        any(!is.finite(residuals$scaledResiduals))) stop("DHARMa residuals are missing or non-finite")
    tests <- list(uniformity = DHARMa::testUniformity(residuals, plot = FALSE),
                  dispersion = DHARMa::testDispersion(residuals, plot = FALSE),
                  outliers = DHARMa::testOutliers(residuals, plot = FALSE, type = "bootstrap", nBoot = min(100L, n_sim)))
    if (model$modelInfo$family$family != "Gamma")
      tests$zero_inflation <- DHARMa::testZeroInflation(residuals, plot = FALSE)
    table <- do.call(rbind, lapply(names(tests), function(name) {
      result <- tests[[name]]
      data.frame(test = name, statistic = paste(names(result$statistic), result$statistic, collapse = "; "),
                 p_value = as.numeric(result$p.value), method = result$method, status = "computed",
                 stringsAsFactors = FALSE)
    }))
    if (model$modelInfo$family$family == "Gamma")
      table <- rbind(table, data.frame(test = "zero_inflation", statistic = NA_character_, p_value = NA_real_,
                                      method = "Strictly positive Gamma response: a zero-inflation count diagnostic is not applicable",
                                      status = "not_applicable"))
    # Diagnostic p-values request substantive review; they never change the model.
    list(success = TRUE, residuals = residuals, table = table, error = NULL,
         simulation = list(seed = seed, n = n_sim, refit = FALSE, rng_kind = RNGkind(),
                           outlier_bootstraps = min(100L, n_sim),
                           random_effects = "glmmTMB/DHARMa default simulation; record package versions"))
  }, error = function(e) list(success = FALSE, residuals = NULL, table = data.frame(),
                              error = conditionMessage(e), simulation = list(seed = seed, n = n_sim)))
}

plot_glm_glmm_diagnostics <- function(candidate) {
  .glm_glmm_check_candidate(candidate)
  if (!isTRUE(candidate$diagnostics$success)) stop("No successful DHARMa diagnostics to plot", call. = FALSE)
  old_par <- graphics::par(mfrow = c(1, 2), oma = c(0, 0, 2, 0))
  on.exit(graphics::par(old_par), add = TRUE)
  residuals <- candidate$diagnostics$residuals
  DHARMa::plotQQunif(residuals, testUniformity = FALSE, testOutliers = FALSE,
                    testDispersion = FALSE, cex.main = .95)
  # The default plot.DHARMa recomputes the stochastic outlier test. Reuse the
  # saved tests instead, so the figure and CSV describe the same diagnostics.
  table <- candidate$diagnostics$table
  shown <- table[table$test %in% c("uniformity", "dispersion", "outliers") & is.finite(table$p_value), , drop = FALSE]
  labels <- paste0(shown$test, ": p = ", format.pval(shown$p_value, digits = 3, eps = 1e-4))
  graphics::legend("topleft", legend = labels, bty = "n", cex = .85,
                   text.col = ifelse(shown$p_value < .05, "firebrick", "black"))
  DHARMa::plotResiduals(residuals, quantreg = FALSE, asFactor = FALSE)
  graphics::mtext(paste("DHARMa diagnostics - step", candidate$step), outer = TRUE, cex = .95)
  .glm_glmm_check_candidate(candidate)
  invisible(candidate$diagnostics$table)
}

.glm_glmm_exists <- function(path) {
  target <- Sys.readlink(path)
  file.exists(path) || dir.exists(path) || (!is.na(target) && nzchar(target))
}

.glm_glmm_fresh_directory <- function(path) {
  path <- path.expand(.glm_glmm_text(path, "output directory"))
  if (.glm_glmm_exists(path))
    stop("Output directory already exists; nothing was overwritten", call. = FALSE)
  parent <- dirname(path)
  if (!dir.exists(parent)) stop("Output parent directory must already exist", call. = FALSE)
  if (!dir.create(path, recursive = FALSE, showWarnings = FALSE))
    stop("Could not exclusively create output directory", call. = FALSE)
  normalizePath(path, mustWork = TRUE)
}

.glm_glmm_checkpoint <- function(candidate, directory) {
  directory <- .glm_glmm_fresh_directory(directory)
  saveRDS(candidate, file.path(directory, "candidate.rds"))
  writeLines(capture.output(print(candidate)), file.path(directory, "model-review.txt"))
  invisible(directory)
}

# Conservative reuse boundary: absent records from older checkpoints require a refit.
.glm_glmm_conditions <- function(seed, n_sim) {
  packages <- c("glmmTMB", "DHARMa", "digest", "TMB", "Matrix")
  .glm_glmm_require(packages)
  settings <- options()
  settings <- settings[sort(grep("^(contrasts$|glmmTMB\\.)", names(settings), value = TRUE))]
  list(seed = as.integer(seed), n_sim = as.integer(n_sim), rng_kind = RNGkind(),
       r_version = as.character(getRversion()), settings = settings,
       package_versions = vapply(packages, function(p) as.character(utils::packageVersion(p)), character(1)))
}

.glm_glmm_fit <- function(data, spec, confirmation, step, parent_revision, seed, n_sim,
                          display, plot, checkpoint_dir, provenance = NULL) {
  .glm_glmm_require(c("glmmTMB", "DHARMa", "digest"))
  if (!inherits(spec, "glm_glmm_spec")) stop("Construct the model with glm_glmm_spec()", call. = FALSE)
  # Revalidate even when a caller edited the list returned by the constructor.
  spec <- do.call(glm_glmm_spec, spec[setdiff(names(spec), "engine")])
  if (!is.data.frame(data) || nrow(data) < 2L || anyDuplicated(names(data)))
    stop("data must be a data frame with at least two rows and unique column names", call. = FALSE)
  .glm_glmm_response_domain(data, spec)
  if (length(seed) != 1L || !is.numeric(seed) || is.na(seed) || seed < 0 || seed > .Machine$integer.max || seed != as.integer(seed))
    stop("seed must be one nonnegative integer", call. = FALSE)
  if (length(n_sim) != 1L || !is.numeric(n_sim) || is.na(n_sim) || n_sim < 20 || n_sim != as.integer(n_sim))
    stop("n_sim must be an integer >= 20 (250 or more recommended)", call. = FALSE)
  if (!is.logical(display) || length(display) != 1L || is.na(display) ||
      !is.logical(plot) || length(plot) != 1L || is.na(plot)) stop("display and plot must be TRUE/FALSE", call. = FALSE)
  # Snapshot data before fitting. Missing model variables cause na.fail, not silent exclusion.
  data <- unserialize(serialize(data, NULL))
  conditions <- .glm_glmm_conditions(seed, n_sim)
  warnings <- character()
  model <- withCallingHandlers(glmmTMB::glmmTMB(
    formula = stats::as.formula(spec$formula, env = asNamespace("stats")), data = data,
    family = .glm_glmm_family(spec), ziformula = stats::as.formula(spec$ziformula, env = asNamespace("stats")),
    dispformula = stats::as.formula(spec$dispformula, env = asNamespace("stats")), priors = spec$priors,
    na.action = stats::na.fail), warning = function(w) {
      warnings <<- c(warnings, conditionMessage(w)); invokeRestart("muffleWarning")
    })
  convergence <- list(success = identical(as.integer(model$fit$convergence), 0L) &&
                       isTRUE(model$sdr$pdHess) && all(is.finite(model$fit$par)) &&
                       is.finite(model$fit$objective),
                     optimizer_code = model$fit$convergence, positive_definite_hessian = model$sdr$pdHess,
                     message = model$fit$message)
  diagnostic_warnings <- character()
  diagnostics <- withCallingHandlers(.glm_glmm_diagnostics(model, as.integer(seed), as.integer(n_sim)),
                                    warning = function(w) {
                                      diagnostic_warnings <<- c(diagnostic_warnings, conditionMessage(w))
                                      invokeRestart("muffleWarning")
                                    })
  candidate <- structure(list(step = step, parent_revision = parent_revision, spec = spec, data = data,
                              data_sha256 = .glm_glmm_hash(data), model = model,
                              conditions = conditions,
                              provenance = if (is.null(provenance)) list(action = "fit", reason = "initial fit", source_revision = NULL) else provenance,
                              summary = capture.output(summary(model)), convergence = convergence,
                              diagnostics = diagnostics, fit_warnings = unique(warnings),
                              diagnostic_warnings = unique(diagnostic_warnings), confirmation = confirmation,
                              package_versions = vapply(c("glmmTMB", "DHARMa", "digest"),
                                                        function(p) as.character(utils::packageVersion(p)), character(1))),
                         class = "glm_glmm_candidate")
  candidate$revision <- .glm_glmm_revision(candidate)
  if (display) print(candidate)
  if (plot && diagnostics$success) plot_glm_glmm_diagnostics(candidate)
  if (!is.null(checkpoint_dir)) .glm_glmm_checkpoint(candidate, checkpoint_dir)
  candidate
}

print.glm_glmm_candidate <- function(x, ...) {
  cat("Step ", x$step, " | model revision ", x$revision, "\n", sep = "")
  if (!is.null(x$provenance)) cat("Computation: ", x$provenance$action, " | ", paste(x$provenance$reason, collapse = "; "), "\n", sep = "")
  cat(paste(x$summary, collapse = "\n"), "\n")
  cat("Convergence gate: ", if (isTRUE(x$convergence$success)) "PASS" else "FAILED — refit required", "\n", sep = "")
  if (length(x$fit_warnings)) cat("Fit warnings:\n", paste(x$fit_warnings, collapse = "\n"), "\n")
  if (isTRUE(x$diagnostics$success)) print(x$diagnostics$table, row.names = FALSE)
  else cat("DHARMa FAILED: ", x$diagnostics$error, "\n", sep = "")
  if (length(x$diagnostic_warnings)) cat("Diagnostic warnings:\n", paste(x$diagnostic_warnings, collapse = "\n"), "\n")
  cat("Review design, effect estimates, residual plots, dispersion, zero inflation and prior sensitivity; p-values do not automatically select a model.\n")
  invisible(x)
}

glm_glmm_step1 <- function(data, spec, confirmation, seed = 1L, n_sim = 250L,
                           display = TRUE, plot = TRUE, checkpoint_dir = NULL) {
  confirmation <- .glm_glmm_confirm(confirmation, choices = list(spec = spec, data = data))
  .glm_glmm_fit(data, spec, confirmation, 1L, NULL, seed, n_sim, display, plot, checkpoint_dir)
}

glm_glmm_step2 <- function(previous, spec = previous$spec, confirmation, data = previous$data,
                           seed = previous$diagnostics$simulation$seed,
                           n_sim = previous$diagnostics$simulation$n,
                           display = TRUE, plot = TRUE, checkpoint_dir = NULL, refit_reason = NULL) {
  .glm_glmm_check_candidate(previous)
  confirmation <- .glm_glmm_confirm(confirmation, previous$revision, choices = list(spec = spec, data = data))
  if (!previous$step %in% c(1L, 2L)) stop("Step 2 requires a step-1 or step-2 candidate", call. = FALSE)
  if (!is.null(refit_reason)) .glm_glmm_text(refit_reason, "refit_reason")
  if (!is.logical(display) || length(display) != 1L || is.na(display) ||
      !is.logical(plot) || length(plot) != 1L || is.na(plot)) stop("display and plot must be TRUE/FALSE", call. = FALSE)
  if (length(seed) != 1L || !is.numeric(seed) || is.na(seed) || seed < 0 || seed > .Machine$integer.max || seed != as.integer(seed))
    stop("seed must be one nonnegative integer", call. = FALSE)
  if (length(n_sim) != 1L || !is.numeric(n_sim) || is.na(n_sim) || n_sim < 20 || n_sim > .Machine$integer.max || n_sim != as.integer(n_sim))
    stop("n_sim must be an integer >= 20 (250 or more recommended)", call. = FALSE)
  # Compare raw numeric values as well, so fractional/invalid requests cannot be
  # truncated into an apparently identical condition and bypass fit validation.
  same_simulation <- identical(as.numeric(seed), as.numeric(previous$diagnostics$simulation$seed)) &&
    identical(as.numeric(n_sim), as.numeric(previous$diagnostics$simulation$n))
  reasons <- character()
  if (!identical(data, previous$data)) reasons <- c(reasons, "data changed")
  if (!identical(spec, previous$spec)) reasons <- c(reasons, "model specification changed")
  if (!same_simulation) reasons <- c(reasons, "diagnostic settings changed")
  if (!identical(previous$conditions, .glm_glmm_conditions(seed, n_sim)))
    reasons <- c(reasons, "estimation/runtime conditions changed or unrecorded")
  if (!isTRUE(previous$convergence$success) || !isTRUE(previous$diagnostics$success))
    reasons <- c(reasons, "previous fit or diagnostics failed")
  if (!is.null(refit_reason)) reasons <- c(reasons, refit_reason)
  if (length(reasons)) return(.glm_glmm_fit(data, spec, confirmation, 2L, previous$revision,
    seed, n_sim, display, plot, checkpoint_dir,
    provenance = list(action = "refit", reason = reasons, source_revision = previous$revision)))
  candidate <- previous
  candidate$step <- 2L
  candidate$parent_revision <- previous$revision
  candidate$confirmation <- confirmation
  candidate$provenance <- list(action = "reuse", reason = "identical conditions; valid fit and diagnostics",
    source_revision = previous$revision,
    computation_revision = if (identical(previous$provenance$action, "reuse")) previous$provenance$computation_revision else previous$revision)
  candidate$revision <- .glm_glmm_revision(candidate)
  if (display) print(candidate)
  if (plot) plot_glm_glmm_diagnostics(candidate)
  if (!is.null(checkpoint_dir)) .glm_glmm_checkpoint(candidate, checkpoint_dir)
  candidate
}

glm_glmm_approve <- function(candidate, confirmation) {
  .glm_glmm_check_candidate(candidate)
  confirmation <- .glm_glmm_confirm(confirmation, candidate$revision)
  if (!identical(candidate$step, 2L)) stop("Only the displayed step-2 model can receive final approval", call. = FALSE)
  if (!isTRUE(candidate$convergence$success) || !isTRUE(candidate$diagnostics$success))
    stop("Nonconvergence or failed DHARMa requires a corrected step-2 model before approval", call. = FALSE)
  structure(list(revision = candidate$revision, confirmation = confirmation), class = "glm_glmm_approval")
}

glm_glmm_comparisons <- function(specs, by = NULL, scale = "response", component = "cond",
                                 adjust = "tukey", weights = "equal", level = 0.95, at = list(),
                                 multiplicity_scope = "within_by") {
  if (!is.character(specs) || !length(specs) || anyNA(specs) || any(!nzchar(specs)) || anyDuplicated(specs))
    stop("specs must explicitly name the factor(s) to compare", call. = FALSE)
  if (!is.null(by) && (!is.character(by) || anyNA(by) || any(!nzchar(by)) || anyDuplicated(by)))
    stop("by must be NULL or explicit factor names", call. = FALSE)
  if (length(intersect(specs, by))) stop("specs and by must not overlap", call. = FALSE)
  if (length(scale) != 1L || !scale %in% c("link", "response")) stop("scale must be link or response", call. = FALSE)
  if (length(component) != 1L || !component %in% c("cond", "zi", "disp", "response", "cmean"))
    stop("Select an explicit glmmTMB emmeans component", call. = FALSE)
  if (component %in% c("response", "cmean") && scale != "response")
    stop("response/cmean components are already response-scale; choose scale='response'", call. = FALSE)
  if (length(adjust) != 1L || !adjust %in% c("tukey", "holm", "bonferroni", "sidak", "mvt", "none"))
    stop("Unsupported multiplicity adjustment", call. = FALSE)
  if (length(multiplicity_scope) != 1L || !multiplicity_scope %in% c("within_by", "across_by"))
    stop("multiplicity_scope must be within_by or across_by", call. = FALSE)
  if (!is.null(by) && multiplicity_scope == "across_by" && adjust == "tukey")
    stop("Tukey does not cover pooled by-families; explicitly choose Holm or another suitable adjustment", call. = FALSE)
  if (length(weights) != 1L || !weights %in% c("equal", "proportional", "outer", "cells", "flat"))
    stop("Select explicit emmeans averaging weights", call. = FALSE)
  if (!is.numeric(level) || length(level) != 1L || is.na(level) || level <= 0 || level >= 1)
    stop("level must lie between zero and one", call. = FALSE)
  if (!is.list(at) || (length(at) && (is.null(names(at)) || any(!nzchar(names(at))) || anyDuplicated(names(at)))))
    stop("at must be a named list of explicit covariate/reference-grid values", call. = FALSE)
  if (any(vapply(at, function(x) !is.atomic(x) || !length(x) || anyNA(x) || (is.numeric(x) && any(!is.finite(x))), logical(1))))
    stop("Every at value must be a nonempty finite atomic vector", call. = FALSE)
  structure(list(specs = specs, by = by, scale = scale, component = component, adjust = adjust,
                 weights = weights, level = level, at = at, multiplicity_scope = multiplicity_scope), class = "glm_glmm_comparisons")
}

.glm_glmm_tidy <- function(model, level) {
  bind_columns <- function(first, second) {
    columns <- union(names(first), names(second))
    for (column in setdiff(columns, names(first))) first[[column]] <- rep(NA, nrow(first))
    for (column in setdiff(columns, names(second))) second[[column]] <- rep(NA, nrow(second))
    rbind(first[columns], second[columns])
  }
  tidy <- as.data.frame(broom.mixed::tidy(model, effects = "fixed",
                                         component = c("cond", "zi"), conf.int = TRUE,
                                         conf.level = level, conf.method = "Wald"))
  tidy$source <- rep("broom.mixed::tidy (fixed effects; Wald intervals)", nrow(tidy))
  # Keep random-parameter intervals uncomputed: joint tidying can misalign glmmTMB
  # dispersion intervals onto random SD rows in the installed broom.mixed version.
  random <- as.data.frame(broom.mixed::tidy(model, effects = "ran_pars",
                                           component = c("cond", "zi"), conf.int = FALSE))
  random$source <- rep("broom.mixed::tidy (random parameter CIs not computed)", nrow(random))
  random$conf.low <- rep(NA_real_, nrow(random))
  random$conf.high <- rep(NA_real_, nrow(random))
  tidy <- bind_columns(tidy, random)
  dispersion <- glmmTMB::fixef(model)$disp
  if (length(dispersion)) {
    # Installed broom.mixed rejects component='disp'; preserve those coefficients explicitly.
    covariance <- stats::vcov(model, full = TRUE)
    indices <- grep("^disp~", colnames(covariance))
    if (length(indices) != length(dispersion)) stop("Could not align dispersion coefficients/covariance; export stopped", call. = FALSE)
    se <- sqrt(diag(covariance)[indices])
    supplement <- data.frame(effect = "fixed", component = "disp", group = NA_character_,
                               term = names(dispersion), estimate = unname(dispersion), std.error = unname(se),
                               statistic = unname(dispersion / se),
                               p.value = 2 * stats::pnorm(-abs(dispersion / se)),
                               conf.low = unname(dispersion - stats::qnorm((1 + level) / 2) * se),
                               conf.high = unname(dispersion + stats::qnorm((1 + level) / 2) * se),
                               source = "glmmTMB::fixef + vcov supplement (log-dispersion; Wald intervals)")
    tidy <- bind_columns(tidy, supplement)
  }
  tidy
}

glm_glmm_step3 <- function(candidate, approval, comparisons, confirmation, output_dir) {
  .glm_glmm_require(c("digest", "emmeans", "broom.mixed", "jsonlite"))
  .glm_glmm_check_candidate(candidate)
  if (!inherits(approval, "glm_glmm_approval") || !identical(approval$revision, candidate$revision))
    stop("Final user approval must belong to this exact step-2 model", call. = FALSE)
  glm_glmm_approve(candidate, approval$confirmation)
  confirmation <- .glm_glmm_confirm(confirmation, candidate$revision, choices = comparisons)
  if (!inherits(comparisons, "glm_glmm_comparisons")) stop("Construct comparisons with glm_glmm_comparisons()", call. = FALSE)
  comparisons <- do.call(glm_glmm_comparisons, unclass(comparisons))
  if (comparisons$component == "zi" && !length(glmmTMB::fixef(candidate$model)$zi))
    stop("A zero-inflation component was requested but this model has none", call. = FALSE)
  variables <- c(comparisons$specs, comparisons$by)
  if (!all(variables %in% names(candidate$model$frame))) stop("Comparison factors must occur in the model frame", call. = FALSE)
  if (!all(vapply(candidate$model$frame[variables], is.factor, logical(1))))
    stop("Pairwise targets and by variables must be explicitly prepared factors", call. = FALSE)
  # Validate destination before computing, then create it exclusively after all calculations succeed.
  output_dir <- path.expand(.glm_glmm_text(output_dir, "output_dir"))
  if (.glm_glmm_exists(output_dir))
    stop("Output directory already exists; nothing was overwritten", call. = FALSE)
  messages <- warnings <- character()
  results <- withCallingHandlers({
    reference_grid <- emmeans::ref_grid(candidate$model, component = comparisons$component,
                                        data = candidate$data, at = comparisons$at)
    # emmeans silently ignores unknown `at` names. Check the selected component's
    # actual grid, which recovers raw predictors such as x in log(x), not frame labels.
    grid_predictors <- intersect(names(reference_grid@levels), names(reference_grid@grid))
    unknown_at <- setdiff(names(comparisons$at), grid_predictors)
    if (length(unknown_at)) stop("Unknown at variable(s) for the selected component reference grid: ",
                                 paste(unknown_at, collapse = ", "), "; available: ",
                                 paste(grid_predictors, collapse = ", "), call. = FALSE)
    emm <- emmeans::emmeans(reference_grid, specs = comparisons$specs, by = comparisons$by,
                            weights = comparisons$weights)
    estimates <- summary(emm, type = comparisons$scale, infer = c(TRUE, FALSE),
                         level = comparisons$level, adjust = "none")
    pairs <- emmeans::contrast(emm, method = "pairwise", adjust = comparisons$adjust)
    pair_arguments <- list(object = pairs, type = comparisons$scale, infer = c(TRUE, TRUE),
                           level = comparisons$level, adjust = comparisons$adjust)
    # Pool already-defined within-stratum tests, never create cross-stratum comparisons.
    if (comparisons$multiplicity_scope == "across_by") pair_arguments["by"] <- list(NULL)
    pair_table <- do.call(summary, pair_arguments)
    tidy <- .glm_glmm_tidy(candidate$model, comparisons$level)
    list(emm = emm, estimates = estimates, pairs = pairs, pair_table = pair_table, tidy = tidy,
         reference_grid_predictors = grid_predictors)
  }, warning = function(w) { warnings <<- c(warnings, conditionMessage(w)); invokeRestart("muffleWarning") },
     message = function(m) { messages <<- c(messages, conditionMessage(m)); invokeRestart("muffleMessage") })
  actual_adjust <- attr(results$pair_table, "adjust")
  if (is.null(actual_adjust)) actual_adjust <- "not reported by emmeans; inspect summary metadata"
  interval_messages <- grep("^Conf-level adjustment:", attr(results$pair_table, "mesg"), value = TRUE)
  interval_adjustment <- if (length(interval_messages)) interval_messages else "No confidence-level adjustment reported"
  comparison_record <- c(unclass(comparisons), list(
    actual_pairwise_adjustment = actual_adjust, emm_interval_adjustment = "none",
    pairwise_pvalue_adjustment = actual_adjust, pairwise_interval_adjustment = interval_adjustment,
    reference_grid_predictors = results$reference_grid_predictors,
    multiplicity_scope_description = if (is.null(comparisons$by)) "one pairwise family" else
      if (comparisons$multiplicity_scope == "within_by")
        paste("separate pairwise family within each combination of", paste(comparisons$by, collapse = ", ")) else
          paste("one pooled family of within-stratum tests across", paste(comparisons$by, collapse = ", ")),
    emm_messages = attr(results$estimates, "mesg"), pairwise_messages = attr(results$pair_table, "mesg"),
    messages = unique(messages), warnings = unique(warnings)))
  # emmeans may recover a cached object inside the fit; detect any scientifically relevant model mutation.
  .glm_glmm_check_candidate(candidate)
  directory <- .glm_glmm_fresh_directory(output_dir)
  saveRDS(candidate$model, file.path(directory, "model.rds"))
  saveRDS(candidate, file.path(directory, "approved-candidate.rds"))
  saveRDS(list(model_approval = approval, comparison_confirmation = confirmation,
               comparisons = comparisons), file.path(directory, "decisions.rds"))
  utils::write.csv(results$tidy, file.path(directory, "model-tidy.csv"), row.names = FALSE, na = "")
  utils::write.csv(as.data.frame(results$estimates), file.path(directory, "emmeans-estimates.csv"), row.names = FALSE, na = "")
  utils::write.csv(as.data.frame(results$pair_table), file.path(directory, "emmeans-pairs.csv"), row.names = FALSE, na = "")
  utils::write.csv(candidate$diagnostics$table, file.path(directory, "dharma-tests.csv"), row.names = FALSE, na = "")
  writeLines(candidate$summary, file.path(directory, "model-summary.txt"))
  writeLines(capture.output(print(results$estimates), print(results$pair_table)), file.path(directory, "emmeans-summary.txt"))
  writeLines(capture.output(utils::sessionInfo()), file.path(directory, "session-info.txt"))
  grDevices::pdf(file.path(directory, "dharma-diagnostics.pdf"))
  tryCatch(plot_glm_glmm_diagnostics(candidate), finally = grDevices::dev.off())
  record <- list(schema_version = 1L, revision = candidate$revision, parent_revision = candidate$parent_revision,
                  step = candidate$step, computation = candidate$provenance, conditions = candidate$conditions,
                  data_sha256 = candidate$data_sha256, spec = unclass(candidate$spec),
                  fit_confirmation = candidate$confirmation, final_model_approval = approval$confirmation,
                  comparison_confirmation = confirmation, comparisons = comparison_record,
                  coefficient_intervals = "Fixed-effect Wald intervals; random-parameter intervals not computed; log-dispersion terms supplemented from glmmTMB fixef/vcov because broom.mixed does not tidy that component",
                  priors_interpretation = "glmmTMB priors regularize a MAP/penalized fit; no posterior draws",
                  convergence = candidate$convergence, diagnostic_simulation = candidate$diagnostics$simulation,
                  fit_warnings = candidate$fit_warnings, diagnostic_warnings = candidate$diagnostic_warnings)
  jsonlite::write_json(record, file.path(directory, "decision-record.json"), pretty = TRUE,
                       auto_unbox = TRUE, null = "null", na = "null", dataframe = "rows")
  # Written last: presence means all promised files were successfully created.
  writeLines(candidate$revision, file.path(directory, "COMPLETE"))
  print(results$estimates)
  print(results$pair_table)
  cat("Saved revision ", candidate$revision, " to ", directory, "\n", sep = "")
  invisible(list(output_dir = directory, revision = candidate$revision, estimates = results$estimates,
                 pairs = results$pair_table, comparison_record = comparison_record))
}
