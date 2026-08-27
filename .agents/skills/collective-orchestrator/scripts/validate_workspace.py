#!/usr/bin/env python3
"""Validate version-2 collective-orchestrator state and cross-record invariants."""

from __future__ import annotations

import argparse
import hashlib
import sys
from pathlib import Path

from common import (
    CLAIM_STATUSES,
    CONFIDENCE_LEVELS,
    DIAGNOSIS_DECISIONS,
    VERIFICATION_MODES,
    index_by_id,
    load_json,
    load_jsonl,
    unique_ids,
)


def sha256_text(text: str) -> str:
    return hashlib.sha256(text.encode("utf-8")).hexdigest()


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--root", default=".")
    args = parser.parse_args()

    state = Path(args.root).resolve() / ".collective"
    errors: list[str] = []
    warnings: list[str] = []

    baseline_path = state / "baseline.md"
    if not baseline_path.exists():
        errors.append("Missing .collective/baseline.md")

    try:
        metadata = load_json(state / "metadata.json")
    except ValueError as exc:
        errors.append(str(exc))
        metadata = {}

    if metadata and metadata.get("schema_version") != 2:
        errors.append(f"Expected schema_version 2, found {metadata.get('schema_version')}")

    if baseline_path.exists() and metadata.get("baseline_sha256"):
        current_hash = sha256_text(baseline_path.read_text(encoding="utf-8"))
        if current_hash != metadata["baseline_sha256"]:
            warnings.append(
                "Baseline hash differs from initialization metadata. Confirm that the change is recorded in goal-changes.jsonl."
            )

    collections: dict[str, list[dict]] = {}
    for name in [
        "operations",
        "instances",
        "evidence",
        "claims",
        "attempts",
        "diagnoses",
        "goal-changes",
        "events",
    ]:
        filename = f"{name}.jsonl"
        try:
            collections[name] = load_jsonl(state / filename)
        except ValueError as exc:
            errors.append(str(exc))
            collections[name] = []

    for label in ["operations", "instances", "evidence", "claims"]:
        errors.extend(unique_ids(collections[label], label.rstrip("s")))

    operations = index_by_id(collections["operations"])
    instances = index_by_id(collections["instances"])
    evidence = index_by_id(collections["evidence"])

    for instance in collections["instances"]:
        instance_id = instance.get("id", "<unknown>")
        operation_id = instance.get("operation_id")
        if operation_id not in operations:
            errors.append(f"Instance {instance_id} references unknown operation {operation_id}")

    for record in collections["evidence"]:
        evidence_id = record.get("id", "<unknown>")
        operation_id = record.get("producer_operation_id")
        instance_id = record.get("producer_instance_id")
        if operation_id not in operations:
            errors.append(f"Evidence {evidence_id} references unknown producer operation {operation_id}")
        if instance_id and instance_id not in instances:
            errors.append(f"Evidence {evidence_id} references unknown producer instance {instance_id}")
        if not record.get("kind"):
            errors.append(f"Evidence {evidence_id} is missing kind")
        if not record.get("locator") and not record.get("artifact_ref"):
            errors.append(f"Evidence {evidence_id} has neither locator nor artifact_ref")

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

    for claim in collections["claims"]:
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
            errors.append(f"Claim {claim_id} has invalid verification_mode: {claim['verification_mode']}")

        producer_operation_id = claim["producer_operation_id"]
        producer_instance_id = claim["producer_instance_id"]
        if producer_operation_id not in operations:
            errors.append(f"Claim {claim_id} references unknown producer operation {producer_operation_id}")
        if producer_instance_id and producer_instance_id not in instances:
            errors.append(f"Claim {claim_id} references unknown producer instance {producer_instance_id}")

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
                errors.append(f"Claim {claim_id} references unknown verification operation {operation_id}")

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
                    if operations.get(operation_id, {}).get("status") != "DONE":
                        errors.append(
                            f"Claim {claim_id} references verification operation {operation_id} that is not DONE"
                        )
            if mode == "none":
                warnings.append(f"Claim {claim_id} is VERIFIED with verification_mode none; confirm this is intentional")

    for diagnosis in collections["diagnoses"]:
        decision = diagnosis.get("decision")
        if decision not in DIAGNOSIS_DECISIONS:
            errors.append(f"Diagnosis has invalid decision: {decision}")

    budget = int(metadata.get("progress_budget_per_blocker", 3)) if metadata else 3
    no_progress_counts: dict[str, int] = {}
    diagnosed: set[str] = {
        str(record.get("blocker_id"))
        for record in collections["diagnoses"]
        if record.get("blocker_id") and record.get("decision") in DIAGNOSIS_DECISIONS
    }
    for attempt in collections["attempts"]:
        blocker_id = str(attempt.get("blocker_id", ""))
        if blocker_id and not attempt.get("new_evidence", False):
            no_progress_counts[blocker_id] = no_progress_counts.get(blocker_id, 0) + 1

    for blocker_id, count in no_progress_counts.items():
        if count >= budget and blocker_id not in diagnosed:
            errors.append(
                f"Blocker {blocker_id} has {count} no-progress attempts and no continue/fork/stop/ask diagnosis"
            )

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
