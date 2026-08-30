# Shared I/O only. Statistical fitting/export lives in the frozen lib/ helpers.
template_load <- function(script_dir) {
  root <- dirname(normalizePath(script_dir, mustWork = TRUE))
  source(file.path(script_dir, "lib", "glm_glmm_modeling.R"), local = .GlobalEnv)
  source(file.path(script_dir, "lib", "glm_glmm_preparation.R"), local = .GlobalEnv)
  settings_file <- file.path(script_dir, "00_settings.R")
  settings <- new.env(parent = .GlobalEnv)
  sys.source(settings_file, envir = settings)
  list(root = root, settings = settings, settings_file = settings_file)
}

template_path <- function(root, path) {
  .glm_glmm_text(path, "configured path")
  path <- path.expand(path)
  if (grepl("^(/|[A-Za-z]:[/\\\\]|\\\\\\\\)", path)) path else file.path(root, path)
}

template_confirmation <- function(confirmed, answer, label) {
  if (!identical(confirmed, TRUE)) stop(label, " confirmation is required; wait for the actual user answer", call. = FALSE)
  .glm_glmm_text(answer, paste(label, "user answer"))
  invisible(TRUE)
}

template_new_output <- function(root, path) {
  path <- template_path(root, path)
  if (.glm_glmm_exists(path)) stop("Output path already exists; choose a new version directory", call. = FALSE)
  if (!dir.exists(dirname(path))) stop("Output parent directory must already exist", call. = FALSE)
  path
}

template_read_candidate <- function(root, path) {
  candidate <- readRDS(template_path(root, path))
  .glm_glmm_check_candidate(candidate)
  candidate
}

template_save_review <- function(candidate, output, settings_file) {
  output <- .glm_glmm_fresh_directory(output)
  saveRDS(candidate, file.path(output, "candidate.rds"))
  utils::write.csv(candidate$data, file.path(output, "prepared-data.csv"), row.names = FALSE)
  writeLines(trimws(capture.output(print(candidate)), which = "right"), file.path(output, "model-review.txt"))
  writeLines(candidate$revision, file.path(output, "revision.txt"))
  utils::write.csv(candidate$diagnostics$table, file.path(output, "dharma-tests.csv"), row.names = FALSE)
  if (!file.copy(settings_file, file.path(output, "settings-used.R"), overwrite = FALSE))
    stop("Could not retain settings; output is incomplete", call. = FALSE)
  if (isTRUE(candidate$diagnostics$success)) {
    grDevices::png(file.path(output, "dharma.png"), width = 1400, height = 700, res = 140)
    tryCatch(plot_glm_glmm_diagnostics(candidate), finally = grDevices::dev.off())
  }
  cat("Review saved to: ", output, "\n", sep = "")
  cat("STOP: show model-review.txt and dharma.png to the user; do not automatically run the next step.\n")
  invisible(output)
}
