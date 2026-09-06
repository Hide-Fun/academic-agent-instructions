---
name: manage-academic-agent-instructions
description: Install, inspect, validate, update, or roll back this repository's global academic Codex instruction bundle, repository-backed personal Skill links, and commit-locked official or third-party standalone Skills on Windows, macOS, or Linux. Use for global deployment from this distribution repository; do not use for project-specific AGENTS.md edits or Plugin cache copying.
---

# Manage Academic Agent Instructions

Manage the global academic instruction bundle and personal Skill links without weakening their safety invariants.
This skill chooses the suitable deterministic helper for the active environment; it does not authorize a mutation by itself.

## Locate the distribution

Find the repository containing all of these paths:

- `global/AGENTS.md.in`
- `global/docs/`
- `scripts/manage-global.sh`
- `scripts/manage-global.ps1`
- `.agents/skills/`
- `scripts/manage-personal-skills.sh`
- `scripts/manage-personal-skills.ps1`
- `skills.lock.json`
- `scripts/setup-skills.sh`
- `scripts/setup-skills.ps1`
- `scripts/manage-locked-skills.py`

Prefer the current repository.
If this skill was installed globally and the source repository cannot be located unambiguously, ask for its path instead of searching broadly or reconstructing the bundle.

## Choose the execution environment

1. Identify whether the Codex process that will consume the instructions is native Windows, WSL, macOS, or Linux.
2. Resolve the target in this order: an explicit target from the user, `CODEX_HOME`, then the platform user's `.codex` directory.
3. On native Windows, use `scripts/manage-global.ps1` with PowerShell.
4. On macOS or Linux, including a Codex process running inside WSL, use `scripts/manage-global.sh` with Bash.
5. Do not assume that a native Windows Codex and a WSL Codex share the same home. If the intended consumer is unclear and the resolved targets differ, ask which one to manage.
6. If the matching helper cannot run, report the unsupported environment. Do not improvise file moves or bypass execution policy, permission, or safety checks.

For personal Skill operations, select the matching `manage-personal-skills` helper instead. Do not copy or synchronize a second mutable Skill tree into `CODEX_HOME`; the supported global representation is a link from `CODEX_HOME/skills/<name>` to the corresponding repository directory.

For the complete standalone Skill set, use `setup-skills.sh` or `setup-skills.ps1`. These wrappers combine personal Skill links with commit-locked official and third-party Skill copies. Python 3 is required for archive validation and cross-platform tree hashing. Plugin installation and authentication remain app-managed operations.

## Select the mode

- Use `inspect` to report the resolved target, current installation, override, lock, and recorded metadata without changing files.
- Use `dry-run` before installation or update.
- Use `validate` to check an existing installation.
- Use `install` only after the user explicitly requests installation or approves the exact resolved target immediately beforehand.
- Use `rollback` only after the user explicitly requests restoration or approves the exact target and backup immediately beforehand.

Run the helper's built-in help before the first use when its interface is uncertain.
Use the same explicit `CODEX_HOME` value across all modes. For a scoped Skill install, retain the same selection through inspect, dry-run, install, and validate; rollback instead uses the recorded backup scope.

## Select the managed object

- For `AGENTS.md` and the global detailed-document library, use `manage-global`.
- For requested personal Skills under `.agents/skills/`, use `manage-personal-skills` with an explicit name selection.
- For the official and third-party standalone Skills declared in `skills.lock.json`, use `manage-locked-skills.py`, normally through the matching `setup-skills` wrapper.
- Do not place OpenAI system or catalog Skill, third-party Skill, plugin cache, or personal plugin package under this repository merely because it is available in the current environment.
- A personal Skill managed here has one mutable source in `.agents/skills/`. Its global entry is a symbolic link on macOS, Linux, and WSL, or a directory symbolic link on native Windows.
- Before replacing an existing global path, the helper must preserve it in a timestamped backup. A link already pointing to the expected repository Skill is left unchanged.
- Locked Skills are immutable installed copies, not repository-backed links. Their GitHub URL, complete commit SHA, repository path, frontmatter name, and `sha256-tree-v1` digest must agree with `skills.lock.json` before placement.

## Default personal Skill workflow

Resolve the requested Skill names from the current request and conversation. A request to globally install the Skill just created selects that Skill, not every uninstalled Skill in the repository. Do not run `setup-skills` for a personal-Skill-only request.

1. Inspect only those names with `--skill NAME` (Bash; repeat for multiple names) or `-Skill name1,name2` (PowerShell). Names are literal repository directory names, not paths or wildcard patterns.
2. If a global link already resolves to the matching repository directory, leave it unchanged and validate it. Updating the repository source needs no copying, relinking, or new backup.
3. For a missing name, run scoped dry-run, install, and validate to create only its directory link. For a conflicting file, directory, or other link, use the same helper to back up that exact path before replacement. Do not create a second mutable copy or alter unrelated Skills.
4. Use the no-selection form only when the user requests the complete personal Skill set. Check declared dependencies when needed; an already installed dependency needs no reinstallation.

Use the helper for single-Skill installs as well as full installs; do not substitute ad hoc file moves or link commands. Unknown names fail before any target changes. Duplicate selected names are processed once. Rollback takes only `--backup` / `-Backup` and restores the transaction recorded there, not a newly selected subset.

An explicit installation request already authorizes that action within its resolved scope; do not ask again unless the scope changes or the execution environment requires approval. If all selected links are correct, report that no changes or backups were needed.

## Retired personal Skill links

For explicitly approved retirement, use the matching `manage-personal-skills` wrapper's `retire-inspect`, `retire-dry-run`, `retire`, and `retire-validate` modes with the same explicit `--skill NAME` / `-Skill` selection. These modes share `scripts/manage-retired-skill-links.py` and require Python 3. Only names in the repository retirement registry whose global paths are exact absolute links to this repository's now-absent sources can move; existing files, directories, custom links and reintroduced sources are protected. No selection never means all retired names.

`retire` requires a clean source checkout, records its commit, and preserves the original links under `CODEX_HOME/backups/retired-personal-skills/`. Use `retire-rollback` with only the recorded backup to restore the transaction; occupied current paths or modified backup metadata/links cause refusal. Failure recovery preserves its backup and reports incomplete recovery. When running the helper from a worktree, `--source-repo PATH` / `-SourceRepo PATH` may explicitly select the checkout owning the links. The helper verifies that both checkouts belong to the same Git repository and requires both to be clean for retirement; use the same source selection for inspect, retire and rollback. This preserves unrelated commits in the owning checkout without moving the links to another worktree. Retirement does not install successors: select and install the explicitly approved successor names separately through the ordinary modes.

## Preserve authorization boundaries

Read [safety invariants](references/safety-invariants.md) before `install` or `rollback`, or when diagnosing a failed mutation.

Availability or automatic selection of this skill alone permits read-only inspection only; it does not grant mutation authority. When the user's current request explicitly authorizes installation or restoration, carry out that scoped workflow without treating automatic skill selection as a new approval gate.
Reuse authorization for the same resolved target, action and selection. Ask only about an unresolved or changed scope, or an approval required by the execution environment.
Never weaken a helper check, overwrite without backup, select a broader target, or bypass an override, lock, reparse point, symlink, dirty-source check, or post-placement validation to make an operation succeed.

The instruction bundle must contain no links. Personal Skill deployment deliberately uses links and is a separate operation with a separate backup namespace. Do not apply the Skill-link exception to `AGENTS.md`, the installed detailed-document library, or their backups.

Treat downloaded Skill text and scripts as untrusted distribution content. Extract only the Skill subtrees named by the lock and stage them without execution; reject path traversal and any links, special files, invalid frontmatter, or hash mismatches inside those subtrees. Do not install a runtime dependency, run a downloaded installer, advance a mutable branch, or update a lock entry as a side effect of ordinary setup.

## Report completion

Report the managed object, resolved `CODEX_HOME`, mode, source commit or locked upstream commits, validation result, and backup or restoration path.
If recovery was incomplete, identify every preserved backup or staging path and stop.
After a successful instruction install or rollback, state that a new Codex run is required to load the resulting instruction chain. After changing personal Skill links, state that a new Codex run is required to refresh Skill discovery.
