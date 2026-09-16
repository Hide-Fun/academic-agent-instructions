#!/usr/bin/env python3
"""Offline structural validator for atomic-analysis Skill packages.

This validator deliberately checks mechanical invariants only.  In particular,
it cannot prove that the natural-language scope in SKILL.md and openai.yaml is
semantically equivalent; that remains an independent human review item.
"""

from __future__ import annotations

import json
import re
import sys
from pathlib import Path, PurePosixPath
from typing import Any, Iterable


REQUIRED_FILES = (
    "SKILL.md",
    "agents/openai.yaml",
    "references/data_preprocessing_workflow.md",
    "references/data_preprocessing_params.json",
    "references/data_visualization_workflow.md",
    "references/data_visualization_params.json",
    "references/statistical_analysis_workflow.md",
    "references/statistical_analysis_params.json",
    "references/source_provenance.json",
    "scripts/quick_validate.py",
    "tests/contract_test.py",
)

MODULES = {
    "preprocessing": ("PREP", "data_preprocessing"),
    "visualization": ("VIZ", "data_visualization"),
    "statistics": ("STAT", "statistical_analysis"),
}

BASE_KEYS = [
    "schema_version",
    "module",
    "module_applicability",
    "column_roles",
    "input_contract",
    "output_contract",
    "step_order",
    "parameters_by_step",
    "validation_parameters",
    "author_input_needed",
]

STAT_KEYS = [
    "schema_version",
    "module",
    "module_applicability",
    "execution_readiness",
    "design_parameters",
    "column_roles",
    "input_contract",
    "output_contract",
    "step_order",
    "parameters_by_step",
    "validation_parameters",
    "author_input_needed",
]

MD_SECTIONS = [
    "対象範囲",
    "入力契約",
    "番号付きの原子的処理",
    "出力契約",
    "完了条件",
    "対象外",
    "AUTHOR_INPUT_NEEDED",
]

STEP_FIELDS = ["入力", "操作", "出力", "実行条件", "停止条件", "パラメータ"]
KNOWN_SEMANTIC_NULLS = {"module_applicability.reason"}
PLACEHOLDER_RE = re.compile(r"\b(?:TODO|TBD|FIXME|PLACEHOLDER|LOREM\s+IPSUM)\b", re.I)
ABSOLUTE_PATH_RE = re.compile(
    r"(?:^|[\s'\"`(=:])(?:~[/\\]|/(?!/)(?:[^/\s'\"`]+/)*[^/\s'\"`]+|[A-Za-z]:[\\/])"
)
CONTEXT_TOKEN_RE = re.compile(
    r"\b(?:fig(?:ure)?\.?\s*\d+|panel\s+[A-Za-z0-9]+|dpi|device|install(?:ation)?|version)\b",
    re.I,
)
FILE_FORMAT_RE = re.compile(r"\.(?:csv|tsv|xlsx?|png|jpe?g|tiff?|pdf|svg)\b", re.I)
SAVE_TOKEN_RE = re.compile(r"(?:\bsave(?:d|s|ing)?\b|保存(?:先|形式|する|し)?)", re.I)
SOURCE_ID_RE = re.compile(r"[a-z0-9][a-z0-9._:-]*")
SHA256_RE = re.compile(r"[0-9a-f]{64}")
PROVENANCE_SCHEMA_VERSION = "1.1"
BINDING_KEYS = [
    "catalog_sha256",
    "operation_provenance_sha256",
    "packaging_contract_sha256",
    "verification_sha256",
]


class Diagnostics:
    def __init__(self) -> None:
        self.items: set[tuple[str, str, str]] = set()

    def add(self, path: str, rule: str, message: str) -> None:
        clean_path = path.replace("\\", "/").lstrip("/") or "."
        clean_message = " ".join(str(message).split())
        self.items.add((clean_path, rule, clean_message))

    def emit(self) -> None:
        for path, rule, message in sorted(self.items):
            print(f"{path}:{rule}:{message}")


def read_text(root: Path, relative: str, diagnostics: Diagnostics) -> str | None:
    path = root / relative
    try:
        return path.read_text(encoding="utf-8")
    except UnicodeDecodeError:
        diagnostics.add(relative, "encoding-utf8", "file is not valid UTF-8")
    except OSError as exc:
        diagnostics.add(relative, "file-read", f"cannot read required file ({exc.__class__.__name__})")
    return None


def parse_json(root: Path, relative: str, diagnostics: Diagnostics) -> Any | None:
    text = read_text(root, relative, diagnostics)
    if text is None:
        return None
    try:
        return json.loads(text)
    except json.JSONDecodeError as exc:
        diagnostics.add(relative, "json-syntax", f"invalid JSON at line {exc.lineno}, column {exc.colno}")
        return None


def parse_frontmatter(text: str, path: str, diagnostics: Diagnostics) -> dict[str, str] | None:
    lines = text.splitlines()
    if not lines or lines[0] != "---":
        diagnostics.add(path, "skill-frontmatter", "frontmatter must start on the first line")
        return None
    try:
        end = lines.index("---", 1)
    except ValueError:
        diagnostics.add(path, "skill-frontmatter", "frontmatter closing delimiter is missing")
        return None
    result: dict[str, str] = {}
    for line in lines[1:end]:
        if not line.strip():
            continue
        match = re.fullmatch(r"([A-Za-z_][A-Za-z0-9_-]*):\s*(.+)", line)
        if not match:
            diagnostics.add(path, "skill-frontmatter", "frontmatter must use one-line scalar fields")
            continue
        key, value = match.groups()
        if (value.startswith('"') and value.endswith('"')) or (
            value.startswith("'") and value.endswith("'")
        ):
            value = value[1:-1]
        result[key] = value.strip()
    return result


def parse_minimal_openai_yaml(text: str, path: str, diagnostics: Diagnostics) -> dict[str, str]:
    """Parse the contract's small YAML subset without pretending to parse YAML."""
    values: dict[str, str] = {}
    current_top: str | None = None
    for line_number, line in enumerate(text.splitlines(), 1):
        if not line.strip() or line.lstrip().startswith("#"):
            continue
        top = re.fullmatch(r"([A-Za-z_][A-Za-z0-9_-]*):\s*", line)
        if top:
            current_top = top.group(1)
            continue
        scalar = re.fullmatch(r'  ([A-Za-z_][A-Za-z0-9_-]*):\s*(["\'])(.*)\2\s*', line)
        if scalar and current_top:
            key, _, value = scalar.groups()
            values[f"{current_top}.{key}"] = value
            continue
        boolean = re.fullmatch(r"  ([A-Za-z_][A-Za-z0-9_-]*):\s*(true|false)\s*", line)
        if boolean and current_top == "policy":
            values[f"{current_top}.{boolean.group(1)}"] = boolean.group(2)
            continue
        # Nested optional sections are allowed, but every scalar must still be quoted.
        nested = re.fullmatch(r"\s+([A-Za-z_][A-Za-z0-9_-]*):\s*(.*)", line)
        if nested and nested.group(2):
            diagnostics.add(path, "openai-quoted-scalar", f"line {line_number} scalar must be quoted")
        elif not nested:
            diagnostics.add(path, "openai-yaml-subset", f"line {line_number} is outside the supported safe subset")
    return values


def check_required_files(root: Path, diagnostics: Diagnostics) -> None:
    for relative in REQUIRED_FILES:
        path = root / relative
        if not path.is_file():
            diagnostics.add(relative, "required-file", "required package file is missing")
    for path in sorted(root.rglob("*")):
        if path.is_file() and re.search(r"(?:placeholder|scaffold|template)", path.name, re.I):
            diagnostics.add(path.relative_to(root).as_posix(), "scaffold-file", "placeholder or scaffold file is not allowed")


def check_skill(root: Path, diagnostics: Diagnostics) -> None:
    relative = "SKILL.md"
    text = read_text(root, relative, diagnostics)
    if text is None:
        return
    fields = parse_frontmatter(text, relative, diagnostics)
    if fields is None:
        return
    name = fields.get("name", "")
    description = fields.get("description", "")
    if not re.fullmatch(r"[a-z0-9]+(?:-[a-z0-9]+)*", name) or len(name) >= 64:
        diagnostics.add(relative, "skill-name", "name must be lowercase kebab-case and shorter than 64 characters")
    if name != root.name:
        diagnostics.add(relative, "skill-name-parity", "frontmatter name must equal the Skill directory name")
    if not description:
        diagnostics.add(relative, "skill-description", "description must be nonempty")
    elif PLACEHOLDER_RE.search(description):
        diagnostics.add(relative, "skill-description", "description contains placeholder text")
    references = ["source_provenance.json"]
    for stem in ("data_preprocessing", "data_visualization", "statistical_analysis"):
        params_path = root / "references" / f"{stem}_params.json"
        try:
            params = json.loads(params_path.read_text(encoding="utf-8"))
            applicable = params.get("module_applicability", {}).get("status") == "applicable"
        except (OSError, ValueError, AttributeError):
            # Module validation reports malformed contracts; never suppress routing
            # requirements when applicability itself cannot be determined.
            applicable = True
        if applicable:
            references.extend((f"{stem}_workflow.md", f"{stem}_params.json"))
    for reference in references:
        if f"references/{reference}" not in text:
            diagnostics.add(relative, "skill-reference-routing", f"missing relative routing link for references/{reference}")
    check_context_text(text, relative, diagnostics)


def check_openai(root: Path, diagnostics: Diagnostics) -> None:
    relative = "agents/openai.yaml"
    text = read_text(root, relative, diagnostics)
    if text is None:
        return
    values = parse_minimal_openai_yaml(text, relative, diagnostics)
    required = ("interface.display_name", "interface.short_description", "interface.default_prompt")
    for key in required:
        if not values.get(key):
            diagnostics.add(relative, "openai-interface", f"missing quoted field {key}")
    short = values.get("interface.short_description", "")
    if short and not 25 <= len(short) <= 64:
        diagnostics.add(relative, "openai-short-description", "short_description must contain 25 to 64 characters")
    prompt = values.get("interface.default_prompt", "")
    expected = f"${root.name}"
    skill_tokens = re.findall(r"\$[a-z0-9-]+", prompt)
    if skill_tokens != [expected]:
        diagnostics.add(relative, "openai-skill-token", f"default_prompt must contain exactly {expected}")
    for key in required:
        check_context_text(values.get(key, ""), relative, diagnostics)
    for icon_key in ("interface.icon_small", "interface.icon_large"):
        if icon_key not in values:
            continue
        icon = values[icon_key]
        pure = PurePosixPath(icon)
        if not icon or icon.startswith("/") or ".." in pure.parts or "\\" in icon:
            diagnostics.add(relative, "openai-icon-path", f"{icon_key} must be a safe relative path")
        elif not (root / icon).is_file():
            diagnostics.add(relative, "openai-icon-path", f"{icon_key} does not identify an existing asset")


def check_context_text(text: str, relative: str, diagnostics: Diagnostics) -> None:
    if ABSOLUTE_PATH_RE.search(text):
        diagnostics.add(relative, "context-absolute-path", "absolute or home-relative path is not allowed")
    if CONTEXT_TOKEN_RE.search(text):
        diagnostics.add(relative, "context-token", "Figure/panel, device, install, DPI, or version context is not allowed")
    if FILE_FORMAT_RE.search(text):
        diagnostics.add(relative, "context-file-format", "input or saved file-format context is not allowed")
    if SAVE_TOKEN_RE.search(text):
        diagnostics.add(relative, "context-save", "save/output-device context is not allowed")
    if PLACEHOLDER_RE.search(text):
        diagnostics.add(relative, "context-placeholder", "unfinished placeholder text is not allowed")


def ordered_keys(value: Any) -> list[str]:
    return list(value.keys()) if isinstance(value, dict) else []


def json_paths(value: Any, prefix: str = "") -> Iterable[tuple[str, Any]]:
    if isinstance(value, dict):
        for key, child in value.items():
            path = f"{prefix}.{key}" if prefix else key
            yield from json_paths(child, path)
    elif isinstance(value, list):
        for index, child in enumerate(value):
            path = f"{prefix}.{index}" if prefix else str(index)
            yield from json_paths(child, path)
    else:
        yield prefix, value


def resolve_dot_path(value: Any, path: str) -> tuple[bool, Any]:
    current = value
    if not path:
        return False, None
    for part in path.split("."):
        if isinstance(current, dict) and part in current:
            current = current[part]
        elif isinstance(current, list) and part.isdigit() and int(part) < len(current):
            current = current[int(part)]
        else:
            return False, None
    return True, current


def nullable_semantics(data: dict[str, Any], relative: str, diagnostics: Diagnostics) -> set[str]:
    result = set(KNOWN_SEMANTIC_NULLS)
    validation = data.get("validation_parameters")
    if not isinstance(validation, dict):
        return result
    declared = validation.get("nullable_semantics", [])
    if declared == []:
        return result
    if not isinstance(declared, list) or any(not isinstance(item, str) for item in declared):
        diagnostics.add(relative, "nullable-semantics", "validation_parameters.nullable_semantics must be a list of dot paths")
        return result
    for path in declared:
        exists, value = resolve_dot_path(data, path)
        if not exists or value is not None:
            diagnostics.add(relative, "nullable-semantics", f"declared semantic-null path {path} must exist and contain null")
        else:
            result.add(path)
    return result


def check_author_inputs(data: dict[str, Any], relative: str, diagnostics: Diagnostics) -> tuple[set[str], set[str]]:
    semantic = nullable_semantics(data, relative, diagnostics)
    nulls = {path for path, value in json_paths(data) if value is None and path not in semantic}
    items = data.get("author_input_needed")
    author_paths: list[str] = []
    if not isinstance(items, list):
        diagnostics.add(relative, "author-input-schema", "author_input_needed must be an array")
        return nulls, set()
    for index, item in enumerate(items):
        if not isinstance(item, dict) or list(item.keys()) != ["path", "question"]:
            diagnostics.add(relative, "author-input-schema", f"item {index} must contain path then question")
            continue
        path = item.get("path")
        question = item.get("question")
        if not isinstance(path, str) or not path:
            diagnostics.add(relative, "author-input-path", f"item {index} path must be nonempty")
            continue
        author_paths.append(path)
        exists, value = resolve_dot_path(data, path)
        if not exists or value is not None:
            diagnostics.add(relative, "author-input-path", f"path {path} must resolve to a null leaf")
        if not isinstance(question, str) or not question.startswith("AUTHOR_INPUT_NEEDED: "):
            diagnostics.add(relative, "author-input-question", f"item {index} question must start with AUTHOR_INPUT_NEEDED: ")
    duplicates = {path for path in author_paths if author_paths.count(path) > 1}
    for path in sorted(duplicates):
        diagnostics.add(relative, "author-input-duplicate", f"path {path} occurs more than once")
    author_set = set(author_paths)
    for path in sorted(nulls - author_set):
        diagnostics.add(relative, "author-input-missing", f"unknown null path {path} lacks author_input_needed")
    for path in sorted(author_set - nulls):
        diagnostics.add(relative, "author-input-extra", f"path {path} is not an unknown null")
    return nulls, author_set


def is_drawing_extent_argument(data: Any, path: str) -> bool:
    """Keep explicit drawing geometry, never output-device dimensions.

    A call is represented as {"function": "geom_*", "arguments": {...}};
    qualified functions and nested position_* calls use the same shape.
    """
    if not isinstance(data, dict) or data.get("module") != "visualization":
        return False
    if not re.fullmatch(r"parameters_by_step\.VIZ-[0-9]{2,}\..+\.arguments\.(?:width|height)", path):
        # Also permit a call directly at the step parameter root.
        if not re.fullmatch(r"parameters_by_step\.VIZ-[0-9]{2,}\.arguments\.(?:width|height)", path):
            return False
    call_path = path.rsplit(".arguments.", 1)[0]
    exists, call = resolve_dot_path(data, call_path)
    if not exists or not isinstance(call, dict):
        return False
    function = call.get("function")
    return isinstance(function, str) and (
        bool(re.fullmatch(
            r"(?:[A-Za-z][A-Za-z0-9.]*::)?(?:geom|position)_[A-Za-z][A-Za-z0-9_]*", function
        ))
        or function in {"stat_summary", "ggplot2::stat_summary", "cowplot::draw_plot"}
    )


def check_json_context(data: Any, relative: str, diagnostics: Diagnostics) -> None:
    forbidden_keys = re.compile(r"(?:^|_)(?:save|output_path|input_path|filename|file_name|sheet|device|dpi|width|height|package_version|install)(?:_|$)", re.I)
    for path, value in json_paths(data):
        key = path.rsplit(".", 1)[-1]
        if key != "schema_version" and forbidden_keys.search(key) and not is_drawing_extent_argument(data, path):
            diagnostics.add(relative, "context-json-key", f"context-specific key {path} is not allowed")
        if isinstance(value, str):
            check_context_text(value, relative, diagnostics)


def check_module_leakage(data: dict[str, Any], module: str, relative: str, diagnostics: Diagnostics) -> None:
    forbidden = {
        "preprocessing": {"plot", "layer", "aesthetic", "scale", "facet", "theme", "coordinate", "model", "formula", "contrast", "emm", "p_value", "cld", "distribution", "link_function"},
        "visualization": {"aggregate", "aggregation", "summarize", "summary_statistic", "group_by", "model", "formula", "contrast", "emm", "p_value", "cld", "distribution", "link_function"},
        "statistics": {"plot", "layer", "aesthetic", "scale", "facet", "theme", "coordinate", "device", "dpi"},
    }[module]
    handoff_keys = {
        "analysis_ready_data", "plot_ready_data", "annotation_table", "cld_table",
        "required_columns", "unique_key", "role",
    }
    for path, _ in json_paths(data):
        key = path.rsplit(".", 1)[-1].lower()
        if key in handoff_keys:
            continue
        if key in forbidden or any(key.startswith(token + "_") for token in forbidden):
            diagnostics.add(relative, "module-boundary-key", f"key {path} indicates operation leakage into {module}")


def parse_workflow(text: str, prefix: str, relative: str, diagnostics: Diagnostics) -> tuple[list[str], dict[str, str]]:
    top_sections: list[str] = []
    steps: list[str] = []
    parameter_refs: dict[str, str] = {}
    current_step: str | None = None
    fields: dict[str, list[str]] = {}
    for line in text.splitlines():
        top = re.fullmatch(r"#\s+(.+?)\s*", line)
        if top:
            top_sections.append(top.group(1))
            current_step = None
            continue
        step = re.fullmatch(r"##\s+([^\s]+)(?:\s+.+)?", line)
        if step:
            current_step = step.group(1)
            steps.append(current_step)
            fields[current_step] = []
            continue
        if current_step:
            field = re.fullmatch(r"-\s+(入力|操作|出力|実行条件|停止条件|パラメータ)：\s*(.*)", line)
            if field:
                field_name, value = field.groups()
                fields[current_step].append(field_name)
                if field_name == "パラメータ":
                    ref = re.fullmatch(r"`parameters_by_step\.([^`]+)`", value.strip())
                    if ref:
                        parameter_refs[current_step] = ref.group(1)
                    else:
                        diagnostics.add(relative, "workflow-parameter-ref", f"step {current_step} has an invalid parameter reference")
    if top_sections != MD_SECTIONS:
        diagnostics.add(relative, "workflow-sections", "top-level sections must match the required seven-section order")
    id_re = re.compile(rf"{prefix}-[0-9]{{2,}}")
    for step in steps:
        if not id_re.fullmatch(step):
            diagnostics.add(relative, "workflow-step-id", f"invalid step ID {step}")
        if fields.get(step) != STEP_FIELDS:
            diagnostics.add(relative, "workflow-step-fields", f"step {step} must contain each required field once and in order")
    expected = [f"{prefix}-{number:02d}" for number in range(1, len(steps) + 1)]
    if steps != expected:
        diagnostics.add(relative, "workflow-step-sequence", "step IDs must be unique and consecutive from 01")
    return steps, parameter_refs


def check_statistics_rules(data: dict[str, Any], relative: str, diagnostics: Diagnostics, nulls: set[str]) -> None:
    readiness = data.get("execution_readiness")
    design = data.get("design_parameters")
    if not isinstance(readiness, dict):
        diagnostics.add(relative, "statistics-readiness", "execution_readiness must be an object")
        return
    status = readiness.get("status")
    blocked_by = readiness.get("blocked_by")
    if list(readiness.keys()) != ["status", "blocked_by"]:
        diagnostics.add(relative, "statistics-readiness", "execution_readiness must contain status then blocked_by")
    if status not in {"ready", "review_required", "blocked", "not_applicable"}:
        diagnostics.add(relative, "statistics-readiness", "invalid execution_readiness.status")
    if not isinstance(blocked_by, list) or any(not isinstance(item, str) for item in blocked_by):
        diagnostics.add(relative, "statistics-blocked-by", "blocked_by must be a string array")
        blocked_set: set[str] = set()
    else:
        blocked_set = set(blocked_by)
        if len(blocked_set) != len(blocked_by):
            diagnostics.add(relative, "statistics-blocked-by", "blocked_by paths must be unique")
        for path in blocked_set:
            exists, value = resolve_dot_path(data, path)
            if not exists or value is not None:
                diagnostics.add(relative, "statistics-blocked-by", f"blocked path {path} must resolve to a null leaf")
    design_nulls = {path for path in nulls if path.startswith("design_parameters.")}
    critical_tokens = ("experimental_unit", "independent_unit", "repeated_measure", "replicate_structure", "block_role", "comparison_family")
    critical_nulls = {path for path in design_nulls if any(token in path.lower() for token in critical_tokens)}
    if critical_nulls and status != "blocked":
        diagnostics.add(relative, "statistics-critical-unknown", "critical design unknowns require blocked readiness")
    if status == "blocked":
        if not design_nulls:
            diagnostics.add(relative, "statistics-blocked-empty", "blocked readiness requires unresolved design paths")
        if blocked_set != design_nulls:
            diagnostics.add(relative, "statistics-blocked-completeness", "blocked_by must equal all unresolved design paths")
    elif blocked_set:
        diagnostics.add(relative, "statistics-blocked-by", "blocked_by must be empty unless readiness is blocked")
    if not isinstance(design, dict):
        diagnostics.add(relative, "statistics-design", "design_parameters must be an object")


def check_module(root: Path, module: str, diagnostics: Diagnostics) -> dict[str, Any] | None:
    prefix, stem = MODULES[module]
    json_relative = f"references/{stem}_params.json"
    md_relative = f"references/{stem}_workflow.md"
    data = parse_json(root, json_relative, diagnostics)
    text = read_text(root, md_relative, diagnostics)
    if not isinstance(data, dict) or text is None:
        if data is not None and not isinstance(data, dict):
            diagnostics.add(json_relative, "json-root", "top-level JSON value must be an object")
        return None
    expected_keys = STAT_KEYS if module == "statistics" else BASE_KEYS
    if ordered_keys(data) != expected_keys:
        diagnostics.add(json_relative, "json-top-level-order", "top-level keys must exactly match the module schema and order")
    if data.get("schema_version") != "1.0":
        diagnostics.add(json_relative, "json-schema-version", "schema_version must equal 1.0")
    if data.get("module") != module:
        diagnostics.add(json_relative, "json-module", f"module must equal {module}")
    applicability = data.get("module_applicability")
    if not isinstance(applicability, dict) or list(applicability.keys()) != ["status", "reason"]:
        diagnostics.add(json_relative, "module-applicability", "module_applicability must contain status then reason")
        status = None
    else:
        status = applicability.get("status")
        if status not in {"applicable", "out_of_scope"}:
            diagnostics.add(json_relative, "module-applicability", "status must be applicable or out_of_scope")
        if status == "applicable" and applicability.get("reason") is not None:
            diagnostics.add(json_relative, "module-applicability", "applicable reason must be semantic null")
        if status == "out_of_scope" and (not isinstance(applicability.get("reason"), str) or not applicability.get("reason", "").strip()):
            diagnostics.add(json_relative, "module-applicability", "out_of_scope reason must be nonempty")
    steps, parameter_refs = parse_workflow(text, prefix, md_relative, diagnostics)
    step_order = data.get("step_order")
    parameters = data.get("parameters_by_step")
    if not isinstance(step_order, list) or any(not isinstance(item, str) for item in step_order):
        diagnostics.add(json_relative, "step-order", "step_order must be a string array")
        step_order = []
    if not isinstance(parameters, dict):
        diagnostics.add(json_relative, "parameters-by-step", "parameters_by_step must be an object")
        parameter_keys: list[str] = []
    else:
        parameter_keys = list(parameters.keys())
        for key, value in parameters.items():
            if not isinstance(value, dict):
                diagnostics.add(json_relative, "parameters-by-step", f"parameters_by_step.{key} must be an object")
    if steps != step_order or steps != parameter_keys:
        diagnostics.add(json_relative, "step-parity", "MD headings, step_order, and parameters_by_step keys/order must match")
    for step in steps:
        if parameter_refs.get(step) != step:
            diagnostics.add(md_relative, "workflow-parameter-parity", f"step {step} must reference its matching JSON object")
    structural_keys = ("column_roles", "input_contract", "output_contract", "validation_parameters")
    for key in structural_keys:
        if not isinstance(data.get(key), dict):
            diagnostics.add(json_relative, "json-object-field", f"{key} must be an object")
    if status == "out_of_scope":
        for key in ("column_roles", "input_contract", "output_contract", "step_order", "parameters_by_step", "validation_parameters", "author_input_needed"):
            if data.get(key) not in ({}, []):
                diagnostics.add(json_relative, "out-of-scope-empty", f"{key} must be empty for out_of_scope")
        if steps:
            diagnostics.add(md_relative, "out-of-scope-steps", "out_of_scope workflow must not contain step headings")
        if "該当する原子的処理なし" not in text:
            diagnostics.add(md_relative, "out-of-scope-marker", "out_of_scope workflow must state 該当する原子的処理なし")
        if module == "statistics":
            readiness = data.get("execution_readiness")
            if readiness != {"status": "not_applicable", "blocked_by": []}:
                diagnostics.add(json_relative, "out-of-scope-statistics", "statistics readiness must be not_applicable with empty blocked_by")
            if data.get("design_parameters") != {}:
                diagnostics.add(json_relative, "out-of-scope-statistics", "statistics design_parameters must be empty")
    elif status == "applicable" and not steps:
        diagnostics.add(md_relative, "applicable-steps", "applicable workflow must have at least one step")
    nulls, _ = check_author_inputs(data, json_relative, diagnostics)
    if module == "statistics":
        check_statistics_rules(data, json_relative, diagnostics, nulls)
    check_module_leakage(data, module, json_relative, diagnostics)
    check_json_context(data, json_relative, diagnostics)
    check_context_text(text, md_relative, diagnostics)
    return data


def check_handoff_shape(value: Any, path: str, relative: str, diagnostics: Diagnostics) -> bool:
    if not isinstance(value, dict):
        diagnostics.add(relative, "cross-module-shape", f"{path} must be an object")
        return False
    if list(value) != ["role", "required_columns", "unique_key"]:
        diagnostics.add(
            relative,
            "cross-module-shape",
            f"{path} must contain role, required_columns, then unique_key",
        )
        return False
    if not isinstance(value.get("role"), str) or not value["role"]:
        diagnostics.add(relative, "cross-module-shape", f"{path}.role must be nonempty")
    elif value["role"] != path.rsplit(".", 1)[-1]:
        diagnostics.add(relative, "cross-module-shape", f"{path}.role must equal its contract key")
    for key in ("required_columns", "unique_key"):
        items = value.get(key)
        if (
            not isinstance(items, list)
            or not items
            or any(not isinstance(item, str) or not item for item in items)
            or len(items) != len(set(items))
        ):
            diagnostics.add(
                relative, "cross-module-shape", f"{path}.{key} must be a nonempty unique string array"
            )
    return True


def module_is_applicable(data: dict[str, Any]) -> bool:
    applicability = data.get("module_applicability")
    return isinstance(applicability, dict) and applicability.get("status") == "applicable"


def check_cross_module_contracts(modules: dict[str, dict[str, Any] | None], diagnostics: Diagnostics) -> None:
    prep = modules.get("preprocessing") or {}
    for target, role in (("statistics", "analysis_ready_data"), ("visualization", "plot_ready_data")):
        downstream = modules.get(target) or {}
        upstream_contract = (prep.get("output_contract") or {}).get(role) if isinstance(prep.get("output_contract"), dict) else None
        downstream_contract = (downstream.get("input_contract") or {}).get(role) if isinstance(downstream.get("input_contract"), dict) else None
        relevant = module_is_applicable(prep) and module_is_applicable(downstream)
        downstream_relative = f"references/{MODULES[target][1]}_params.json"
        if relevant and upstream_contract is None:
            diagnostics.add(
                "references/data_preprocessing_params.json",
                "cross-module-missing",
                f"output_contract.{role} is required when {target} is applicable",
            )
        if relevant and downstream_contract is None:
            diagnostics.add(
                downstream_relative,
                "cross-module-missing",
                f"input_contract.{role} is required when preprocessing is applicable",
            )
        upstream_ok = upstream_contract is not None and check_handoff_shape(
            upstream_contract, f"output_contract.{role}", "references/data_preprocessing_params.json", diagnostics
        )
        downstream_ok = downstream_contract is not None and check_handoff_shape(
            downstream_contract, f"input_contract.{role}", downstream_relative, diagnostics
        )
        if upstream_ok and downstream_ok and upstream_contract != downstream_contract:
            diagnostics.add(
                downstream_relative,
                "cross-module-contract",
                f"input_contract.{role} must match preprocessing output_contract.{role}",
            )
    stat = modules.get("statistics") or {}
    viz = modules.get("visualization") or {}
    for role in ("annotation_table", "cld_table"):
        stat_contract = (stat.get("output_contract") or {}).get(role) if isinstance(stat.get("output_contract"), dict) else None
        viz_contract = (viz.get("input_contract") or {}).get(role) if isinstance(viz.get("input_contract"), dict) else None
        stat_ok = stat_contract is not None and check_handoff_shape(
            stat_contract, f"output_contract.{role}", "references/statistical_analysis_params.json", diagnostics
        )
        viz_ok = viz_contract is not None and check_handoff_shape(
            viz_contract, f"input_contract.{role}", "references/data_visualization_params.json", diagnostics
        )
        if stat_ok and viz_ok and stat_contract != viz_contract:
            diagnostics.add("references/data_visualization_params.json", "cross-module-contract", f"input_contract.{role} must match statistics output_contract.{role}")


def check_provenance(root: Path, diagnostics: Diagnostics) -> None:
    relative = "references/source_provenance.json"
    data = parse_json(root, relative, diagnostics)
    if not isinstance(data, dict):
        if data is not None:
            diagnostics.add(relative, "provenance-root", "provenance must be an object")
        return
    schema_version = data.get("schema_version")
    versioned = schema_version is not None
    if versioned and schema_version != PROVENANCE_SCHEMA_VERSION:
        diagnostics.add(relative, "provenance-schema-version", f"schema_version must equal {PROVENANCE_SCHEMA_VERSION}")
    legacy_keys = ["sources", "family_decisions", "parameter_conflicts"]
    versioned_keys = [
        "schema_version", "bindings", "operation_step_coverage", "sources",
        "family_decisions", "implementation_variants", "parameter_conflicts",
    ]
    if list(data) != (versioned_keys if versioned else legacy_keys):
        diagnostics.add(relative, "provenance-schema", "top-level fields/order do not match the selected provenance schema")
    required = ("sources", "family_decisions", "parameter_conflicts")
    for key in required:
        if not isinstance(data.get(key), list):
            diagnostics.add(relative, "provenance-schema", f"{key} must be an array")
    if isinstance(data.get("sources"), list) and not data["sources"]:
        diagnostics.add(relative, "provenance-schema", "sources must contain at least one static locator")
    if isinstance(data.get("family_decisions"), list) and not data["family_decisions"]:
        diagnostics.add(relative, "provenance-schema", "family_decisions must contain at least one decision")
    if versioned:
        bindings = data.get("bindings")
        if not isinstance(bindings, dict) or list(bindings) != BINDING_KEYS:
            diagnostics.add(relative, "provenance-bindings", "bindings must contain the four required hashes in schema order")
        else:
            for key, value in bindings.items():
                if not isinstance(value, str) or not SHA256_RE.fullmatch(value):
                    diagnostics.add(relative, "provenance-bindings", f"bindings.{key} must be lowercase 64-hex")
        if not isinstance(data.get("operation_step_coverage"), list) or not data["operation_step_coverage"]:
            diagnostics.add(relative, "provenance-operation-coverage", "operation_step_coverage must be a nonempty array")
        if not isinstance(data.get("implementation_variants"), list):
            diagnostics.add(relative, "provenance-variant", "implementation_variants must be an array")
    for path, value in json_paths(data):
        if isinstance(value, str) and ("\n" in value or len(value) > 1000):
            diagnostics.add(relative, "provenance-embedded-content", f"{path} appears to embed source content instead of a concise record")
    source_ids: list[str] = []
    for index, source in enumerate(data.get("sources", []) if isinstance(data.get("sources"), list) else []):
        source_path = f"sources.{index}"
        required_source = ["repository_id", "repository_revision", "relative_path", "content_sha256", "role", "evidence"]
        if versioned:
            required_source.insert(0, "source_id")
        if not isinstance(source, dict) or any(key not in source for key in required_source):
            diagnostics.add(relative, "provenance-source", f"{source_path} lacks required locator fields")
            continue
        if versioned:
            source_id = source.get("source_id")
            if not isinstance(source_id, str) or not SOURCE_ID_RE.fullmatch(source_id):
                diagnostics.add(relative, "provenance-source-id", f"{source_path}.source_id is invalid")
            else:
                source_ids.append(source_id)
        locator = source.get("relative_path")
        locator_parts = locator.split("/") if isinstance(locator, str) else []
        if (
            not isinstance(locator, str)
            or not locator
            or locator.startswith(("/", "~"))
            or any(part in {"", ".", ".."} for part in locator_parts)
            or ":" in locator
            or "\\" in locator
        ):
            diagnostics.add(relative, "provenance-relative-path", f"{source_path}.relative_path must be a repository-relative POSIX path without ..")
        digest = source.get("content_sha256")
        if not isinstance(digest, str) or not re.fullmatch(r"[0-9a-f]{64}", digest):
            diagnostics.add(relative, "provenance-sha256", f"{source_path}.content_sha256 must be lowercase 64-hex")
        revision = source.get("repository_revision")
        if revision is not None and (not isinstance(revision, str) or not re.fullmatch(r"[0-9a-f]{40}", revision)):
            diagnostics.add(relative, "provenance-revision", f"{source_path}.repository_revision must be full lowercase 40-hex or null")
        if not isinstance(source.get("repository_id"), str) or not source.get("repository_id"):
            diagnostics.add(relative, "provenance-source", f"{source_path}.repository_id must be nonempty")
        if source.get("role") not in {"entrypoint", "implementation", "documentation", "test", "output_evidence"}:
            diagnostics.add(relative, "provenance-role", f"{source_path}.role is invalid")
        if not isinstance(source.get("evidence"), str) or not source.get("evidence"):
            diagnostics.add(relative, "provenance-source", f"{source_path}.evidence must be nonempty")
    if versioned and len(source_ids) != len(set(source_ids)):
        diagnostics.add(relative, "provenance-source-id", "source_id values must be unique")
    source_id_set = set(source_ids)
    for index, decision in enumerate(data.get("family_decisions", []) if isinstance(data.get("family_decisions"), list) else []):
        required_decision = {"candidate_family_id", "decision", "existing_skill", "matched_contracts", "unmatched_contracts", "evidence_source_ids"}
        if not isinstance(decision, dict) or not required_decision.issubset(decision):
            diagnostics.add(relative, "provenance-family-decision", f"family_decisions.{index} lacks required fields")
        elif decision.get("decision") not in {"reuse_existing", "extend_existing", "create_new", "unresolved_cluster"}:
            diagnostics.add(relative, "provenance-family-decision", f"family_decisions.{index}.decision is invalid")
        if versioned and isinstance(decision, dict):
            evidence_ids = decision.get("evidence_source_ids")
            if not isinstance(evidence_ids, list) or not evidence_ids or any(not isinstance(item, str) for item in evidence_ids):
                diagnostics.add(relative, "provenance-evidence-link", f"family_decisions.{index}.evidence_source_ids must be nonempty")
            else:
                unknown = sorted(set(evidence_ids) - source_id_set)
                if unknown:
                    diagnostics.add(relative, "provenance-evidence-link", f"family_decisions.{index} references unknown source IDs")
    variant_operation_ids: set[str] = set()
    variant_ids: list[str] = []
    if versioned and isinstance(data.get("implementation_variants"), list):
        expected_variant_keys = [
            "variant_id", "operation_ids", "evidence_source_ids", "compatibility", "applicability",
        ]
        for index, variant in enumerate(data["implementation_variants"]):
            path = f"implementation_variants.{index}"
            if not isinstance(variant, dict) or list(variant) != expected_variant_keys:
                diagnostics.add(relative, "provenance-variant", f"{path} has an invalid shape")
                continue
            variant_id = variant.get("variant_id")
            if not isinstance(variant_id, str) or not variant_id:
                diagnostics.add(relative, "provenance-variant", f"{path}.variant_id must be nonempty")
            else:
                variant_ids.append(variant_id)
            operations = variant.get("operation_ids")
            if not isinstance(operations, list) or not operations or any(not isinstance(item, str) or not item for item in operations):
                diagnostics.add(relative, "provenance-variant", f"{path}.operation_ids must be nonempty")
            else:
                variant_operation_ids.update(operations)
            evidence_ids = variant.get("evidence_source_ids")
            if not isinstance(evidence_ids, list) or not evidence_ids or not set(evidence_ids).issubset(source_id_set):
                diagnostics.add(relative, "provenance-evidence-link", f"{path}.evidence_source_ids must reference known sources")
            if variant.get("compatibility") not in {"compatible", "distinct_contract", "unresolved"}:
                diagnostics.add(relative, "provenance-variant", f"{path}.compatibility is invalid")
            if not isinstance(variant.get("applicability"), str) or not variant["applicability"]:
                diagnostics.add(relative, "provenance-variant", f"{path}.applicability must be nonempty")
        if len(variant_ids) != len(set(variant_ids)):
            diagnostics.add(relative, "provenance-variant", "variant_id values must be unique")
    if versioned and isinstance(data.get("operation_step_coverage"), list):
        all_steps: set[str] = set()
        for module, (_, stem) in MODULES.items():
            params = parse_json(root, f"references/{stem}_params.json", Diagnostics())
            if isinstance(params, dict) and isinstance(params.get("step_order"), list):
                all_steps.update(item for item in params["step_order"] if isinstance(item, str))
        covered_steps: set[str] = set()
        coverage_operations: list[str] = []
        for index, record in enumerate(data["operation_step_coverage"]):
            path = f"operation_step_coverage.{index}"
            if not isinstance(record, dict) or list(record) != ["operation_id", "canonical_step_ids", "evidence_source_ids"]:
                diagnostics.add(relative, "provenance-operation-coverage", f"{path} has an invalid shape")
                continue
            operation_id = record.get("operation_id")
            if not isinstance(operation_id, str) or not operation_id:
                diagnostics.add(relative, "provenance-operation-coverage", f"{path}.operation_id must be nonempty")
            else:
                coverage_operations.append(operation_id)
            steps = record.get("canonical_step_ids")
            if not isinstance(steps, list) or not steps or not set(steps).issubset(all_steps):
                diagnostics.add(relative, "provenance-operation-coverage", f"{path}.canonical_step_ids must reference package steps")
            else:
                covered_steps.update(steps)
            evidence_ids = record.get("evidence_source_ids")
            if not isinstance(evidence_ids, list) or not evidence_ids or not set(evidence_ids).issubset(source_id_set):
                diagnostics.add(relative, "provenance-evidence-link", f"{path}.evidence_source_ids must reference known sources")
        if len(coverage_operations) != len(set(coverage_operations)):
            diagnostics.add(relative, "provenance-operation-coverage", "operation_id values must be unique")
        if set(coverage_operations) != variant_operation_ids:
            diagnostics.add(relative, "provenance-operation-coverage", "coverage operation IDs must equal variant operation IDs")
        if covered_steps != all_steps:
            diagnostics.add(relative, "provenance-operation-coverage", "every package step must be covered")
    for index, conflict in enumerate(data.get("parameter_conflicts", []) if isinstance(data.get("parameter_conflicts"), list) else []):
        if not isinstance(conflict, dict):
            diagnostics.add(relative, "provenance-conflict", f"parameter_conflicts.{index} lacks conflict-resolution fields")
            continue
        semantic_key = next((key for key in ("semantic_parameter", "parameter_path") if key in conflict), None)
        observations_key = next((key for key in ("observations", "source_values", "variants") if key in conflict), None)
        resolution_key = next(
            (
                key
                for key in (
                    "resolution_or_author_question",
                    "resolution_reason",
                    "resolution",
                    "author_question",
                )
                if key in conflict
            ),
            None,
        )
        if semantic_key is None or observations_key is None or resolution_key is None or "conflict_id" not in conflict or "resolution_status" not in conflict:
            diagnostics.add(relative, "provenance-conflict", f"parameter_conflicts.{index} lacks conflict-resolution fields")
            continue
        if not isinstance(conflict.get(observations_key), list) or not conflict[observations_key]:
            diagnostics.add(relative, "provenance-conflict", f"parameter_conflicts.{index}.observations must be nonempty")
        elif versioned:
            for observation_index, observation in enumerate(conflict[observations_key]):
                if not isinstance(observation, dict) or observation.get("source_id") not in source_id_set:
                    diagnostics.add(
                        relative,
                        "provenance-evidence-link",
                        f"parameter_conflicts.{index}.observations.{observation_index} must reference a known source_id",
                    )
        for key in ("conflict_id", semantic_key, "resolution_status", resolution_key):
            if not isinstance(conflict.get(key), str) or not conflict[key].strip():
                diagnostics.add(relative, "provenance-conflict", f"parameter_conflicts.{index}.{key} must be nonempty")


def validate(root: Path) -> Diagnostics:
    diagnostics = Diagnostics()
    check_required_files(root, diagnostics)
    check_skill(root, diagnostics)
    check_openai(root, diagnostics)
    modules = {module: check_module(root, module, diagnostics) for module in MODULES}
    check_cross_module_contracts(modules, diagnostics)
    check_provenance(root, diagnostics)
    return diagnostics


def main(argv: list[str]) -> int:
    if len(argv) == 1:
        script = Path(__file__).resolve()
        if script.name != "quick_validate.py" or script.parent.name != "scripts":
            print("usage: atomic-analysis-skill-validator.py /path/to/skill", file=sys.stderr)
            return 2
        root = script.parent.parent
    elif len(argv) == 2:
        root = Path(argv[1]).expanduser().resolve()
    else:
        print("usage: atomic-analysis-skill-validator.py /path/to/skill", file=sys.stderr)
        return 2
    if not root.is_dir():
        print("usage: Skill path must be an existing directory", file=sys.stderr)
        return 2
    try:
        diagnostics = validate(root)
    except Exception as exc:  # validator failure, not a package violation
        print(f"validator-internal-error:{exc.__class__.__name__}", file=sys.stderr)
        return 2
    diagnostics.emit()
    return 1 if diagnostics.items else 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv))
