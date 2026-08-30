#!/usr/bin/env python3
"""Author deterministic schema-1.1 manifest drafts from reconciled TSV inputs.

This is a static scaffold author.  It reads source files only to validate their
locator, complete-file digest, and line bounds; it never imports or executes
source repository code.
"""

from __future__ import annotations

import argparse
import csv
import hashlib
import json
import os
import re
import shutil
import sys
import tempfile
from collections import defaultdict
from pathlib import Path
from typing import Any


CATALOG_FIELDS = """canonical_family module_scope action existing_skill source_units
operation_count semantic_contract implementation_variants author_input_needed
execution_readiness blocked_by verification_status notes""".split()
PROVENANCE_FIELDS = """operation_id source_unit source_unit_role initial_family
canonical_family disposition action module repo_root relative_path line_start line_end
repository_revision content_sha256 tracked_state operation_summary
source_confirmed_parameters author_input_needed evidence_note""".split()
MODULES = {
    "PREP": ("preprocessing", "PREP"),
    "VIZ": ("visualization", "VIZ"),
    "STAT": ("statistics", "STAT"),
}
MODULE_ORDER = {name: index for index, name in enumerate(MODULES)}
SHA256_RE = re.compile(r"[0-9a-f]{64}")
FAMILY_RE = re.compile(r"[a-z0-9]+(?:-[a-z0-9]+)*")
SAFE_KEY_RE = re.compile(r"[a-z][a-z0-9_]*")
QUESTION_KEYS = {"field", "question", "value"}
VARIANT_KEYS = {
    "evidence_order",
    "module",
    "source_confirmed_parameters",
    "source_locator",
    "source_unit",
    "stage_summary",
    "variant_relationship",
}
VARIANT_RELATIONSHIPS = {"source_bound_stage", "alternative", "duplicate_or_subset_variant"}
MODULE_FORBIDDEN_KEYS = {
    "PREP": {
        "plot", "layer", "aesthetic", "scale", "facet", "theme", "coordinate", "model",
        "formula", "contrast", "emm", "p_value", "cld", "distribution", "link_function",
    },
    "VIZ": {
        "aggregate", "aggregation", "summarize", "summary_statistic", "group_by", "model",
        "formula", "contrast", "emm", "p_value", "cld", "distribution", "link_function",
    },
    "STAT": {"plot", "layer", "aesthetic", "scale", "facet", "theme", "coordinate", "device", "dpi"},
}
UNSAFE_KEY_RE = re.compile(
    r"(?:^|_)(?:file|filename|file_name|sheet|save|output_path|input_path|device|dpi|"
    r"width|height|install|installation|version|figure|panel)(?:_|$)", re.I
)
UNSAFE_TEXT_RE = re.compile(
    r"(?:^|[\s'\"`(=:])(?:~[/\\]|/(?!/)(?:[^/\s'\"`]+/)*[^/\s'\"`]+|[A-Za-z]:[\\/])"
    r"|\b(?:file|sheet|width|height|fig(?:ure)?\.?\s*\d*|panel\s+[A-Za-z0-9]+|dpi|"
    r"device|install(?:ation)?|version|save(?:d|s|ing)?)\b|"
    r"\.(?:csv|tsv|xlsx?|png|jpe?g|tiff?|pdf|svg)\b",
    re.I,
)


class AuthorError(ValueError):
    pass


def fail(message: str) -> None:
    raise AuthorError(message)


def sha256(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def json_text(value: Any) -> str:
    return json.dumps(value, ensure_ascii=False, indent=2) + "\n"


def parse_json(text: str, expected: type, where: str) -> Any:
    try:
        value = json.loads(text)
    except json.JSONDecodeError as exc:
        fail(f"{where} is invalid JSON: {exc.msg}")
    if not isinstance(value, expected):
        fail(f"{where} must be a JSON {expected.__name__}")
    return value


def parse_questions(text: str, where: str) -> list[dict[str, Any]]:
    value = parse_json(text, list, where)
    questions: list[dict[str, Any]] = []
    for index, item in enumerate(value):
        path = f"{where}[{index}]"
        if not isinstance(item, dict) or set(item) != QUESTION_KEYS:
            fail(f"{path} must contain exactly field, question, and value")
        field = item.get("field")
        question = item.get("question")
        if not isinstance(field, str) or not SAFE_KEY_RE.fullmatch(field):
            fail(f"{path}.field must be a safe lower-snake-case key")
        if not isinstance(question, str) or not question.strip():
            fail(f"{path}.question must be a nonempty string")
        if item.get("value") is not None:
            fail(f"{path}.value must be null in an unresolved catalog")
        questions.append({"field": field, "question": question, "value": None})
    return questions


def question_identity(item: dict[str, Any]) -> str:
    return json.dumps(item, ensure_ascii=False, sort_keys=True, separators=(",", ":"))


def read_tsv(path: Path, fields: list[str], label: str) -> list[dict[str, str]]:
    try:
        with path.open(newline="", encoding="utf-8") as handle:
            reader = csv.DictReader(handle, delimiter="\t")
            if reader.fieldnames != fields:
                fail(f"{label} columns do not match the required schema")
            rows = list(reader)
    except (OSError, UnicodeError, csv.Error) as exc:
        fail(f"cannot read {label}: {exc.__class__.__name__}")
    if not rows:
        fail(f"{label} must contain at least one row")
    if any(None in row or any(value is None for value in row.values()) for row in rows):
        fail(f"{label} contains a malformed row")
    return rows


def safe_component(value: str, where: str, *, family: bool = False) -> str:
    pattern = FAMILY_RE if family else re.compile(r"[^/\\]+")
    if not pattern.fullmatch(value) or value in {".", ".."}:
        fail(f"{where} is not a safe path component")
    return value


def safe_relative(value: str, where: str) -> Path:
    if not value or value.startswith(("/", "~")) or "\\" in value or ":" in value:
        fail(f"{where} is not a safe relative path")
    parts = value.split("/")
    if any(part in {"", ".", ".."} for part in parts):
        fail(f"{where} is not a safe relative path")
    return Path(*parts)


def decision_key(field: str, question: str, used: set[str]) -> str:
    base = field[:48]
    key = base
    if key in used:
        identity = f"{field}\0{question}"
        key = f"{base[:39]}_{hashlib.sha256(identity.encode()).hexdigest()[:8]}"
    suffix = 2
    while key in used:
        key = f"{base[:42]}_{suffix}"
        suffix += 1
    used.add(key)
    return key


def source_id(row: dict[str, str]) -> str:
    identity = "\0".join((row["repo_root"], row["relative_path"], row["content_sha256"]))
    return "source-" + hashlib.sha256(identity.encode()).hexdigest()[:16]


def unsafe_leaf(value: Any) -> bool:
    if isinstance(value, str):
        return bool(UNSAFE_TEXT_RE.search(value))
    if isinstance(value, list):
        return any(unsafe_leaf(item) for item in value)
    if isinstance(value, dict):
        return any(
            not isinstance(key, str)
            or not SAFE_KEY_RE.fullmatch(key)
            or bool(UNSAFE_KEY_RE.search(key))
            or unsafe_leaf(child)
            for key, child in value.items()
        )
    return value is None or not isinstance(value, (bool, int, float))


def module_key_forbidden(key: str, module: str) -> bool:
    lowered = key.lower()
    return any(
        lowered == token or lowered.startswith(token + "_")
        for token in MODULE_FORBIDDEN_KEYS[module]
    )


def nested_module_key_forbidden(value: Any, module: str) -> bool:
    if isinstance(value, dict):
        return any(
            isinstance(key, str) and module_key_forbidden(key, module)
            or nested_module_key_forbidden(child, module)
            for key, child in value.items()
        )
    if isinstance(value, list):
        return any(nested_module_key_forbidden(child, module) for child in value)
    return False


def normalize_parameters(
    value: dict[str, Any], operation_id: str, module: str
) -> tuple[dict[str, Any], list[dict[str, str]]]:
    clean: dict[str, Any] = {}
    issues: list[dict[str, str]] = []
    for key in sorted(value):
        child = value[key]
        module_leakage = isinstance(key, str) and module_key_forbidden(key, module)
        unsafe = (
            not isinstance(key, str)
            or not SAFE_KEY_RE.fullmatch(key)
            or bool(UNSAFE_KEY_RE.search(key))
            or module_leakage
            or nested_module_key_forbidden(child, module)
            or unsafe_leaf(child)
        )
        if unsafe:
            locator = f"{operation_id}:{key}"
            issues.append(
                {
                    "operation_id": operation_id,
                    "source_parameter_path": key,
                    "issue_id": "context-" + hashlib.sha256(locator.encode()).hexdigest()[:12],
                }
            )
        else:
            clean[key] = child
    return clean, issues


def author_decisions(
    questions: list[dict[str, Any]], prefix: str, used: set[str]
) -> tuple[dict[str, None], list[dict[str, str]]]:
    leaves: dict[str, None] = {}
    items: list[dict[str, str]] = []
    for question_item in questions:
        question = question_item["question"]
        key = decision_key(question_item["field"], question, used)
        leaves[key] = None
        items.append({"path": f"{prefix}.{key}", "question": f"AUTHOR_INPUT_NEEDED: {question}"})
    return leaves, items


def context_decisions(
    issues: list[dict[str, str]], prefix: str, used: set[str]
) -> tuple[dict[str, None], list[dict[str, str]]]:
    leaves: dict[str, None] = {}
    items: list[dict[str, str]] = []
    for issue in sorted(issues, key=lambda item: item["issue_id"]):
        question = f"Resolve source context item {issue['issue_id']} into a portable semantic parameter."
        key = decision_key("context_decision", question, used)
        leaves[key] = None
        items.append({"path": f"{prefix}.{key}", "question": f"AUTHOR_INPUT_NEEDED: {question}"})
        issue["author_decision_path"] = f"{prefix}.{key}"
    return leaves, items


def blank_module(applicable: bool, module_name: str) -> dict[str, Any]:
    label = module_name.capitalize()
    value: dict[str, Any] = {
        "applicability": "applicable" if applicable else "out_of_scope",
        "reason": None if applicable else "No joined create-new operation is assigned to this module.",
        "scope": f"Review the mechanically assigned {label} operations before semantic acceptance.",
        "input_contract_text": "Input roles and unique keys require semantic review before execution.",
        "steps": [],
        "output_contract_text": "Output roles and unique keys require semantic review before execution.",
        "completion_text": "Complete only after all recorded author decisions and review items are resolved.",
        "out_of_scope_text": "Operations not assigned by the bound provenance are outside this draft module.",
        "author_input_needed_text": "Resolve every structured author decision before execution.",
        "column_roles": {},
        "input_contract": {},
        "output_contract": {},
        "validation_parameters": {},
        "author_input_needed": [],
    }
    if module_name == "statistics":
        value["execution_readiness"] = {
            "status": "review_required" if applicable else "not_applicable",
            "blocked_by": [],
        }
        value["design_parameters"] = {}
    return value


def review_items() -> list[dict[str, str]]:
    return [
        {"code": "semantic-step-ordering", "status": "required"},
        {"code": "semantic-step-consolidation", "status": "required"},
        {"code": "module-contract-roles", "status": "required"},
        {"code": "module-contract-unique-keys", "status": "required"},
        {"code": "trigger-wording", "status": "required"},
        {"code": "source-parameter-context-normalization", "status": "required"},
        {"code": "structured-author-field-collisions", "status": "required"},
        {"code": "variant-compatibility", "status": "required"},
        {"code": "scientific-readiness", "status": "required"},
    ]


def build_family(
    catalog: dict[str, str], rows: list[dict[str, str]], bindings: dict[str, str]
) -> tuple[dict[str, Any], dict[str, Any]]:
    family = catalog["canonical_family"]
    safe_component(family, f"catalog family {family}", family=True)
    rows = sorted(rows, key=lambda row: row["operation_id"])
    operation_ids = [row["operation_id"] for row in rows]
    if len(operation_ids) != len(set(operation_ids)):
        fail(f"duplicate operation ID in family {family}")
    try:
        expected_count = int(catalog["operation_count"])
    except ValueError:
        fail(f"invalid operation_count for family {family}")
    if expected_count != len(rows):
        fail(f"operation count mismatch for family {family}")
    expected_units = sorted({row["source_unit"] for row in rows})
    if catalog["source_units"].split(";") != expected_units:
        fail(f"source-unit membership mismatch for family {family}")
    expected_modules = sorted({row["module"] for row in rows}, key=MODULE_ORDER.get)
    if catalog["module_scope"].split("/") != expected_modules:
        fail(f"module membership mismatch for family {family}")
    variants = parse_json(catalog["implementation_variants"], dict, f"{family}.implementation_variants")
    if set(variants) != set(operation_ids):
        fail(f"operation membership mismatch for family {family}")
    relationship_values: set[str] = set()
    stage_orders: list[int] = []
    for row in rows:
        operation_id = row["operation_id"]
        variant = variants[operation_id]
        if not isinstance(variant, dict) or set(variant) != VARIANT_KEYS:
            fail(f"operation variant schema mismatch for {operation_id}")
        expected_locator = f"{row['repo_root']}/{row['relative_path']}:{row['line_start']}-{row['line_end']}"
        expected_values = {
            "module": row["module"],
            "source_confirmed_parameters": parse_json(
                row["source_confirmed_parameters"], dict, f"{operation_id}.source_confirmed_parameters"
            ),
            "source_locator": expected_locator,
            "source_unit": row["source_unit"],
            "stage_summary": row["operation_summary"],
        }
        if any(variant.get(key) != value for key, value in expected_values.items()):
            fail(f"operation variant mismatch for {operation_id}")
        relationship = variant.get("variant_relationship")
        order = variant.get("evidence_order")
        if relationship not in VARIANT_RELATIONSHIPS:
            fail(f"operation variant relationship is invalid for {operation_id}")
        relationship_values.add(relationship)
        if relationship == "source_bound_stage":
            if isinstance(order, bool) or not isinstance(order, int) or order < 1:
                fail(f"source-bound stage order is invalid for {operation_id}")
            stage_orders.append(order)
        elif order is not None:
            fail(f"unordered variant must have null evidence_order for {operation_id}")
    if len(relationship_values) != 1:
        fail(f"variant relationships must not be mixed within family {family}")
    if stage_orders and sorted(stage_orders) != list(range(1, len(rows) + 1)):
        fail(f"source-bound stage orders must be unique and contiguous for family {family}")

    catalog_questions = parse_questions(catalog["author_input_needed"], f"{family}.author_input_needed")
    row_question_map: dict[str, dict[str, Any]] = {}
    for row in rows:
        for question in parse_questions(
            row["author_input_needed"], f"{row['operation_id']}.author_input_needed"
        ):
            row_question_map.setdefault(question_identity(question), question)
    if {question_identity(item) for item in catalog_questions} != set(row_question_map):
        fail(f"author-input membership mismatch for family {family}")
    unsafe_question_issues: list[dict[str, str]] = []
    safe_catalog_questions: list[dict[str, Any]] = []
    for question_item in catalog_questions:
        question = question_item["question"]
        field = question_item["field"]
        if (
            UNSAFE_TEXT_RE.search(question)
            or UNSAFE_KEY_RE.search(field)
            or any(module_key_forbidden(field, code) for code in expected_modules)
        ):
            unsafe_question_issues.append(
                {
                    "operation_id": "catalog-author-input",
                    "source_parameter_path": "author_input_needed",
                    "field": field,
                    "source_question": question,
                    "issue_id": "context-" + hashlib.sha256(question_identity(question_item).encode()).hexdigest()[:12],
                }
            )
        else:
            safe_catalog_questions.append(question_item)
    catalog_blocked = parse_json(catalog["blocked_by"], list, f"{family}.blocked_by")
    if any(not isinstance(item, str) or not item.strip() for item in catalog_blocked):
        fail(f"blocked_by must contain nonempty question strings for family {family}")
    expected_blocked = [item["question"] for item in catalog_questions]
    if catalog_blocked != expected_blocked:
        fail(f"blocked_by must exactly follow structured author questions for family {family}")
    if catalog["execution_readiness"] == "blocked":
        if "STAT" not in expected_modules or not catalog_questions:
            fail(f"blocked readiness mismatch for family {family}")
    elif catalog["execution_readiness"] not in {"review_required", "ready"}:
        fail(f"execution_readiness is invalid for family {family}")

    locators: dict[tuple[str, str, str], dict[str, str]] = {}
    for row in rows:
        key = (row["repo_root"], row["relative_path"], row["content_sha256"])
        locators[key] = row
    ids = {key: source_id(row) for key, row in locators.items()}
    sources = []
    for key in sorted(locators):
        row = locators[key]
        revision = row["repository_revision"] or None
        if revision is not None and not re.fullmatch(r"[0-9a-f]{40}", revision):
            fail(f"invalid repository revision for {row['operation_id']}")
        sources.append(
            {
                "source_id": ids[key],
                "repository_id": row["repo_root"],
                "repository_revision": revision,
                "relative_path": row["relative_path"],
                "content_sha256": row["content_sha256"],
                "role": "implementation",
                "evidence": "Static locator for one or more joined create-new operations.",
            }
        )

    modules = {name: blank_module(code in expected_modules, name) for code, (name, _) in MODULES.items()}
    context_issues: list[dict[str, str]] = list(unsafe_question_issues)
    step_for_operation: dict[str, str] = {}
    for code in expected_modules:
        name, prefix = MODULES[code]
        module_rows = [row for row in rows if row["module"] == code]
        module_rows.sort(
            key=lambda row: (
                0 if variants[row["operation_id"]]["variant_relationship"] == "source_bound_stage" else 1,
                variants[row["operation_id"]]["evidence_order"] or 0,
                row["operation_id"],
            )
        )
        for number, row in enumerate(module_rows, 1):
            parameters, issues = normalize_parameters(
                parse_json(row["source_confirmed_parameters"], dict, f"{row['operation_id']}.source_confirmed_parameters"),
                row["operation_id"],
                row["module"],
            )
            context_issues.extend(issues)
            step_id = f"{prefix}-{number:02d}"
            step_for_operation[row["operation_id"]] = step_id
            relationship = variants[row["operation_id"]]["variant_relationship"]
            if relationship == "source_bound_stage":
                condition = "The source-bound stage order and required roles have been semantically reviewed"
                stop = "A prior source-bound stage, required role, or author decision is unresolved"
            elif relationship == "alternative":
                condition = "An explicit applicability branch selects this alternative and required roles are resolved"
                stop = "No reviewed applicability branch selects this alternative"
            else:
                condition = "Its duplicate-or-subset relationship and required roles have been semantically reviewed"
                stop = "Equivalence, subset boundaries, or a required role remain unresolved"
            modules[name]["steps"].append(
                {
                    "id": step_id,
                    "title": "Review one source-confirmed operation",
                    "input": "A role-addressed input object",
                    "operation": "Apply only the bound source-confirmed operation after semantic review",
                    "output": "A role-addressed intermediate object",
                    "condition": condition,
                    "stop": stop,
                    "parameters": parameters,
                }
            )

    used: set[str] = set()
    target_name = "statistics" if "STAT" in expected_modules else MODULES[expected_modules[0]][0]
    question_prefix = (
        "design_parameters" if catalog["execution_readiness"] == "blocked" else "validation_parameters.author_decisions"
    )
    question_leaves, question_items = author_decisions(safe_catalog_questions, question_prefix, used)
    unsafe_question_leaves, unsafe_question_items = context_decisions(
        unsafe_question_issues, question_prefix, used
    )
    question_leaves.update(unsafe_question_leaves)
    question_items.extend(unsafe_question_items)
    if question_prefix == "design_parameters":
        modules["statistics"]["design_parameters"] = question_leaves
        modules["statistics"]["author_input_needed"].extend(question_items)
        modules["statistics"]["execution_readiness"] = {
            "status": "blocked",
            "blocked_by": [item["path"] for item in question_items],
        }
    elif question_leaves:
        modules[target_name]["validation_parameters"]["author_decisions"] = question_leaves
        modules[target_name]["author_input_needed"].extend(question_items)

    parameter_context_issues = [issue for issue in context_issues if issue not in unsafe_question_issues]
    if parameter_context_issues:
        context_prefix = "validation_parameters.author_decisions"
        context_leaves, context_items = context_decisions(parameter_context_issues, context_prefix, used)
        target = modules[target_name]
        existing = target["validation_parameters"].setdefault("author_decisions", {})
        existing.update(context_leaves)
        target["author_input_needed"].extend(context_items)

    if "STAT" in expected_modules and catalog["execution_readiness"] != "blocked":
        modules["statistics"]["execution_readiness"]["status"] = "review_required"

    operation_sources = {
        row["operation_id"]: ids[(row["repo_root"], row["relative_path"], row["content_sha256"])]
        for row in rows
    }
    manifest = {
        "manifest_schema_version": "1.1",
        "bindings": bindings,
        "name": family,
        "description": "Review and apply a bound atomic analysis family using explicit role contracts.",
        "display_name": family.replace("-", " ").title(),
        "short_description": "Review bound atomic analysis operations safely",
        "default_prompt": f"Use ${family} after resolving its recorded semantic review requirements.",
        "modules": modules,
        "operation_step_coverage": [
            {
                "operation_id": operation_id,
                "canonical_step_ids": [step_for_operation[operation_id]],
                "evidence_source_ids": [operation_sources[operation_id]],
            }
            for operation_id in operation_ids
        ],
        "provenance": {
            "sources": sources,
            "family_decisions": [
                {
                    "candidate_family_id": family,
                    "decision": "create_new",
                    "existing_skill": None,
                    "matched_contracts": [],
                    "unmatched_contracts": ["Semantic package review remains required."],
                    "evidence_source_ids": sorted(set(operation_sources.values())),
                }
            ],
            "implementation_variants": [
                {
                    "variant_id": "variant-" + hashlib.sha256(row["operation_id"].encode()).hexdigest()[:16],
                    "operation_ids": [row["operation_id"]],
                    "evidence_source_ids": [operation_sources[row["operation_id"]]],
                    "compatibility": "unresolved",
                    "applicability": (
                        f"Source-bound stage {variants[row['operation_id']]['evidence_order']} requires semantic ordering review."
                        if variants[row["operation_id"]]["variant_relationship"] == "source_bound_stage"
                        else "This source alternative requires an explicit applicability branch and is not a sequential stage."
                        if variants[row["operation_id"]]["variant_relationship"] == "alternative"
                        else "This duplicate-or-subset variant requires an explicit equivalence or subset branch."
                    ),
                }
                for row in sorted(rows, key=lambda item: step_for_operation[item["operation_id"]])
            ],
            "parameter_conflicts": [],
        },
    }
    roster = {
        "family": family,
        "semantic_acceptance": "not_claimed",
        "operation_ids": operation_ids,
        "review_items": review_items(),
        "source_context_issues": sorted(context_issues, key=lambda item: item["issue_id"]),
        "author_field_collisions": [
            {
                "field": field,
                "questions": [item["question"] for item in catalog_questions if item["field"] == field],
                "resolution": "Semantic consolidation is required; distinct questions remain distinct null leaves in this scaffold.",
            }
            for field in sorted({item["field"] for item in catalog_questions})
            if sum(item["field"] == field for item in catalog_questions) > 1
        ],
    }
    return manifest, roster


def validate_sources(rows: list[dict[str, str]], source_root: Path) -> None:
    seen_operations: set[str] = set()
    for row in rows:
        operation_id = row["operation_id"]
        if not operation_id or operation_id in seen_operations:
            fail(f"duplicate or empty operation ID: {operation_id!r}")
        seen_operations.add(operation_id)
        if row["action"] != "create_new":
            fail(f"internal join contains non-create-new operation {operation_id}")
        safe_component(row["repo_root"], f"{operation_id}.repo_root")
        relative = safe_relative(row["relative_path"], f"{operation_id}.relative_path")
        path = source_root / row["repo_root"] / relative
        if path.is_symlink() or not path.is_file():
            fail(f"source is not a regular non-symlink file for {operation_id}")
        digest = hashlib.sha256(path.read_bytes()).hexdigest()
        if not SHA256_RE.fullmatch(row["content_sha256"]) or digest != row["content_sha256"]:
            fail(f"source content hash mismatch for {operation_id}")
        try:
            start, end = int(row["line_start"]), int(row["line_end"])
        except ValueError:
            fail(f"invalid line bounds for {operation_id}")
        line_count = len(path.read_bytes().splitlines())
        if start < 1 or end < start or end > line_count:
            fail(f"invalid line bounds for {operation_id}")


def write_outputs(output_root: Path, manifests: dict[str, dict[str, Any]], roster: list[dict[str, Any]]) -> None:
    if output_root.exists() or output_root.is_symlink():
        fail("output root already exists")
    parent = output_root.parent
    if not parent.is_dir():
        fail("output root parent must already exist")
    staging = Path(tempfile.mkdtemp(prefix=f".{output_root.name}.tmp-", dir=parent))
    try:
        for family in sorted(manifests):
            (staging / f"{family}.json").write_text(json_text(manifests[family]), encoding="utf-8", newline="\n")
        roster_data = {"schema_version": "1.0", "families": sorted(roster, key=lambda item: item["family"])}
        (staging / "review-roster.json").write_text(json_text(roster_data), encoding="utf-8", newline="\n")
        if output_root.exists() or output_root.is_symlink():
            fail("output root collision detected before publication")
        os.replace(staging, output_root)
    finally:
        if staging.exists():
            shutil.rmtree(staging)


def run(args: argparse.Namespace) -> tuple[int, str]:
    input_paths = [args.catalog, args.operation_provenance, args.packaging_contract, args.verification]
    for path in input_paths:
        if path.is_symlink() or not path.is_file():
            fail(f"required input is not a regular non-symlink file: {path}")
    if args.source_root.is_symlink() or not args.source_root.is_dir():
        fail("source root must be a non-symlink directory")
    catalog_rows = read_tsv(args.catalog, CATALOG_FIELDS, "catalog")
    provenance_rows = read_tsv(args.operation_provenance, PROVENANCE_FIELDS, "operation provenance")
    catalog_create = [row for row in catalog_rows if row["action"] == "create_new"]
    if not catalog_create:
        fail("catalog contains no create_new families")
    if len({row["canonical_family"] for row in catalog_create}) != len(catalog_create):
        fail("catalog contains duplicate create_new families")
    create_families = {row["canonical_family"] for row in catalog_create}
    joined = [
        row
        for row in provenance_rows
        if row["action"] == "create_new" and row["canonical_family"] in create_families
    ]
    provenance_create_families = {
        row["canonical_family"] for row in provenance_rows if row["action"] == "create_new"
    }
    if provenance_create_families != create_families:
        fail("create_new family membership differs between catalog and provenance")
    if any(not row["canonical_family"] or row["module"] not in MODULES for row in joined):
        fail("joined provenance contains an invalid family or module")
    validate_sources(joined, args.source_root)
    bindings = {
        "catalog_sha256": sha256(args.catalog),
        "operation_provenance_sha256": sha256(args.operation_provenance),
        "packaging_contract_sha256": sha256(args.packaging_contract),
        "verification_sha256": sha256(args.verification),
    }
    by_family: dict[str, list[dict[str, str]]] = defaultdict(list)
    for row in joined:
        by_family[row["canonical_family"]].append(row)
    manifests: dict[str, dict[str, Any]] = {}
    roster: list[dict[str, Any]] = []
    for catalog in sorted(catalog_create, key=lambda row: row["canonical_family"]):
        family = catalog["canonical_family"]
        manifest, review = build_family(catalog, by_family[family], bindings)
        manifests[family] = manifest
        roster.append(review)
    write_outputs(args.output_root, manifests, roster)
    tree_digest = hashlib.sha256(
        b"".join(
            path.relative_to(args.output_root).as_posix().encode() + b"\0" + hashlib.sha256(path.read_bytes()).digest()
            for path in sorted(args.output_root.iterdir())
        )
    ).hexdigest()
    return len(manifests), tree_digest


def parser() -> argparse.ArgumentParser:
    value = argparse.ArgumentParser(description=__doc__)
    value.add_argument("--catalog", required=True, type=Path)
    value.add_argument("--operation-provenance", required=True, type=Path)
    value.add_argument("--packaging-contract", required=True, type=Path)
    value.add_argument("--verification", required=True, type=Path)
    value.add_argument("--source-root", required=True, type=Path)
    value.add_argument("--output-root", required=True, type=Path)
    return value


def main(argv: list[str] | None = None) -> int:
    args = parser().parse_args(argv)
    try:
        count, digest = run(args)
    except AuthorError as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 2
    print(f"PASS families={count} tree_sha256={digest}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
