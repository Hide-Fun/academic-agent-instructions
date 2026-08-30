# Create a standalone analysis scaffold; never source analysis code or fit a model.

.glm_glmm_init_exists <- function(path) {
  link <- Sys.readlink(path)
  file.exists(path) || dir.exists(path) || (!is.na(link) && nzchar(link))
}

.glm_glmm_init_is_link <- function(path) {
  link <- Sys.readlink(path)
  !is.na(link) && nzchar(link)
}

.glm_glmm_init_regular_file <- function(path) {
  !.glm_glmm_init_is_link(path) && isTRUE(utils::file_test("-f", path))
}

.glm_glmm_init_inventory <- function(root) {
  if (.glm_glmm_init_is_link(root) || !dir.exists(root))
    stop("Template must be an ordinary directory: ", root, call. = FALSE)
  files <- character()
  directories <- character()
  visit <- function(relative = "") {
    entries <- list.files(file.path(root, relative), all.files = TRUE,
                          no.. = TRUE, full.names = FALSE)
    for (entry in entries) {
      item <- if (nzchar(relative)) file.path(relative, entry) else entry
      path <- file.path(root, item)
      if (.glm_glmm_init_is_link(path))
        stop("Template entries must not be symbolic links: ", path, call. = FALSE)
      if (dir.exists(path)) {
        directories <<- c(directories, item)
        visit(item)
      } else if (.glm_glmm_init_regular_file(path)) {
        files <<- c(files, item)
      } else {
        stop("Template entries must be ordinary files or directories: ", path,
             call. = FALSE)
      }
    }
  }
  visit()
  list(files = files, directories = directories)
}

init_glm_glmm_analysis <- function(target, skill_root) {
  if (!is.character(target) || length(target) != 1L || is.na(target) ||
      !nzchar(trimws(target)))
    stop("Supply one new analysis directory", call. = FALSE)
  # Remove trailing separators so a broken destination link is still detected.
  target <- sub("[/\\\\]+$", "", path.expand(target))
  if (!nzchar(target) || .glm_glmm_init_exists(target))
    stop("Destination already exists or is not a new directory: ", target,
         call. = FALSE)
  parent <- dirname(target)
  if (!dir.exists(parent))
    stop("Destination parent must already be a directory: ", parent,
         call. = FALSE)
  parent <- normalizePath(parent, winslash = "/", mustWork = TRUE)
  target <- file.path(parent, basename(target))
  if (.glm_glmm_init_exists(target))
    stop("Destination already exists: ", target, call. = FALSE)

  skill_root <- normalizePath(skill_root, winslash = "/", mustWork = TRUE)
  template_root <- file.path(skill_root, "assets", "project-template")
  inventory <- .glm_glmm_init_inventory(template_root)
  required <- file.path("scripts", c("00_settings.R", "01_fit_base.R",
                                    "02_update_model.R", "03_compare_export.R",
                                    "_shared.R"))
  missing <- setdiff(required, inventory$files)
  if (length(missing))
    stop("Template is missing required files: ", paste(missing, collapse = ", "),
         call. = FALSE)

  helpers <- c("glm_glmm_modeling.R", "glm_glmm_preparation.R")
  helper_sources <- file.path(skill_root, "scripts", helpers)
  if (!all(vapply(helper_sources, .glm_glmm_init_regular_file, logical(1))))
    stop("Frozen helpers must be ordinary regular files", call. = FALSE)
  helper_targets <- file.path("scripts", "lib", helpers)
  reserved_files <- c(file.path("scripts", "lib"), "results")
  if (any(reserved_files %in% inventory$files) ||
      any(helper_targets %in% c(inventory$files, inventory$directories)))
    stop("Template conflicts with frozen helpers or the results directory",
         call. = FALSE)

  sources <- c(file.path(template_root, inventory$files), helper_sources)
  relative_targets <- c(inventory$files, helper_targets)
  source_hashes <- unname(tools::md5sum(sources))
  if (anyNA(source_hashes))
    stop("All template and helper files must be readable before initialization",
         call. = FALSE)
  directories <- unique(c(inventory$directories, file.path("scripts", "lib"),
                          "results"))
  directories <- directories[order(nchar(directories), directories)]

  if (!dir.create(target, recursive = FALSE, showWarnings = FALSE))
    stop("Could not create new destination: ", target, call. = FALSE)
  tryCatch({
    for (directory in directories) {
      path <- file.path(target, directory)
      if (!dir.create(path, recursive = FALSE, showWarnings = FALSE))
        stop("Could not create directory: ", path, call. = FALSE)
    }
    destinations <- file.path(target, relative_targets)
    copied <- file.copy(sources, destinations, overwrite = FALSE,
                        recursive = FALSE, copy.mode = TRUE, copy.date = TRUE)
    if (!all(copied))
      stop("Could not copy: ", paste(relative_targets[!copied], collapse = ", "),
           call. = FALSE)
    if (!identical(unname(tools::md5sum(destinations)), source_hashes))
      stop("Copied files failed checksum verification", call. = FALSE)
  }, error = function(e) {
    stop("Initialization failed; destination is left incomplete at ", target,
         ". Inspect it before retrying. Cause: ", conditionMessage(e),
         call. = FALSE)
  })
  message("Created analysis scaffold: ", target)
  message("Edit scripts/00_settings.R and record user confirmations before fitting.")
  invisible(target)
}

glm_glmm_initializer_main <- function(args = commandArgs(trailingOnly = TRUE)) {
  if (length(args) != 1L || !nzchar(trimws(args[[1L]])))
    stop("Usage: Rscript --vanilla init_glm_glmm_analysis.R <new-analysis-directory>",
         call. = FALSE)
  script_arg <- commandArgs(trailingOnly = FALSE)
  script_arg <- script_arg[grepl("^--file=", script_arg)]
  if (length(script_arg) != 1L)
    stop("Run the initializer as an Rscript file", call. = FALSE)
  # R's --file argument encodes spaces as ~+~ even though trailing args do not.
  script_path <- sub("^--file=", "", script_arg)
  if (!file.exists(script_path)) script_path <- gsub("~+~", " ", script_path, fixed = TRUE)
  script <- normalizePath(script_path, winslash = "/",
                          mustWork = TRUE)
  init_glm_glmm_analysis(args[[1L]], dirname(dirname(script)))
}

if (sys.nframe() == 0L) glm_glmm_initializer_main()
