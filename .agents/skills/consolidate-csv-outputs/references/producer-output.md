# Change future producer output


Use this section only when producer changes are part of the request.

1. Locate output filenames, directories, and writer calls such as `to_csv`, `write.csv`, `write_csv`, `fwrite`, `csv.writer`, or `readr::write_*`.
2. Keep the patch close to the existing style. Derive metadata from loop variables or configuration already used by the producer. Add metadata as each result is created, collect results, and concatenate or bind once per coherent group.
3. Retain legacy CSVs when downstream code depends on them, unless their removal is explicitly requested. Do not expand the task to unrelated consumers or broad refactors.
4. Snapshot original outputs before a regeneration that could replace them, using the project's approved temporary area outside version control. Regenerate only the requested outputs or the minimum outputs needed to validate the producer change, within authorized resource limits.
5. Apply the same value verification described in [the skill](../SKILL.md#completion). If regenerated values differ because inputs, randomness, or analysis settings changed, report the discrepancy; do not claim preservation or alter results to force a match.
