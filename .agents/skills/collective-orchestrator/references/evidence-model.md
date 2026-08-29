# Evidence Model

## Evidence records

Each live evidence record is stored in the runtime database through `record_runtime.py --kind evidence`. Checkpoint export stores portable records in `checkpoint.json` and emits a reduced locator/hash record in `.collective/evidence-index.jsonl`.

Recommended fields:

```json
{
  "id": "E001",
  "kind": "source_reference",
  "locator": "src/auth/session.py:41-88",
  "summary": "Session mutation occurs through rotate_session().",
  "producer_operation_id": "O001",
  "producer_instance_id": "I001",
  "artifact_ref": "",
  "notes": ""
}
```

Evidence should point to inspectable material when practical: files and symbols, data rows, commands and outputs, primary sources, test artifacts, or reproducible calculations.

## Claim records

Each live claim is stored through `record_runtime.py --kind claim` and exported to `checkpoint.json` at an explicit handoff or synthesis boundary.

Required fields:

```json
{
  "id": "C001",
  "statement": "All session rotation paths converge on rotate_session().",
  "status": "UNVERIFIED",
  "producer_operation_id": "O001",
  "producer_instance_id": "I001",
  "evidence_ids": ["E001", "E002"],
  "confidence": "medium",
  "verification_operation_ids": [],
  "verification_mode": "fresh_context",
  "dependencies": [],
  "notes": ""
}
```

Allowed statuses:

- `UNVERIFIED`
- `SUPPORTED`
- `VERIFIED`
- `REJECTED`

## Promotion rules

1. Evidence IDs must resolve to existing evidence records.
2. Repetition by multiple instances is not independent evidence by itself.
3. `VERIFIED` requires at least one evidence record.
4. When `verification_mode` is `fresh_context` or `mixed`, `VERIFIED` requires at least one completed verification operation distinct from the producer operation.
5. When `verification_mode` is `deterministic`, the claim must reference evidence that records the deterministic check or artifact.
6. A producing instance must not self-promote its own claim solely by assertion.
