from __future__ import annotations

import json
import shutil
import subprocess
import tempfile
import unittest
from pathlib import Path


REPOSITORY_ROOT = Path(__file__).resolve().parents[2]
VALIDATOR = REPOSITORY_ROOT / "scripts" / "atomic-analysis-skill-validator.py"


def workflow(prefix: str | None = None) -> str:
    lines = [
        "# 対象範囲",
        "",
        "Role-based analysis transformation.",
        "",
        "# 入力契約",
        "",
        "Semantic input roles are required.",
        "",
        "# 番号付きの原子的処理",
        "",
    ]
    if prefix:
        step = f"{prefix}-01"
        lines.extend(
            [
                f"## {step} Validate roles",
                "",
                "- 入力：Semantic input roles",
                "- 操作：Validate required roles",
                "- 出力：Validated role table",
                "- 実行条件：Required roles are declared",
                "- 停止条件：A required role is absent",
                f"- パラメータ：`parameters_by_step.{step}`",
                "",
            ]
        )
    else:
        lines.extend(["該当する原子的処理なし", ""])
    lines.extend(
        [
            "# 出力契約",
            "",
            "A role-addressed object or no output for an out-of-scope module.",
            "",
            "# 完了条件",
            "",
            "All mechanical invariants pass.",
            "",
            "# 対象外",
            "",
            "This module is outside the family when no step is present.",
            "",
            "# AUTHOR_INPUT_NEEDED",
            "",
            "None.",
            "",
        ]
    )
    return "\n".join(lines)


def module_params(module: str, applicable: bool) -> dict:
    data = {
        "schema_version": "1.0",
        "module": module,
        "module_applicability": {
            "status": "applicable" if applicable else "out_of_scope",
            "reason": None if applicable else "This family has no operations in this module.",
        },
        "column_roles": {},
        "input_contract": {},
        "output_contract": {},
        "step_order": [],
        "parameters_by_step": {},
        "validation_parameters": {},
        "author_input_needed": [],
    }
    if applicable:
        prefix = {"preprocessing": "PREP", "visualization": "VIZ", "statistics": "STAT"}[module]
        step = f"{prefix}-01"
        data["step_order"] = [step]
        data["parameters_by_step"] = {step: {}}
    if module == "statistics":
        data = {
            "schema_version": data["schema_version"],
            "module": data["module"],
            "module_applicability": data["module_applicability"],
            "execution_readiness": {
                "status": "ready" if applicable else "not_applicable",
                "blocked_by": [],
            },
            "design_parameters": {},
            "column_roles": data["column_roles"],
            "input_contract": data["input_contract"],
            "output_contract": data["output_contract"],
            "step_order": data["step_order"],
            "parameters_by_step": data["parameters_by_step"],
            "validation_parameters": data["validation_parameters"],
            "author_input_needed": data["author_input_needed"],
        }
    return data


def write_json(path: Path, value: object) -> None:
    path.write_text(json.dumps(value, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")


def handoff(role: str) -> dict:
    return {
        "role": role,
        "required_columns": ["record_id"],
        "unique_key": ["record_id"],
    }


def build_valid_package(parent: Path) -> Path:
    root = parent / "role-table-preparation"
    for directory in ("agents", "references", "scripts", "tests"):
        (root / directory).mkdir(parents=True, exist_ok=True)
    (root / "SKILL.md").write_text(
        """---
name: role-table-preparation
description: Prepare a table through explicit semantic roles. Use when a reusable analysis family requires deterministic role validation.
---

# Role table preparation

Read [preprocessing workflow](references/data_preprocessing_workflow.md) and [preprocessing parameters](references/data_preprocessing_params.json) for preparation requests. Read [visualization workflow](references/data_visualization_workflow.md) and [visualization parameters](references/data_visualization_params.json) for drawing requests. Read [statistical workflow](references/statistical_analysis_workflow.md) and [statistical parameters](references/statistical_analysis_params.json) for inference requests. Read [provenance](references/source_provenance.json) when reviewing family evidence.
""",
        encoding="utf-8",
    )
    (root / "agents" / "openai.yaml").write_text(
        'interface:\n  display_name: "Role Table Preparation"\n  short_description: "Prepare role-based analysis data"\n  default_prompt: "Use $role-table-preparation to prepare analysis data by semantic role."\n',
        encoding="utf-8",
    )
    specifications = (
        ("data_preprocessing", "preprocessing", "PREP"),
        ("data_visualization", "visualization", None),
        ("statistical_analysis", "statistics", None),
    )
    for stem, module, prefix in specifications:
        (root / "references" / f"{stem}_workflow.md").write_text(workflow(prefix), encoding="utf-8")
        write_json(root / "references" / f"{stem}_params.json", module_params(module, prefix is not None))
    provenance = {
        "sources": [
            {
                "repository_id": "generic-analysis-source",
                "repository_revision": None,
                "relative_path": "scripts/analysis.R",
                "content_sha256": "a" * 64,
                "role": "implementation",
                "evidence": "Static implementation evidence for the role-validation operation.",
            }
        ],
        "family_decisions": [
            {
                "candidate_family_id": "role-table-preparation",
                "decision": "create_new",
                "existing_skill": None,
                "matched_contracts": [],
                "unmatched_contracts": ["No existing Skill has the same input contract."],
                "evidence_source_ids": ["generic-analysis-source:scripts/analysis.R"],
            }
        ],
        "parameter_conflicts": [],
    }
    write_json(root / "references" / "source_provenance.json", provenance)
    shutil.copyfile(VALIDATOR, root / "scripts" / "quick_validate.py")
    (root / "tests" / "contract_test.py").write_text(
        '"""Package-local static contract test; no research analysis is executed."""\n',
        encoding="utf-8",
    )
    return root


class AtomicAnalysisSkillValidatorTests(unittest.TestCase):
    def setUp(self) -> None:
        self.temporary = tempfile.TemporaryDirectory()
        self.root = build_valid_package(Path(self.temporary.name))

    def tearDown(self) -> None:
        self.temporary.cleanup()

    def run_validator(self, *extra: str, no_argument_copy: bool = False) -> subprocess.CompletedProcess[str]:
        command = ["python3", str(self.root / "scripts" / "quick_validate.py")] if no_argument_copy else ["python3", str(VALIDATOR), str(self.root)]
        command.extend(extra)
        return subprocess.run(command, text=True, capture_output=True, check=False)

    def read_params(self, stem: str) -> tuple[Path, dict]:
        path = self.root / "references" / f"{stem}_params.json"
        return path, json.loads(path.read_text(encoding="utf-8"))

    def make_applicable(self, stem: str, module: str, prefix: str) -> dict:
        path, data = self.read_params(stem)
        data["module_applicability"] = {"status": "applicable", "reason": None}
        data["step_order"] = [f"{prefix}-01"]
        data["parameters_by_step"] = {f"{prefix}-01": {}}
        if module == "statistics":
            data["execution_readiness"] = {"status": "ready", "blocked_by": []}
        write_json(path, data)
        (self.root / "references" / f"{stem}_workflow.md").write_text(
            workflow(prefix), encoding="utf-8"
        )
        return data

    def test_valid_package_succeeds_centrally_and_as_copied_quick_validator(self) -> None:
        central = self.run_validator()
        copied = self.run_validator(no_argument_copy=True)
        self.assertEqual((central.returncode, central.stdout, central.stderr), (0, "", ""))
        self.assertEqual((copied.returncode, copied.stdout, copied.stderr), (0, "", ""))

    def test_routing_requires_only_applicable_modules(self) -> None:
        skill = self.root / "SKILL.md"
        text = skill.read_text()
        for stem in ("data_visualization", "statistical_analysis"):
            for suffix in ("workflow.md", "params.json"):
                text = text.replace(f"references/{stem}_{suffix}", "not-required")
        skill.write_text(text)
        result = self.run_validator()
        self.assertEqual(result.returncode, 0, result.stdout)
        # Removing an active preparation contract is still a genuine routing failure.
        skill.write_text(skill.read_text().replace("references/data_preprocessing", "removed-active"))
        result = self.run_validator()
        self.assertEqual(result.returncode, 1)
        self.assertIn("skill-reference-routing", result.stdout)

    def test_step_parity_failure_is_reported(self) -> None:
        path, data = self.read_params("data_preprocessing")
        data["step_order"] = ["PREP-02"]
        write_json(path, data)
        result = self.run_validator()
        self.assertEqual(result.returncode, 1)
        self.assertIn(":step-parity:", result.stdout)

    def test_explicit_drawing_extents_are_not_output_dimensions(self) -> None:
        self.make_applicable("data_visualization", "visualization", "VIZ")
        path, data = self.read_params("data_visualization")
        prep_path, prep = self.read_params("data_preprocessing")
        prep["output_contract"]["plot_ready_data"] = handoff("plot_ready_data")
        data["input_contract"]["plot_ready_data"] = handoff("plot_ready_data")
        write_json(prep_path, prep)
        data["parameters_by_step"]["VIZ-01"] = {
            "function": "ggplot2::geom_errorbar",
            "arguments": {"width": 0.2},
            "position": {
                "function": "position_jitter",
                "arguments": {"width": 0.1, "height": 0.05},
            },
        }
        write_json(path, data)
        result = self.run_validator()
        self.assertEqual(result.returncode, 0, result.stdout)

        for function, arguments in (
            ("stat_summary", {"width": 0.2}),
            ("ggplot2::stat_summary", {"width": 0.2}),
            ("cowplot::draw_plot", {"width": 1, "height": 1}),
        ):
            with self.subTest(function=function):
                data["parameters_by_step"]["VIZ-01"] = {
                    "function": function, "arguments": arguments
                }
                write_json(path, data)
                result = self.run_validator()
                self.assertEqual(result.returncode, 0, result.stdout)

    def test_output_dimensions_do_not_use_drawing_argument_exception(self) -> None:
        self.make_applicable("data_visualization", "visualization", "VIZ")
        path, data = self.read_params("data_visualization")
        for parameters in (
            {"width": 10},
            {"function": "ggsave", "arguments": {"width": 10}},
            {"function": "geom_point", "arguments": {"device_width": 10}},
            {"arguments": {"height": 10}},
        ):
            with self.subTest(parameters=parameters):
                data["parameters_by_step"]["VIZ-01"] = parameters
                write_json(path, data)
                result = self.run_validator()
                self.assertEqual(result.returncode, 1, result.stdout)
                self.assertIn(":context-json-key:", result.stdout)

    def test_nonvisualization_extent_is_still_rejected(self) -> None:
        path, data = self.read_params("data_preprocessing")
        data["parameters_by_step"]["PREP-01"] = {
            "function": "geom_errorbar", "arguments": {"width": 0.2}
        }
        write_json(path, data)
        result = self.run_validator()
        self.assertEqual(result.returncode, 1, result.stdout)
        self.assertIn(":context-json-key:", result.stdout)

    def test_unknown_null_requires_mapping_but_explicit_semantic_null_does_not(self) -> None:
        path, data = self.read_params("data_preprocessing")
        data["parameters_by_step"]["PREP-01"]["optional_filter"] = None
        data["validation_parameters"] = {
            "nullable_semantics": ["parameters_by_step.PREP-01.optional_filter"]
        }
        write_json(path, data)
        semantic = self.run_validator()
        self.assertEqual(semantic.returncode, 0, semantic.stdout)

        data["validation_parameters"] = {}
        write_json(path, data)
        unknown = self.run_validator()
        self.assertEqual(unknown.returncode, 1)
        self.assertIn(":author-input-missing:", unknown.stdout)

    def test_critical_statistics_unknown_requires_blocked_readiness(self) -> None:
        path, data = self.read_params("statistical_analysis")
        data["module_applicability"] = {"status": "applicable", "reason": None}
        data["execution_readiness"] = {"status": "ready", "blocked_by": []}
        data["design_parameters"] = {"experimental_unit": None}
        data["step_order"] = ["STAT-01"]
        data["parameters_by_step"] = {"STAT-01": {}}
        data["author_input_needed"] = [
            {
                "path": "design_parameters.experimental_unit",
                "question": "AUTHOR_INPUT_NEEDED: define the independent experimental unit",
            }
        ]
        write_json(path, data)
        (self.root / "references" / "statistical_analysis_workflow.md").write_text(workflow("STAT"), encoding="utf-8")
        result = self.run_validator()
        self.assertEqual(result.returncode, 1)
        self.assertIn(":statistics-critical-unknown:", result.stdout)

    def test_blocked_statistics_with_complete_unknown_mapping_is_valid(self) -> None:
        path, data = self.read_params("statistical_analysis")
        data["module_applicability"] = {"status": "applicable", "reason": None}
        data["execution_readiness"] = {
            "status": "blocked", "blocked_by": ["design_parameters.experimental_unit"]
        }
        data["design_parameters"] = {"experimental_unit": None}
        data["input_contract"] = {"analysis_ready_data": handoff("analysis_ready_data")}
        data["step_order"] = ["STAT-01"]
        data["parameters_by_step"] = {"STAT-01": {}}
        data["author_input_needed"] = [{
            "path": "design_parameters.experimental_unit",
            "question": "AUTHOR_INPUT_NEEDED: define the independent experimental unit",
        }]
        write_json(path, data)
        prep_path, prep = self.read_params("data_preprocessing")
        prep["output_contract"] = {"analysis_ready_data": handoff("analysis_ready_data")}
        write_json(prep_path, prep)
        (self.root / "references" / "statistical_analysis_workflow.md").write_text(
            workflow("STAT"), encoding="utf-8"
        )
        result = self.run_validator()
        self.assertEqual(result.returncode, 0, result.stdout)

    def test_ready_multi_module_handoffs_require_shape_and_parity(self) -> None:
        prep_path, prep = self.read_params("data_preprocessing")
        prep["output_contract"] = {
            "analysis_ready_data": handoff("analysis_ready_data"),
            "plot_ready_data": handoff("plot_ready_data"),
        }
        write_json(prep_path, prep)
        stat = self.make_applicable("statistical_analysis", "statistics", "STAT")
        stat_path = self.root / "references" / "statistical_analysis_params.json"
        stat["input_contract"] = {"analysis_ready_data": handoff("analysis_ready_data")}
        stat["output_contract"] = {"annotation_table": handoff("annotation_table")}
        write_json(stat_path, stat)
        viz = self.make_applicable("data_visualization", "visualization", "VIZ")
        viz_path = self.root / "references" / "data_visualization_params.json"
        viz["input_contract"] = {
            "plot_ready_data": handoff("plot_ready_data"),
            "annotation_table": handoff("annotation_table"),
        }
        write_json(viz_path, viz)
        valid = self.run_validator()
        self.assertEqual(valid.returncode, 0, valid.stdout)

        viz["input_contract"]["plot_ready_data"]["unique_key"] = ["different_id"]
        write_json(viz_path, viz)
        invalid = self.run_validator()
        self.assertEqual(invalid.returncode, 1)
        self.assertIn(":cross-module-contract:", invalid.stdout)

    def test_applicable_downstream_requires_handoff(self) -> None:
        self.make_applicable("data_visualization", "visualization", "VIZ")
        result = self.run_validator()
        self.assertEqual(result.returncode, 1)
        self.assertIn(":cross-module-missing:", result.stdout)

    def test_provenance_rejects_parent_path_and_malformed_hash(self) -> None:
        path = self.root / "references" / "source_provenance.json"
        data = json.loads(path.read_text(encoding="utf-8"))
        data["sources"][0]["relative_path"] = "../outside.R"
        data["sources"][0]["content_sha256"] = "abc"
        write_json(path, data)
        result = self.run_validator()
        self.assertEqual(result.returncode, 1)
        self.assertIn(":provenance-relative-path:", result.stdout)
        self.assertIn(":provenance-sha256:", result.stdout)

    def test_versioned_provenance_links_variants_conflicts_and_coverage(self) -> None:
        path = self.root / "references" / "source_provenance.json"
        legacy = json.loads(path.read_text(encoding="utf-8"))
        source = {"source_id": "source-1", **legacy["sources"][0]}
        decision = legacy["family_decisions"][0]
        decision["evidence_source_ids"] = ["source-1"]
        data = {
            "schema_version": "1.1",
            "bindings": {
                "catalog_sha256": "1" * 64,
                "operation_provenance_sha256": "2" * 64,
                "packaging_contract_sha256": "3" * 64,
                "verification_sha256": "4" * 64,
            },
            "operation_step_coverage": [{
                "operation_id": "op-1",
                "canonical_step_ids": ["PREP-01"],
                "evidence_source_ids": ["source-1"],
            }],
            "sources": [source],
            "family_decisions": [decision],
            "implementation_variants": [{
                "variant_id": "variant-1",
                "operation_ids": ["op-1"],
                "evidence_source_ids": ["source-1"],
                "compatibility": "compatible",
                "applicability": "Default role mapping.",
            }],
            "parameter_conflicts": [{
                "conflict_id": "conflict-1",
                "semantic_parameter": "parameters_by_step.PREP-01.mode",
                "observations": [{"source_id": "source-1", "value": "variant-a"}],
                "resolution_status": "unresolved",
                "resolution_or_author_question": "AUTHOR_INPUT_NEEDED: choose a semantic mode",
            }],
        }
        write_json(path, data)
        valid = self.run_validator()
        self.assertEqual(valid.returncode, 0, valid.stdout)

        data["parameter_conflicts"][0]["observations"][0]["source_id"] = "missing"
        write_json(path, data)
        invalid = self.run_validator()
        self.assertEqual(invalid.returncode, 1)
        self.assertIn(":provenance-evidence-link:", invalid.stdout)

    def test_context_leakage_rejects_absolute_path(self) -> None:
        skill = self.root / "SKILL.md"
        skill.write_text(skill.read_text(encoding="utf-8") + "\n/Users/example/private-analysis\n", encoding="utf-8")
        result = self.run_validator()
        self.assertEqual(result.returncode, 1)
        self.assertIn("SKILL.md:context-absolute-path:", result.stdout)
        self.assertNotIn("/Users/example", result.stdout)

    def test_diagnostics_are_deterministic_and_sorted(self) -> None:
        skill = self.root / "SKILL.md"
        skill.write_text(skill.read_text(encoding="utf-8") + "\n~/private\nFigure 7 panel B\n", encoding="utf-8")
        first = self.run_validator()
        second = self.run_validator()
        self.assertEqual(first.returncode, 1)
        self.assertEqual(first.stdout, second.stdout)
        self.assertEqual(first.stderr, second.stderr)
        lines = first.stdout.splitlines()
        self.assertEqual(lines, sorted(lines))

    def test_scope_semantics_remain_an_explicit_human_review_limit(self) -> None:
        yaml = self.root / "agents" / "openai.yaml"
        yaml.write_text(
            'interface:\n  display_name: "Different Mechanical Label"\n  short_description: "Describe a distinct semantic workflow"\n  default_prompt: "Use $role-table-preparation to describe this workflow."\n',
            encoding="utf-8",
        )
        result = self.run_validator()
        self.assertEqual(result.returncode, 0, result.stdout)
        source = VALIDATOR.read_text(encoding="utf-8")
        self.assertIn("cannot prove", source)

    def test_usage_error_returns_two(self) -> None:
        result = subprocess.run(
            ["python3", str(VALIDATOR)], text=True, capture_output=True, check=False
        )
        self.assertEqual(result.returncode, 2)


if __name__ == "__main__":
    unittest.main()
