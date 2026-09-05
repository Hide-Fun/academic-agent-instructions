#!/usr/bin/env python3
"""Validate version-3 tracked state, checkpoint, and local runtime invariants."""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

from common import (
    CLAIM_STATUSES,
    CONFIDENCE_LEVELS,
    DIAGNOSIS_DECISIONS,
    OPERATION_STATUSES,
    VERIFICATION_MODES,
    index_by_id,
    load_json,
    load_workflow,
)
from runtime_store import (
    checkpoint_payload,
    connect_runtime,
    operation_statuses,
    sync_operations,
    validate_checkpoint,
)
from validate_plan import find_cycle, validate_operation
from discovery import discovery_records, validate_discovery_state


def decoded_rows(connection, table: str) -> list[dict]:
    return [json.loads(row["record_json"]) for row in connection.execute(f"SELECT record_json FROM {table}")]


def decoded_journal(connection, kind: str) -> list[dict]:
    return [
        json.loads(row["record_json"])
        for row in connection.execute(
            "SELECT record_json FROM journal WHERE kind = ? ORDER BY seq", (kind,)
        )
    ]


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--root", default=".")
    args = parser.parse_args()

    root = Path(args.root).resolve()
    errors: list[str] = []
    warnings: list[str] = []

    try:
        workflow = load_workflow(root)
    except ValueError as exc:
        print("WORKSPACE VALIDATION: FAIL")
        print(f"ERROR: {exc}")
        sys.exit(1)

    operations_list = workflow["operations"]
    operations = index_by_id(operations_list)
    known_ids = set(operations)
    for operation in operations_list:
        errors.extend(validate_operation(operation, known_ids))
    if not errors:
        cycle = find_cycle(operations)
        if cycle:
            errors.append(f"Dependency cycle detected: {' -> '.join(cycle)}")

    connection = connect_runtime(root)
    try:
        try:
            sync_operations(connection, workflow)
        except ValueError as exc:
            errors.append(str(exc))

        integrity = connection.execute("PRAGMA integrity_check").fetchone()[0]
        if integrity != "ok":
            errors.append(f"SQLite integrity_check failed: {integrity}")

        statuses = operation_statuses(connection)
        for operation_id, status in statuses.items():
            if status not in OPERATION_STATUSES:
                errors.append(f"Operation {operation_id} has invalid runtime status: {status}")

        leases = {
            row["operation_id"]: row
            for row in connection.execute(
                "SELECT operation_id, instance_id, holder, expires_at FROM leases"
            )
        }
        instances = {
            row["id"]: dict(row)
            for row in connection.execute(
                "SELECT id, operation_id, status, agent_profile, result_ref FROM instances"
            )
        }
        for operation_id, status in statuses.items():
            if status == "RUNNING" and operation_id not in leases:
                errors.append(f"RUNNING operation {operation_id} has no lease")
            if status != "RUNNING" and operation_id in leases:
                errors.append(f"Non-RUNNING operation {operation_id} has an active lease")
        for operation_id, lease in leases.items():
            instance = instances.get(lease["instance_id"])
            if instance is None:
                errors.append(
                    f"Lease for {operation_id} references unknown instance {lease['instance_id']}"
                )
            elif instance["operation_id"] != operation_id or instance["status"] != "RUNNING":
                errors.append(f"Lease for {operation_id} does not match a RUNNING instance")

        evidence_list = decoded_rows(connection, "evidence")
        claims_list = decoded_rows(connection, "claims")
        evidence = index_by_id(evidence_list)

        errors.extend(validate_discovery_state(
            workflow,
            discovery_records(connection, "signal"),
            discovery_records(connection, "proposal"),
            evidence_ids=set(evidence),
            instances={key: value["operation_id"] for key, value in instances.items()},
        ))

        for record in evidence_list:
            evidence_id = record.get("id", "<unknown>")
            operation_id = record.get("producer_operation_id")
            instance_id = record.get("producer_instance_id")
            if operation_id not in operations:
                errors.append(f"Evidence {evidence_id} references unknown producer operation {operation_id}")
            if instance_id and instance_id not in instances:
                errors.append(f"Evidence {evidence_id} references unknown producer instance {instance_id}")
            if not record.get("kind"):
                errors.append(f"Evidence {evidence_id} is missing kind")
            if not any(record.get(key) for key in ("locator", "artifact_ref", "sha256")):
                errors.append(
                    f"Evidence {evidence_id} has no locator, artifact_ref, or sha256"
                )

        required_claim_fields = {
            "id",
            "statement",
            "status",
            "producer_operation_id",
            "producer_instance_id",
            "evidence_ids",
            "confidence",
            "verification_operation_ids",
            "verification_mode",
        }
        for claim in claims_list:
            claim_id = claim.get("id", "<unknown>")
            missing = required_claim_fields - set(claim)
            if missing:
                errors.append(f"Claim {claim_id} missing fields: {sorted(missing)}")
                continue
            if claim["status"] not in CLAIM_STATUSES:
                errors.append(f"Claim {claim_id} has invalid status: {claim['status']}")
            if claim["confidence"] not in CONFIDENCE_LEVELS:
                errors.append(f"Claim {claim_id} has invalid confidence: {claim['confidence']}")
            if claim["verification_mode"] not in VERIFICATION_MODES:
                errors.append(
                    f"Claim {claim_id} has invalid verification_mode: {claim['verification_mode']}"
                )
            producer_operation_id = claim["producer_operation_id"]
            producer_instance_id = claim["producer_instance_id"]
            if producer_operation_id not in operations:
                errors.append(
                    f"Claim {claim_id} references unknown producer operation {producer_operation_id}"
                )
            if producer_instance_id and producer_instance_id not in instances:
                errors.append(
                    f"Claim {claim_id} references unknown producer instance {producer_instance_id}"
                )
            evidence_ids = claim["evidence_ids"]
            if not isinstance(evidence_ids, list):
                errors.append(f"Claim {claim_id} evidence_ids must be a list")
                evidence_ids = []
            for evidence_id in evidence_ids:
                if evidence_id not in evidence:
                    errors.append(f"Claim {claim_id} references unknown evidence {evidence_id}")
            verification_ids = claim["verification_operation_ids"]
            if not isinstance(verification_ids, list):
                errors.append(f"Claim {claim_id} verification_operation_ids must be a list")
                verification_ids = []
            for operation_id in verification_ids:
                if operation_id not in operations:
                    errors.append(
                        f"Claim {claim_id} references unknown verification operation {operation_id}"
                    )
            if claim["status"] == "VERIFIED":
                if not evidence_ids:
                    errors.append(f"Claim {claim_id} is VERIFIED without evidence")
                mode = claim["verification_mode"]
                if mode in {"fresh_context", "mixed"}:
                    if not verification_ids:
                        errors.append(
                            f"Claim {claim_id} is VERIFIED with {mode} verification but has no verification operation"
                        )
                    if producer_operation_id in verification_ids:
                        errors.append(
                            f"Claim {claim_id} uses its producer operation as independent verification"
                        )
                    for operation_id in verification_ids:
                        if statuses.get(operation_id) != "DONE":
                            errors.append(
                                f"Claim {claim_id} references verification operation {operation_id} that is not DONE"
                            )
                if mode == "none":
                    warnings.append(
                        f"Claim {claim_id} is VERIFIED with verification_mode none; confirm this is intentional"
                    )

        diagnoses = decoded_journal(connection, "diagnosis")
        for diagnosis in diagnoses:
            if diagnosis.get("decision") not in DIAGNOSIS_DECISIONS:
                errors.append(f"Diagnosis has invalid decision: {diagnosis.get('decision')}")

        budget = workflow.get("progress_budget_per_blocker", 3)
        if not isinstance(budget, int) or budget < 1:
            errors.append("progress_budget_per_blocker must be a positive integer")
            budget = 3
        diagnosed = {
            str(record.get("blocker_id"))
            for record in diagnoses
            if record.get("blocker_id") and record.get("decision") in DIAGNOSIS_DECISIONS
        }
        no_progress_counts: dict[str, int] = {}
        for attempt in decoded_journal(connection, "attempt"):
            blocker_id = str(attempt.get("blocker_id", ""))
            if blocker_id and not attempt.get("new_evidence", False):
                no_progress_counts[blocker_id] = no_progress_counts.get(blocker_id, 0) + 1
        for blocker_id, count in no_progress_counts.items():
            if count >= budget and blocker_id not in diagnosed:
                errors.append(
                    f"Blocker {blocker_id} has {count} no-progress attempts and no diagnosis"
                )

        checkpoint_path = root / ".collective" / "checkpoint.json"
        try:
            checkpoint = load_json(checkpoint_path)
            validate_checkpoint(checkpoint, workflow)
            current = checkpoint_payload(connection, workflow)
            if checkpoint.get("checkpoint_sha256") != current.get("checkpoint_sha256"):
                warnings.append("Tracked checkpoint is stale; run export_checkpoint.py")
        except ValueError as exc:
            errors.append(str(exc))
    finally:
        connection.close()

    if errors:
        print("WORKSPACE VALIDATION: FAIL")
        for error in errors:
            print(f"ERROR: {error}")
        for warning in warnings:
            print(f"WARNING: {warning}")
        sys.exit(1)

    print("WORKSPACE VALIDATION: PASS")
    for warning in warnings:
        print(f"WARNING: {warning}")


if __name__ == "__main__":
    main()
