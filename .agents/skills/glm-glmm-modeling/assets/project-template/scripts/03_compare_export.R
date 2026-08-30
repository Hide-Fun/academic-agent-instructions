# Step 3 only. Run after explicit OK for the displayed Step 2 model AND EMM choices.
entry <- grep("^--file=", commandArgs(), value = TRUE)
if (length(entry) != 1L || length(commandArgs(trailingOnly = TRUE)))
  stop("Run with Rscript --vanilla /path/to/scripts/03_compare_export.R (no extra arguments)")
entry_path <- sub("^--file=", "", entry)
if (!file.exists(entry_path)) entry_path <- gsub("~+~", " ", entry_path, fixed = TRUE)
script_dir <- dirname(normalizePath(entry_path, mustWork = TRUE))
source(file.path(script_dir, "_shared.R"))
context <- template_load(script_dir)
settings <- context$settings$step3
template_confirmation(settings$model_ok, settings$model_ok_answer, "Final model")
template_confirmation(settings$comparisons_confirmed, settings$comparisons_answer, "Comparisons")
invisible(.glm_glmm_text(settings$approved_revision, "approved_revision"))
output <- template_new_output(context$root, settings$output_dir)
candidate <- template_read_candidate(context$root, settings$candidate)

approval <- glm_glmm_approve(candidate, list(confirmed = TRUE, note = settings$model_ok_answer,
                                            revision = settings$approved_revision))
comparisons <- do.call(glm_glmm_comparisons, settings$comparisons)
confirmation <- glm_glmm_confirm(comparisons, settings$comparisons_answer,
                                  confirmed = TRUE, revision = settings$approved_revision)
glm_glmm_step3(candidate, approval, comparisons, confirmation, output)
