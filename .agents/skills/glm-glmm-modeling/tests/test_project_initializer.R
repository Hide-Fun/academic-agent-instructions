# Base-R subprocess checks. All generated fixtures and outputs stay under tempdir().
args <- commandArgs(trailingOnly = FALSE)
script <- sub("^--file=", "", args[grepl("^--file=", args)][1L])
script <- gsub("~+~", " ", script, fixed = TRUE)
skill_root <- dirname(dirname(normalizePath(script, winslash = "/")))
scratch <- tempfile("glm initializer ")
stopifnot(dir.create(scratch))

run_tests <- function() {
  on.exit(unlink(scratch, recursive = TRUE), add = TRUE)
  fixture <- file.path(scratch, "skill copy with spaces")
  stopifnot(dir.create(fixture), dir.create(file.path(fixture, "scripts")),
            dir.create(file.path(fixture, "assets")))
  initializer_name <- "init_glm_glmm_analysis.R"
  helpers <- c("glm_glmm_modeling.R", "glm_glmm_preparation.R")
  stopifnot(all(file.copy(file.path(skill_root, "scripts", c(initializer_name, helpers)),
                         file.path(fixture, "scripts"))),
            file.copy(file.path(skill_root, "assets", "project-template"),
                      file.path(fixture, "assets"), recursive = TRUE))
  initializer <- file.path(fixture, "scripts", initializer_name)
  template <- file.path(fixture, "assets", "project-template")
  subprocess <- function(target = character(), extra = character()) {
    output <- suppressWarnings(system2(
      file.path(R.home("bin"), "Rscript"),
      c("--vanilla", shQuote(initializer), shQuote(target), shQuote(extra)),
      stdout = TRUE, stderr = TRUE,
      env = c("R_DEFAULT_PACKAGES=NULL",
              paste0("R_LIBS_USER=", shQuote(file.path(scratch, "unused library"))))
    ))
    status <- attr(output, "status")
    list(status = if (is.null(status)) 0L else as.integer(status), output = output)
  }
  expect_failure <- function(result, pattern) {
    if (identical(result$status, 0L) ||
        !any(grepl(pattern, result$output, fixed = TRUE)))
      stop("Expected failure containing '", pattern, "':\n",
           paste(result$output, collapse = "\n"))
  }
  tree_hashes <- function(root) {
    files <- list.files(root, recursive = TRUE, all.files = TRUE,
                        no.. = TRUE, full.names = FALSE)
    hashes <- unname(tools::md5sum(file.path(root, files)))
    stats::setNames(hashes, files)
  }
  assert_scaffold <- function(destination) {
    template_files <- list.files(template, recursive = TRUE, all.files = TRUE,
                                 no.. = TRUE, full.names = FALSE)
    expected_files <- c(template_files, file.path("scripts", "lib", helpers))
    actual_files <- list.files(destination, recursive = TRUE, all.files = TRUE,
                               no.. = TRUE, full.names = FALSE)
    stopifnot(identical(sort(actual_files), sort(expected_files)),
              dir.exists(file.path(destination, "results")),
              !length(list.files(file.path(destination, "results"), all.files = TRUE,
                                 no.. = TRUE)),
              identical(unname(tools::md5sum(file.path(destination, template_files))),
                        unname(tools::md5sum(file.path(template, template_files)))),
              identical(unname(tools::md5sum(file.path(destination, "scripts", "lib", helpers))),
                        unname(tools::md5sum(file.path(fixture, "scripts", helpers)))))
    contents <- unlist(lapply(file.path(destination, actual_files), readLines,
                              warn = FALSE), use.names = FALSE)
    for (path in c(skill_root, fixture, "/.codex/skills/", "CODEX_HOME"))
      stopifnot(!any(grepl(path, contents, fixed = TRUE)))
    stopifnot(!dir.exists(file.path(scratch, "unused library")))
  }

  # Sourcing the initializer only defines functions; it does not use --file or run.
  before_source <- list.files(scratch, recursive = TRUE, all.files = TRUE)
  source(initializer, local = new.env(parent = baseenv()))
  stopifnot(identical(before_source, list.files(scratch, recursive = TRUE, all.files = TRUE)))

  before_fixture <- tree_hashes(fixture)
  destination <- file.path(scratch, "new analysis with spaces")
  success <- subprocess(destination)
  if (success$status != 0L) stop(paste(success$output, collapse = "\n"))
  assert_scaffold(destination)
  stopifnot(identical(tree_hashes(fixture), before_fixture))

  # Existing directories/files, including an initialized scaffold, never get merged.
  before_destination <- tree_hashes(destination)
  expect_failure(subprocess(destination), "Destination already exists")
  stopifnot(identical(tree_hashes(destination), before_destination))
  existing_directory <- file.path(scratch, "existing directory")
  stopifnot(dir.create(existing_directory))
  writeLines("keep me", file.path(existing_directory, "sentinel.txt"))
  directory_hashes <- tree_hashes(existing_directory)
  expect_failure(subprocess(existing_directory), "Destination already exists")
  stopifnot(identical(tree_hashes(existing_directory), directory_hashes))
  existing_file <- file.path(scratch, "existing file")
  writeLines("do not replace", existing_file)
  file_hash <- tools::md5sum(existing_file)
  expect_failure(subprocess(existing_file), "Destination already exists")
  stopifnot(identical(tools::md5sum(existing_file), file_hash))

  missing_parent <- file.path(scratch, "absent parent", "analysis")
  expect_failure(subprocess(missing_parent), "Destination parent must already")
  stopifnot(!file.exists(dirname(missing_parent)))
  expect_failure(subprocess(), "Usage:")
  expect_failure(subprocess(file.path(scratch, "too many"), "arguments"), "Usage:")
  stopifnot(!file.exists(file.path(scratch, "too many")))

  # Links are not ordinary destinations or source files, including dangling links.
  ordinary_link <- file.path(scratch, "linked destination")
  if (isTRUE(suppressWarnings(file.symlink(existing_directory, ordinary_link)))) {
    expect_failure(subprocess(ordinary_link), "Destination already exists")
    stopifnot(identical(tree_hashes(existing_directory), directory_hashes),
              nzchar(Sys.readlink(ordinary_link)))
    broken_link <- file.path(scratch, "broken destination")
    stopifnot(file.symlink(file.path(scratch, "missing link target"), broken_link))
    expect_failure(subprocess(broken_link), "Destination already exists")
    expect_failure(subprocess(paste0(broken_link, "/")), "Destination already exists")
    stopifnot(nzchar(Sys.readlink(broken_link)),
              !file.exists(file.path(scratch, "missing link target")))

    helper <- file.path(fixture, "scripts", helpers[[1L]])
    saved_helper <- paste0(helper, ".saved")
    stopifnot(file.rename(helper, saved_helper), file.symlink(saved_helper, helper))
    rejected <- file.path(scratch, "reject helper link")
    expect_failure(subprocess(rejected), "Frozen helpers must be ordinary regular files")
    stopifnot(!file.exists(rejected))
    unlink(helper)
    stopifnot(file.symlink(file.path(scratch, "missing helper"), helper))
    expect_failure(subprocess(rejected), "Frozen helpers must be ordinary regular files")
    stopifnot(!file.exists(rejected), !file.exists(file.path(scratch, "missing helper")))
    unlink(helper)
    stopifnot(file.rename(saved_helper, helper))

    template_link <- file.path(template, "linked asset")
    stopifnot(file.symlink(existing_file, template_link))
    rejected <- file.path(scratch, "reject asset link")
    expect_failure(subprocess(rejected), "Template entries must not be symbolic links")
    stopifnot(!file.exists(rejected))
    unlink(template_link)
    stopifnot(file.symlink(existing_directory, template_link))
    expect_failure(subprocess(rejected), "Template entries must not be symbolic links")
    stopifnot(!file.exists(rejected),
              identical(tree_hashes(existing_directory), directory_hashes))
    unlink(template_link)
  } else {
    message("Symbolic-link cases skipped: this platform did not permit symlink creation")
  }

  required_asset <- file.path(template, "scripts", "01_fit_base.R")
  moved_asset <- file.path(scratch, "saved required asset.R")
  stopifnot(file.rename(required_asset, moved_asset))
  rejected <- file.path(scratch, "reject missing asset")
  expect_failure(subprocess(rejected), "Template is missing required files")
  stopifnot(!file.exists(rejected), file.rename(moved_asset, required_asset))

  helper <- file.path(fixture, "scripts", helpers[[1L]])
  saved_helper <- file.path(scratch, "saved helper.R")
  stopifnot(file.rename(helper, saved_helper), dir.create(helper))
  rejected <- file.path(scratch, "reject helper directory")
  expect_failure(subprocess(rejected), "Frozen helpers must be ordinary regular files")
  stopifnot(!file.exists(rejected))
  unlink(helper, recursive = TRUE)
  stopifnot(file.rename(saved_helper, helper))

  reserved_file <- file.path(template, "results")
  writeLines("results must be a directory", reserved_file)
  rejected <- file.path(scratch, "reject reserved path")
  expect_failure(subprocess(rejected), "Template conflicts with frozen helpers")
  stopifnot(!file.exists(rejected))
  unlink(reserved_file)

  # Deliberately executable fixtures establish that initialization only copies code.
  marker <- file.path(scratch, "analysis unexpectedly ran")
  trap <- paste0("writeLines('unexpected analysis', ", deparse(marker), "); stop('must not run')")
  code_files <- c(file.path(fixture, "scripts", helpers),
                  list.files(template, pattern = "[.]R$", full.names = TRUE,
                             recursive = TRUE))
  for (path in code_files) write(trap, file = path, append = TRUE)
  destination_no_execution <- file.path(scratch, "copy without execution")
  success <- subprocess(destination_no_execution)
  if (success$status != 0L) stop(paste(success$output, collapse = "\n"))
  assert_scaffold(destination_no_execution)
  stopifnot(!file.exists(marker))
  cat("Project initializer checks: PASS (exact standalone copies, space paths, refusal cases, no execution)\n")
}

run_tests()
