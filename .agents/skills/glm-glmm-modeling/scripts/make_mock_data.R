# Entirely fictional, single-project binomial observations for the example/tests.
make_glm_glmm_mock <- function(seed = 104L) {
  set.seed(seed)
  data <- expand.grid(replicate = seq_len(4L), treatment = c("control", "low", "high"),
                      block = sprintf("block%02d", seq_len(18L)),
                      KEEP.OUT.ATTRS = FALSE, stringsAsFactors = FALSE)
  data$project <- "fictional-glm-glmm-example"
  data$observation_id <- sprintf("mock%03d", seq_len(nrow(data)))
  effects <- c(control = 0, low = .5, high = .9)
  block_effect <- stats::rnorm(18L, sd = .45)
  eta <- -.8 + unname(effects[data$treatment]) + block_effect[match(data$block, unique(data$block))]
  probability <- stats::plogis(eta)
  concentration <- 18
  data$trials <- 25L
  trial_probability <- stats::rbeta(nrow(data), probability * concentration,
                                    (1 - probability) * concentration)
  data$successes <- stats::rbinom(nrow(data), data$trials, trial_probability)
  data[c("project", "observation_id", "block", "treatment", "replicate", "trials", "successes")]
}

if (sys.nframe() == 0L) {
  args <- commandArgs(trailingOnly = TRUE)
  existing <- if (length(args) == 1L) {
    link <- Sys.readlink(args[[1L]])
    file.exists(args[[1L]]) || dir.exists(args[[1L]]) || (!is.na(link) && nzchar(link))
  } else TRUE
  if (existing) {
    stop("Usage: Rscript --vanilla make_mock_data.R <new-csv-path>; existing files are never replaced")
  }
  utils::write.csv(make_glm_glmm_mock(), args[[1L]], row.names = FALSE)
}
