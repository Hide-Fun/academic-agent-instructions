#!/usr/bin/env python3
"""List operations whose dependencies are complete and that are ready to run."""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

from common import load_workflow, operator_defaults
from runtime_store import (
    connect_runtime,
    operation_statuses,
    release_expired_leases,
    sync_operations,
)


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--root", default=".")
    parser.add_argument("--json", action="store_true")
    args = parser.parse_args()

    root = Path(args.root).resolve()
    try:
        workflow = load_workflow(root)
        operations = workflow["operations"]
        defaults = operator_defaults(workflow)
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

    runnable: list[dict] = []

    for operation in operations:
        if statuses.get(operation.get("id")) not in {"PENDING", "INTERRUPTED"}:
            continue
        dependencies = operation.get("dependencies", [])
        if not isinstance(dependencies, list):
            continue
        if all(statuses.get(dependency) == "DONE" for dependency in dependencies):
            runnable.append(
                {
                    "id": operation.get("id"),
                    "objective": operation.get("objective"),
                    "execution_class": operation.get("execution_class"),
                    "parallel_safe": operation.get("parallel_safe"),
                    "capabilities": operation.get("capabilities", []),
                    "runtime_status": statuses.get(operation.get("id")),
                    "model": defaults["model"],
                    "reasoning_effort": defaults["reasoning_effort"],
                }
            )

    if args.json:
        print(json.dumps(runnable, ensure_ascii=False, indent=2))
        return

    if not runnable:
        print("No runnable operations.")
        return

    for item in runnable:
        profile = "collective_readonly" if item["execution_class"] == "epistemic" else "collective_workspace"
        if item["execution_class"] == "elevated":
            profile = "runtime-approval-required"
        parallel = "parallel-safe" if item["parallel_safe"] else "serialize"
        print(f"{item['id']}\t{profile}\t{parallel}\t{item['objective']}")


if __name__ == "__main__":
    main()
