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
Use the same explicit `CODEX_HOME` value across inspect, dry-run, install, validate, and rollback.

## Select the managed object

- For `AGENTS.md` and the global detailed-document library, use `manage-global`.
- For every direct child of `.agents/skills/` containing `SKILL.md`, use `manage-personal-skills`.
- For the official and third-party standalone Skills declared in `skills.lock.json`, use `manage-locked-skills.py`, normally through the matching `setup-skills` wrapper.
- Do not place OpenAI system or catalog Skill, third-party Skill, plugin cache, or personal plugin package under this repository merely because it is available in the current environment.
- A personal Skill managed here has one mutable source in `.agents/skills/`. Its global entry is a symbolic link on macOS, Linux, and WSL, or a directory symbolic link on native Windows.
- Before replacing an existing global path, the helper must preserve it in a timestamped backup. A link already pointing to the expected repository Skill is left unchanged.
- Locked Skills are immutable installed copies, not repository-backed links. Their GitHub URL, complete commit SHA, repository path, frontmatter name, and `sha256-tree-v1` digest must agree with `skills.lock.json` before placement.

## Preserve authorization boundaries

Read [safety invariants](references/safety-invariants.md) before `install` or `rollback`, or when diagnosing a failed mutation.

Automatic skill selection permits read-only inspection only.
It does not grant permission to install, update, replace, restore, delete, push, tag, or change an external repository.
Never weaken a helper check, overwrite without backup, select a broader target, or bypass an override, lock, reparse point, symlink, dirty-source check, or post-placement validation to make an operation succeed.

The instruction bundle must contain no links. Personal Skill deployment deliberately uses links and is a separate operation with a separate backup namespace. Do not apply the Skill-link exception to `AGENTS.md`, the installed detailed-document library, or their backups.

Treat downloaded Skill text and scripts as untrusted distribution content. Extract only the Skill subtrees named by the lock and stage them without execution; reject path traversal and any links, special files, invalid frontmatter, or hash mismatches inside those subtrees. Do not install a runtime dependency, run a downloaded installer, advance a mutable branch, or update a lock entry as a side effect of ordinary setup.

## Report completion

Report the managed object, resolved `CODEX_HOME`, mode, source commit or locked upstream commits, validation result, and backup or restoration path.
If recovery was incomplete, identify every preserved backup or staging path and stop.
After a successful instruction install or rollback, state that a new Codex run is required to load the resulting instruction chain. After changing personal Skill links, state that a new Codex run is required to refresh Skill discovery.
