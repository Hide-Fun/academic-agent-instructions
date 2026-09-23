---
name: collective-manuscript-writing
description: 独立した文献調査と複数agentの編集評価を使い、原稿全体を執筆・反復改訂するときに使う。単なる校正や文献検索は対象外。
---

# Collective Manuscript Writing

Coordinate bounded operations on top of `collective-orchestrator`. The durable
units are inputs, operations, evidence, issues and manuscript versions, not fixed
agent personas. Do not run an autonomous review loop merely because this skill
is available; follow the user's writing or revision scope.

Read [references/writing-policy.md](references/writing-policy.md) before drafting
or evaluating. Its three criteria are story weighting, claim–evidence alignment,
and reader progression/pacing. Assume an expert reader. The initial draft must
contain **zero self-evident explanations, boilerplate hedges, or anticipatory
disclaimers**. Examine limitations but express the correct claim scope instead
of adding prose that advertises caution.

## Dependencies and state

Read `collective-orchestrator` and follow its operation, evidence and safety
contracts. Its installed directory is resolved as a sibling of this skill's
physical directory; use `--orchestrator <skill-directory>` when installed
elsewhere. If unavailable, report the missing dependency rather than imitating
its scheduler or bypassing its checks.

Python 3.10+ and the standard library are sufficient. The manifest is **JSON**;
YAML is not accepted. Start with [assets/manifest.example.json](assets/manifest.example.json).
Read [references/contracts.md](references/contracts.md) when issuing CLI commands or constructing
payloads. Read [references/architecture.md](references/architecture.md) when
planning the operation graph.

The helper stores immutable round inputs, original reports, decisions, patches
and verification in `.collective/artifacts/accepted/manuscript/<run-id>/`.
`state.json` stores the portable history. Track these curated artifacts together
with the collective workflow/checkpoint when the task authorizes a Git handoff;
never rely on runtime `event` records for recovery. Do not store full copyrighted
papers or credentials in these artifacts. This skill does not edit original
manuscript files or perform publication, submission, messaging, or global setup.

## Defaults and delegation

- Model: `gpt-5.6-sol`; reasoning: `medium` except initial drafting and accepted
  editing, which use `high`.
- Independent literature surveys: 3; full manuscript assessments: 3; prose-flow
  assessment: 1; an additional style-only candidate panel, when needed: 3.
- Interpretation, story design, issue matching, source verification, editing,
  and edit verification: one bounded operation each.
- The frozen manifest overrides models, efforts, survey/assessment counts, parallel limit and
  cycle/edit-attempt budgets. Single canonical transformations remain serialized.
  Defaults are three review cycles and two edit attempts per cycle, as ceilings,
  not targets. Stop earlier on convergence.

Use `scripts/manuscript_workflow.py contract`, **not the core compiler alone**,
to obtain the effective model, effort, frozen writing policy and input contract.
The core compiler does not forward manuscript-specific settings. Medium Sol
operations can use `collective_readonly` / `collective_workspace`. The fixed
medium profiles cannot run high: use a supported `default` operator with explicit
model/effort and a fresh-context fork, or stop if the host cannot honor them.
Before claiming, run `contract` with `--actual-model`, `--actual-effort`, and
`--actual-profile` matching the actual planned tool arguments. The helper checks
consistency; it cannot inspect or grant provider capabilities. Never downgrade
silently. Preserve the running Root's model configuration.

Use the core `validate_plan`, `select_runnable`, lease claim/heartbeat/finish and
checkpoint tools normally. Every replica receives a separate operation ID and
fresh context. Claim before spawning. Keep outputs isolated and do not expose
other assessments or history to blind reviewers. This is a context contract,
not filesystem isolation. Limit parallelism to the lesser of the manifest
ceiling and available subagent slots; the four assessment operations need not
run simultaneously.

## Choose the round

Read [round workflow](references/round-workflow.md) before freezing inputs or planning a new or resumed round. New manuscripts begin with preparation round 0; existing drafts start at review round 1. Follow only the applicable operations and frozen budgets.

Continue accepted edits through apply, independent verification and close. Semantic ambiguity requires a recorded user decision; missing matching analysis requires completing that analysis. Neither is convergence. Only CONVERGED is success; report other stopping states and preserve the resumable artifacts. A new run ID must not reset a budget or revive a rejected proposal.

## Verification and handoff

Run `python3 -B -m unittest discover -s <skill-dir>/tests -v` after changing these
helpers. Before handoff, export and validate the core checkpoint and ensure the
referenced manuscript artifacts and `state.json` accompany it. Report the final
manuscript, important decisions and actual stopping state, not internal process
commentary as additional manuscript prose.
