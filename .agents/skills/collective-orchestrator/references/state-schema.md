# Shared State Schema

The `.collective/` directory is an evidence-bearing blackboard, not a transcript dump. It is local runtime state and must remain outside Git history; `init_workspace.py` ensures an effective project-root `.gitignore` rule when initialized in a Git project.

## Files

### `baseline.md`
Accepted goal, success criteria, constraints, and explicit non-goals.

### `metadata.json`
Workspace schema version, creation time, baseline hash, and progress-budget settings.

### `operations.jsonl`
Durable operation specifications. Operations describe transformations, capabilities, evidence requirements, dependencies, verification, and stopping conditions.

### `instances.jsonl`
Disposable execution instances associated with operations.

Suggested fields: `id`, `operation_id`, `agent_profile`, `status`, `started_at`, `finished_at`, `result_ref`.

### `evidence.jsonl`
Inspectible evidence records referenced by claims and operation results.

### `claims.jsonl`
Claims and their verification state. See `evidence-model.md`.

### `attempts.jsonl`
Substantive attempts at blockers.

Suggested fields: `blocker_id`, `operation_id`, `instance_id`, `method`, `result`, `new_evidence`, `timestamp`.

### `diagnoses.jsonl`
Progress diagnoses after stalls.

Suggested fields: `blocker_id`, `decision`, `reason`, `next_operation_ids`, `timestamp`.

Allowed decisions: `continue`, `fork`, `stop`, `ask`.

### `goal-changes.jsonl`
Append-only record of user-requested changes to the accepted goal.

### `events.jsonl`
Concise orchestration events such as operation creation, instance spawn, verification, fork, stop, and synthesis checkpoint.

### `artifacts/`
Durable outputs such as patches, tables, reports, test summaries, and extracted evidence.

## Separation of concerns

- **Operation**: durable specification of work.
- **Instance**: disposable execution attempt.
- **Evidence**: inspectable support.
- **Claim**: proposition whose status can change.
- **Artifact**: durable output.
- **Diagnosis**: explicit control decision after stalled progress.

This separation prevents agent identity from becoming the architecture.
