# Locate the distribution and consumer

Read before invoking a deployment helper for a new or changed target. Reuse the established source and consumer for unchanged operations.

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
