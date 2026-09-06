# Step 2 only. Ask about diagnostics/changes after showing the previous result.
# Repeated revisions: select the previous candidate and choose a NEW output_dir.
entry <- grep("^--file=", commandArgs(), value = TRUE)
if (length(entry) != 1L || length(commandArgs(trailingOnly = TRUE)))
  stop("Run with Rscript --vanilla /path/to/scripts/02_update_model.R (no extra arguments)")
entry_path <- sub("^--file=", "", entry)
if (!file.exists(entry_path)) entry_path <- gsub("~+~", " ", entry_path, fixed = TRUE)
script_dir <- dirname(normalizePath(entry_path, mustWork = TRUE))
source(file.path(script_dir, "_shared.R"))
context <- template_load(script_dir)
settings <- context$settings$step2
template_confirmation(settings$confirmed, settings$user_answer, "Step 2")
invisible(.glm_glmm_text(settings$reviewed_revision, "reviewed_revision"))
output <- template_new_output(context$root, settings$output_dir)
previous <- template_read_candidate(context$root, settings$previous_candidate)

# Preserve the exact prepared observations; do not reread a possibly changed CSV.
data <- previous$data
spec <- do.call(glm_glmm_spec, settings$model)
confirmation <- glm_glmm_confirm(list(spec = spec, data = data), settings$user_answer,
                                  confirmed = TRUE, revision = settings$reviewed_revision)
candidate <- glm_glmm_step2(previous, spec, confirmation, data = data,
                            seed = settings$seed, n_sim = settings$n_sim, display = TRUE, plot = FALSE,
                            refit_reason = settings$refit_reason)
template_save_review(candidate, output, context$settings_file)
