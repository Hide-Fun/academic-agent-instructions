# Edit after discussing the actual data/design. Proposals below are NOT consent.
# Run the numbered scripts separately with Rscript --vanilla, never as one batch.
# Paths are relative to this analysis directory unless absolute.

analysis <- list(
  input_csv = NULL,
  preparation_answer = NULL  # Actual agreement on columns, rows, units and preparation.
)

prepare_data <- function(data) {
  # Implement only agreed preparation here, then remove the stop below.
  # Examples (not defaults):
  # data$group <- factor(data$group, levels = c("control", "low", "high"))
  # data$block <- factor(data$block)
  # data <- prep_binomial_counts(data, "successes", "trials")
  # Do not silently drop missing rows or invent a binomial denominator.
  stop("Implement the confirmed preparation in prepare_data()")
  data
}

step1 <- list(
  confirmed = FALSE,
  user_answer = NULL,
  model = list(formula = NULL, family = NULL, link = NULL,
               ziformula = "~0", dispformula = "~1", priors = NULL),
  seed = 1L, n_sim = 250L,
  output_dir = "results/step1-v1"
)

step2 <- list(
  confirmed = FALSE,
  user_answer = NULL,  # Include the decisions on overdispersion, ZI, dispersion and prior.
  previous_candidate = "results/step1-v1/candidate.rds",
  reviewed_revision = NULL,  # Copy revision.txt only AFTER reviewing that model.
  # Set a COMPLETE agreed specification, even when retaining the initial model.
  model = list(formula = NULL, family = NULL, link = NULL,
               ziformula = "~0", dispformula = "~1", priors = NULL),
  seed = 1L, n_sim = 250L,
  refit_reason = NULL,  # State a diagnostic reason when recomputation is needed despite unchanged conditions.
  output_dir = "results/step2-v1"
)

step3 <- list(
  candidate = "results/step2-v1/candidate.rds",
  approved_revision = NULL,  # The exact displayed Step 2 revision the user approved.
  model_ok = FALSE,
  model_ok_answer = NULL,
  comparisons_confirmed = FALSE,
  comparisons_answer = NULL,
  comparisons = list(specs = NULL, by = NULL, at = list(),
                     scale = "response", component = NULL, adjust = "tukey",
                     weights = "equal", level = .95, multiplicity_scope = "within_by"),
  output_dir = "results/approved-v1"
)
