# Operation Model

## Principle

The system schedules transformations, not personalities.

An operation describes **what must happen to information or artifacts**, the minimum capabilities required, the evidence needed to judge success, and the conditions that terminate the attempt.

## Operation schema

Each entry in the `operations` array of `.collective/workflow.json` is one object. Runtime status is deliberately absent from the tracked operation specification. It lives in the local SQLite runtime and is exported to `checkpoint.json` only at an explicit checkpoint.

Increment `workflow_revision` whenever the baseline, operation definitions, or dependency graph changes, then export a new checkpoint before handoff.

Required fields:

```json
{
  "id": "O001",
  "objective": "Map the code paths that can mutate authentication state.",
  "capabilities": ["workspace.read", "shell.readonly"],
  "evidence_requirements": [
    {
      "kind": "source_reference",
      "minimum": 2,
      "criterion": "Cite exact files and symbols supporting each path."
    }
  ],
  "verification": {
    "required": false,
    "mode": "none",
    "criterion": ""
  },
  "dependencies": [],
  "parallel_safe": true,
  "execution_class": "epistemic",
  "stop_conditions": [
    "The authorized workspace contains no relevant implementation."
  ],
  "output_contract": "Return paths, symbols, observations, unresolved gaps, and evidence IDs."
}
```

## Status values

- `PENDING`
- `RUNNING`
- `INTERRUPTED`
- `BLOCKED`
- `DONE`
- `STOPPED`
- `REJECTED`

`RUNNING` always requires a live lease. Checkpoint export normalizes `RUNNING` to `INTERRUPTED` and never exports leases or heartbeats. Therefore a Root restored elsewhere cannot mistake abandoned work for a live operator.

## Capability vocabulary

Use the smallest useful set. Recommended core vocabulary:

- `workspace.read`
- `workspace.write`
- `shell.readonly`
- `shell.execute`
- `web.read`
- `external.write`
- `credential.use`

Capabilities describe requirements. They do not grant authority.

Unknown domain-specific capabilities may be added when the project defines them explicitly.

## Execution classes

### `epistemic`

The operation gathers, transforms, challenges, or verifies information without intentionally changing project or external state.

It must not require `workspace.write`, `external.write`, or `credential.use`.

### `workspace_write`

The operation intentionally changes artifacts inside the authorized workspace.

It may require `workspace.write` and normal sandboxed execution.

### `elevated`

The operation can affect systems outside the workspace or uses sensitive authority, such as external writes, sends, deploys, destructive actions, or credentialed operations.

The operation record does not authorize the action. Runtime policy and approval remain authoritative.

## Verification modes

- `none` — no separate verification is required;
- `fresh_context` — a separate operator instance checks the result without inheriting the producer's reasoning path;
- `deterministic` — tests, scripts, calculations, or another deterministic procedure are sufficient;
- `mixed` — both independent operator review and deterministic checks are required.

## Dynamic decomposition

Do not pre-create a fixed role roster.

Create operations only when the current state exposes a need. Re-diagnose after meaningful evidence arrives.

Operators may identify that need themselves and publish signals or propose a full operation through [the discovery protocol](discovery-protocol.md). Root adopts justified work within the accepted scope; a proposal does not enter the runnable set until accepted. The compiled contract always includes the baseline and selected execution workspace, with board context included only by explicit signal ID.

A task may therefore instantiate one operator, several parallel operators, a fresh verifier, or no subagent at all.
