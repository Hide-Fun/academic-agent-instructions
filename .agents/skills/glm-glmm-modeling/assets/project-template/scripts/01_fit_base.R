# Step 1 only. First agree on the data/design and complete 00_settings.R.
entry <- grep("^--file=", commandArgs(), value = TRUE)
if (length(entry) != 1L || length(commandArgs(trailingOnly = TRUE)))
  stop("Run with Rscript --vanilla /path/to/scripts/01_fit_base.R (no extra arguments)")
entry_path <- sub("^--file=", "", entry)
if (!file.exists(entry_path)) entry_path <- gsub("~+~", " ", entry_path, fixed = TRUE)
script_dir <- dirname(normalizePath(entry_path, mustWork = TRUE))
source(file.path(script_dir, "_shared.R"))
context <- template_load(script_dir)
settings <- context$settings$step1
template_confirmation(settings$confirmed, settings$user_answer, "Step 1")
invisible(.glm_glmm_text(context$settings$analysis$preparation_answer, "preparation agreement"))
output <- template_new_output(context$root, settings$output_dir)

raw_data <- utils::read.csv(template_path(context$root, context$settings$analysis$input_csv),
                            stringsAsFactors = FALSE, check.names = FALSE)
data <- context$settings$prepare_data(raw_data)
spec <- do.call(glm_glmm_spec, settings$model)
confirmation <- glm_glmm_confirm(list(spec = spec, data = data), settings$user_answer, confirmed = TRUE)
candidate <- glm_glmm_step1(data, spec, confirmation, seed = settings$seed, n_sim = settings$n_sim,
                            display = TRUE, plot = FALSE)
template_save_review(candidate, output, context$settings_file)
