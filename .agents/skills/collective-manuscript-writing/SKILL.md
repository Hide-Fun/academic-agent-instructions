---
name: collective-manuscript-writing
description: Write and iteratively revise academic manuscripts using independent literature surveys, majority-gated editorial review, expert-facing prose assessment, grilling-assisted user decisions for ambiguous findings, and durable decision history. Use for manuscript-scale drafting or revision with subagents, not isolated proofreading or literature search alone.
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
Read [references/contracts.md](references/contracts.md) for CLI commands and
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

## Workflow

1. Fix the authorized research question, expert audience, source materials and
   writing scope. Prepare a UTF-8 text/Markdown manuscript view and an evidence
   ID index. Use document-specific tooling separately for DOCX/PDF extraction or
   final formatting; do not feed binary documents into this helper.
2. For a new draft, freeze preparation round 0 and plan `preparation`. Interpret
   supplied results and run the frozen manifest's configured number of independent
   surveys of the same question (default: three).
   Integrate sources by publication identity, preserving coverage gaps and
   access status. Then design the story and draft. Finish preparation and use
   its resulting manuscript to freeze review round 1. For an existing draft,
   start directly at round 1.
3. Plan `review` using the frozen manifest counts: independent whole-manuscript
   assessments (default: three), prose-flow assessments (default: one), then
   matching of their original findings. Empty findings are
   valid. Group related findings without rewriting their individual quotations or
   proposed changes. Preserve stable issue IDs across rounds even when suggestions
   are paraphrased or reversed. Shared subject matter is not sufficient agreement.
4. Compare meaning before running `prepare-decision`: different quotations,
   proposed wording or criteria are comparison signals. Record each original
   finding's relation to the common problem, remedy compatibility, and the minimal
   edit policy in `comparison` (see [contracts](references/contracts.md)). Missing
   comparison returns MATCHING_INCOMPLETE: append it without rewriting originals
   or restarting reviews. Equivalent findings with compatible remedies follow
   the normal majority path. Uncertain identity, claim strength, scope or remedy,
   mixed factual/editorial kinds, and explicit ambiguity require WAITING_FOR_USER.
   Read [references/grilling.md](references/grilling.md) for those unresolved
   choices and record the actual response with `confirm`. A matching judgment is
   not user consent or another vote. Resume the same round without an edit attempt.
5. The style operation has no privileged vote. For genuinely new style-only
   candidates, plan one `additional` panel. Supply only neutral issue IDs,
   problem statements, targets and the fixed manuscript, not proposer reasoning
   or prior votes. Do not re-panel a rejected main-review finding. If a factual
   discrepancy is found, plan `facts` to inspect sources; agreement never makes
   a scientific claim true. Return uncertainty as unresolved.
6. Root assembles original results and matching into an assessment bundle.
   `decide` validates the complete electorate, original finding membership,
   version identity and history before counting a strict majority. It persists
   the decision once. It does not promote collective scientific claims to
   VERIFIED; source verification must satisfy that separate evidence contract.
7. If settled edits were accepted, plan `edit`. Its high-effort operator produces
   only old/new patches for accepted edit targets, following the recorded user or matching policy.
   `apply` checks exact scope and overlap and creates a new artifact. Plan `verify` with a fresh operator to
   check resolution and regressions, including unwanted caveat additions.
   Do not let this verification reopen the whole manuscript review.
8. `close` records the outcome. If CONTINUE, freeze the verified edited artifact
   as a new round and evaluate the entire draft again. Change manifest settings
   only at this boundary. Reuse source work unless relevant claims or evidence
   changed. Preserve a rejected issue unless its target or relevant evidence
   changed; a new model or majority alone is not new evidence.

CONVERGED means all required work completed with no new accepted changes.
STALLED, LIMIT_REACHED and INFORMATION_MISSING are incomplete outcomes, not
success. MATCHING_INCOMPLETE means a missing semantic assessment, not a user decision.
WAITING_FOR_USER is a resumable pause, never convergence or missing
scientific evidence. A user deferral remains visible as USER_DEFERRED and prevents
convergence. A required unavailable source or failed operation must not disappear
from the electorate. Use a concrete stop reason and the core diagnosis protocol;
never create a new run ID just to reset a budget or retry a rejected proposal.

## Verification and handoff

Run `python3 -B -m unittest discover -s <skill-dir>/tests -v` after changing these
helpers. Before handoff, export and validate the core checkpoint and ensure the
referenced manuscript artifacts and `state.json` accompany it. Report the final
manuscript, important decisions and actual stopping state, not internal process
commentary as additional manuscript prose.
