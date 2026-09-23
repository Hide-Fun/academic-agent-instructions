---
name: manage-academic-agent-instructions
description: この配布物の導入状態を点検し、グローバル指示・個人Skillリンク・commit固定Skillを導入、更新、復元するときに使う。
---

# Manage Academic Agent Instructions

Manage the global academic instruction bundle and personal Skill links without weakening their safety invariants.
This skill chooses the suitable deterministic helper for the active environment; it does not authorize a mutation by itself.

## Locate the target

For a new or changed installation target, read [distribution and environment selection](references/locate-and-environment.md) before invoking a helper. Reuse an established source, consumer and target for the same operation. Personal Skill source editing alone does not require inspecting or changing a global installation.

## 操作を選ぶ

対象と操作が決まったら[配布対象・モード・リンク移行](references/deployment-modes.md)の該当節を使う。既存の正しいリンクは作り直さず、未導入のものだけを選択する。明示的な導入依頼はその対象への操作を含み、工程ごとの再承認を必要としない。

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
