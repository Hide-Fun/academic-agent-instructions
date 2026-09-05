#!/usr/bin/env python3
"""Validate operation contracts and their dependency graph."""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

from common import (
    EXECUTION_CLASSES,
    VERIFICATION_MODES,
    index_by_id,
    load_workflow,
    unique_ids,
)

REQUIRED_FIELDS = {
    "id",
    "objective",
    "capabilities",
    "evidence_requirements",
    "verification",
    "dependencies",
    "parallel_safe",
    "execution_class",
    "stop_conditions",
    "output_contract",
}


def validate_operation(operation: dict, known_ids: set[str]) -> list[str]:
    errors: list[str] = []
    operation_id = str(operation.get("id", "<unknown>"))
    missing = REQUIRED_FIELDS - set(operation)
    if missing:
        errors.append(f"Operation {operation_id} missing fields: {sorted(missing)}")
        return errors

    if not isinstance(operation["objective"], str) or not operation["objective"].strip():
        errors.append(f"Operation {operation_id} has an empty objective")

    capabilities = operation["capabilities"]
    if not isinstance(capabilities, list) or not all(isinstance(item, str) and item for item in capabilities):
        errors.append(f"Operation {operation_id} capabilities must be a list of non-empty strings")
        capabilities = []

    execution_class = operation["execution_class"]
    if execution_class not in EXECUTION_CLASSES:
        errors.append(f"Operation {operation_id} has invalid execution_class: {execution_class}")

    if execution_class == "epistemic":
        forbidden = {"workspace.write", "external.write", "credential.use"}.intersection(capabilities)
        if forbidden:
            errors.append(
                f"Operation {operation_id} is epistemic but requests mutating/elevated capabilities: {sorted(forbidden)}"
            )
    if execution_class == "workspace_write" and "external.write" in capabilities:
        errors.append(f"Operation {operation_id} requests external.write but is not elevated")
    if execution_class != "elevated" and "credential.use" in capabilities:
        errors.append(f"Operation {operation_id} requests credential.use but is not elevated")

    evidence_requirements = operation["evidence_requirements"]
    if not isinstance(evidence_requirements, list):
        errors.append(f"Operation {operation_id} evidence_requirements must be a list")
    else:
        for index, requirement in enumerate(evidence_requirements, start=1):
            if not isinstance(requirement, dict):
                errors.append(f"Operation {operation_id} evidence requirement {index} must be an object")
                continue
            for field in ("kind", "minimum", "criterion"):
                if field not in requirement:
                    errors.append(
                        f"Operation {operation_id} evidence requirement {index} missing field: {field}"
                    )
            minimum = requirement.get("minimum")
            if not isinstance(minimum, int) or minimum < 0:
                errors.append(
                    f"Operation {operation_id} evidence requirement {index} minimum must be a non-negative integer"
                )

    verification = operation["verification"]
    if not isinstance(verification, dict):
        errors.append(f"Operation {operation_id} verification must be an object")
    else:
        required = verification.get("required")
        mode = verification.get("mode")
        if not isinstance(required, bool):
            errors.append(f"Operation {operation_id} verification.required must be boolean")
        if mode not in VERIFICATION_MODES:
            errors.append(f"Operation {operation_id} has invalid verification mode: {mode}")
        if required is True and mode == "none":
            errors.append(f"Operation {operation_id} requires verification but mode is none")
        if required is False and mode in {"fresh_context", "mixed"}:
            errors.append(
                f"Operation {operation_id} uses independent verification mode but verification.required is false"
            )

    dependencies = operation["dependencies"]
    if not isinstance(dependencies, list) or not all(isinstance(item, str) for item in dependencies):
        errors.append(f"Operation {operation_id} dependencies must be a list of operation IDs")
    else:
        for dependency in dependencies:
            if dependency == operation_id:
                errors.append(f"Operation {operation_id} depends on itself")
            elif dependency not in known_ids:
                errors.append(f"Operation {operation_id} depends on unknown operation {dependency}")

    if not isinstance(operation["parallel_safe"], bool):
        errors.append(f"Operation {operation_id} parallel_safe must be boolean")

    if not isinstance(operation["stop_conditions"], list) or not all(
        isinstance(item, str) and item.strip() for item in operation["stop_conditions"]
    ):
        errors.append(f"Operation {operation_id} stop_conditions must be a list of non-empty strings")

    if not isinstance(operation["output_contract"], str) or not operation["output_contract"].strip():
        errors.append(f"Operation {operation_id} has an empty output_contract")

    return errors


def find_cycle(operations: dict[str, dict]) -> list[str] | None:
    visiting: set[str] = set()
    visited: set[str] = set()
    path: list[str] = []

    def visit(operation_id: str) -> list[str] | None:
        if operation_id in visiting:
            start = path.index(operation_id)
            return path[start:] + [operation_id]
        if operation_id in visited:
            return None
        visiting.add(operation_id)
        path.append(operation_id)
        for dependency in operations[operation_id].get("dependencies", []):
            if dependency in operations:
                cycle = visit(dependency)
                if cycle:
                    return cycle
        path.pop()
        visiting.remove(operation_id)
        visited.add(operation_id)
        return None

    for operation_id in operations:
        cycle = visit(operation_id)
        if cycle:
            return cycle
    return None


def main() -> None:
    from discovery import validate_discovery_workflow

    parser = argparse.ArgumentParser()
    parser.add_argument("--root", default=".")
    args = parser.parse_args()

    root = Path(args.root).resolve()
    errors: list[str] = []

    try:
        workflow = load_workflow(root)
        operations = workflow["operations"]
    except ValueError as exc:
        print("PLAN VALIDATION: FAIL")
        print(f"ERROR: {exc}")
        sys.exit(1)

    revision = workflow.get("workflow_revision")
    if not isinstance(revision, int) or revision < 1:
        errors.append("workflow_revision must be a positive integer")
    budget = workflow.get("progress_budget_per_blocker")
    if not isinstance(budget, int) or budget < 1:
        errors.append("progress_budget_per_blocker must be a positive integer")
    defaults = workflow.get("operator_defaults")
    if defaults is not None:
        if not isinstance(defaults, dict):
            errors.append("operator_defaults must be an object")
        else:
            model = defaults.get("model")
            effort = defaults.get("reasoning_effort")
            if not isinstance(model, str) or not model.strip():
                errors.append("operator_defaults.model must be a non-empty string")
            if not isinstance(effort, str) or not effort.strip():
                errors.append(
                    "operator_defaults.reasoning_effort must be a non-empty string"
                )
    baseline = workflow.get("baseline")
    if not isinstance(baseline, dict):
        errors.append("baseline must be an object")
    else:
        for field in ("goal", "success_criteria", "constraints"):
            if not isinstance(baseline.get(field), str) or not baseline[field].strip():
                errors.append(f"baseline.{field} must be a non-empty string")
        non_goals = baseline.get("non_goals")
        if not isinstance(non_goals, list) or not all(
            isinstance(item, str) and item.strip() for item in non_goals
        ):
            errors.append("baseline.non_goals must be a list of non-empty strings")

    errors.extend(validate_discovery_workflow(workflow))
    errors.extend(unique_ids(operations, "operation"))
    operation_index = index_by_id(operations)
    known_ids = set(operation_index)

    for operation in operations:
        errors.extend(validate_operation(operation, known_ids))

    if not errors:
        cycle = find_cycle(operation_index)
        if cycle:
            errors.append(f"Dependency cycle detected: {' -> '.join(cycle)}")

    if errors:
        print("PLAN VALIDATION: FAIL")
        for error in errors:
            print(f"ERROR: {error}")
        sys.exit(1)

    print(f"PLAN VALIDATION: PASS ({len(operations)} operations)")


if __name__ == "__main__":
    main()
