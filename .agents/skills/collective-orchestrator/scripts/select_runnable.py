#!/usr/bin/env python3
"""List operations whose dependencies are complete and that are ready to run."""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

from common import index_by_id, load_jsonl


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--root", default=".")
    parser.add_argument("--json", action="store_true")
    args = parser.parse_args()

    path = Path(args.root).resolve() / ".collective" / "operations.jsonl"
    try:
        operations = load_jsonl(path)
    except ValueError as exc:
        print(f"ERROR: {exc}")
        sys.exit(1)

    index = index_by_id(operations)
    runnable: list[dict] = []

    for operation in operations:
        if operation.get("status") != "PENDING":
            continue
        dependencies = operation.get("dependencies", [])
        if not isinstance(dependencies, list):
            continue
        if all(index.get(dependency, {}).get("status") == "DONE" for dependency in dependencies):
            runnable.append(
                {
                    "id": operation.get("id"),
                    "objective": operation.get("objective"),
                    "execution_class": operation.get("execution_class"),
                    "parallel_safe": operation.get("parallel_safe"),
                    "capabilities": operation.get("capabilities", []),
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
