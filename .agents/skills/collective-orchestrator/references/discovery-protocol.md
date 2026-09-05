# Discovery and proposal protocol

An operator can notice something Root did not put in the original plan. The board makes that finding usable by another operator without sharing a whole conversation. Root evaluates proposed work against the accepted goal; it does not have to originate every question.

```text
accepted baseline ────────────────► each operation's bounded contract
                                      │
                 independent work ────┤
                                      ▼
                           signal + evidence references
                                      │ selective reading
                                      ▼
                           proposed operation + cost
                                      │ Root decision
                    ┌─────────┬───────┴────────┬─────────┐
                  accept     merge            defer    reject
                    │      existing work       │         │
                    ▼                          └── recorded
             validated operation
                    │ dependencies satisfied + lease
                    ▼
              fresh operator ─────────► further evidence or discoveries
```

This is a bounded, event-driven workflow executed by Codex, not a background scheduler. Scripts persist and validate records; they do not infer scientific relevance, decide resource affordability, grant capabilities, or launch agents.

## Record contracts

Signals and proposals are immutable. An identical record with the same kind and ID is an idempotent retry; different content under that ID is rejected. Use a new ID for a correction, explaining the relationship in the summary or contribution. IDs should distinguish producers, for example `S-O001-01` and `P-O002-01`.

| Record | Required content |
| --- | --- |
| Signal | `id`, `kind`, `summary`, `producer_operation_id`, `baseline_sha256`, `evidence_ids`, `related_operation_ids` |
| Proposal | `id`, `producer_operation_id`, `baseline_sha256`, `signal_ids`, `goal_contribution`, `estimated_cost`, full `operation` |

Both accept an optional `producer_instance_id`, which must refer to an instance of the producer operation. Evidence and operation references must already exist. A proposal may combine signals from different producers; it is not restricted to findings made by its author. Its dependencies must refer to existing operations, not other unadopted proposals.

Signal kinds are `observation`, `question`, `contradiction`, and `help_needed`. Observations and contradictions require at least one evidence ID. A question or request for help may have none. Evidence IDs preserve provenance but do not prove the interpretation; use the existing claim/verification protocol for conclusions.

New records use the current baseline hash supplied by the compiled contract or board listing. Adoption and merge reject a proposal whose baseline has changed. Historical findings remain available and can support a new proposal after reassessment. Unrelated workflow revisions do not invalidate the baseline hash.

Only the declared record fields and operation contract fields are accepted. Put raw outputs in temporary artifacts and publish concise, shareable summaries and evidence references. The schema is not a secret detector: do not include credentials, private logs, or local absolute paths in portable text.

## Example: a missing reproducibility check

Suppose operation `O001` inspected a data importer and recorded evidence `E001`. It found that input order might change the output. The baseline hash below is a placeholder: replace it with the actual `baseline_sha256` from `list` or the operation contract. Save files inside the selected workspace's `.collective/artifacts/temporary/`.

`signal.json`:

```json
{
  "id": "S-O001-01",
  "kind": "question",
  "summary": "Does changing input row order alter the import result? E001 identifies the relevant sorting path.",
  "producer_operation_id": "O001",
  "baseline_sha256": "<current baseline_sha256>",
  "evidence_ids": ["E001"],
  "related_operation_ids": ["O001"]
}
```

A different operator can turn this into `proposal.json` (use its actual producer ID):

```json
{
  "id": "P-O002-01",
  "producer_operation_id": "O002",
  "baseline_sha256": "<current baseline_sha256>",
  "signal_ids": ["S-O001-01"],
  "goal_contribution": "Check the accepted reproducibility criterion before integrating the importer.",
  "estimated_cost": "One operator, one small fixture, at most two test variants; no downloads.",
  "operation": {
    "id": "O003",
    "objective": "Compare importer results for two row orders of the same fixture.",
    "capabilities": ["workspace.read", "workspace.write", "shell.execute"],
    "evidence_requirements": [
      {"kind": "test_result", "minimum": 1, "criterion": "Record exact inputs, command, and output comparison."}
    ],
    "verification": {"required": true, "mode": "deterministic", "criterion": "Repeat the comparison with the recorded fixture."},
    "dependencies": ["O001"],
    "parallel_safe": true,
    "execution_class": "workspace_write",
    "stop_conditions": ["The fixture requires production data or exceeds the authorized resources."],
    "output_contract": "Return the comparison, evidence IDs, and any remaining uncertainty."
  }
}
```

Publish and inspect:

```bash
python3 <skill-dir>/scripts/discovery_board.py --root . publish --file .collective/artifacts/temporary/signal.json
python3 <skill-dir>/scripts/discovery_board.py --root . propose --file .collective/artifacts/temporary/proposal.json
python3 <skill-dir>/scripts/discovery_board.py --root . list --related-operation O001 --limit 20
```

`publish` and `propose` also accept a JSON object on stdin. `list` supports `--kind signal|proposal|observation|question|contradiction|help_needed`, `--related-operation`, `--limit`, and `--offset`. Each result array is independently limited; totals and `next_offset` prevent mistaking a partial page for the whole board. Paging is a fresh read, not a stable historical snapshot.

After checking relevance, duplication, capabilities, and cost, Root accepts with the listing's actual revision:

```bash
python3 <skill-dir>/scripts/discovery_board.py --root . resolve --proposal-id P-O002-01 --decision accept --expected-revision 2 --reason "This small comparison is required by the accepted reproducibility goal and fits the remaining budget."
python3 <skill-dir>/scripts/validate_plan.py --root .
python3 <skill-dir>/scripts/select_runnable.py --root .
```

`O003` is now part of the plan but remains unrunnable until `O001` is `DONE`. Claim and compile it normally. To share the question intentionally, compile with `--id O003 --signal-id S-O001-01`. Without that flag the contract shares no board signals.

## Decisions, limits, and recovery

| Decision | Effect |
| --- | --- |
| `accept` | Add the proposed operation and resolution in one atomic workflow replacement. |
| `merge` | Record that an existing operation covers the proposal; requires `--operation-id`. Does not change that operation's contract or status. |
| `defer` | Keep the proposal open with a reason; it may later be resolved. |
| `reject` | Close the proposal without adding work. |

Accept, merge, and reject are terminal. An exact retry of the latest decision is a no-op even when the supplied revision is old. A conflicting terminal decision is rejected. Other stale revisions require a fresh read and reassessment. Merge means Root checked that the target actually covers the work; the helper checks references, not semantic equivalence.

`discovery_policy` defaults to `max_open_proposals: 16` and `max_adopted_operations: 8`. The first includes pending and deferred proposals; the second counts cumulative accepts, including completed operations. Merges add no operations and do not consume that count. These defaults also apply to older v3 workflows that omit the field. Counts bound queue growth; Root must still assess time, compute, and monetary costs. Change limits only under an established resource allowance and increment the workflow revision.

All discovery commands serialize through a SQLite transaction. A resolution changes only the portable workflow file, atomically adding its operation and decision together; runtime operation state is synchronized by the ordinary execution commands. Direct manual workflow editors do not participate in that transaction: pause them during automated decisions, and increment the revision for every plan change. An adopted operation can subsequently be revised through the normal plan-editing process; the resolution retains the original proposal digest as provenance.

Before handoff run `export_checkpoint.py`, then `validate_workspace.py`. Export serializes with discovery writes. Signals and proposals are deterministic optional checkpoint arrays; decisions remain in `workflow.json`. A fresh runtime restores references and decisions without replaying an acceptance or a live lease. Existing v3 workflows/checkpoints without discovery data remain supported; use this updated skill wherever discovery-enabled state is resumed. Keep the matching workflow/checkpoint pair together and do not copy SQLite files as portable state.

For follow-up validation, run the skill's test suite from the branch containing this update:

```bash
python3 -m unittest discover -s .agents/skills/collective-orchestrator/tests -p 'test_*.py' -v
```

Behavioral testing still requires a new Codex run that loads this branch's `SKILL.md`. A global skill link pointing at another checkout will continue to load that checkout's version.
