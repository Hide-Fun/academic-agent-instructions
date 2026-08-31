# Resolve ambiguous findings with the user

Read this reference only when `prepare-decision` returns WAITING_FOR_USER or the
matcher identifies uncertain issue identity, scope or remedies. Load the
available `grilling` skill via its actual catalog path; do not hard-code a user's
installation path, auto-install it, or claim to have used it if unavailable.
If it cannot be loaded, report the missing dependency and preserve the pause.
This is a conversation led by Root, not another reviewer or vote. Model settings,
review counts and edit/cycle budgets remain unchanged.

## What needs a decision

Keep three things separate:

1. Original findings: each reviewer's problem, exact quotation and suggested change.
2. Voting issue: whether those findings identify the same concrete defect.
3. Editing policy: the exact span(s) and direction of the change to make if that
   issue is accepted. Agreement about a defect does not imply agreement about a remedy.

The helper requests clarification when a group has distinct quotation strings,
proposed-change strings, finding kinds or criteria, or an explicit `ambiguity`
reason from matching. It does not infer semantic equivalence from words. The
matcher must flag consequential differences not captured in those fields. Never
normalize the original quotations or erase suggestions to avoid this gate.
Different spans may be nested, adjacent or in separate paragraphs; none of these
alone establishes a shared issue. For straightforward unambiguous groups, retain
the normal majority path without an interview.

## Interview and confirmation

Follow grilling's design tree and frontier rounds. Show the expert reader the
actual quotations and the concrete choice, with a recommendation and its reason.
Do not dump internal JSON, generic cautions or the entire review discussion into
the manuscript. For example:

> ❓ **Q1 — Same problem?** Reviewer 1 quotes sentence A and proposes naming the
> result. Reviewer 2 quotes the surrounding paragraph and proposes reordering it.
> Do both identify the same missing contribution, or are these separate defects?
>
> ➡️ Recommended: treat them as one issue if the paragraph's order is only a way
> of repairing the same missing contribution; otherwise split them.

Once that prerequisite is settled, ask which edit direction and spans should be
used, if still undecided. Do not ask a dependent question as though its premise
were already agreed. Ask independent pending questions together, number them,
and offer recommended answers. Facts are the agent's job: inspect the frozen
manuscript/evidence, or dispatch a bounded read-only investigation through the
core when needed. Its findings are not extra review votes. Never ask the user
for facts that can be looked up. Unresolved scientific evidence stays on the
source-verification path, regardless of the user's editorial preference.

Capture answers from the real conversation. If the user settles multiple branches
in one answer, use it rather than re-asking. Present the resulting grouping,
chosen edit direction and exact scope, then obtain explicit confirmation of the
shared understanding before recording it. Recommendations, silence, an agent's
answer or an incomplete response are not confirmation. Existing explicit user
decisions with matching scope can be cited; do not request them again. For a long
interview, keep task-relevant questions and answers in `grilling-notes.md` in the
current round directory so another context can continue the conversation. These
notes are not themselves a confirmed policy.

## Persist and resume

`prepare-decision` freezes `assessment-base.json` and, if needed,
`clarification.json`. Its output includes `request_hash`, `input_hash`, complete
original findings, candidate issues, and `needs_user_decision`. WAITING_FOR_USER
is a nonterminal state inside the current OPEN round. `close` reports that pause;
edit planning, dependent panels, application and the next freeze cannot proceed.
Do not close as INFORMATION_MISSING merely because the user has not answered.
An explicit stop with its real reason remains available.

After the user confirms all pending branches, save a resolution envelope:

```json
{
  "input_hash": "copy the frozen input hash",
  "request_hash": "copy the clarification request hash",
  "confirmation": {
    "confirmed": true,
    "source_ref": "actual conversation/message locator, or a saved response artifact",
    "user_response": "The actual confirming response; never invent this text"
  },
  "resolutions": [{
    "issue_id": "I1",
    "action": "merge",
    "reason": "The user confirmed these as the same missing contribution.",
    "groups": [{
      "issue_id": "I1",
      "members": [["R1", "F1"], ["R2", "F1"]],
      "problem": "The measured contribution is not stated.",
      "edit_targets": ["Exact sentence A.", "Exact sentence B."],
      "edit_instruction": "Name the measured result in A and connect B to it; retain the paragraph order."
    }]
  }]
}
```

This is a schema example, not a usable user approval. Root must record a traceable
actual response confirming the complete policy, including choices settled in
previous interview rounds. The script checks structure, binding and explicit
confirmation; it cannot authenticate the author of a supplied JSON file.

- `merge`: one group, retaining the original issue ID and every original member.
- `split`: two or more groups, partitioning the original members exactly once.
  Assign stable IDs and state a neutral problem and edit policy for each. Support
  is counted separately for each child from its own distinct reviewers; the
  parent's apparent majority is not inherited. Factual and editorial findings
  must be split rather than merged across the evidence/vote boundary.
- `defer`: a reason, no `groups`. The issue stays USER_DEFERRED, is not edited and
  prevents convergence. Deferral does not claim that a factual discrepancy was resolved.

Every confirmed edit target must occur exactly once in the frozen manuscript;
multiple targets for one issue must not overlap. The user may select a minimal
subspan or a broader context span, or multiple disjoint spans. All such scope
changes must be in the confirmed policy; the first reviewer's quotation does not
supply a default for an ambiguous group. Do not combine overlapping patches from
different issues silently.

```sh
python3 -B "$SKILL_DIR/scripts/manuscript_workflow.py" --root "$PROJECT_DIR" \
  confirm --run-id paper --resolution resolution.json
```

The helper saves immutable `user-confirmation.json` and returns READY_FOR_DECISION
with the resolved candidates. Run any required conditional panels on these
settled issues, then `decide` with the frozen original reports/groups and completed
additional/source results. No review restarts, extra ballots or budget increments
are needed. Neither the user choice nor a chosen remedy supplies scientific
verification or a majority. Edit only accepted issues and follow the confirmed
`edit_instruction`; the independent verifier checks its fulfillment.

Carry assessment originals, clarification, confirmation and round/state files
with the core checkpoint when resuming elsewhere. Repeated preparation reads the
same saved context; duplicate confirmation, changed originals and changed frozen
confirmation artifacts are rejected. The final decision records the confirmation
hash, and per-issue policies are retained in history. Unchanged issue context is
history-blocked and its prior policy is shown, so paraphrased remedies, a different
quote order or new model alone do not reopen the question. Relevant quotation or
evidence changes require a new decision under the existing history rules.
