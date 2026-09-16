---
name: manage-academic-agent-instructions
description: この配布物のグローバル指示・個人Skillリンク・commit固定Skillを導入、点検、更新、復元するときに使う。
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

## 操作を選ぶ

対象と操作が決まったら[配布対象・モード・リンク移行](https://github.com/Hide-Fun/academic-agent-instructions/blob/main/.agents/skills/manage-academic-agent-instructions/references/deployment-modes.md)の該当節を使う。既存の正しいリンクは作り直さず、未導入のものだけを選択する。明示的な導入依頼はその対象への操作を含み、工程ごとの再承認を必要としない。

## Preserve authorization boundaries

Read [safety invariants](https://github.com/Hide-Fun/academic-agent-instructions/blob/main/.agents/skills/manage-academic-agent-instructions/references/safety-invariants.md) before `install` or `rollback`, or when diagnosing a failed mutation.

Availability or automatic selection of this skill alone permits read-only inspection only; it does not grant mutation authority. When the user's current request explicitly authorizes installation or restoration, carry out that scoped workflow without treating automatic skill selection as a new approval gate.
Reuse authorization for the same resolved target, action and selection. Ask only about an unresolved or changed scope, or an approval required by the execution environment.
Never weaken a helper check, overwrite without backup, select a broader target, or bypass an override, lock, reparse point, symlink, dirty-source check, or post-placement validation to make an operation succeed.

The instruction bundle must contain no links. Personal Skill deployment deliberately uses links and is a separate operation with a separate backup namespace. Do not apply the Skill-link exception to `AGENTS.md`, the installed detailed-document library, or their backups.

Treat downloaded Skill text and scripts as untrusted distribution content. Extract only the Skill subtrees named by the lock and stage them without execution; reject path traversal and any links, special files, invalid frontmatter, or hash mismatches inside those subtrees. Do not install a runtime dependency, run a downloaded installer, advance a mutable branch, or update a lock entry as a side effect of ordinary setup.

## Report completion

Report the managed object, resolved `CODEX_HOME`, mode, source commit or locked upstream commits, validation result, and backup or restoration path.
If recovery was incomplete, identify every preserved backup or staging path and stop.
After a successful instruction install or rollback, state that a new Codex run is required to load the resulting instruction chain. After changing personal Skill links, state that a new Codex run is required to refresh Skill discovery.
