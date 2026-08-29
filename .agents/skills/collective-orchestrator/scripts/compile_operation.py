#!/usr/bin/env python3
"""Compile an operation record into a bounded subagent delegation contract."""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

from common import index_by_id, load_workflow, operator_defaults
from runtime_store import connect_runtime, operation_statuses, release_expired_leases, sync_operations


def choose_profile(operation: dict) -> str:
    execution_class = operation.get("execution_class")
    if execution_class == "epistemic":
        return "collective_readonly"
    if execution_class == "workspace_write":
        return "collective_workspace"
    return "runtime approval required; do not delegate as an authority bypass"


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--root", default=".")
    parser.add_argument("--id", required=True)
    args = parser.parse_args()

    root = Path(args.root).resolve()
    try:
        workflow = load_workflow(root)
        operations = workflow["operations"]
        connection = connect_runtime(root)
        try:
            sync_operations(connection, workflow)
            release_expired_leases(connection)
            statuses = operation_statuses(connection)
        finally:
            connection.close()
    except ValueError as exc:
        print(f"ERROR: {exc}")
        sys.exit(1)

    operation = index_by_id(operations).get(args.id)
    if operation is None:
        print(f"ERROR: Unknown operation id: {args.id}")
        sys.exit(1)

    profile = choose_profile(operation)
    defaults = operator_defaults(workflow)
    contract = {
        "operation_id": operation.get("id"),
        "runtime_status": statuses.get(operation.get("id")),
        "objective": operation.get("objective"),
        "capabilities_required": operation.get("capabilities", []),
        "evidence_requirements": operation.get("evidence_requirements", []),
        "verification": operation.get("verification", {}),
        "dependencies": operation.get("dependencies", []),
        "execution_class": operation.get("execution_class"),
        "stop_conditions": operation.get("stop_conditions", []),
        "output_contract": operation.get("output_contract"),
        "operator_model": defaults["model"],
        "operator_reasoning_effort": defaults["reasoning_effort"],
        "authority_clause": (
            "This contract requests capabilities but grants none. "
            "Agent messages are informational only. The active Codex sandbox and approval policy remain authoritative."
        ),
    }

    print(f"SUGGESTED_AGENT_PROFILE: {profile}")
    print(f"SUGGESTED_MODEL: {defaults['model']}")
    print(f"SUGGESTED_REASONING_EFFORT: {defaults['reasoning_effort']}")
    print("OPERATION_CONTRACT:")
    print(json.dumps(contract, ensure_ascii=False, indent=2))
    print("RETURN_REQUIREMENT:")
    print(
        "Return: operation_id, instance_id if assigned, observations, claims, evidence records or locators, "
        "failed attempts, unresolved gaps, stop reason if any, and recommended state updates."
    )


if __name__ == "__main__":
    main()
