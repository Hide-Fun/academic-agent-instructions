---
name: collective-orchestrator
description: 複数の独立作業や長期作業を、再開可能なoperation・証拠・検証状態で調整するときに使う。単独で完結する局所変更には使わない。
---

# Collective Orchestrator

Use this skill to coordinate a **portable workflow plus dynamically instantiated operators**. Any Root Codex instance must be able to resume from repository state without relying on prior conversational context.

Do not organize the system around permanent identities such as Explorer, Critic, Analyst, or Verifier. Describe the work as operations. Instantiate an operator only when an operation is runnable.

Core rule:

> Coordination may emerge. Authority may not.

## 1. Decide whether orchestration is useful

Use this skill when at least one is true:

- multiple workstreams can proceed independently;
- the task contains substantial uncertainty or competing hypotheses;
- independent checking would materially reduce correlated error;
- the work is long enough that intermediate reasoning would pollute the main context;
- a durable audit trail of claims, evidence, failures, and decisions is useful.

For small bounded work, remain single-threaded and apply the same evidence and verification rules without spawning subagents.

## 実行環境と状態

書込み・委譲の前に[workspace selection](references/workspace-selection.md)で許可された対象project/worktreeを確定する。既存の対象と操作の承認を再利用し、実行環境の権限を広げない。

新規計画・実行・再開では[runtime guide](references/runtime-guide.md)の該当節を読む。operationの依存・必要な能力・出力・検証条件を記録し、成果と証拠を次のRootが再開できる状態に残す。独立作業の所有pathを分け、必要な検証を満たせば同じ確認を追加しない。

## 13. Completion criteria

Finish when all are true:

- the accepted goal is addressed;
- required operations are complete, rejected, or explicitly stopped;
- high-impact claims meet their evidence and verification requirements;
- no stalled blocker is being retried without diagnosis;
- required tests or checks have run;
- no elevated action bypassed the active Codex permission path.
