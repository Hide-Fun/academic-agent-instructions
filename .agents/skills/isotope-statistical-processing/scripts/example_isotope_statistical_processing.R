# Synthetic example only. Source the runner before calling the example function.
# Direct CLI use requires --confirm-lm or --confirm-lmm; no output files are written.
isotope_statistical_processing_example <- function(model_choice = "lm", confirmed = FALSE) {
  if (!isTRUE(confirmed)) {
    stop("Confirm the LM/LMM choice before running even this synthetic example.", call. = FALSE)
  }
  model_choice <- match.arg(model_choice, c("lm", "lmm"))
  data <- expand.grid(
    label = c("reference", "group_a", "group_b"),
    plot = paste0("block_", seq_len(8)),
    replicate = seq_len(3), stringsAsFactors = FALSE
  )
  index <- seq_len(nrow(data))
  group_effect <- match(data$label, c("reference", "group_a", "group_b")) - 1
  block_effect <- if (model_choice == "lmm") {
    (match(data$plot, paste0("block_", seq_len(8))) - 4.5) * 0.7
  } else rep(0, nrow(data))
  data$observation_id <- paste0("synthetic_", index)
  data$d13c <- -28 + group_effect * 1.2 + block_effect + sin(index * 1.73) * 0.8
  data$d15n <- 2 + group_effect * 2 + block_effect + cos(index * 2.17) * 0.9
  data$project <- "synthetic_example"
  if (model_choice == "lm") data$plot <- NULL
  design <- isotope_statistical_processing_design()
  design$model_choice_confirmed <- TRUE
  design$model_choice_reason <- paste("Explicit", model_choice, "selection for the synthetic example.")
  design$experimental_unit <- "one synthetic observation"
  design$technical_replicate_policy <- "no technical replicates in this synthetic fixture"
  design$singleton_policy <- "include"
  design$exclusion_policy <- "none"
  design$within_plot_independence_confirmed <- model_choice == "lm"
  if (model_choice == "lmm") {
    design$selected_branch <- "mixed_random_plot"
    design$plot_role <- "random_intercept"
  }
  isotope_statistical_processing(
    data, design, label_levels = c("reference", "group_a", "group_b"),
    responses = c("d13c", "d15n")
  )
}

if (sys.nframe() == 0L) {
  arguments <- commandArgs(trailingOnly = TRUE)
  if (length(arguments) != 1L || !arguments %in% c("--confirm-lm", "--confirm-lmm")) {
    stop("Usage: Rscript example_isotope_statistical_processing.R --confirm-lm | --confirm-lmm (synthetic data only).", call. = FALSE)
  }
  file_argument <- grep("^--file=", commandArgs(), value = TRUE)
  if (length(file_argument) != 1L) stop("Run the example with Rscript.", call. = FALSE)
  script_directory <- dirname(normalizePath(sub("^--file=", "", file_argument)))
  source(file.path(script_directory, "isotope_statistical_processing.R"))
  result <- isotope_statistical_processing_example(
    sub("^--confirm-", "", arguments), confirmed = TRUE
  )
  print(result$model_selection)
  print(result$model_summary_table)
  print(result$contrast_table)
}
