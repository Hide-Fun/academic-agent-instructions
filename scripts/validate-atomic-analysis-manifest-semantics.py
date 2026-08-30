#!/usr/bin/env python3
"""Validate machine-checkable semantic invariants of atomic-analysis manifests.

This complements the structural manifest/package validators.  It does not prove
that natural-language manifest statements are semantically equivalent to the
referenced source code; that remains an independent human-review obligation.
"""

from __future__ import annotations

import argparse
import csv
import hashlib
import json
import re
import sys
from collections import Counter, defaultdict
from pathlib import Path
from typing import Any


DENYLIST = (
    "Review and apply a bound atomic analysis family",
    "Review bound atomic analysis operations safely",
    "Review the mechanically assigned",
    "Review one source-confirmed operation",
    "A role-addressed input object",
    "Apply only the bound source-confirmed operation",
    "No joined create-new operation",
    "Semantic package review remains required.",
    "Requires semantic compatibility review before use.",
    "Resolve source context item context-",
    "semantic_acceptance: not_claimed",
)
MODULE_PREFIX = {"preprocessing": "PREP", "visualization": "VIZ", "statistics": "STAT"}
MODULE_ORDER = ("preprocessing", "statistics", "visualization")
CRITICAL_STAT = ("experimental_unit", "replicate_structure", "block_role", "comparison_family")
ACCEPTED_REVIEW = {"accepted", "complete", "completed", "not_applicable", "resolved"}
RESOLVED_CONFLICT = {"resolved", "selected", "branched", "separate_family", "superseded_or_unadopted"}
SHA256_RE = re.compile(r"[0-9a-f]{64}")


class Diagnostics:
    def __init__(self) -> None:
        self.items: set[tuple[str, str, str]] = set()

    def add(self, path: str, rule: str, message: str) -> None:
        self.items.add((path, rule, message.replace("\n", " ")))

    def emit(self) -> None:
        for path, rule, message in sorted(self.items):
            print(f"{path}:{rule}:{message}")


def digest(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def load_json(path: Path, diagnostics: Diagnostics, label: str) -> Any | None:
    try:
        return json.loads(path.read_text(encoding="utf-8"))
    except (OSError, UnicodeError, json.JSONDecodeError) as exc:
        diagnostics.add(path.as_posix(), "input-json", f"cannot read {label}: {exc.__class__.__name__}")
        return None


def load_tsv(path: Path, diagnostics: Diagnostics, label: str) -> list[dict[str, str]]:
    try:
        with path.open(newline="", encoding="utf-8") as handle:
            reader = csv.DictReader(handle, delimiter="\t")
            rows = list(reader)
    except (OSError, UnicodeError, csv.Error) as exc:
        diagnostics.add(path.as_posix(), "input-tsv", f"cannot read {label}: {exc.__class__.__name__}")
        return []
    if not reader.fieldnames or any(None in row for row in rows):
        diagnostics.add(path.as_posix(), "input-tsv", f"malformed {label}")
        return []
    return rows


def walk_strings(value: Any, path: str = "manifest") -> list[tuple[str, str]]:
    found: list[tuple[str, str]] = []
    if isinstance(value, str):
        found.append((path, value))
    elif isinstance(value, list):
        for index, child in enumerate(value):
            found.extend(walk_strings(child, f"{path}[{index}]"))
    elif isinstance(value, dict):
        for key in sorted(value):
            found.extend(walk_strings(value[key], f"{path}.{key}"))
    return found


def resolve_dot_path(root: Any, path: str) -> tuple[bool, Any]:
    value = root
    for part in path.split("."):
        if isinstance(value, dict) and part in value:
            value = value[part]
        elif isinstance(value, list) and part.isdigit() and int(part) < len(value):
            value = value[int(part)]
        else:
            return False, None
    return True, value


def role_objects(contract: Any) -> dict[str, dict[str, Any]]:
    if not isinstance(contract, dict):
        return {}
    candidate = contract.get("roles", contract)
    if not isinstance(candidate, dict):
        return {}
    return {str(key): value for key, value in candidate.items() if isinstance(value, dict)}


def normalized_role(role: dict[str, Any]) -> tuple[tuple[str, ...], tuple[str, ...]]:
    columns = role.get("required_columns", [])
    key = role.get("unique_key", [])
    if isinstance(columns, str):
        columns = [columns]
    if isinstance(key, str):
        key = [key]
    return tuple(columns) if isinstance(columns, list) else (), tuple(key) if isinstance(key, list) else ()


def expected_source_id(repository_id: str, relative_path: str, content_sha256: str) -> str:
    identity = "\0".join((repository_id, relative_path, content_sha256))
    return "source-" + hashlib.sha256(identity.encode()).hexdigest()[:16]


def author_items(manifest: dict[str, Any]) -> dict[str, list[dict[str, Any]]]:
    result: dict[str, list[dict[str, Any]]] = {}
    for module_name, module in manifest.get("modules", {}).items():
        if isinstance(module, dict) and isinstance(module.get("author_input_needed"), list):
            for item in module["author_input_needed"]:
                if isinstance(item, dict) and isinstance(item.get("path"), str):
                    result.setdefault(item["path"], []).append(item)
    return result


def null_design_paths(value: Any, prefix: str = "design_parameters") -> list[str]:
    if value is None:
        return [prefix]
    if isinstance(value, dict):
        return [
            path
            for key in sorted(value)
            for path in null_design_paths(value[key], f"{prefix}.{key}")
        ]
    if isinstance(value, list):
        return [
            path
            for index, child in enumerate(value)
            for path in null_design_paths(child, f"{prefix}.{index}")
        ]
    return []


def validate_module_semantics(relative: str, manifest: dict[str, Any], diagnostics: Diagnostics) -> None:
    modules = manifest.get("modules")
    if not isinstance(modules, dict):
        diagnostics.add(relative, "module-contract", "modules must be an object")
        return
    applicable: list[tuple[str, dict[str, Any]]] = []
    for name in MODULE_ORDER:
        module = modules.get(name)
        if not isinstance(module, dict) or module.get("applicability") != "applicable":
            continue
        applicable.append((name, module))
        for field in ("input_contract", "output_contract"):
            contract = module.get(field)
            roles = role_objects(contract)
            if not isinstance(contract, dict) or not contract or not roles:
                diagnostics.add(relative, "module-contract", f"modules.{name}.{field} requires nonempty semantic role objects")
        inferred_tabular = any(
            normalized_role(role)[0] or normalized_role(role)[1]
            for role in role_objects(module.get("input_contract")).values()
        ) or any(
            normalized_role(role)[0] or normalized_role(role)[1]
            for role in role_objects(module.get("output_contract")).values()
        )
        if inferred_tabular and not module.get("column_roles"):
            diagnostics.add(relative, "column-roles", f"modules.{name}.column_roles is empty for a deterministically tabular contract")

    for (left_name, left), (right_name, right) in zip(applicable, applicable[1:]):
        outputs = role_objects(left.get("output_contract"))
        inputs = role_objects(right.get("input_contract"))
        shared = sorted(set(outputs) & set(inputs))
        if not shared:
            diagnostics.add(relative, "module-handoff", f"{left_name} output and {right_name} input have no shared semantic role")
            continue
        for role_name in shared:
            if normalized_role(outputs[role_name]) != normalized_role(inputs[role_name]):
                diagnostics.add(relative, "module-handoff", f"role {role_name} differs in required_columns or unique_key between {left_name} and {right_name}")

    statistics = modules.get("statistics")
    if not isinstance(statistics, dict) or statistics.get("applicability") != "applicable":
        return
    design = statistics.get("design_parameters")
    if not isinstance(design, dict):
        diagnostics.add(relative, "stat-design", "modules.statistics.design_parameters must be an object")
        return
    readiness = statistics.get("execution_readiness")
    readiness = readiness if isinstance(readiness, dict) else {}
    blocked_by = readiness.get("blocked_by") if isinstance(readiness.get("blocked_by"), list) else []
    inputs = author_items(manifest)
    for key in CRITICAL_STAT:
        path = f"design_parameters.{key}"
        if key not in design:
            diagnostics.add(relative, "stat-design", f"missing critical statistics field {path}")
            continue
        value = design[key]
        if isinstance(value, dict) and value.get("status") == "not_applicable":
            if not isinstance(value.get("rationale"), str) or not value["rationale"].strip():
                diagnostics.add(relative, "stat-design", f"{path} not_applicable requires a rationale")
    unresolved_design = null_design_paths(design)
    for path in unresolved_design:
        matching = inputs.get(path, [])
        if len(matching) != 1 or not str(matching[0].get("question", "")).startswith("AUTHOR_INPUT_NEEDED: "):
            diagnostics.add(relative, "stat-blocking", f"{path} null requires exactly one structured author-input item")
        ok, value = resolve_dot_path(statistics, path)
        if not ok or value is not None:
            diagnostics.add(relative, "stat-blocking", f"{path} must be an addressable null design leaf")
    if unresolved_design:
        if readiness.get("status") != "blocked":
            diagnostics.add(relative, "stat-blocking", "null statistics design fields require execution_readiness.status blocked")
        if len(blocked_by) != len(set(blocked_by)) or sorted(blocked_by) != sorted(unresolved_design):
            diagnostics.add(relative, "stat-blocking", "execution_readiness.blocked_by must exactly link all null statistics design fields")
    elif readiness.get("status") == "blocked" or blocked_by:
        diagnostics.add(relative, "stat-blocking", "blocked readiness requires unresolved design leaves and no other blocker paths")


def validate_variants_and_conflicts(relative: str, manifest: dict[str, Any], diagnostics: Diagnostics) -> list[str]:
    provenance = manifest.get("provenance")
    if not isinstance(provenance, dict):
        return []
    variants = provenance.get("implementation_variants")
    variants = variants if isinstance(variants, list) else []
    operations: list[str] = []
    for index, variant in enumerate(variants):
        if not isinstance(variant, dict):
            continue
        compatibility = variant.get("compatibility")
        if compatibility not in {"compatible", "distinct_contract"}:
            diagnostics.add(relative, "variant-resolution", f"implementation_variants[{index}] compatibility is unresolved")
        branch = variant.get("applicability")
        if not isinstance(branch, str) or not branch.strip() or "review" in branch.lower():
            diagnostics.add(relative, "variant-resolution", f"implementation_variants[{index}] requires an explicit applicability branch")
        evidence = variant.get("evidence_source_ids")
        if not isinstance(evidence, list) or not evidence:
            diagnostics.add(relative, "variant-resolution", f"implementation_variants[{index}] requires evidence_source_ids")
        ids = variant.get("operation_ids")
        if isinstance(ids, list):
            operations.extend(item for item in ids if isinstance(item, str))
    for operation_id, count in sorted(Counter(operations).items()):
        if count > 1:
            diagnostics.add(relative, "variant-membership", f"operation {operation_id} appears in {count} variants")

    items = author_items(manifest)
    modules = manifest.get("modules", {})
    for index, conflict in enumerate(provenance.get("parameter_conflicts", []) if isinstance(provenance.get("parameter_conflicts"), list) else []):
        if not isinstance(conflict, dict):
            continue
        status = conflict.get("resolution_status")
        resolution = conflict.get("resolution_or_author_question")
        if status in RESOLVED_CONFLICT:
            if not isinstance(resolution, str) or not resolution.strip():
                diagnostics.add(relative, "parameter-conflict", f"parameter_conflicts[{index}] resolved status requires an explicit resolution")
            continue
        if status != "author_input_required" or not isinstance(resolution, str) or not resolution.startswith("AUTHOR_INPUT_NEEDED: "):
            diagnostics.add(relative, "parameter-conflict", f"parameter_conflicts[{index}] has neither an explicit resolution nor a structured author question")
            continue
        parameter = conflict.get("semantic_parameter")
        linked: list[tuple[str, dict[str, Any]]] = []
        for module_name, module in modules.items() if isinstance(modules, dict) else []:
            if not isinstance(module, dict) or not isinstance(parameter, str):
                continue
            for prefix in ("design_parameters",):
                ok, value = resolve_dot_path(module, f"{prefix}.{parameter}")
                if module_name == "statistics" and ok and value is None:
                    linked.append((f"{prefix}.{parameter}", module))
        if len(linked) != 1:
            diagnostics.add(relative, "parameter-conflict", f"parameter_conflicts[{index}] unresolved execution-blocking parameter must link to one null statistics design path")
            continue
        path, module = linked[0]
        if len(items.get(path, [])) != 1:
            diagnostics.add(relative, "parameter-conflict", f"parameter_conflicts[{index}] null path requires one author-input item")
        readiness = module.get("execution_readiness", {})
        if not isinstance(readiness, dict) or readiness.get("status") != "blocked" or path not in readiness.get("blocked_by", []):
            diagnostics.add(relative, "parameter-conflict", f"parameter_conflicts[{index}] unresolved path requires blocking linkage")
    return operations


def validate_manifest(
    path: Path,
    root: Path,
    expected_family: str,
    rows: list[dict[str, str]],
    disallowed_operation_ids: set[str],
    bindings: dict[str, str],
    diagnostics: Diagnostics,
) -> dict[str, Any] | None:
    relative = path.relative_to(root).as_posix()
    data = load_json(path, diagnostics, "manifest")
    if not isinstance(data, dict):
        return None
    if path.stem != expected_family or data.get("name") != expected_family:
        diagnostics.add(relative, "family-name", "filename, manifest name, and catalog family must match")
    if data.get("bindings") != bindings:
        diagnostics.add(relative, "binding-hash", "manifest bindings do not match the supplied artifacts")
    for string_path, text in walk_strings(data):
        for phrase in DENYLIST:
            if phrase in text:
                diagnostics.add(relative, "scaffold-text", f"{string_path} contains forbidden scaffold phrase {phrase!r}")

    expected_rows = {row["operation_id"]: row for row in rows}
    coverage = data.get("operation_step_coverage")
    coverage = coverage if isinstance(coverage, list) else []
    covered = [item.get("operation_id") for item in coverage if isinstance(item, dict)]
    if Counter(covered) != Counter(expected_rows.keys()):
        diagnostics.add(relative, "operation-coverage", "operation_step_coverage multiset differs from active create_new provenance")
    leaked = sorted(set(item for item in covered if isinstance(item, str)) & disallowed_operation_ids)
    if leaked:
        diagnostics.add(relative, "operation-leak", f"blocked, excluded, or reuse operation IDs leaked into coverage: {', '.join(leaked)}")
    sources = data.get("provenance", {}).get("sources", []) if isinstance(data.get("provenance"), dict) else []
    source_by_id = {item.get("source_id"): item for item in sources if isinstance(item, dict)}
    for index, source in enumerate(sources):
        if not isinstance(source, dict):
            continue
        repository_id = source.get("repository_id")
        relative_path = source.get("relative_path")
        content_sha256 = source.get("content_sha256")
        portable = (
            isinstance(repository_id, str)
            and bool(repository_id)
            and "/" not in repository_id
            and "\\" not in repository_id
            and repository_id not in {".", ".."}
            and isinstance(relative_path, str)
            and bool(relative_path)
            and not relative_path.startswith(("/", "~"))
            and "\\" not in relative_path
            and ":" not in relative_path
            and all(part not in {"", ".", ".."} for part in relative_path.split("/"))
            and isinstance(content_sha256, str)
            and bool(SHA256_RE.fullmatch(content_sha256))
        )
        if not portable:
            diagnostics.add(relative, "source-portability", f"provenance.sources[{index}] has a non-portable locator or hash")
        elif source.get("source_id") != expected_source_id(repository_id, relative_path, content_sha256):
            diagnostics.add(relative, "source-binding", f"provenance.sources[{index}].source_id is not derived from its locator/hash")
    modules = data.get("modules", {}) if isinstance(data.get("modules"), dict) else {}
    step_ids = {
        step.get("id")
        for module in modules.values()
        if isinstance(module, dict)
        for step in module.get("steps", [])
        if isinstance(step, dict)
    }
    for index, item in enumerate(coverage):
        if not isinstance(item, dict) or item.get("operation_id") not in expected_rows:
            continue
        row = expected_rows[item["operation_id"]]
        ids = item.get("canonical_step_ids") if isinstance(item.get("canonical_step_ids"), list) else []
        prefix = row.get("module", "") + "-"
        if not ids or any(step not in step_ids or not str(step).startswith(prefix) for step in ids):
            diagnostics.add(relative, "step-support", f"coverage for {item['operation_id']} lacks a valid {row.get('module')} canonical step")
        evidence_ids = item.get("evidence_source_ids") if isinstance(item.get("evidence_source_ids"), list) else []
        matching = False
        for source_id in evidence_ids:
            source = source_by_id.get(source_id)
            if isinstance(source, dict) and (
                source.get("repository_id"), source.get("relative_path"), source.get("content_sha256")
            ) == (row.get("repo_root"), row.get("relative_path"), row.get("content_sha256")):
                matching = True
        if not matching:
            diagnostics.add(relative, "source-binding", f"coverage for {item['operation_id']} lacks its provenance locator/hash evidence")
    referenced_steps = {
        step
        for item in coverage
        if isinstance(item, dict) and isinstance(item.get("canonical_step_ids"), list)
        for step in item["canonical_step_ids"]
        if isinstance(step, str)
    }
    missing_step_support = sorted(step for step in step_ids if isinstance(step, str) and step not in referenced_steps)
    if missing_step_support:
        diagnostics.add(relative, "step-support", f"canonical steps lack operation evidence: {', '.join(missing_step_support)}")

    variant_operations = validate_variants_and_conflicts(relative, data, diagnostics)
    if Counter(variant_operations) != Counter(expected_rows.keys()):
        diagnostics.add(relative, "variant-membership", "implementation variant operation multiset differs from active create_new provenance")

    steps = [
        step
        for module in modules.values()
        if isinstance(module, dict)
        for step in module.get("steps", [])
        if isinstance(step, dict)
    ]
    # Shared input roles and safety gates are often intentional (for example,
    # multiple drawing layers over the same prepared table).  Field-level
    # duplication cannot establish a generic scaffold.  Reject an identical
    # complete semantic description plus parameters instead; the denylist
    # above independently rejects known unauthored scaffold phrases.
    semantic_fields = ("title", "input", "operation", "output", "condition", "stop", "parameters")
    signatures = Counter(
        json.dumps({field: step.get(field) for field in semantic_fields}, sort_keys=True, ensure_ascii=False)
        for step in steps
    )
    for signature, count in sorted(signatures.items()):
        if count > 1:
            title = json.loads(signature).get("title")
            diagnostics.add(relative, "generic-step", f"complete semantic step {title!r} is repeated {count} times")
    validate_module_semantics(relative, data, diagnostics)
    return data


def validate_roster(
    path: Path,
    roster: Any,
    expected: dict[str, list[dict[str, str]]],
    manifests: dict[str, dict[str, Any]],
    diagnostics: Diagnostics,
) -> None:
    relative = path.as_posix()
    families = roster.get("families") if isinstance(roster, dict) else None
    if not isinstance(families, list):
        diagnostics.add(relative, "review-roster", "review roster must contain a families array")
        return
    by_family: dict[str, dict[str, Any]] = {}
    for item in families:
        if isinstance(item, dict) and isinstance(item.get("family"), str):
            if item["family"] in by_family:
                diagnostics.add(relative, "review-roster", f"duplicate roster family {item['family']}")
            by_family[item["family"]] = item
    if set(by_family) != set(expected):
        diagnostics.add(relative, "review-roster", "review roster family set differs from catalog create_new set")
    for family in sorted(set(expected) & set(by_family)):
        item = by_family[family]
        if item.get("semantic_acceptance") != "accepted":
            diagnostics.add(relative, "semantic-acceptance", f"{family} semantic_acceptance must be accepted")
        expected_ops = sorted(row["operation_id"] for row in expected[family])
        if sorted(item.get("operation_ids", [])) != expected_ops:
            diagnostics.add(relative, "review-roster", f"{family} operation_ids differ from active provenance")
        reviews = item.get("review_items")
        if not isinstance(reviews, list) or not reviews:
            diagnostics.add(relative, "review-item", f"{family} review_items must be nonempty and completed")
        else:
            for index, review in enumerate(reviews):
                if not isinstance(review, dict) or review.get("status") not in ACCEPTED_REVIEW:
                    diagnostics.add(relative, "review-item", f"{family} review_items[{index}] is unresolved")
        manifest = manifests.get(family, {})
        issues = item.get("source_context_issues", [])
        if not isinstance(issues, list):
            diagnostics.add(relative, "context-resolution", f"{family} source_context_issues must be an array")
            continue
        for index, issue in enumerate(issues):
            if not isinstance(issue, dict):
                diagnostics.add(relative, "context-resolution", f"{family} source_context_issues[{index}] is malformed")
                continue
            manifest_path = issue.get("manifest_path") or issue.get("resolution_path") or issue.get("author_decision_path")
            resolution = issue.get("resolution") or issue.get("resolution_note")
            ok, _ = resolve_dot_path(manifest, manifest_path) if isinstance(manifest_path, str) else (False, None)
            if not ok or not isinstance(resolution, str) or not resolution.strip():
                diagnostics.add(relative, "context-resolution", f"{family} source_context_issues[{index}] needs an existing manifest path and explicit resolution")


def parser() -> argparse.ArgumentParser:
    value = argparse.ArgumentParser(description=__doc__)
    value.add_argument("--manifest-root", required=True, type=Path)
    value.add_argument("--catalog", required=True, type=Path)
    value.add_argument("--operation-provenance", required=True, type=Path)
    value.add_argument("--packaging-contract", required=True, type=Path)
    value.add_argument("--verification", required=True, type=Path)
    value.add_argument("--review-roster", required=True, type=Path)
    return value


def run(args: argparse.Namespace) -> int:
    diagnostics = Diagnostics()
    files = (args.catalog, args.operation_provenance, args.packaging_contract, args.verification, args.review_roster)
    for path in files:
        if path.is_symlink() or not path.is_file():
            diagnostics.add(path.as_posix(), "input-path", "required input must be a regular non-symlink file")
    if args.manifest_root.is_symlink() or not args.manifest_root.is_dir():
        diagnostics.add(args.manifest_root.as_posix(), "input-path", "manifest root must be a non-symlink directory")
    if diagnostics.items:
        diagnostics.emit()
        return 2

    catalog = load_tsv(args.catalog, diagnostics, "catalog")
    provenance = load_tsv(args.operation_provenance, diagnostics, "operation provenance")
    roster = load_json(args.review_roster, diagnostics, "review roster")
    required_catalog = {"canonical_family", "action"}
    required_provenance = {"operation_id", "canonical_family", "action", "module", "repo_root", "relative_path", "content_sha256"}
    if catalog and not required_catalog <= set(catalog[0]):
        diagnostics.add(args.catalog.as_posix(), "input-schema", "catalog lacks required fields")
    if provenance and not required_provenance <= set(provenance[0]):
        diagnostics.add(args.operation_provenance.as_posix(), "input-schema", "operation provenance lacks required fields")
    if diagnostics.items:
        diagnostics.emit()
        return 2

    families = [row["canonical_family"] for row in catalog if row.get("action") == "create_new"]
    if len(families) != len(set(families)):
        diagnostics.add(args.catalog.as_posix(), "family-set", "catalog create_new families must be unique")
    expected = {
        family: [row for row in provenance if row.get("action") == "create_new" and row.get("canonical_family") == family]
        for family in sorted(set(families))
    }
    disallowed_operation_ids = {
        row.get("operation_id", "") for row in provenance if row.get("action") != "create_new"
    }
    active_families = {row.get("canonical_family") for row in provenance if row.get("action") == "create_new"}
    if active_families != set(expected) or any(not rows for rows in expected.values()):
        diagnostics.add(args.operation_provenance.as_posix(), "family-set", "active provenance family set differs from catalog create_new set")
    manifest_paths = sorted(path for path in args.manifest_root.glob("*.json") if path.name != args.review_roster.name)
    stems = [path.stem for path in manifest_paths]
    if len(stems) != len(set(stems)) or set(stems) != set(expected):
        diagnostics.add(args.manifest_root.as_posix(), "family-set", "manifest filename set differs from catalog create_new set")
    bindings = {
        "catalog_sha256": digest(args.catalog),
        "operation_provenance_sha256": digest(args.operation_provenance),
        "packaging_contract_sha256": digest(args.packaging_contract),
        "verification_sha256": digest(args.verification),
    }
    manifests: dict[str, dict[str, Any]] = {}
    for path in manifest_paths:
        data = validate_manifest(
            path,
            args.manifest_root,
            path.stem,
            expected.get(path.stem, []),
            disallowed_operation_ids,
            bindings,
            diagnostics,
        )
        if data is not None:
            manifests[path.stem] = data
    validate_roster(args.review_roster, roster, expected, manifests, diagnostics)
    if diagnostics.items:
        diagnostics.emit()
        return 1
    print(
        f"PASS families={len(expected)} operations={sum(len(rows) for rows in expected.values())}; "
        "human_review_limit=natural-language source equivalence is not mechanically proven"
    )
    return 0


def main(argv: list[str] | None = None) -> int:
    try:
        args = parser().parse_args(argv)
    except SystemExit as exc:
        return int(exc.code)
    return run(args)


if __name__ == "__main__":
    raise SystemExit(main())
