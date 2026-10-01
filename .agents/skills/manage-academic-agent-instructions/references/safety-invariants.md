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
- An explicit request for the same resolved target, action and selection satisfies this requirement; do not request a second conversational approval solely because execution is about to begin. A changed or unresolved target and actual environment approvals remain separate.
- Permission for one target or action does not authorize another.
- Never bypass hooks, execution policy, sandbox policy, permissions, validation, or rollback safeguards.

## Personal Skill links

- Treat `.agents/skills/*/SKILL.md` as the managed personal Skill set. Do not infer personal ownership from arbitrary entries already present in `CODEX_HOME/skills`.
- Select only the requested names by default (`--skill` / `-Skill`). Omission selects the complete set and is appropriate only for a full-set request. Inspect, dry-run, install, and validate must use the same selection; rollback must use the recorded backup transaction without a new selection.
- Keep a link that already resolves to its repository source unchanged. Source edits are visible through that link; do not copy, relink, or create a backup for a no-op. Missing names need only a link, not a copied Skill tree.
- Require each managed Skill directory and its contents to be real repository objects, not symbolic links, junctions, or other reparse points.
- The global representation is intentionally a directory link from `CODEX_HOME/skills/<name>` to the matching repository directory. This exception does not apply to the installed instruction bundle.
- Before replacing any existing global Skill path, move that exact path into a unique timestamped backup under `CODEX_HOME/backups/personal-skills/`.
- Record the managed, replaced, newly created, and successfully linked names. If placement fails, restore the displaced paths and preserve the backup for inspection.
- Rollback may remove only links that still resolve to the expected repository Skill. Stop if a target has changed since installation.
- Do not modify or delete an older source tree merely because a global link previously targeted it. Moving ownership from another repository is a separate change to that repository.

Retirement is a separate explicit operation. `retire-*` modes accept only selected names from the versioned retirement registry, require the source name to be absent, and move only exact absolute links to that repository source. Real paths, other links, and reintroduced sources are protected. The transaction records original link destinations and source commit under `backups/retired-personal-skills`; rollback requires unchanged saved links and absent destination paths. A lock prevents overlapping retirement/rollback operations, and failure recovery must never overwrite a newly occupied path. Successor installation remains a separate scoped operation.

## Commit-locked standalone Skills

- Prefer an available same-name system Skill and do not reinstall its standalone duplicate. Report existing duplicates in inspect/dry-run and refuse ordinary install until explicitly retired. A missing system version keeps the commit-locked fallback available.
- Use the common Python manager's retire-inspect/retire-dry-run/retire with one explicit --skill. Require an unchanged locked tree, available same-name system Skill, clean source, real path components and operation lock. Move only that standalone tree into backups/retired-locked-skills. Never mutate system/plugin cache. retire-rollback restores only an unchanged backup to an absent target.

- Treat `skills.lock.json` as the complete allowlist for copied official and third-party standalone Skills. A branch name, mutable tag alone, or URL without a full commit SHA is insufficient.
- Fetch only the GitHub repository and commit declared in the lock. Stage every source on the target filesystem and do not execute any downloaded file during setup.
- Extract only subtrees explicitly named by the lock. Reject archive path traversal globally and reject symbolic links, hard links, device files, other special files, invalid Skill paths, unexpected frontmatter names, and tree-hash mismatches within selected subtrees.
- Complete staging and validation for every locked Skill before moving an existing target. Back up each conflicting target under `CODEX_HOME/backups/locked-skills/` and record its prior-existence state.
- If placement or post-placement validation fails, restore every displaced target in the same operation. Report and preserve the backup if recovery is incomplete.
- Rollback may remove a current locked Skill only while its tree hash still equals the recorded installed hash. Stop if the user or another process changed it.
- Installing a Skill file does not authorize installing its CLI, dependencies, credentials, or Plugin. Do not run `curl | sh`, a package-manager global install, or a downloaded helper unless separately requested and reviewed.
- Plugin-provided and Codex system Skills remain app-managed. Validate their availability when relevant; never copy them from a cache into the standalone Skill directory.
