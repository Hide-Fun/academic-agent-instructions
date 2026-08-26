# Safety invariants

Read this document before a global installation or rollback, or when diagnosing a failed mutation.

## Shared requirements

- Treat the resolved `CODEX_HOME`, source repository, action, and selected backup as explicit targets.
- Require a clean source Git worktree for install or update so metadata identifies the exact distributed content.
- Refuse `AGENTS.override.md`, because it would mask the installed global `AGENTS.md`.
- Refuse a filesystem root, user profile itself, operating-system top-level directory, any path that contains or lies inside the source repository, symbolic link, junction, or other reparse point as a target.
- Stage and validate a complete bundle before moving the previous installation.
- Keep staging on the target filesystem for replacement operations.
- Back up the existing `AGENTS.md` and `academic-agent-instructions` library to a unique timestamped path before replacement.
- Use literal paths and resolved absolute paths. Do not allow wildcard expansion or ambiguous `.` and `..` components to select mutation targets.
- Preserve UTF-8 text and replace every `{{GLOBAL_DOCS_ROOT}}` with the resolved absolute docs path.
- Record the source commit, source repository, installation time, resolved target, backup path, and which prior objects existed.
- Validate after placement. Restore the prior objects in the same operation if validation or placement fails.
- Do not conceal partial recovery, leftover staging data, or a locked file.

## Bundle validation

- The installed global `AGENTS.md` must be no larger than 8 KiB.
- No unresolved placeholder or project-relative `docs/instruction/` reference may remain.
- Every generated absolute Markdown reference must resolve inside the installed global docs library.
- The global bundle must not contain R-, Quarto-, Air-, tidyverse-, ggplot2-, or research-R-template-specific rules.
- The installed bundle must contain no symbolic links or Windows reparse points.

For an installed bundle, also validate that installation metadata has one non-empty value for every required key, identifies the same resolved `CODEX_HOME`, names a direct child of the managed backup directory, and agrees with the backed-up objects that actually exist.

## Authorization

- `inspect`, `dry-run`, and `validate` are read-only.
- `install` and `rollback` require the user's explicit request or immediate approval after the exact target is shown.
- Permission for one target or action does not authorize another.
- Never bypass hooks, execution policy, sandbox policy, permissions, validation, or rollback safeguards.
