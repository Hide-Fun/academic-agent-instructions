args <- commandArgs(trailingOnly = TRUE)

usage <- function(status = 0L) {
  stream <- if (status == 0L) stdout() else stderr()
  writeLines(
    c(
      "Usage: Rscript scripts/check-figure-output.R [--all | --staged | FILE ...]",
      "",
      "  --all      Check tracked R, R Markdown, and Quarto files (default).",
      "  --staged   Check staged files only.",
      "  FILE ...   Check the specified files."
    ),
    con = stream
  )
  quit(save = "no", status = status)
}

if (any(args %in% c("-h", "--help"))) {
  usage()
}

mode_flags <- args[args %in% c("--all", "--staged")]
unknown_flags <- args[
  startsWith(args, "-") & !args %in% c("--all", "--staged", "--")
]

if (length(unique(mode_flags)) > 1L || length(unknown_flags) > 0L) {
  usage(2L)
}

explicit_files <- args[!startsWith(args, "-")]
if (length(mode_flags) > 0L && length(explicit_files) > 0L) {
  usage(2L)
}

run_git <- function(arguments) {
  output <- suppressWarnings(system2(
    "git",
    arguments,
    stdout = TRUE,
    stderr = TRUE
  ))
  status <- attr(output, "status")
  if (!is.null(status) && status != 0L) {
    stop(paste(output, collapse = "\n"), call. = FALSE)
  }
  output
}

project_root <- run_git(c("rev-parse", "--show-toplevel"))[[1L]]
setwd(project_root)

mode <- if (length(mode_flags) == 0L) "--all" else mode_flags[[1L]]
files <- if (length(explicit_files) > 0L) {
  explicit_files
} else if (identical(mode, "--staged")) {
  run_git(c("diff", "--cached", "--name-only", "--diff-filter=ACMR", "--"))
} else {
  run_git(c("ls-files", "--"))
}

is_r_source <- function(path) {
  tolower(tools::file_ext(path)) %in% c("r", "rmd", "qmd")
}

is_canonical_script <- function(path) {
  normalized <- gsub("\\\\", "/", path)
  grepl("(^|/)scripts/(figure-output|check-figure-output)\\.R$", normalized)
}

files <- unique(files[is_r_source(files) & file.exists(files)])
files <- files[!vapply(files, is_canonical_script, logical(1))]

forbidden_calls <- c(
  "ggsave",
  "pdf",
  "cairo_pdf",
  "svg",
  "svglite",
  "postscript",
  "xfig",
  "pictex",
  "win.metafile",
  "quartz",
  "dev.copy",
  "dev.copy2eps",
  "dev.copy2pdf",
  "dev.print",
  "Cairo",
  "CairoPDF",
  "CairoSVG"
)

extract_blocks <- function(path) {
  lines <- readLines(path, warn = FALSE)
  extension <- tolower(tools::file_ext(path))

  if (identical(extension, "r")) {
    return(list(list(lines = lines, start_line = 1L)))
  }

  blocks <- list()
  in_r_chunk <- FALSE
  block_lines <- character()
  block_start <- NA_integer_

  for (line_number in seq_along(lines)) {
    line <- lines[[line_number]]

    if (
      !in_r_chunk &&
        grepl("^\\s*```\\{[rR](?:[ ,].*)?\\}\\s*$", line, perl = TRUE)
    ) {
      in_r_chunk <- TRUE
      block_lines <- character()
      block_start <- line_number + 1L
    } else if (in_r_chunk && grepl("^\\s*```\\s*$", line)) {
      blocks[[length(blocks) + 1L]] <- list(
        lines = block_lines,
        start_line = block_start
      )
      in_r_chunk <- FALSE
    } else if (in_r_chunk) {
      block_lines <- c(block_lines, line)
    }
  }

  if (in_r_chunk) {
    blocks[[length(blocks) + 1L]] <- list(
      lines = block_lines,
      start_line = block_start
    )
  }

  blocks
}

inspect_block <- function(path, block) {
  source_text <- paste(block$lines, collapse = "\n")
  if (!nzchar(source_text)) {
    return(character())
  }

  parsed <- tryCatch(
    parse(text = source_text, keep.source = TRUE),
    error = identity
  )

  if (inherits(parsed, "error")) {
    return(sprintf(
      "%s:%d: unable to parse R code: %s",
      path,
      block$start_line,
      conditionMessage(parsed)
    ))
  }

  parse_data <- getParseData(parsed)
  if (is.null(parse_data) || nrow(parse_data) == 0L) {
    return(character())
  }

  calls <- parse_data[
    parse_data$token == "SYMBOL_FUNCTION_CALL" &
      parse_data$text %in% forbidden_calls,
    ,
    drop = FALSE
  ]

  if (nrow(calls) == 0L) {
    return(character())
  }

  sprintf(
    "%s:%d: direct graphics output call '%s()'; use scripts/figure-output.R",
    path,
    calls$line1 + block$start_line - 1L,
    calls$text
  )
}

violations <- unlist(
  lapply(files, function(path) {
    unlist(
      lapply(extract_blocks(path), inspect_block, path = path),
      use.names = FALSE
    )
  }),
  use.names = FALSE
)

if (length(violations) > 0L) {
  writeLines(violations, con = stderr())
  quit(save = "no", status = 1L)
}

message("Figure output check passed (", length(files), " file(s)).")
