# Demonstration only: no real dataset or user confirmation is accepted by this script.
main <- function() {
  args <- commandArgs(trailingOnly = TRUE)
  if (length(args) != 2L || args[[2L]] != "--synthetic-example") {
    stop("Usage: Rscript --vanilla example_glm_glmm_modeling.R <new-output-directory> --synthetic-example")
  }
  script <- sub("^--file=", "", grep("^--file=", commandArgs(), value = TRUE)[[1L]])
  skill <- dirname(dirname(normalizePath(script)))
  source(file.path(skill, "scripts", "glm_glmm_modeling.R"))
  source(file.path(skill, "scripts", "glm_glmm_preparation.R"))
  output <- .glm_glmm_fresh_directory(args[[1L]])
  data <- utils::read.csv(file.path(skill, "assets", "mock-binomial.csv"), stringsAsFactors = FALSE)
  stopifnot(identical(unique(data$project), "fictional-glm-glmm-example"))
  data$treatment <- factor(data$treatment, levels = c("control", "low", "high"))
  data$block <- factor(data$block)
  data <- prep_binomial_counts(data, "successes", "trials")
  utils::write.csv(data, file.path(output, "prepared-mock-data.csv"), row.names = FALSE)

  run_stage <- function(name, action) {
    grDevices::png(file.path(output, paste0(name, "-dharma.png")),
                   width = 1400, height = 700, res = 140)
    on.exit(grDevices::dev.off(), add = TRUE)
    text <- capture.output(candidate <- action())
    writeLines(text, file.path(output, paste0(name, "-review.txt")))
    cat(paste(text, collapse = "\n"), "\n")
    candidate
  }

  spec1 <- glm_glmm_spec("cbind(successes, failures) ~ treatment + (1 | block)",
                         "binomial", "logit")
  note1 <- "SYNTHETIC EXAMPLE ONLY: grouped counts, independent mock rows conditional on block, binomial/logit, zi~0, disp~1, no priors; n=250 seed=1"
  first <- run_stage("step1", function() glm_glmm_step1(
    data, spec1, glm_glmm_confirm(list(spec = spec1, data = data), note1, confirmed = TRUE),
    n_sim = 250, seed = 1, checkpoint_dir = file.path(output, "step1-checkpoint")
  ))

  # This preset response is valid only for the fabricated beta-binomial generator.
  # Real use must pause here and ask the actual user after showing stage1 diagnostics.
  spec2 <- glm_glmm_spec(spec1$formula, "betabinomial", "logit",
                         ziformula = "~0", dispformula = "~1", priors = NULL)
  note2 <- "SYNTHETIC EXAMPLE ONLY: choose beta-binomial to model the deliberately generated extra-binomial variation; retain block, constant dispersion, no ZI or priors"
  second <- run_stage("step2", function() glm_glmm_step2(
    first, spec2,
    glm_glmm_confirm(list(spec = spec2, data = data), note2, TRUE, first$revision),
    data = data, n_sim = 250, seed = 1, checkpoint_dir = file.path(output, "step2-checkpoint")
  ))

  # Synthetic approval is not reusable as user approval for any other data/model.
  approval <- glm_glmm_approve(second, list(
    confirmed = TRUE, note = "SYNTHETIC EXAMPLE ONLY: approve this displayed second-stage revision",
    revision = second$revision
  ))
  comparison <- glm_glmm_comparisons("treatment", by = NULL, scale = "response",
                                      component = "cond", adjust = "tukey", weights = "equal")
  confirmation3 <- glm_glmm_confirm(
    comparison,
    "SYNTHETIC EXAMPLE ONLY: compare all three treatments in one Tukey family, equal weighting and conditional response scale",
    TRUE, second$revision
  )
  glm_glmm_step3(second, approval, comparison, confirmation3, file.path(output, "approved"))
  writeLines(c(
    "Fictional data only. Predetermined demonstration decisions are NOT user consent for real analyses.",
    paste("rows:", nrow(data)), paste("step1_revision:", first$revision),
    paste("step2_revision:", second$revision),
    "Real use pauses after step1 and each step2, and requires a model OK before step3."
  ), file.path(output, "EXAMPLE-NOT-REAL-ANALYSIS.txt"))
  invisible(output)
}

if (sys.nframe() == 0L) main()
