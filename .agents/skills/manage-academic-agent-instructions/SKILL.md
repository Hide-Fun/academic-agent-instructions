---
name: manage-academic-agent-instructions
description: Install, inspect, validate, update, or roll back this repository's global academic Codex instruction bundle on Windows, macOS, or Linux. Use for global deployment from this distribution repository; do not use for project-specific AGENTS.md edits.
---

# Manage Academic Agent Instructions

Manage the global academic instruction bundle without weakening its safety invariants.
This skill chooses the suitable deterministic helper for the active environment; it does not authorize a mutation by itself.

## Locate the distribution

Find the repository containing all of these paths:

- `global/AGENTS.md.in`
- `global/docs/`
- `scripts/manage-global.sh`
- `scripts/manage-global.ps1`

Prefer the current repository.
If this skill was installed globally and the source repository cannot be located unambiguously, ask for its path instead of searching broadly or reconstructing the bundle.

## Choose the execution environment

1. Identify whether the Codex process that will consume the instructions is native Windows, WSL, macOS, or Linux.
2. Resolve the target in this order: an explicit target from the user, `CODEX_HOME`, then the platform user's `.codex` directory.
3. On native Windows, use `scripts/manage-global.ps1` with PowerShell.
4. On macOS or Linux, including a Codex process running inside WSL, use `scripts/manage-global.sh` with Bash.
5. Do not assume that a native Windows Codex and a WSL Codex share the same home. If the intended consumer is unclear and the resolved targets differ, ask which one to manage.
6. If the matching helper cannot run, report the unsupported environment. Do not improvise file moves or bypass execution policy, permission, or safety checks.

## Select the mode

- Use `inspect` to report the resolved target, current installation, override, lock, and recorded metadata without changing files.
- Use `dry-run` before installation or update.
- Use `validate` to check an existing installation.
- Use `install` only after the user explicitly requests installation or approves the exact resolved target immediately beforehand.
- Use `rollback` only after the user explicitly requests restoration or approves the exact target and backup immediately beforehand.

Run the helper's built-in help before the first use when its interface is uncertain.
Use the same explicit `CODEX_HOME` value across inspect, dry-run, install, validate, and rollback.

## Preserve authorization boundaries

Read [safety invariants](references/safety-invariants.md) before `install` or `rollback`, or when diagnosing a failed mutation.

Automatic skill selection permits read-only inspection only.
It does not grant permission to install, update, replace, restore, delete, push, tag, or change an external repository.
Never weaken a helper check, overwrite without backup, select a broader target, or bypass an override, lock, reparse point, symlink, dirty-source check, or post-placement validation to make an operation succeed.

## Report completion

Report the resolved `CODEX_HOME`, mode, source commit, validation result, and backup or restoration path.
If recovery was incomplete, identify every preserved backup or staging path and stop.
After a successful install or rollback, state that a new Codex run is required to load the resulting instruction chain.
