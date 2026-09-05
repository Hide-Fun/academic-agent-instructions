#!/usr/bin/env python3
"""Bounded signal publication and operation-proposal workflow."""

from __future__ import annotations

import copy
import json
import re
import sqlite3
from pathlib import Path

from common import canonical_json, load_workflow, sha256_value, unique_ids, write_json_atomic
from runtime_store import connect_runtime
from validate_plan import REQUIRED_FIELDS, find_cycle, validate_operation


DISCOVERY_KINDS = {"signal", "proposal"}
SIGNAL_KINDS = {"observation", "question", "contradiction", "help_needed"}
DECISIONS = {"accept", "merge", "defer", "reject"}
TERMINAL_DECISIONS = {"accept", "merge", "reject"}
DEFAULT_DISCOVERY_POLICY = {
    "max_open_proposals": 16,
    "max_adopted_operations": 8,
}
SIGNAL_FIELDS = {
    "id",
    "kind",
    "summary",
    "producer_operation_id",
    "producer_instance_id",
    "baseline_sha256",
    "evidence_ids",
    "related_operation_ids",
}
SIGNAL_REQUIRED_FIELDS = SIGNAL_FIELDS - {"producer_instance_id"}
PROPOSAL_FIELDS = {
    "id",
    "producer_operation_id",
    "producer_instance_id",
    "baseline_sha256",
    "signal_ids",
    "goal_contribution",
    "estimated_cost",
    "operation",
}
PROPOSAL_REQUIRED_FIELDS = PROPOSAL_FIELDS - {"producer_instance_id"}
RESOLUTION_FIELDS = {
    "proposal_id",
    "proposal_sha256",
    "decision",
    "reason",
    "workflow_revision",
    "operation_id",
}
RESOLUTION_REQUIRED_FIELDS = RESOLUTION_FIELDS - {"operation_id"}
SHA256_RE = re.compile(r"^[0-9a-f]{64}$", re.IGNORECASE)


def _nonempty_string(value: object) -> bool:
    return isinstance(value, str) and bool(value.strip())


def _positive_int(value: object) -> bool:
    return isinstance(value, int) and not isinstance(value, bool) and value > 0


def _choice(value: object, choices: set[str]) -> bool:
    return isinstance(value, str) and value in choices


def _validate_id_list(value: object, label: str, *, nonempty: bool = False) -> list[str]:
    if not isinstance(value, list) or not all(_nonempty_string(item) for item in value):
        return [f"{label} must be a list of non-empty string IDs"]
    errors: list[str] = []
    if nonempty and not value:
        errors.append(f"{label} must contain at least one ID")
    if len(value) != len(set(value)):
        errors.append(f"{label} must not contain duplicate IDs")
    return errors


def _unknown_fields(record: dict, allowed: set[str], label: str) -> list[str]:
    unknown = set(record) - allowed
    return [f"{label} has unknown fields: {sorted(unknown)}"] if unknown else []


def discovery_records(connection: sqlite3.Connection, kind: str) -> list[dict]:
    """Return decoded signal or proposal records in stable ID order."""
    if kind not in DISCOVERY_KINDS:
        raise ValueError(f"Invalid discovery record kind: {kind}")
    records = [
        json.loads(row[0])
        for row in connection.execute(
            "SELECT record_json FROM journal WHERE kind = ?", (kind,)
        )
    ]
    return sorted(records, key=lambda record: str(record.get("id", "")))


def discovery_policy(workflow: dict) -> dict[str, int]:
    """Return validated discovery limits with defaults filled in."""
    configured = workflow.get("discovery_policy", {})
    if not isinstance(configured, dict):
        raise ValueError("discovery_policy must be an object")
    unknown = set(configured) - set(DEFAULT_DISCOVERY_POLICY)
    if unknown:
        raise ValueError(f"discovery_policy has unknown fields: {sorted(unknown)}")
    policy = {**DEFAULT_DISCOVERY_POLICY, **configured}
    for field, value in policy.items():
        if not _positive_int(value):
            raise ValueError(f"discovery_policy.{field} must be a positive integer")
    return policy


def validate_discovery_workflow(workflow: dict) -> list[str]:
    """Validate optional discovery policy and durable proposal decisions."""
    errors: list[str] = []
    try:
        discovery_policy(workflow)
    except ValueError as exc:
        errors.append(str(exc))

    resolutions = workflow.get("proposal_resolutions", [])
    if not isinstance(resolutions, list):
        return errors + ["proposal_resolutions must be a list"]
    operation_ids = {
        operation.get("id")
        for operation in workflow.get("operations", [])
        if isinstance(operation, dict) and _nonempty_string(operation.get("id"))
    }
    terminal_by_proposal: set[str] = set()
    seen_revisions: set[int] = set()
    last_revision = 0
    workflow_revision = workflow.get("workflow_revision")
    for index, resolution in enumerate(resolutions, start=1):
        label = f"Proposal resolution {index}"
        if not isinstance(resolution, dict):
            errors.append(f"{label} must be an object")
            continue
        errors.extend(_unknown_fields(resolution, RESOLUTION_FIELDS, label))
        missing = RESOLUTION_REQUIRED_FIELDS - set(resolution)
        if missing:
            errors.append(f"{label} missing fields: {sorted(missing)}")
            continue
        proposal_id = resolution.get("proposal_id")
        if not _nonempty_string(proposal_id):
            errors.append(f"{label}.proposal_id must be a non-empty string")
        digest = resolution.get("proposal_sha256")
        if not isinstance(digest, str) or SHA256_RE.fullmatch(digest) is None:
            errors.append(f"{label}.proposal_sha256 must be a 64-character hexadecimal digest")
        decision = resolution.get("decision")
        if not _choice(decision, DECISIONS):
            errors.append(f"{label} has invalid decision: {decision}")
            continue
        if not _nonempty_string(resolution.get("reason")):
            errors.append(f"{label}.reason must be a non-empty string")
        revision = resolution.get("workflow_revision")
        if not _positive_int(revision):
            errors.append(f"{label}.workflow_revision must be a positive integer")
        else:
            if revision in seen_revisions:
                errors.append(f"Duplicate proposal resolution workflow_revision: {revision}")
            if revision <= last_revision:
                errors.append("proposal_resolutions must be ordered by workflow_revision")
            if isinstance(workflow_revision, int) and revision > workflow_revision:
                errors.append(f"{label}.workflow_revision exceeds workflow_revision")
            seen_revisions.add(revision)
            last_revision = revision

        operation_id = resolution.get("operation_id")
        if decision in {"accept", "merge"}:
            if not _nonempty_string(operation_id):
                errors.append(f"{label}.operation_id is required for {decision}")
            elif operation_id not in operation_ids:
                errors.append(f"{label} references unknown operation {operation_id}")
        elif "operation_id" in resolution:
            errors.append(f"{label}.operation_id is only allowed for accept or merge")

        if isinstance(proposal_id, str):
            if proposal_id in terminal_by_proposal:
                errors.append(f"{label} follows a terminal resolution for {proposal_id}")
            if decision in TERMINAL_DECISIONS:
                terminal_by_proposal.add(proposal_id)
    return errors


def _validate_signal(
    signal: object,
    *,
    operation_ids: set[str],
    evidence_ids: set[str],
    instances: dict[str, str],
) -> list[str]:
    if not isinstance(signal, dict):
        return ["Signal must be an object"]
    signal_id = signal.get("id")
    label = f"Signal {signal_id if _nonempty_string(signal_id) else '<unknown>'}"
    errors = _unknown_fields(signal, SIGNAL_FIELDS, label)
    missing = SIGNAL_REQUIRED_FIELDS - set(signal)
    if missing:
        errors.append(f"{label} missing fields: {sorted(missing)}")
        return errors
    if not _nonempty_string(signal_id):
        errors.append(f"{label}.id must be a non-empty string")
    kind = signal.get("kind")
    if not _choice(kind, SIGNAL_KINDS):
        errors.append(f"{label} has invalid kind: {kind}")
    if not _nonempty_string(signal.get("summary")):
        errors.append(f"{label}.summary must be a non-empty string")
    producer = signal.get("producer_operation_id")
    if not _nonempty_string(producer) or producer not in operation_ids:
        errors.append(f"{label} references unknown producer operation {producer}")
    digest = signal.get("baseline_sha256")
    if not isinstance(digest, str) or SHA256_RE.fullmatch(digest) is None:
        errors.append(f"{label}.baseline_sha256 must be a 64-character hexadecimal digest")
    errors.extend(_validate_id_list(signal.get("evidence_ids"), f"{label}.evidence_ids"))
    errors.extend(
        _validate_id_list(signal.get("related_operation_ids"), f"{label}.related_operation_ids")
    )
    evidence = signal.get("evidence_ids")
    if isinstance(evidence, list):
        unknown = {item for item in evidence if isinstance(item, str)} - evidence_ids
        if unknown:
            errors.append(f"{label} references unknown evidence: {sorted(unknown)}")
        if _choice(kind, {"observation", "contradiction"}) and not evidence:
            errors.append(f"{label} kind {kind} requires at least one evidence ID")
    related = signal.get("related_operation_ids")
    if isinstance(related, list):
        unknown = {item for item in related if isinstance(item, str)} - operation_ids
        if unknown:
            errors.append(f"{label} references unknown related operations: {sorted(unknown)}")
    instance_id = signal.get("producer_instance_id")
    if "producer_instance_id" in signal:
        if not _nonempty_string(instance_id) or instance_id not in instances:
            errors.append(f"{label} references unknown producer instance {instance_id}")
        elif instances[instance_id] != producer:
            errors.append(f"{label} producer instance does not belong to operation {producer}")
    return errors


def _validate_proposal(
    proposal: object,
    *,
    operation_ids: set[str],
    signal_ids: set[str],
    instances: dict[str, str],
) -> list[str]:
    if not isinstance(proposal, dict):
        return ["Proposal must be an object"]
    proposal_id = proposal.get("id")
    label = f"Proposal {proposal_id if _nonempty_string(proposal_id) else '<unknown>'}"
    errors = _unknown_fields(proposal, PROPOSAL_FIELDS, label)
    missing = PROPOSAL_REQUIRED_FIELDS - set(proposal)
    if missing:
        errors.append(f"{label} missing fields: {sorted(missing)}")
        return errors
    if not _nonempty_string(proposal_id):
        errors.append(f"{label}.id must be a non-empty string")
    producer = proposal.get("producer_operation_id")
    if not _nonempty_string(producer) or producer not in operation_ids:
        errors.append(f"{label} references unknown producer operation {producer}")
    digest = proposal.get("baseline_sha256")
    if not isinstance(digest, str) or SHA256_RE.fullmatch(digest) is None:
        errors.append(f"{label}.baseline_sha256 must be a 64-character hexadecimal digest")
    errors.extend(_validate_id_list(proposal.get("signal_ids"), f"{label}.signal_ids", nonempty=True))
    referenced_signals = proposal.get("signal_ids")
    if isinstance(referenced_signals, list):
        unknown = {item for item in referenced_signals if isinstance(item, str)} - signal_ids
        if unknown:
            errors.append(f"{label} references unknown signals: {sorted(unknown)}")
    for field in ("goal_contribution", "estimated_cost"):
        if not _nonempty_string(proposal.get(field)):
            errors.append(f"{label}.{field} must be a non-empty string")
    instance_id = proposal.get("producer_instance_id")
    if "producer_instance_id" in proposal:
        if not _nonempty_string(instance_id) or instance_id not in instances:
            errors.append(f"{label} references unknown producer instance {instance_id}")
        elif instances[instance_id] != producer:
            errors.append(f"{label} producer instance does not belong to operation {producer}")

    operation = proposal.get("operation")
    if not isinstance(operation, dict):
        errors.append(f"{label}.operation must be an object")
        return errors
    proposed_id = operation.get("id")
    errors.extend(_unknown_fields(operation, REQUIRED_FIELDS, f"{label}.operation"))
    if not _nonempty_string(proposed_id):
        errors.append(f"{label}.operation.id must be a non-empty string")
    known_for_validation = set(operation_ids)
    if isinstance(proposed_id, str) and proposed_id:
        known_for_validation.add(proposed_id)
    try:
        errors.extend(validate_operation(operation, known_for_validation))
    except (TypeError, AttributeError) as exc:
        errors.append(f"{label}.operation contains invalid field types: {exc}")
    return errors


def validate_discovery_state(
    workflow: dict,
    signals: list[dict],
    proposals: list[dict],
    *,
    evidence_ids: set[str],
    instances: dict[str, str],
) -> list[str]:
    """Validate discovery records against current durable and runtime references."""
    errors = validate_discovery_workflow(workflow)
    if not isinstance(signals, list):
        errors.append("signals must be a list")
        signals = []
    if not isinstance(proposals, list):
        errors.append("proposals must be a list")
        proposals = []
    operation_ids = {
        operation.get("id")
        for operation in workflow.get("operations", [])
        if isinstance(operation, dict) and _nonempty_string(operation.get("id"))
    }
    signal_ids: set[str] = set()
    for signal in signals:
        if isinstance(signal, dict) and _nonempty_string(signal.get("id")):
            if signal["id"] in signal_ids:
                errors.append(f"Duplicate signal id: {signal['id']}")
            signal_ids.add(signal["id"])
        errors.extend(
            _validate_signal(
                signal,
                operation_ids=operation_ids,
                evidence_ids=evidence_ids,
                instances=instances,
            )
        )
    proposal_ids: set[str] = set()
    proposal_index: dict[str, dict] = {}
    for proposal in proposals:
        if isinstance(proposal, dict) and _nonempty_string(proposal.get("id")):
            if proposal["id"] in proposal_ids:
                errors.append(f"Duplicate proposal id: {proposal['id']}")
            proposal_ids.add(proposal["id"])
            proposal_index[proposal["id"]] = proposal
        errors.extend(
            _validate_proposal(
                proposal,
                operation_ids=operation_ids,
                signal_ids=signal_ids,
                instances=instances,
            )
        )

    terminal_by_proposal: set[str] = set()
    resolutions = workflow.get("proposal_resolutions", [])
    if not isinstance(resolutions, list):
        return errors
    for index, resolution in enumerate(resolutions, start=1):
        if not isinstance(resolution, dict):
            continue
        proposal_id = resolution.get("proposal_id")
        if not _nonempty_string(proposal_id) or proposal_id not in proposal_index:
            errors.append(f"Proposal resolution {index} references unknown proposal {proposal_id}")
            continue
        proposal = proposal_index[proposal_id]
        if resolution.get("proposal_sha256") != sha256_value(proposal):
            errors.append(f"Proposal resolution {index} digest does not match proposal {proposal_id}")
        decision = resolution.get("decision")
        if proposal_id in terminal_by_proposal:
            continue
        if decision == "accept":
            operation_id = resolution.get("operation_id")
            if operation_id != proposal.get("operation", {}).get("id"):
                errors.append(f"Accepted proposal {proposal_id} has the wrong operation_id")
        if _choice(decision, TERMINAL_DECISIONS):
            terminal_by_proposal.add(proposal_id)
    return errors


def _runtime_references(connection: sqlite3.Connection) -> tuple[set[str], dict[str, str]]:
    evidence_ids = {row[0] for row in connection.execute("SELECT id FROM evidence")}
    instances = {
        row[0]: row[1]
        for row in connection.execute("SELECT id, operation_id FROM instances")
    }
    return evidence_ids, instances


def _open_proposal_ids(workflow: dict, proposals: list[dict]) -> set[str]:
    terminal = {
        resolution.get("proposal_id")
        for resolution in workflow.get("proposal_resolutions", [])
        if isinstance(resolution, dict) and resolution.get("decision") in TERMINAL_DECISIONS
    }
    return {
        proposal["id"]
        for proposal in proposals
        if isinstance(proposal, dict) and _nonempty_string(proposal.get("id"))
        and proposal["id"] not in terminal
    }


def _prepare_connection(root: Path) -> sqlite3.Connection:
    # Discovery needs definitions, not operation_state. Do not sync an old
    # workflow snapshot before obtaining the discovery transaction lock.
    load_workflow(root)
    return connect_runtime(root)


def publish_record(root: Path, kind: str, record: dict) -> dict:
    """Publish one immutable signal or proposal, idempotently by kind and ID."""
    if kind not in DISCOVERY_KINDS:
        raise ValueError(f"Invalid discovery record kind: {kind}")
    if not isinstance(record, dict):
        raise ValueError("Discovery record must be a JSON object")
    root = Path(root).resolve()
    connection = _prepare_connection(root)
    try:
        connection.execute("BEGIN IMMEDIATE")
        try:
            workflow = load_workflow(root)
            signals = discovery_records(connection, "signal")
            proposals = discovery_records(connection, "proposal")
            records = signals if kind == "signal" else proposals
            record_id = record.get("id")
            for existing in records:
                if existing.get("id") == record_id:
                    if canonical_json(existing) == canonical_json(record):
                        connection.commit()
                        return {"kind": kind, "record": existing, "created": False}
                    raise ValueError(f"Conflicting {kind} id: {record_id}")

            candidate_signals = signals + ([record] if kind == "signal" else [])
            candidate_proposals = proposals + ([record] if kind == "proposal" else [])
            evidence_ids, instances = _runtime_references(connection)
            errors = validate_discovery_state(
                workflow,
                candidate_signals,
                candidate_proposals,
                evidence_ids=evidence_ids,
                instances=instances,
            )
            current_baseline = sha256_value(workflow.get("baseline"))
            if record.get("baseline_sha256") != current_baseline:
                errors.append(f"New {kind} must use the current baseline SHA-256")
            if kind == "proposal":
                policy = discovery_policy(workflow)
                if len(_open_proposal_ids(workflow, proposals)) >= policy["max_open_proposals"]:
                    errors.append("discovery_policy.max_open_proposals has been reached")
            if errors:
                raise ValueError("; ".join(errors))
            connection.execute(
                "INSERT INTO journal(kind, record_json) VALUES(?, ?)",
                (kind, canonical_json(record)),
            )
            connection.commit()
            return {"kind": kind, "record": record, "created": True}
        except Exception:
            connection.rollback()
            raise
    finally:
        connection.close()


def _same_resolution_request(
    resolution: dict,
    *,
    proposal_id: str,
    proposal_sha256: str,
    decision: str,
    reason: str,
    operation_id: str | None,
) -> bool:
    expected_operation = operation_id
    return (
        resolution.get("proposal_id") == proposal_id
        and resolution.get("proposal_sha256") == proposal_sha256
        and resolution.get("decision") == decision
        and resolution.get("reason") == reason
        and resolution.get("operation_id") == expected_operation
    )


def resolve_proposal(
    root: Path,
    *,
    proposal_id: str,
    decision: str,
    reason: str,
    expected_revision: int,
    operation_id: str | None = None,
) -> dict:
    """Record a proposal decision and, for accept, add its operation atomically."""
    if not _nonempty_string(proposal_id):
        raise ValueError("proposal_id must be a non-empty string")
    if decision not in DECISIONS:
        raise ValueError(f"Invalid proposal decision: {decision}")
    if not _nonempty_string(reason):
        raise ValueError("reason must be a non-empty string")
    if not _positive_int(expected_revision):
        raise ValueError("expected_revision must be a positive integer")
    if decision == "merge" and not _nonempty_string(operation_id):
        raise ValueError("operation_id is required for merge")
    if decision != "merge" and operation_id is not None:
        raise ValueError("operation_id is only accepted for merge")

    root = Path(root).resolve()
    connection = _prepare_connection(root)
    try:
        connection.execute("BEGIN IMMEDIATE")
        try:
            workflow = load_workflow(root)
            signals = discovery_records(connection, "signal")
            proposals = discovery_records(connection, "proposal")
            proposal = next((item for item in proposals if item.get("id") == proposal_id), None)
            if proposal is None:
                raise ValueError(f"Unknown proposal id: {proposal_id}")
            proposal_sha256 = sha256_value(proposal)
            accepted_operation_id = proposal.get("operation", {}).get("id")
            resolved_operation_id = accepted_operation_id if decision == "accept" else operation_id
            resolutions = workflow.get("proposal_resolutions", [])
            for existing in reversed(resolutions):
                if existing.get("proposal_id") != proposal_id:
                    continue
                if _same_resolution_request(
                    existing,
                    proposal_id=proposal_id,
                    proposal_sha256=proposal_sha256,
                    decision=decision,
                    reason=reason,
                    operation_id=resolved_operation_id,
                ):
                    connection.commit()
                    return {
                        "resolution": existing,
                        "created": False,
                        "workflow_revision": workflow.get("workflow_revision"),
                    }
                break

            revision = workflow.get("workflow_revision")
            if revision != expected_revision:
                raise ValueError(
                    f"workflow revision mismatch: expected {expected_revision}, found {revision}"
                )
            prior = [item for item in resolutions if item.get("proposal_id") == proposal_id]
            if any(item.get("decision") in TERMINAL_DECISIONS for item in prior):
                raise ValueError(f"Proposal {proposal_id} already has a terminal resolution")

            evidence_ids, instances = _runtime_references(connection)
            errors = validate_discovery_state(
                workflow,
                signals,
                proposals,
                evidence_ids=evidence_ids,
                instances=instances,
            )
            if decision in {"accept", "merge"}:
                if proposal.get("baseline_sha256") != sha256_value(workflow.get("baseline")):
                    errors.append(f"Proposal {proposal_id} was published against a stale baseline")

            prospective = copy.deepcopy(workflow)
            operation_ids = {
                operation.get("id")
                for operation in workflow.get("operations", [])
                if isinstance(operation, dict)
            }
            if decision == "accept":
                if accepted_operation_id in operation_ids:
                    errors.append(f"Operation id already exists: {accepted_operation_id}")
                operation = proposal.get("operation")
                if isinstance(operation, dict):
                    errors.extend(validate_operation(operation, operation_ids | {accepted_operation_id}))
                    prospective["operations"].append(copy.deepcopy(operation))
                    errors.extend(unique_ids(prospective["operations"], "operation"))
                    for item in prospective["operations"]:
                        errors.extend(validate_operation(item, operation_ids | {accepted_operation_id}))
                    prospective_index = {
                        item["id"]: item
                        for item in prospective["operations"]
                        if isinstance(item, dict) and _nonempty_string(item.get("id"))
                    }
                    cycle = find_cycle(prospective_index)
                    if cycle:
                        errors.append(f"Dependency cycle detected: {' -> '.join(cycle)}")
                adopted = sum(
                    item.get("decision") == "accept"
                    for item in resolutions
                    if isinstance(item, dict)
                )
                if adopted >= discovery_policy(workflow)["max_adopted_operations"]:
                    errors.append("discovery_policy.max_adopted_operations has been reached")
            elif decision == "merge" and operation_id not in operation_ids:
                errors.append(f"Unknown merge operation id: {operation_id}")

            next_revision = revision + 1
            resolution = {
                "proposal_id": proposal_id,
                "proposal_sha256": proposal_sha256,
                "decision": decision,
                "reason": reason,
                "workflow_revision": next_revision,
            }
            if decision in {"accept", "merge"}:
                resolution["operation_id"] = resolved_operation_id
            prospective.setdefault("proposal_resolutions", []).append(resolution)
            prospective["workflow_revision"] = next_revision
            if not errors:
                errors.extend(validate_discovery_workflow(prospective))
                errors.extend(
                    validate_discovery_state(
                        prospective,
                        signals,
                        proposals,
                        evidence_ids=evidence_ids,
                        instances=instances,
                    )
                )
            if errors:
                raise ValueError("; ".join(errors))

            write_json_atomic(root / ".collective" / "workflow.json", prospective)
            connection.commit()
            return {
                "resolution": resolution,
                "created": True,
                "workflow_revision": next_revision,
            }
        except Exception:
            connection.rollback()
            raise
    finally:
        connection.close()


def _proposal_resolution(workflow: dict, proposal_id: str) -> dict | None:
    matching = [
        resolution
        for resolution in workflow.get("proposal_resolutions", [])
        if isinstance(resolution, dict) and resolution.get("proposal_id") == proposal_id
    ]
    return matching[-1] if matching else None


def board_snapshot(
    root: Path,
    *,
    related_operation: str | None = None,
    kind: str | None = None,
    limit: int = 20,
    offset: int = 0,
) -> dict:
    """Return a stable, bounded snapshot of discovery state."""
    if not _positive_int(limit):
        raise ValueError("limit must be a positive integer")
    if not isinstance(offset, int) or isinstance(offset, bool) or offset < 0:
        raise ValueError("offset must be a non-negative integer")
    allowed_kinds = DISCOVERY_KINDS | SIGNAL_KINDS
    if kind is not None and kind not in allowed_kinds:
        raise ValueError(f"Invalid list kind: {kind}")
    if related_operation is not None and not _nonempty_string(related_operation):
        raise ValueError("related_operation must be a non-empty string")

    root = Path(root).resolve()
    connection = _prepare_connection(root)
    try:
        connection.execute("BEGIN IMMEDIATE")
        try:
            workflow = load_workflow(root)
            signals = discovery_records(connection, "signal")
            proposals = discovery_records(connection, "proposal")
            related_signal_ids = {
                signal["id"] for signal in signals
                if signal.get("producer_operation_id") == related_operation
                or related_operation in signal.get("related_operation_ids", [])
            } if related_operation else set()
            if kind == "proposal":
                signals = []
            elif kind == "signal":
                proposals = []
            elif kind in SIGNAL_KINDS:
                signals = [signal for signal in signals if signal.get("kind") == kind]
                proposals = []
            if related_operation is not None:
                signals = [
                    signal
                    for signal in signals
                    if signal.get("producer_operation_id") == related_operation
                    or related_operation in signal.get("related_operation_ids", [])
                ]
                proposals = [
                    proposal
                    for proposal in proposals
                    if proposal.get("producer_operation_id") == related_operation
                    or proposal.get("operation", {}).get("id") == related_operation
                    or related_operation in proposal.get("operation", {}).get("dependencies", [])
                    or related_signal_ids.intersection(proposal.get("signal_ids", []))
                ]
            enriched = []
            for proposal in proposals[offset:offset + limit]:
                resolution = _proposal_resolution(workflow, proposal.get("id"))
                item = copy.deepcopy(proposal)
                item["status"] = "pending" if resolution is None else resolution.get("decision")
                item["resolution"] = copy.deepcopy(resolution)
                enriched.append(item)
            snapshot = {
                "workflow_revision": workflow.get("workflow_revision"),
                "baseline_sha256": sha256_value(workflow.get("baseline")),
                "policy": discovery_policy(workflow),
                "total_signals": len(signals),
                "total_proposals": len(proposals),
                "next_offset": offset + limit if max(len(signals), len(proposals)) > offset + limit else None,
                "signals": signals[offset:offset + limit],
                "proposals": enriched,
            }
            connection.commit()
            return snapshot
        except Exception:
            connection.rollback()
            raise
    finally:
        connection.close()
