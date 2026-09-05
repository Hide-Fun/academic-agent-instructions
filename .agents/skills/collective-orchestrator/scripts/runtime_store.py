#!/usr/bin/env python3
"""SQLite-backed volatile runtime state for collective-orchestrator."""

from __future__ import annotations

import json
import sqlite3
import time
from datetime import datetime, timezone
from pathlib import Path, PureWindowsPath

from common import OPERATION_STATUSES, SCHEMA_VERSION, canonical_json, sha256_value


TERMINAL_OPERATION_STATUSES = {"DONE", "STOPPED", "REJECTED"}
RESUMABLE_OPERATION_STATUSES = {"PENDING", "INTERRUPTED"}
FINISH_STATUSES = {"DONE", "BLOCKED", "STOPPED", "REJECTED"}


def utc_now() -> str:
    return datetime.now(timezone.utc).isoformat()


def runtime_path(root: Path) -> Path:
    return root / ".collective" / "runtime" / "state.sqlite3"


def connect_runtime(root: Path) -> sqlite3.Connection:
    path = runtime_path(root)
    path.parent.mkdir(parents=True, exist_ok=True)
    connection = sqlite3.connect(path)
    connection.row_factory = sqlite3.Row
    connection.execute("PRAGMA foreign_keys = ON")
    connection.execute("PRAGMA journal_mode = WAL")
    initialize_schema(connection)
    return connection


def initialize_schema(connection: sqlite3.Connection) -> None:
    connection.executescript(
        """
        CREATE TABLE IF NOT EXISTS runtime_metadata (
            key TEXT PRIMARY KEY,
            value TEXT NOT NULL
        );
        CREATE TABLE IF NOT EXISTS operation_state (
            operation_id TEXT PRIMARY KEY,
            status TEXT NOT NULL,
            last_instance_id TEXT,
            result_ref TEXT,
            updated_at TEXT NOT NULL
        );
        CREATE TABLE IF NOT EXISTS instances (
            id TEXT PRIMARY KEY,
            operation_id TEXT NOT NULL,
            status TEXT NOT NULL,
            agent_profile TEXT,
            started_at TEXT,
            finished_at TEXT,
            result_ref TEXT
        );
        CREATE TABLE IF NOT EXISTS leases (
            operation_id TEXT PRIMARY KEY,
            instance_id TEXT NOT NULL UNIQUE,
            holder TEXT NOT NULL,
            expires_at REAL NOT NULL
        );
        CREATE TABLE IF NOT EXISTS evidence (
            id TEXT PRIMARY KEY,
            record_json TEXT NOT NULL
        );
        CREATE TABLE IF NOT EXISTS claims (
            id TEXT PRIMARY KEY,
            record_json TEXT NOT NULL
        );
        CREATE TABLE IF NOT EXISTS journal (
            seq INTEGER PRIMARY KEY AUTOINCREMENT,
            kind TEXT NOT NULL,
            record_json TEXT NOT NULL
        );
        """
    )
    connection.execute(
        "INSERT OR REPLACE INTO runtime_metadata(key, value) VALUES('schema_version', ?)",
        (str(SCHEMA_VERSION),),
    )
    connection.commit()


def sync_operations(
    connection: sqlite3.Connection, workflow: dict, *, commit: bool = True
) -> None:
    now = utc_now()
    operation_ids = {operation.get("id") for operation in workflow["operations"]}
    for operation_id in sorted(item for item in operation_ids if isinstance(item, str) and item):
        connection.execute(
            """
            INSERT OR IGNORE INTO operation_state(operation_id, status, updated_at)
            VALUES(?, 'PENDING', ?)
            """,
            (operation_id, now),
        )
    stale = {
        row["operation_id"]
        for row in connection.execute("SELECT operation_id FROM operation_state")
    } - operation_ids
    if stale:
        raise ValueError(
            "Runtime contains operations absent from workflow.json: " + ", ".join(sorted(stale))
        )
    if commit:
        connection.commit()


def release_expired_leases(connection: sqlite3.Connection, *, now: float | None = None) -> list[str]:
    timestamp = time.time() if now is None else now
    connection.execute("BEGIN IMMEDIATE")
    try:
        expired = list(
            connection.execute(
                "SELECT operation_id, instance_id FROM leases WHERE expires_at <= ? ORDER BY operation_id",
                (timestamp,),
            )
        )
        if not expired:
            connection.commit()
            return []
        changed_at = utc_now()
        for row in expired:
            connection.execute(
                """
                UPDATE operation_state
                SET status = 'INTERRUPTED', updated_at = ?
                WHERE operation_id = ? AND status = 'RUNNING'
                """,
                (changed_at, row["operation_id"]),
            )
            connection.execute(
                """
                UPDATE instances
                SET status = 'INTERRUPTED', finished_at = ?
                WHERE id = ? AND status = 'RUNNING'
                """,
                (changed_at, row["instance_id"]),
            )
            connection.execute("DELETE FROM leases WHERE operation_id = ?", (row["operation_id"],))
        connection.commit()
    except Exception:
        connection.rollback()
        raise
    return [row["operation_id"] for row in expired]


def operation_statuses(connection: sqlite3.Connection) -> dict[str, str]:
    return {
        row["operation_id"]: row["status"]
        for row in connection.execute("SELECT operation_id, status FROM operation_state")
    }


def claim_operation(
    connection: sqlite3.Connection,
    workflow: dict,
    *,
    operation_id: str,
    instance_id: str,
    holder: str,
    lease_seconds: int,
    agent_profile: str | None,
) -> None:
    if lease_seconds < 1:
        raise ValueError("lease_seconds must be at least 1")
    operation_index = {operation["id"]: operation for operation in workflow["operations"]}
    if operation_id not in operation_index:
        raise ValueError(f"Unknown operation id: {operation_id}")

    release_expired_leases(connection)
    now = utc_now()
    connection.execute("BEGIN IMMEDIATE")
    try:
        state = connection.execute(
            "SELECT status FROM operation_state WHERE operation_id = ?", (operation_id,)
        ).fetchone()
        if state is None or state["status"] not in RESUMABLE_OPERATION_STATUSES:
            current = None if state is None else state["status"]
            raise ValueError(f"Operation {operation_id} is not claimable; status is {current}")
        statuses = operation_statuses(connection)
        incomplete = [
            dependency
            for dependency in operation_index[operation_id].get("dependencies", [])
            if statuses.get(dependency) != "DONE"
        ]
        if incomplete:
            raise ValueError(
                f"Operation {operation_id} has incomplete dependencies: {', '.join(incomplete)}"
            )
        connection.execute(
            """
            INSERT INTO instances(id, operation_id, status, agent_profile, started_at)
            VALUES(?, ?, 'RUNNING', ?, ?)
            """,
            (instance_id, operation_id, agent_profile, now),
        )
        connection.execute(
            """
            INSERT INTO leases(operation_id, instance_id, holder, expires_at)
            VALUES(?, ?, ?, ?)
            """,
            (operation_id, instance_id, holder, time.time() + lease_seconds),
        )
        connection.execute(
            """
            UPDATE operation_state
            SET status = 'RUNNING', last_instance_id = ?, updated_at = ?
            WHERE operation_id = ?
            """,
            (instance_id, now, operation_id),
        )
        connection.commit()
    except sqlite3.IntegrityError as exc:
        connection.rollback()
        raise ValueError(f"Unable to claim {operation_id}: {exc}") from exc
    except Exception:
        connection.rollback()
        raise


def heartbeat(
    connection: sqlite3.Connection,
    *,
    operation_id: str,
    instance_id: str,
    lease_seconds: int,
) -> None:
    if lease_seconds < 1:
        raise ValueError("lease_seconds must be at least 1")
    connection.execute("BEGIN IMMEDIATE")
    try:
        result = connection.execute(
            """
            UPDATE leases SET expires_at = ?
            WHERE operation_id = ? AND instance_id = ? AND expires_at > ?
            """,
            (time.time() + lease_seconds, operation_id, instance_id, time.time()),
        )
        if result.rowcount != 1:
            raise ValueError(f"No active lease for {operation_id}/{instance_id}")
        connection.commit()
    except Exception:
        connection.rollback()
        raise


def finish_operation(
    connection: sqlite3.Connection,
    *,
    operation_id: str,
    instance_id: str,
    status: str,
    result_ref: str | None,
) -> None:
    if status not in FINISH_STATUSES:
        raise ValueError(f"Invalid finish status: {status}")
    now = utc_now()
    connection.execute("BEGIN IMMEDIATE")
    try:
        lease = connection.execute(
            "SELECT instance_id FROM leases WHERE operation_id = ? AND expires_at > ?",
            (operation_id, time.time()),
        ).fetchone()
        if lease is None or lease["instance_id"] != instance_id:
            raise ValueError(f"No matching active lease for {operation_id}/{instance_id}")
        connection.execute(
            """
            UPDATE instances SET status = ?, finished_at = ?, result_ref = ? WHERE id = ?
            """,
            (status, now, result_ref, instance_id),
        )
        connection.execute("DELETE FROM leases WHERE operation_id = ?", (operation_id,))
        connection.execute(
            """
            UPDATE operation_state SET status = ?, result_ref = ?, updated_at = ?
            WHERE operation_id = ?
            """,
            (status, result_ref, now, operation_id),
        )
        connection.commit()
    except Exception:
        connection.rollback()
        raise


def record_runtime(connection: sqlite3.Connection, kind: str, record: dict) -> None:
    encoded = canonical_json(record)
    if kind in {"evidence", "claim"}:
        record_id = record.get("id")
        if not isinstance(record_id, str) or not record_id:
            raise ValueError(f"{kind} record requires a non-empty id")
        table = "evidence" if kind == "evidence" else "claims"
        with connection:
            connection.execute(
                f"INSERT INTO {table}(id, record_json) VALUES(?, ?)",
                (record_id, encoded),
            )
        return
    if kind not in {"attempt", "diagnosis", "goal_change", "event"}:
        raise ValueError(f"Unsupported runtime record kind: {kind}")
    with connection:
        connection.execute(
            "INSERT INTO journal(kind, record_json) VALUES(?, ?)",
            (kind, encoded),
        )


def _decoded_rows(connection: sqlite3.Connection, query: str, parameters: tuple = ()) -> list[dict]:
    return [json.loads(row["record_json"]) for row in connection.execute(query, parameters)]


def _is_absolute_reference(value: str) -> bool:
    return Path(value).is_absolute() or PureWindowsPath(value).is_absolute()


def _portable_reference(value: object, label: str) -> str | None:
    if value is None:
        return None
    if not isinstance(value, str):
        raise ValueError(f"{label} must be a string or null")
    if _is_absolute_reference(value):
        raise ValueError(f"{label} must be portable, not absolute: {value}")
    return value


def portable_evidence_records(connection: sqlite3.Connection) -> list[dict]:
    allowed = {
        "id",
        "kind",
        "sha256",
        "locator",
        "artifact_ref",
        "producer_operation_id",
        "producer_instance_id",
        "summary",
    }
    result: list[dict] = []
    for record in _decoded_rows(connection, "SELECT record_json FROM evidence ORDER BY id"):
        portable = {key: record[key] for key in sorted(allowed) if key in record}
        for key in ("locator", "artifact_ref"):
            value = portable.get(key)
            if isinstance(value, str) and _is_absolute_reference(value):
                portable.pop(key)
        if not any(portable.get(key) for key in ("locator", "artifact_ref", "sha256")):
            raise ValueError(
                f"Evidence {record.get('id')} has no portable locator, artifact_ref, or sha256"
            )
        result.append(portable)
    return result


def checkpoint_payload(connection: sqlite3.Connection, workflow: dict) -> dict:
    from discovery import discovery_records, validate_discovery_state

    operation_state = []
    for row in connection.execute(
        """
        SELECT operation_id, status, last_instance_id, result_ref
        FROM operation_state ORDER BY operation_id
        """
    ):
        status = "INTERRUPTED" if row["status"] == "RUNNING" else row["status"]
        operation_state.append(
            {
                "operation_id": row["operation_id"],
                "status": status,
                "last_instance_id": row["last_instance_id"],
                "result_ref": _portable_reference(
                    row["result_ref"], f"Operation {row['operation_id']} result_ref"
                ),
            }
        )
    instances = []
    for row in connection.execute(
        """
        SELECT id, operation_id, status, agent_profile, result_ref
        FROM instances ORDER BY id
        """
    ):
        status = "INTERRUPTED" if row["status"] == "RUNNING" else row["status"]
        instances.append(
            {
                "id": row["id"],
                "operation_id": row["operation_id"],
                "status": status,
                "agent_profile": row["agent_profile"],
                "result_ref": _portable_reference(
                    row["result_ref"], f"Instance {row['id']} result_ref"
                ),
            }
        )
    payload = {
        "schema_version": SCHEMA_VERSION,
        "workflow_sha256": sha256_value(workflow),
        "workflow_revision": workflow.get("workflow_revision", 1),
        "operation_state": operation_state,
        "instances": instances,
        "evidence": portable_evidence_records(connection),
        "claims": _decoded_rows(connection, "SELECT record_json FROM claims ORDER BY id"),
        "attempts": _decoded_rows(
            connection, "SELECT record_json FROM journal WHERE kind = 'attempt' ORDER BY seq"
        ),
        "diagnoses": _decoded_rows(
            connection, "SELECT record_json FROM journal WHERE kind = 'diagnosis' ORDER BY seq"
        ),
        "goal_changes": _decoded_rows(
            connection, "SELECT record_json FROM journal WHERE kind = 'goal_change' ORDER BY seq"
        ),
    }
    signals = discovery_records(connection, "signal")
    proposals = discovery_records(connection, "proposal")
    errors = validate_discovery_state(
        workflow, signals, proposals,
        evidence_ids={record["id"] for record in payload["evidence"]},
        instances={record["id"]: record["operation_id"] for record in instances},
    )
    if errors:
        raise ValueError("Invalid discovery state: " + "; ".join(errors))
    # Omit empty extensions so pre-discovery v3 checkpoints round-trip unchanged.
    if signals:
        payload["signals"] = signals
    if proposals:
        payload["proposals"] = proposals
    return {**payload, "checkpoint_sha256": sha256_value(payload)}


def validate_checkpoint(checkpoint: dict, workflow: dict) -> None:
    from discovery import validate_discovery_state

    if checkpoint.get("schema_version") != SCHEMA_VERSION:
        raise ValueError(
            f"Expected checkpoint schema_version {SCHEMA_VERSION}, "
            f"found {checkpoint.get('schema_version')}"
        )
    supplied_hash = checkpoint.get("checkpoint_sha256")
    payload = {key: value for key, value in checkpoint.items() if key != "checkpoint_sha256"}
    if supplied_hash != sha256_value(payload):
        raise ValueError("checkpoint_sha256 does not match checkpoint contents")
    if checkpoint.get("workflow_sha256") != sha256_value(workflow):
        raise ValueError("Checkpoint was generated from a different workflow.json")
    required_lists = {
        "operation_state",
        "instances",
        "evidence",
        "claims",
        "attempts",
        "diagnoses",
        "goal_changes",
    }
    for key in required_lists:
        if not isinstance(checkpoint.get(key), list):
            raise ValueError(f"Checkpoint field {key} must be a list")
    known_ids = {operation.get("id") for operation in workflow["operations"]}
    operation_records = checkpoint["operation_state"]
    checkpoint_ids = {record.get("operation_id") for record in operation_records}
    unknown = checkpoint_ids - known_ids
    if unknown:
        raise ValueError("Checkpoint references unknown operations: " + ", ".join(sorted(unknown)))
    if checkpoint_ids != known_ids:
        missing = known_ids - checkpoint_ids
        raise ValueError("Checkpoint is missing operations: " + ", ".join(sorted(missing)))
    if len(checkpoint_ids) != len(operation_records):
        raise ValueError("Checkpoint contains duplicate operation_state records")
    for record in operation_records:
        if record.get("status") not in OPERATION_STATUSES:
            raise ValueError(
                f"Checkpoint operation {record.get('operation_id')} has invalid status: {record.get('status')}"
            )
    instance_ids: set[str] = set()
    for record in checkpoint["instances"]:
        instance_id = record.get("id")
        if not isinstance(instance_id, str) or not instance_id:
            raise ValueError("Checkpoint instance requires a non-empty id")
        if instance_id in instance_ids:
            raise ValueError(f"Checkpoint contains duplicate instance id: {instance_id}")
        instance_ids.add(instance_id)
        if record.get("operation_id") not in known_ids:
            raise ValueError(
                f"Checkpoint instance {instance_id} references unknown operation {record.get('operation_id')}"
            )
        if record.get("status") not in OPERATION_STATUSES:
            raise ValueError(
                f"Checkpoint instance {instance_id} has invalid status: {record.get('status')}"
            )
    for key in ("evidence", "claims"):
        ids: set[str] = set()
        for record in checkpoint[key]:
            record_id = record.get("id")
            if not isinstance(record_id, str) or not record_id:
                raise ValueError(f"Checkpoint {key} record requires a non-empty id")
            if record_id in ids:
                raise ValueError(f"Checkpoint contains duplicate {key} id: {record_id}")
            ids.add(record_id)

    for key in ("signals", "proposals"):
        if key in checkpoint and not isinstance(checkpoint[key], list):
            raise ValueError(f"Checkpoint field {key} must be a list")
    errors = validate_discovery_state(
        workflow, checkpoint.get("signals", []), checkpoint.get("proposals", []),
        evidence_ids={record["id"] for record in checkpoint["evidence"]},
        instances={record["id"]: record["operation_id"] for record in checkpoint["instances"]},
    )
    if errors:
        raise ValueError("Invalid checkpoint discovery state: " + "; ".join(errors))


def runtime_has_progress(connection: sqlite3.Connection) -> bool:
    if connection.execute("SELECT 1 FROM instances LIMIT 1").fetchone():
        return True
    if connection.execute("SELECT 1 FROM evidence LIMIT 1").fetchone():
        return True
    if connection.execute("SELECT 1 FROM claims LIMIT 1").fetchone():
        return True
    if connection.execute("SELECT 1 FROM journal LIMIT 1").fetchone():
        return True
    return bool(
        connection.execute(
            "SELECT 1 FROM operation_state WHERE status != 'PENDING' LIMIT 1"
        ).fetchone()
    )


def restore_checkpoint(connection: sqlite3.Connection, checkpoint: dict, workflow: dict) -> None:
    validate_checkpoint(checkpoint, workflow)
    if runtime_has_progress(connection):
        raise ValueError("Runtime contains progress; refusing to overwrite it")
    now = utc_now()
    with connection:
        connection.execute("DELETE FROM leases")
        connection.execute("DELETE FROM instances")
        connection.execute("DELETE FROM evidence")
        connection.execute("DELETE FROM claims")
        connection.execute("DELETE FROM journal")
        connection.execute("DELETE FROM operation_state")
        for record in checkpoint.get("operation_state", []):
            status = "INTERRUPTED" if record.get("status") == "RUNNING" else record.get("status")
            connection.execute(
                """
                INSERT INTO operation_state(
                    operation_id, status, last_instance_id, result_ref, updated_at
                ) VALUES(?, ?, ?, ?, ?)
                """,
                (
                    record.get("operation_id"),
                    status,
                    record.get("last_instance_id"),
                    record.get("result_ref"),
                    now,
                ),
            )
        for record in checkpoint.get("instances", []):
            status = "INTERRUPTED" if record.get("status") == "RUNNING" else record.get("status")
            connection.execute(
                """
                INSERT INTO instances(id, operation_id, status, agent_profile, result_ref)
                VALUES(?, ?, ?, ?, ?)
                """,
                (
                    record.get("id"),
                    record.get("operation_id"),
                    status,
                    record.get("agent_profile"),
                    record.get("result_ref"),
                ),
            )
        for table, key in (("evidence", "evidence"), ("claims", "claims")):
            for record in checkpoint.get(key, []):
                connection.execute(
                    f"INSERT INTO {table}(id, record_json) VALUES(?, ?)",
                    (record.get("id"), canonical_json(record)),
                )
        for kind, key in (
            ("attempt", "attempts"),
            ("diagnosis", "diagnoses"),
            ("goal_change", "goal_changes"),
            ("signal", "signals"),
            ("proposal", "proposals"),
        ):
            for record in checkpoint.get(key, []):
                connection.execute(
                    "INSERT INTO journal(kind, record_json) VALUES(?, ?)",
                    (kind, canonical_json(record)),
                )
    sync_operations(connection, workflow)


def portable_evidence_index(connection: sqlite3.Connection) -> list[dict]:
    allowed = {
        "id",
        "kind",
        "sha256",
        "locator",
        "artifact_ref",
        "producer_operation_id",
        "producer_instance_id",
    }
    return [
        {key: record[key] for key in sorted(allowed) if key in record}
        for record in portable_evidence_records(connection)
    ]
