# Manuscript rounds

Read before freezing or planning a drafting/review round. These state transitions and consent gates also govern resumed rounds. Script paths are relative to the skill root.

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
   edit policy in `comparison` (see [contracts](contracts.md)). Missing
   comparison returns MATCHING_INCOMPLETE: append it without rewriting originals
   or restarting reviews. Equivalent findings with compatible remedies follow
   the normal majority path. Uncertain identity, claim strength, scope or remedy,
   mixed factual/editorial kinds, and explicit ambiguity require WAITING_FOR_USER.
   Read [references/grilling.md](grilling.md) for those unresolved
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
