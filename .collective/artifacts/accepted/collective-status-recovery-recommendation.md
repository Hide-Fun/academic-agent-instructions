# Read-only status-record recovery investigation (O081)

Two coordinator-created claims, C068 andC071, used the non-schema enum `CONTRADICTED` instead of the supported `REJECTED`. Their scientific refutation meaning and evidence are correct; the invalid enum prevents workspace validation. No repair was performed by this read-only operation.

The supplied `collective-orchestrator/scripts/runtime_store.py` provides insert-only record APIs (around line290), refuses checkpoint import over existing progress (around line482), and requires claimable pending/interrupted operations with completed dependencies (around line158). There is no in-place claim correction API.

## Supported reconstruction route

After freezing/exporting the current state, preserve the old runtime and original checkpoint unchanged. In a new temporary root with the identical workflow, replay operation/instance records using official claim/finish/release-expired APIs, and evidence/claims/journal through the official record API. Correct only C068/C071 status values in the replayed claim inputs; retain the original invalid records and correction reason as diagnosis evidence. Do not edit SQLite or the checkpoint file directly.

An interrupted historical instance can be reproduced with a short real lease, its actual expiry and official release-expired, then its resumed instance. Clock mocking, direct state assignment and weakening dependency checks are unnecessary. At investigation time O053 had this pattern; final replay must discover all instances again because an approval wait may create more interrupted records.

Export the new checkpoint with the official exporter and compare portable payloads. Except for the two corrected enums, an explicit added diagnosis and the derived checksum, all workflow, operation, instance, evidence and original journal records must match. An additional empty-root official import/export can confirm recovery before publishing the validated runtime.

This preserves portable state, not volatile runtime timestamps/leases/events: the exporter deliberately omits those and filters extra evidence attributes (around lines330-410). The archived original runtime retains that local history. Do not claim it was byte-identically reconstructed.

Read-only dependency simulation found no blocked historical replay in the inspected snapshot: all nonpending operations could be scheduled against the current dependency graph. Recheck this after all pending operations finish. No files, source code, checkpoint, runtime API mutation or research execution were performed by the operator.
