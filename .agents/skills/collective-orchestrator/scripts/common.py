#!/usr/bin/env python3
"""Shared helpers for collective-orchestrator scripts."""

from __future__ import annotations

import json
from pathlib import Path
from typing import Iterable


OPERATION_STATUSES = {"PENDING", "RUNNING", "BLOCKED", "DONE", "STOPPED", "REJECTED"}
CLAIM_STATUSES = {"UNVERIFIED", "SUPPORTED", "VERIFIED", "REJECTED"}
CONFIDENCE_LEVELS = {"low", "medium", "high"}
EXECUTION_CLASSES = {"epistemic", "workspace_write", "elevated"}
VERIFICATION_MODES = {"none", "fresh_context", "deterministic", "mixed"}
DIAGNOSIS_DECISIONS = {"continue", "fork", "stop", "ask"}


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
