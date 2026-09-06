#!/usr/bin/env python3
"""Generate one atomic-analysis Skill from a fully explicit JSON manifest."""

from __future__ import annotations

import argparse
import hashlib
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path
from typing import Any


MODULES = {
    "preprocessing": ("PREP", "data_preprocessing"),
    "visualization": ("VIZ", "data_visualization"),
    "statistics": ("STAT", "statistical_analysis"),
}
LEGACY_ROOT_KEYS = {
    "name",
    "description",
    "display_name",
    "short_description",
    "default_prompt",
    "modules",
    "provenance",
}
MANIFEST_SCHEMA_VERSION = "1.1"
ROOT_KEYS = LEGACY_ROOT_KEYS | {
    "manifest_schema_version",
    "bindings",
    "operation_step_coverage",
}
BINDING_KEYS = {
    "catalog_sha256",
    "operation_provenance_sha256",
    "packaging_contract_sha256",
    "verification_sha256",
}
COMMON_MODULE_KEYS = {
    "applicability",
    "reason",
    "scope",
    "input_contract_text",
    "steps",
    "output_contract_text",
    "completion_text",
    "out_of_scope_text",
    "author_input_needed_text",
    "column_roles",
    "input_contract",
    "output_contract",
    "validation_parameters",
    "author_input_needed",
}
STEP_KEYS = {"id", "title", "input", "operation", "output", "condition", "stop", "parameters"}
SOURCE_ID_RE = re.compile(r"[a-z0-9][a-z0-9._:-]*")
SHA256_RE = re.compile(r"[0-9a-f]{64}")


class ManifestError(ValueError):
    pass


def fail(message: str) -> None:
    raise ManifestError(message)


def require_object(value: Any, path: str) -> dict[str, Any]:
    if not isinstance(value, dict):
        fail(f"{path} must be an object")
    return value


def require_array(value: Any, path: str) -> list[Any]:
    if not isinstance(value, list):
        fail(f"{path} must be an array")
    return value


def require_text(value: Any, path: str, *, one_line: bool = False) -> str:
    if not isinstance(value, str) or not value.strip():
        fail(f"{path} must be a nonempty string")
    if one_line and ("\n" in value or "\r" in value):
        fail(f"{path} must be a single line")
    return value


def require_exact_keys(value: dict[str, Any], expected: set[str], path: str) -> None:
    missing = sorted(expected - set(value))
    extra = sorted(set(value) - expected)
    if missing:
        fail(f"{path} missing required field(s): {', '.join(missing)}")
    if extra:
        fail(f"{path} has unsupported field(s): {', '.join(extra)}")


def validate_author_inputs(module: dict[str, Any], path: str) -> None:
    items = require_array(module["author_input_needed"], f"{path}.author_input_needed")
    for index, item in enumerate(items):
        obj = require_object(item, f"{path}.author_input_needed[{index}]")
        if list(obj) != ["path", "question"]:
            fail(f"{path}.author_input_needed[{index}] must contain path then question")
        require_text(obj["path"], f"{path}.author_input_needed[{index}].path", one_line=True)
        question = require_text(
            obj["question"], f"{path}.author_input_needed[{index}].question", one_line=True
        )
        if not question.startswith("AUTHOR_INPUT_NEEDED: "):
            fail(f"{path}.author_input_needed[{index}].question has an invalid prefix")


def validate_module(name: str, value: Any) -> dict[str, Any]:
    path = f"modules.{name}"
    module = require_object(value, path)
    expected = COMMON_MODULE_KEYS | ({"execution_readiness", "design_parameters"} if name == "statistics" else set())
    require_exact_keys(module, expected, path)
    status = module["applicability"]
    if status not in {"applicable", "out_of_scope"}:
        fail(f"{path}.applicability must be applicable or out_of_scope")
    for field in (
        "scope",
        "input_contract_text",
        "output_contract_text",
        "completion_text",
        "out_of_scope_text",
        "author_input_needed_text",
    ):
        require_text(module[field], f"{path}.{field}")
    for field in ("column_roles", "input_contract", "output_contract", "validation_parameters"):
        require_object(module[field], f"{path}.{field}")
    validate_author_inputs(module, path)
    steps = require_array(module["steps"], f"{path}.steps")
    prefix = MODULES[name][0]
    for index, item in enumerate(steps):
        step_path = f"{path}.steps[{index}]"
        step = require_object(item, step_path)
        require_exact_keys(step, STEP_KEYS, step_path)
        expected_id = f"{prefix}-{index + 1:02d}"
        if step["id"] != expected_id:
            fail(f"{step_path}.id must be {expected_id}")
        for field in ("title", "input", "operation", "output", "condition", "stop"):
            require_text(step[field], f"{step_path}.{field}", one_line=True)
        require_object(step["parameters"], f"{step_path}.parameters")

    if status == "applicable":
        if module["reason"] is not None:
            fail(f"{path}.reason must be null when applicable")
        if not steps:
            fail(f"{path}.steps must contain at least one step when applicable")
    else:
        if not isinstance(module["reason"], str) or not module["reason"].strip():
            fail(f"{path}.reason must be nonempty when out_of_scope")
        empties = {
            "steps": [],
            "column_roles": {},
            "input_contract": {},
            "output_contract": {},
            "validation_parameters": {},
            "author_input_needed": [],
        }
        for field, expected_empty in empties.items():
            if module[field] != expected_empty:
                fail(f"{path}.{field} must be empty when out_of_scope")

    if name == "statistics":
        readiness = require_object(module["execution_readiness"], f"{path}.execution_readiness")
        if list(readiness) != ["status", "blocked_by"]:
            fail(f"{path}.execution_readiness must contain status then blocked_by")
        if readiness.get("status") not in {"ready", "review_required", "blocked", "not_applicable"}:
            fail(f"{path}.execution_readiness.status is invalid")
        blocked = require_array(readiness.get("blocked_by"), f"{path}.execution_readiness.blocked_by")
        if any(not isinstance(item, str) or not item for item in blocked):
            fail(f"{path}.execution_readiness.blocked_by must contain nonempty strings")
        require_object(module["design_parameters"], f"{path}.design_parameters")
        if status == "out_of_scope":
            if readiness != {"status": "not_applicable", "blocked_by": []}:
                fail(f"{path}.execution_readiness must be not_applicable when out_of_scope")
            if module["design_parameters"] != {}:
                fail(f"{path}.design_parameters must be empty when out_of_scope")
        elif readiness["status"] == "not_applicable":
            fail(f"{path}.execution_readiness cannot be not_applicable when applicable")
    return module


def require_string_array(value: Any, path: str, *, nonempty: bool = False) -> list[str]:
    items = require_array(value, path)
    if any(not isinstance(item, str) or not item for item in items):
        fail(f"{path} must contain nonempty strings")
    if len(items) != len(set(items)):
        fail(f"{path} must contain unique strings")
    if nonempty and not items:
        fail(f"{path} must be nonempty")
    return items


def validate_bindings(value: Any) -> dict[str, str]:
    bindings = require_object(value, "bindings")
    require_exact_keys(bindings, BINDING_KEYS, "bindings")
    for key, digest in bindings.items():
        if not isinstance(digest, str) or not SHA256_RE.fullmatch(digest):
            fail(f"bindings.{key} must be lowercase 64-hex")
    return bindings


def validate_v11_provenance(value: Any) -> tuple[dict[str, Any], set[str]]:
    provenance = require_object(value, "provenance")
    require_exact_keys(
        provenance,
        {"sources", "family_decisions", "implementation_variants", "parameter_conflicts"},
        "provenance",
    )
    for field in provenance:
        require_array(provenance[field], f"provenance.{field}")
    if not provenance["sources"] or not provenance["family_decisions"]:
        fail("provenance sources and family_decisions must be nonempty")
    source_ids: list[str] = []
    source_keys = {
        "source_id", "repository_id", "repository_revision", "relative_path",
        "content_sha256", "role", "evidence",
    }
    for index, raw_source in enumerate(provenance["sources"]):
        path = f"provenance.sources[{index}]"
        source = require_object(raw_source, path)
        require_exact_keys(source, source_keys, path)
        source_id = source.get("source_id")
        if not isinstance(source_id, str) or not SOURCE_ID_RE.fullmatch(source_id):
            fail(f"{path}.source_id is invalid")
        source_ids.append(source_id)
        require_text(source["repository_id"], f"{path}.repository_id", one_line=True)
        revision = source["repository_revision"]
        if revision is not None and (
            not isinstance(revision, str) or not re.fullmatch(r"[0-9a-f]{40}", revision)
        ):
            fail(f"{path}.repository_revision must be full lowercase 40-hex or null")
        relative_path = source["relative_path"]
        if (
            not isinstance(relative_path, str)
            or not relative_path
            or relative_path.startswith(("/", "~"))
            or "\\" in relative_path
            or ":" in relative_path
            or any(part in {"", ".", ".."} for part in relative_path.split("/"))
        ):
            fail(f"{path}.relative_path must be a safe repository-relative POSIX path")
        if not isinstance(source["content_sha256"], str) or not SHA256_RE.fullmatch(
            source["content_sha256"]
        ):
            fail(f"{path}.content_sha256 must be lowercase 64-hex")
        if source["role"] not in {
            "entrypoint", "implementation", "documentation", "test", "output_evidence"
        }:
            fail(f"{path}.role is invalid")
        require_text(source["evidence"], f"{path}.evidence", one_line=True)
    if len(source_ids) != len(set(source_ids)):
        fail("provenance.sources source_id values must be unique")
    source_id_set = set(source_ids)
    for index, raw_decision in enumerate(provenance["family_decisions"]):
        path = f"provenance.family_decisions[{index}]"
        decision = require_object(raw_decision, path)
        required_decision = {
            "candidate_family_id", "decision", "existing_skill", "matched_contracts",
            "unmatched_contracts", "evidence_source_ids",
        }
        missing = sorted(required_decision - set(decision))
        if missing:
            fail(f"{path} missing required field(s): {', '.join(missing)}")
        if decision["decision"] not in {
            "reuse_existing", "extend_existing", "create_new", "unresolved_cluster"
        }:
            fail(f"{path}.decision is invalid")
        evidence_ids = require_string_array(
            decision.get("evidence_source_ids"), f"{path}.evidence_source_ids", nonempty=True
        )
        unknown = sorted(set(evidence_ids) - source_id_set)
        if unknown:
            fail(f"{path}.evidence_source_ids references unknown source_id(s): {', '.join(unknown)}")
    variant_ids: list[str] = []
    operation_ids: set[str] = set()
    variant_keys = {
        "variant_id", "operation_ids", "evidence_source_ids", "compatibility", "applicability",
    }
    for index, raw_variant in enumerate(provenance["implementation_variants"]):
        path = f"provenance.implementation_variants[{index}]"
        variant = require_object(raw_variant, path)
        require_exact_keys(variant, variant_keys, path)
        variant_id = require_text(variant["variant_id"], f"{path}.variant_id", one_line=True)
        variant_ids.append(variant_id)
        operations = require_string_array(
            variant["operation_ids"], f"{path}.operation_ids", nonempty=True
        )
        operation_ids.update(operations)
        evidence_ids = require_string_array(
            variant["evidence_source_ids"], f"{path}.evidence_source_ids", nonempty=True
        )
        unknown = sorted(set(evidence_ids) - source_id_set)
        if unknown:
            fail(f"{path}.evidence_source_ids references unknown source_id(s): {', '.join(unknown)}")
        if variant["compatibility"] not in {"compatible", "distinct_contract", "unresolved"}:
            fail(f"{path}.compatibility is invalid")
        require_text(variant["applicability"], f"{path}.applicability", one_line=True)
    if len(variant_ids) != len(set(variant_ids)):
        fail("provenance.implementation_variants variant_id values must be unique")
    if not variant_ids:
        fail("provenance.implementation_variants must be nonempty")
    for index, raw_conflict in enumerate(provenance["parameter_conflicts"]):
        path = f"provenance.parameter_conflicts[{index}]"
        conflict = require_object(raw_conflict, path)
        required_conflict = {
            "conflict_id", "semantic_parameter", "observations", "resolution_status",
            "resolution_or_author_question",
        }
        missing = sorted(required_conflict - set(conflict))
        if missing:
            fail(f"{path} missing required field(s): {', '.join(missing)}")
        for key in (
            "conflict_id", "semantic_parameter", "resolution_status",
            "resolution_or_author_question",
        ):
            require_text(conflict[key], f"{path}.{key}", one_line=True)
        observations = require_array(conflict.get("observations"), f"{path}.observations")
        if not observations:
            fail(f"{path}.observations must be nonempty")
        for observation_index, raw_observation in enumerate(observations):
            observation_path = f"{path}.observations[{observation_index}]"
            observation = require_object(raw_observation, observation_path)
            if "source_id" not in observation or "value" not in observation:
                fail(f"{observation_path} must contain source_id and value")
            source_id = observation.get("source_id")
            if source_id not in source_id_set:
                fail(f"{observation_path}.source_id references an unknown source_id")
    return provenance, operation_ids


def validate_operation_coverage(
    value: Any, modules: dict[str, Any], source_operation_ids: set[str]
) -> list[dict[str, Any]]:
    coverage = require_array(value, "operation_step_coverage")
    if not coverage:
        fail("operation_step_coverage must be nonempty")
    canonical_steps = {
        step["id"] for module in modules.values() for step in module["steps"]
    }
    seen_operations: list[str] = []
    covered_steps: set[str] = set()
    for index, raw_record in enumerate(coverage):
        path = f"operation_step_coverage[{index}]"
        record = require_object(raw_record, path)
        require_exact_keys(
            record, {"operation_id", "canonical_step_ids", "evidence_source_ids"}, path
        )
        operation_id = require_text(record["operation_id"], f"{path}.operation_id", one_line=True)
        seen_operations.append(operation_id)
        steps = require_string_array(
            record["canonical_step_ids"], f"{path}.canonical_step_ids", nonempty=True
        )
        unknown_steps = sorted(set(steps) - canonical_steps)
        if unknown_steps:
            fail(f"{path}.canonical_step_ids references unknown step(s): {', '.join(unknown_steps)}")
        require_string_array(
            record["evidence_source_ids"], f"{path}.evidence_source_ids", nonempty=True
        )
        covered_steps.update(steps)
    if len(seen_operations) != len(set(seen_operations)):
        fail("operation_step_coverage operation_id values must be unique")
    if source_operation_ids and set(seen_operations) != source_operation_ids:
        fail("operation_step_coverage operation IDs must equal implementation variant operation IDs")
    missing_steps = sorted(canonical_steps - covered_steps)
    if missing_steps:
        fail(f"operation_step_coverage does not cover canonical step(s): {', '.join(missing_steps)}")
    return coverage


def validate_manifest(data: Any) -> dict[str, Any]:
    manifest = require_object(data, "manifest")
    schema_version = manifest.get("manifest_schema_version")
    if schema_version is None:
        require_exact_keys(manifest, LEGACY_ROOT_KEYS, "manifest")
    elif schema_version == MANIFEST_SCHEMA_VERSION:
        require_exact_keys(manifest, ROOT_KEYS, "manifest")
    else:
        fail(f"manifest_schema_version must equal {MANIFEST_SCHEMA_VERSION}")
    name = require_text(manifest["name"], "name", one_line=True)
    if not re.fullmatch(r"[a-z0-9]+(?:-[a-z0-9]+)*", name) or len(name) >= 64:
        fail("name must be lowercase kebab-case and shorter than 64 characters")
    for field in ("description", "display_name", "short_description", "default_prompt"):
        require_text(manifest[field], field, one_line=True)
    if not 25 <= len(manifest["short_description"]) <= 64:
        fail("short_description must contain 25 to 64 characters")
    tokens = re.findall(r"\$[a-z0-9-]+", manifest["default_prompt"])
    if tokens != [f"${name}"]:
        fail(f"default_prompt must contain exactly ${name}")
    modules = require_object(manifest["modules"], "modules")
    require_exact_keys(modules, set(MODULES), "modules")
    validated_modules = {
        module_name: validate_module(module_name, modules[module_name]) for module_name in MODULES
    }
    if schema_version is None:
        provenance = require_object(manifest["provenance"], "provenance")
        require_exact_keys(provenance, {"sources", "family_decisions", "parameter_conflicts"}, "provenance")
        for field in ("sources", "family_decisions", "parameter_conflicts"):
            require_array(provenance[field], f"provenance.{field}")
        if not provenance["sources"] or not provenance["family_decisions"]:
            fail("provenance sources and family_decisions must be nonempty")
    else:
        validate_bindings(manifest["bindings"])
        provenance, operation_ids = validate_v11_provenance(manifest["provenance"])
        coverage = validate_operation_coverage(
            manifest["operation_step_coverage"], validated_modules, operation_ids
        )
        source_ids = {source["source_id"] for source in provenance["sources"]}
        for index, record in enumerate(coverage):
            unknown = sorted(set(record["evidence_source_ids"]) - source_ids)
            if unknown:
                fail(
                    f"operation_step_coverage[{index}].evidence_source_ids references unknown "
                    f"source_id(s): {', '.join(unknown)}"
                )
    return manifest


def json_text(value: Any) -> str:
    return json.dumps(value, ensure_ascii=False, indent=2) + "\n"


def yaml_scalar(value: str) -> str:
    return json.dumps(value, ensure_ascii=False)


def workflow_text(module: dict[str, Any]) -> str:
    lines = [
        "# 対象範囲",
        "",
        module["scope"],
        "",
        "# 入力契約",
        "",
        module["input_contract_text"],
        "",
        "# 番号付きの原子的処理",
        "",
    ]
    if module["steps"]:
        for step in module["steps"]:
            lines.extend(
                [
                    f"## {step['id']} {step['title']}",
                    "",
                    f"- 入力：{step['input']}",
                    f"- 操作：{step['operation']}",
                    f"- 出力：{step['output']}",
                    f"- 実行条件：{step['condition']}",
                    f"- 停止条件：{step['stop']}",
                    f"- パラメータ：`parameters_by_step.{step['id']}`",
                    "",
                ]
            )
    else:
        lines.extend(["該当する原子的処理なし", ""])
    lines.extend(
        [
            "# 出力契約",
            "",
            module["output_contract_text"],
            "",
            "# 完了条件",
            "",
            module["completion_text"],
            "",
            "# 対象外",
            "",
            module["out_of_scope_text"],
            "",
            "# AUTHOR_INPUT_NEEDED",
            "",
            module["author_input_needed_text"],
            "",
        ]
    )
    return "\n".join(lines)


def params_data(module_name: str, module: dict[str, Any]) -> dict[str, Any]:
    data: dict[str, Any] = {
        "schema_version": "1.0",
        "module": module_name,
        "module_applicability": {"status": module["applicability"], "reason": module["reason"]},
    }
    if module_name == "statistics":
        data["execution_readiness"] = module["execution_readiness"]
        data["design_parameters"] = module["design_parameters"]
    data.update(
        {
            "column_roles": module["column_roles"],
            "input_contract": module["input_contract"],
            "output_contract": module["output_contract"],
            "step_order": [step["id"] for step in module["steps"]],
            "parameters_by_step": {step["id"]: step["parameters"] for step in module["steps"]},
            "validation_parameters": module["validation_parameters"],
            "author_input_needed": module["author_input_needed"],
        }
    )
    return data


def contract_test_text() -> str:
    return '''#!/usr/bin/env python3
"""Package-local static contract test; no research analysis is executed."""

from __future__ import annotations

import subprocess
import json
import shutil
import sys
import tempfile
import unittest
from pathlib import Path


class PackageContractTest(unittest.TestCase):
    def test_quick_validator_accepts_package(self) -> None:
        root = Path(__file__).resolve().parents[1]
        result = subprocess.run(
            [sys.executable, str(root / "scripts" / "quick_validate.py")],
            text=True,
            capture_output=True,
            check=False,
        )
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        self.assertEqual(result.stdout, "")
        self.assertEqual(result.stderr, "")

    def test_quick_validator_rejects_step_parity_failure(self) -> None:
        source = Path(__file__).resolve().parents[1]
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary) / source.name
            shutil.copytree(source, root)
            params = root / "references" / "data_preprocessing_params.json"
            data = json.loads(params.read_text(encoding="utf-8"))
            data["step_order"] = ["PREP-99"] if data["step_order"] else ["PREP-99"]
            params.write_text(json.dumps(data, ensure_ascii=False, indent=2) + "\\n", encoding="utf-8")
            result = subprocess.run(
                [sys.executable, str(root / "scripts" / "quick_validate.py")],
                text=True,
                capture_output=True,
                check=False,
            )
            self.assertEqual(result.returncode, 1, result.stdout + result.stderr)
            self.assertIn(":step-parity:", result.stdout)


if __name__ == "__main__":
    unittest.main()
'''


def write_package(root: Path, manifest: dict[str, Any], validator_bytes: bytes) -> None:
    for directory in ("agents", "references", "scripts", "tests"):
        (root / directory).mkdir(parents=True, exist_ok=False)
    name = manifest["name"]
    skill = f'''---
name: {name}
description: {yaml_scalar(manifest["description"])}
---

# {manifest["display_name"]}

Use this Skill only for the analysis family described by its module contracts. Here, a role is an input's semantic role, not an agent persona.

Reuse the user's explicit choices and project records that establish input facts or record the same decision for unchanged inputs and analysis; do not ask again about resolved conditions. Read only applicable modules, and do not request decisions for modules marked outside the callable scope. If a required input role or applicable author decision is unresolved, hold the steps that depend on it while continuing authorized read-only inspection and independent work. Do not invent missing values, defaults or author consent. Revisit a decision when its inputs or analysis conditions change.

- Read [preprocessing workflow](references/data_preprocessing_workflow.md) with [preprocessing parameters](references/data_preprocessing_params.json) for preparation work.
- Read [visualization workflow](references/data_visualization_workflow.md) with [visualization parameters](references/data_visualization_params.json) for drawing work.
- Read [statistical workflow](references/statistical_analysis_workflow.md) with [statistical parameters](references/statistical_analysis_params.json) for inference work.
- Read [source provenance](references/source_provenance.json) only when reviewing evidence and family decisions.
'''
    (root / "SKILL.md").write_text(skill, encoding="utf-8", newline="\n")
    openai = (
        "interface:\n"
        f"  display_name: {yaml_scalar(manifest['display_name'])}\n"
        f"  short_description: {yaml_scalar(manifest['short_description'])}\n"
        f"  default_prompt: {yaml_scalar(manifest['default_prompt'])}\n"
    )
    (root / "agents" / "openai.yaml").write_text(openai, encoding="utf-8", newline="\n")
    for module_name, (_, stem) in MODULES.items():
        module = manifest["modules"][module_name]
        (root / "references" / f"{stem}_workflow.md").write_text(
            workflow_text(module), encoding="utf-8", newline="\n"
        )
        (root / "references" / f"{stem}_params.json").write_text(
            json_text(params_data(module_name, module)), encoding="utf-8", newline="\n"
        )
    provenance = manifest["provenance"]
    if manifest.get("manifest_schema_version") == MANIFEST_SCHEMA_VERSION:
        provenance = {
            "schema_version": MANIFEST_SCHEMA_VERSION,
            "bindings": manifest["bindings"],
            "operation_step_coverage": manifest["operation_step_coverage"],
            "sources": provenance["sources"],
            "family_decisions": provenance["family_decisions"],
            "implementation_variants": provenance["implementation_variants"],
            "parameter_conflicts": provenance["parameter_conflicts"],
        }
    (root / "references" / "source_provenance.json").write_text(
        json_text(provenance), encoding="utf-8", newline="\n"
    )
    (root / "scripts" / "quick_validate.py").write_bytes(validator_bytes)
    (root / "tests" / "contract_test.py").write_text(
        contract_test_text(), encoding="utf-8", newline="\n"
    )


def tree_manifest_hash(root: Path) -> str:
    digest = hashlib.sha256()
    for path in sorted(item for item in root.rglob("*") if item.is_file()):
        relative = path.relative_to(root).as_posix().encode("utf-8")
        content_hash = hashlib.sha256(path.read_bytes()).hexdigest().encode("ascii")
        digest.update(relative + b"\0" + content_hash + b"\n")
    return digest.hexdigest()


def check_rendered_manifest(manifest: dict[str, Any], validator_bytes: bytes) -> None:
    with tempfile.TemporaryDirectory(prefix="atomic-manifest-check-") as parent_text:
        root = Path(parent_text) / manifest["name"]
        root.mkdir()
        write_package(root, manifest, validator_bytes)
        validation = subprocess.run(
            [sys.executable, str(root / "scripts" / "quick_validate.py")],
            text=True,
            capture_output=True,
            check=False,
        )
        if validation.returncode != 0:
            detail = (validation.stdout or validation.stderr).splitlines()
            fail(f"rendered manifest failed validation: {detail[0] if detail else 'no diagnostic'}")


def parse_args(argv: list[str]) -> argparse.Namespace:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--manifest", required=True, type=Path)
    parser.add_argument("--output-root", type=Path)
    parser.add_argument(
        "--check-manifest",
        action="store_true",
        help="validate via a temporary rendered package without promoting it",
    )
    parser.add_argument(
        "--validator-template",
        type=Path,
        default=Path(__file__).with_name("atomic-analysis-skill-validator.py"),
    )
    return parser.parse_args(argv)


def main(argv: list[str] | None = None) -> int:
    args = parse_args(sys.argv[1:] if argv is None else argv)
    try:
        manifest = validate_manifest(json.loads(args.manifest.read_text(encoding="utf-8")))
        validator_bytes = args.validator_template.read_bytes()
        if args.check_manifest:
            if args.output_root is not None:
                fail("output-root cannot be used with --check-manifest")
            check_rendered_manifest(manifest, validator_bytes)
            return 0
        if args.output_root is None:
            fail("output-root is required unless --check-manifest is used")
        if not args.output_root.is_dir():
            fail("output-root must be an existing directory")
        target = args.output_root / manifest["name"]
        if target.exists():
            fail("output target already exists; refusing to overwrite")
        temporary_parent = Path(
            tempfile.mkdtemp(prefix=f".{manifest['name']}.tmp-", dir=args.output_root)
        )
        temporary = temporary_parent / manifest["name"]
        try:
            temporary.mkdir()
            write_package(temporary, manifest, validator_bytes)
            validation = subprocess.run(
                [sys.executable, str(temporary / "scripts" / "quick_validate.py")],
                text=True,
                capture_output=True,
                check=False,
            )
            if validation.returncode != 0:
                detail = (validation.stdout or validation.stderr).splitlines()
                fail(f"generated package failed validation: {detail[0] if detail else 'no diagnostic'}")
            if target.exists():
                fail("output target appeared during generation; refusing to overwrite")
            os.rename(temporary, target)
            temporary_parent.rmdir()
        except Exception:
            if temporary_parent.exists():
                shutil.rmtree(temporary_parent)
            raise
        print(tree_manifest_hash(target))
        return 0
    except (OSError, UnicodeError, json.JSONDecodeError, ManifestError) as exc:
        print(f"manifest-error: {exc}", file=sys.stderr)
        return 2


if __name__ == "__main__":
    raise SystemExit(main())
