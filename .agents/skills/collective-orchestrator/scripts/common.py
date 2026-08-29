#!/usr/bin/env python3
"""Shared helpers for collective-orchestrator scripts."""

from __future__ import annotations

import json
import hashlib
import os
import tempfile
from pathlib import Path
from typing import Iterable


SCHEMA_VERSION = 3
DEFAULT_OPERATOR_MODEL = "gpt-5.6-sol"
DEFAULT_OPERATOR_REASONING_EFFORT = "medium"
OPERATION_STATUSES = {
    "PENDING",
    "RUNNING",
    "INTERRUPTED",
    "BLOCKED",
    "DONE",
    "STOPPED",
    "REJECTED",
}
CLAIM_STATUSES = {"UNVERIFIED", "SUPPORTED", "VERIFIED", "REJECTED"}
CONFIDENCE_LEVELS = {"low", "medium", "high"}
EXECUTION_CLASSES = {"epistemic", "workspace_write", "elevated"}
VERIFICATION_MODES = {"none", "fresh_context", "deterministic", "mixed"}
DIAGNOSIS_DECISIONS = {"continue", "fork", "stop", "ask"}


def operator_defaults(workflow: dict) -> dict[str, str]:
    configured = workflow.get("operator_defaults", {})
    if not isinstance(configured, dict):
        configured = {}
    model = configured.get("model", DEFAULT_OPERATOR_MODEL)
    reasoning_effort = configured.get(
        "reasoning_effort", DEFAULT_OPERATOR_REASONING_EFFORT
    )
    return {"model": model, "reasoning_effort": reasoning_effort}


def canonical_json(value: object) -> str:
    return json.dumps(value, ensure_ascii=False, sort_keys=True, separators=(",", ":"))


def sha256_value(value: object) -> str:
    return hashlib.sha256(canonical_json(value).encode("utf-8")).hexdigest()


def write_json_atomic(path: Path, value: object) -> None:
    write_text_atomic(
        path,
        json.dumps(value, ensure_ascii=False, sort_keys=True, indent=2) + "\n",
    )


def write_text_atomic(path: Path, content: str) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    temporary_path: Path | None = None
    try:
        with tempfile.NamedTemporaryFile(
            mode="w",
            encoding="utf-8",
            dir=path.parent,
            prefix=f".{path.name}.",
            delete=False,
        ) as handle:
            handle.write(content)
            temporary_path = Path(handle.name)
        os.replace(temporary_path, path)
    finally:
        if temporary_path is not None and temporary_path.exists():
            temporary_path.unlink()


def load_json(path: Path) -> dict:
    if not path.exists():
        raise ValueError(f"Missing file: {path}")
    try:
        value = json.loads(path.read_text(encoding="utf-8"))
    except json.JSONDecodeError as exc:
        raise ValueError(f"Invalid JSON in {path}: {exc}") from exc
    if not isinstance(value, dict):
        raise ValueError(f"Expected JSON object in {path}")
    return value


def load_workflow(root: Path) -> dict:
    workflow = load_json(root / ".collective" / "workflow.json")
    if workflow.get("schema_version") != SCHEMA_VERSION:
        raise ValueError(
            f"Expected workflow schema_version {SCHEMA_VERSION}, "
            f"found {workflow.get('schema_version')}"
        )
    operations = workflow.get("operations")
    if not isinstance(operations, list):
        raise ValueError("workflow.json field operations must be a list")
    return workflow


def load_jsonl(path: Path) -> list[dict]:
    if not path.exists():
        raise ValueError(f"Missing file: {path}")
    records: list[dict] = []
    for line_no, raw in enumerate(path.read_text(encoding="utf-8").splitlines(), start=1):
        if not raw.strip():
            continue
        try:
            value = json.loads(raw)
        except json.JSONDecodeError as exc:
            raise ValueError(f"Invalid JSON in {path}:{line_no}: {exc}") from exc
        if not isinstance(value, dict):
            raise ValueError(f"Expected object in {path}:{line_no}")
        records.append(value)
    return records


def unique_ids(records: Iterable[dict], label: str) -> list[str]:
    errors: list[str] = []
    seen: set[str] = set()
    for index, record in enumerate(records, start=1):
        record_id = record.get("id")
        if not isinstance(record_id, str) or not record_id.strip():
            errors.append(f"{label} record {index} has missing or invalid id")
            continue
        if record_id in seen:
            errors.append(f"Duplicate {label} id: {record_id}")
        seen.add(record_id)
    return errors


def index_by_id(records: Iterable[dict]) -> dict[str, dict]:
    index: dict[str, dict] = {}
    for record in records:
        record_id = record.get("id")
        if isinstance(record_id, str) and record_id:
            index[record_id] = record
    return index
