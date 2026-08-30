from __future__ import annotations

import copy
import csv
import hashlib
import json
import runpy
import subprocess
import tempfile
import unittest
from pathlib import Path


ROOT = Path(__file__).resolve().parents[2]
VALIDATOR = ROOT / "scripts" / "validate-atomic-analysis-manifest-semantics.py"
CATALOG_FIELDS = """canonical_family module_scope action existing_skill source_units
operation_count semantic_contract implementation_variants author_input_needed
execution_readiness blocked_by verification_status notes""".split()
PROVENANCE_FIELDS = """operation_id source_unit source_unit_role initial_family
canonical_family disposition action module repo_root relative_path line_start line_end
repository_revision content_sha256 tracked_state operation_summary
source_confirmed_parameters author_input_needed evidence_note""".split()
SOURCE_ID = "source-" + hashlib.sha256(
    ("repo-a\0analysis/normalize.R\0" + "b" * 64).encode()
).hexdigest()[:16]


def write_tsv(path: Path, fields: list[str], rows: list[dict[str, str]]) -> None:
    with path.open("w", newline="", encoding="utf-8") as handle:
        writer = csv.DictWriter(handle, delimiter="\t", fieldnames=fields, lineterminator="\n")
        writer.writeheader()
        writer.writerows(rows)


def out_module(reason: str) -> dict:
    return {
        "applicability": "out_of_scope",
        "reason": reason,
        "scope": reason,
        "input_contract_text": reason,
        "steps": [],
        "output_contract_text": reason,
        "completion_text": reason,
        "out_of_scope_text": reason,
        "author_input_needed_text": "No author input is needed.",
        "column_roles": {},
        "input_contract": {},
        "output_contract": {},
        "validation_parameters": {},
        "author_input_needed": [],
    }


def prep_module() -> dict:
    return {
        "applicability": "applicable",
        "reason": None,
        "scope": "Normalize semantic sample identifiers and verify one row per identifier.",
        "input_contract_text": "sample_table supplies sample_id and response roles.",
        "steps": [{
            "id": "PREP-01",
            "title": "Normalize sample identifiers",
            "input": "sample_table keyed by sample_id",
            "operation": "Trim identifier whitespace and reject duplicate sample_id values",
            "output": "analysis_ready_data with unique sample_id values",
            "condition": "sample_id and response roles are mapped",
            "stop": "sample_id is missing or duplicated",
            "parameters": {"trim_whitespace": True},
        }],
        "output_contract_text": "analysis_ready_data preserves response and unique sample_id.",
        "completion_text": "Every sample_id is present and unique.",
        "out_of_scope_text": "No model is fitted and no graphic is rendered.",
        "author_input_needed_text": "No author input is needed.",
        "column_roles": {"sample_id": "sample identifier", "response": "measured response"},
        "input_contract": {"roles": {"sample_table": {
            "required_columns": ["sample_id", "response"], "unique_key": ["sample_id"]
        }}},
        "output_contract": {"roles": {"analysis_ready_data": {
            "required_columns": ["sample_id", "response"], "unique_key": ["sample_id"]
        }}},
        "validation_parameters": {},
        "author_input_needed": [],
    }


class SemanticManifestValidatorTests(unittest.TestCase):
    def setUp(self) -> None:
        self.temp = tempfile.TemporaryDirectory()
        self.base = Path(self.temp.name)
        self.manifests = self.base / "manifests"
        self.manifests.mkdir()
        self.catalog = self.base / "catalog.tsv"
        self.provenance = self.base / "provenance.tsv"
        self.contract = self.base / "contract.md"
        self.verification = self.base / "verification.md"
        self.roster = self.base / "review-roster.json"
        self.contract.write_text("contract\n", encoding="utf-8")
        self.verification.write_text("independent verification\n", encoding="utf-8")
        self.family = "sample-role-normalization"
        self.catalog_rows = [{
            "canonical_family": self.family, "module_scope": "PREP", "action": "create_new",
            "existing_skill": "", "source_units": "unit-1", "operation_count": "1",
            "semantic_contract": "Normalize semantic sample identifiers.",
            "implementation_variants": "{}", "author_input_needed": "[]",
            "execution_readiness": "ready", "blocked_by": "[]",
            "verification_status": "verified", "notes": "fixture",
        }]
        self.provenance_rows = [{
            "operation_id": "op-1", "source_unit": "unit-1", "source_unit_role": "primary",
            "initial_family": self.family, "canonical_family": self.family, "disposition": "keep",
            "action": "create_new", "module": "PREP", "repo_root": "repo-a",
            "relative_path": "analysis/normalize.R", "line_start": "2", "line_end": "8",
            "repository_revision": "a" * 40, "content_sha256": "b" * 64,
            "tracked_state": "tracked", "operation_summary": "Normalize identifiers",
            "source_confirmed_parameters": "{}", "author_input_needed": "[]",
            "evidence_note": "static fixture",
        }]
        self.write_tables()
        self.manifest = self.make_manifest()
        self.roster_data = self.make_roster()
        self.write_all()

    def tearDown(self) -> None:
        self.temp.cleanup()

    def write_tables(self) -> None:
        write_tsv(self.catalog, CATALOG_FIELDS, self.catalog_rows)
        write_tsv(self.provenance, PROVENANCE_FIELDS, self.provenance_rows)

    def bindings(self) -> dict[str, str]:
        return {
            "catalog_sha256": hashlib.sha256(self.catalog.read_bytes()).hexdigest(),
            "operation_provenance_sha256": hashlib.sha256(self.provenance.read_bytes()).hexdigest(),
            "packaging_contract_sha256": hashlib.sha256(self.contract.read_bytes()).hexdigest(),
            "verification_sha256": hashlib.sha256(self.verification.read_bytes()).hexdigest(),
        }

    def make_manifest(self) -> dict:
        statistics = out_module("This family does not fit inferential statistical models.")
        statistics.update({"execution_readiness": {"status": "not_applicable", "blocked_by": []}, "design_parameters": {}})
        return {
            "manifest_schema_version": "1.1", "bindings": self.bindings(), "name": self.family,
            "description": "Normalize sample identifiers when a tabular analysis needs stable semantic row identity.",
            "display_name": "Sample Role Normalization", "short_description": "Normalize stable semantic sample identifiers",
            "default_prompt": f"Use ${self.family} to normalize semantic sample identifiers.",
            "modules": {
                "preprocessing": prep_module(),
                "visualization": out_module("This family does not render a visualization."),
                "statistics": statistics,
            },
            "operation_step_coverage": [{
                "operation_id": "op-1", "canonical_step_ids": ["PREP-01"],
                "evidence_source_ids": [SOURCE_ID],
            }],
            "provenance": {
                "sources": [{
                    "source_id": SOURCE_ID, "repository_id": "repo-a", "repository_revision": "a" * 40,
                    "relative_path": "analysis/normalize.R", "content_sha256": "b" * 64,
                    "role": "implementation", "evidence": "Lines 2-8 normalize identifier roles.",
                }],
                "family_decisions": [{
                    "candidate_family_id": self.family, "decision": "create_new", "existing_skill": None,
                    "matched_contracts": [], "unmatched_contracts": ["Identifier normalization is a distinct intent."],
                    "evidence_source_ids": [SOURCE_ID],
                }],
                "implementation_variants": [{
                    "variant_id": "variant-1", "operation_ids": ["op-1"],
                    "evidence_source_ids": [SOURCE_ID], "compatibility": "compatible",
                    "applicability": "Use for a table with an explicit sample_id role.",
                }],
                "parameter_conflicts": [],
            },
        }

    def make_roster(self) -> dict:
        return {"schema_version": "1.0", "families": [{
            "family": self.family, "semantic_acceptance": "accepted", "operation_ids": ["op-1"],
            "review_items": [{"code": "source-equivalence", "status": "completed"}],
            "source_context_issues": [],
        }]}

    def write_all(self) -> None:
        (self.manifests / f"{self.family}.json").write_text(
            json.dumps(self.manifest, ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
        )
        self.roster.write_text(json.dumps(self.roster_data, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")

    def run_validator(self) -> subprocess.CompletedProcess[str]:
        return subprocess.run([
            "python3", str(VALIDATOR), "--manifest-root", str(self.manifests),
            "--catalog", str(self.catalog), "--operation-provenance", str(self.provenance),
            "--packaging-contract", str(self.contract), "--verification", str(self.verification),
            "--review-roster", str(self.roster),
        ], text=True, capture_output=True, check=False)

    def test_positive_minimal_fixture_and_human_review_limit(self) -> None:
        result = self.run_validator()
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        self.assertIn("PASS families=1 operations=1", result.stdout)
        self.assertIn("natural-language source equivalence is not mechanically proven", result.stdout)

    def test_stale_binding_hash_is_rejected(self) -> None:
        self.manifest["bindings"]["verification_sha256"] = "0" * 64
        self.write_all()
        self.assertIn(":binding-hash:", self.run_validator().stdout)

    def test_missing_family_and_missing_operation_are_rejected(self) -> None:
        (self.manifests / f"{self.family}.json").unlink()
        result = self.run_validator()
        self.assertIn(":family-set:", result.stdout)
        self.manifest["operation_step_coverage"] = []
        self.manifest["provenance"]["implementation_variants"][0]["operation_ids"] = []
        self.write_all()
        result = self.run_validator()
        self.assertIn(":operation-coverage:", result.stdout)
        self.assertIn(":variant-membership:", result.stdout)

    def test_scaffold_and_repeated_generic_step_text_are_rejected(self) -> None:
        self.manifest["description"] = "Review and apply a bound atomic analysis family."
        extra = copy.deepcopy(self.manifest["modules"]["preprocessing"]["steps"][0])
        extra["id"] = "PREP-02"
        self.manifest["modules"]["preprocessing"]["steps"].append(extra)
        self.manifest["operation_step_coverage"][0]["canonical_step_ids"].append("PREP-02")
        self.write_all()
        result = self.run_validator()
        self.assertIn(":scaffold-text:", result.stdout)
        self.assertIn(":generic-step:", result.stdout)

    def test_empty_applicable_contract_and_column_roles_are_rejected(self) -> None:
        module = self.manifest["modules"]["preprocessing"]
        module["input_contract"] = {}
        module["column_roles"] = {}
        self.write_all()
        result = self.run_validator()
        self.assertIn(":module-contract:", result.stdout)
        self.assertIn(":column-roles:", result.stdout)

    def test_distinct_steps_can_share_input_and_safety_gate(self) -> None:
        steps = self.manifest["modules"]["preprocessing"]["steps"]
        extra = copy.deepcopy(steps[0])
        extra.update({
            "id": "PREP-02",
            "title": "Check response finiteness",
            "operation": "Check that every supplied response is finite",
            "output": "A response finiteness diagnostic",
            "parameters": {"require_finite": True},
        })
        steps.append(extra)
        self.manifest["operation_step_coverage"][0]["canonical_step_ids"].append("PREP-02")
        self.write_all()
        result = self.run_validator()
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)

    def test_distinct_explicit_parameters_are_not_duplicate_steps(self) -> None:
        steps = self.manifest["modules"]["preprocessing"]["steps"]
        extra = copy.deepcopy(steps[0])
        extra["id"] = "PREP-02"
        steps[0]["parameters"] = {"target_role": "sample_id"}
        extra["parameters"] = {"target_role": "block_id"}
        steps.append(extra)
        self.manifest["operation_step_coverage"][0]["canonical_step_ids"].append("PREP-02")
        self.write_all()
        result = self.run_validator()
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)

    def test_unresolved_and_duplicate_variants_are_rejected(self) -> None:
        first = self.manifest["provenance"]["implementation_variants"][0]
        first["compatibility"] = "unresolved"
        duplicate = copy.deepcopy(first)
        duplicate["variant_id"] = "variant-2"
        self.manifest["provenance"]["implementation_variants"].append(duplicate)
        self.write_all()
        result = self.run_validator()
        self.assertIn(":variant-resolution:", result.stdout)
        self.assertIn(":variant-membership:", result.stdout)

    def make_statistics_applicable(self) -> dict:
        stat = self.manifest["modules"]["statistics"]
        stat.update({
            "applicability": "applicable", "reason": None,
            "scope": "Fit a prespecified response model.",
            "input_contract": {"roles": {"analysis_ready_data": {
                "required_columns": ["sample_id", "response"], "unique_key": ["sample_id"]
            }}},
            "output_contract": {"roles": {"model_result": {
                "required_columns": ["term", "estimate"], "unique_key": ["term"]
            }}},
            "column_roles": {"sample_id": "experimental unit", "response": "response"},
            "steps": [{
                "id": "STAT-01", "title": "Fit prespecified response model",
                "input": "analysis_ready_data with response", "operation": "Fit the declared model family",
                "output": "model_result keyed by term", "condition": "Design roles are complete",
                "stop": "The design matrix is rank deficient", "parameters": {},
            }],
            "execution_readiness": {"status": "ready", "blocked_by": []},
            "design_parameters": {
                "experimental_unit": "sample_id", "replicate_structure": "one row per sample_id",
                "block_role": {"status": "not_applicable", "rationale": "No block is present in this design."},
                "comparison_family": "all declared group contrasts",
            },
        })
        return stat

    def test_statistics_missing_critical_field_is_rejected(self) -> None:
        stat = self.make_statistics_applicable()
        del stat["design_parameters"]["experimental_unit"]
        self.write_all()
        self.assertIn(":stat-design:", self.run_validator().stdout)

    def test_statistics_null_requires_author_item_and_complete_block(self) -> None:
        stat = self.make_statistics_applicable()
        stat["design_parameters"]["experimental_unit"] = None
        self.write_all()
        result = self.run_validator()
        self.assertIn(":stat-blocking:", result.stdout)
        stat["author_input_needed"] = [{
            "path": "design_parameters.experimental_unit",
            "question": "AUTHOR_INPUT_NEEDED: define the independent experimental unit",
        }]
        stat["execution_readiness"] = {
            "status": "blocked", "blocked_by": ["design_parameters.experimental_unit"]
        }
        self.write_all()
        result = self.run_validator()
        self.assertNotIn(":stat-blocking:", result.stdout)

    def package_statistics_diagnostics(self, stat: dict) -> set[tuple[str, str, str]]:
        support = runpy.run_path(str(ROOT / "scripts" / "atomic-analysis-skill-validator.py"))
        data = {
            "execution_readiness": stat["execution_readiness"],
            "design_parameters": stat["design_parameters"],
            "validation_parameters": stat["validation_parameters"],
            "author_input_needed": stat["author_input_needed"],
        }
        diagnostics = support["Diagnostics"]()
        nulls, _ = support["check_author_inputs"](data, "fixture", diagnostics)
        support["check_statistics_rules"](data, "fixture", diagnostics, nulls)
        return diagnostics.items

    def test_all_additional_and_nested_design_nulls_share_complete_blocker_contract(self) -> None:
        stat = self.make_statistics_applicable()
        stat["design_parameters"]["response_role"] = None
        stat["design_parameters"]["contrast_options"] = {"adjustment": None}
        paths = ["design_parameters.contrast_options.adjustment", "design_parameters.response_role"]
        stat["author_input_needed"] = [
            {"path": path, "question": f"AUTHOR_INPUT_NEEDED: define {path.rsplit('.', 1)[-1]}"}
            for path in paths
        ]
        stat["execution_readiness"] = {"status": "blocked", "blocked_by": paths}
        self.write_all()
        self.assertNotIn(":stat-blocking:", self.run_validator().stdout)
        self.assertEqual(self.package_statistics_diagnostics(stat), set())

        stat["execution_readiness"]["blocked_by"] = paths[:1]
        self.write_all()
        self.assertIn(":stat-blocking:", self.run_validator().stdout)
        self.assertTrue(
            any(rule == "statistics-blocked-completeness" for _, rule, _ in self.package_statistics_diagnostics(stat))
        )

    def test_noncritical_design_null_still_requires_one_author_question_and_blocking(self) -> None:
        stat = self.make_statistics_applicable()
        stat["design_parameters"]["response_role"] = None
        self.write_all()
        result = self.run_validator()
        self.assertIn("design_parameters.response_role null requires exactly one", result.stdout)
        self.assertIn("null statistics design fields require", result.stdout)
        stat["author_input_needed"] = [{
            "path": "design_parameters.response_role",
            "question": "AUTHOR_INPUT_NEEDED: define the response role",
        }]
        stat["execution_readiness"] = {
            "status": "blocked", "blocked_by": ["design_parameters.response_role"]
        }
        self.write_all()
        self.assertNotIn(":stat-blocking:", self.run_validator().stdout)
        stat["author_input_needed"].append(copy.deepcopy(stat["author_input_needed"][0]))
        self.write_all()
        self.assertIn(":stat-blocking:", self.run_validator().stdout)

    def test_execution_blocking_conflict_requires_statistics_design_path(self) -> None:
        stat = self.make_statistics_applicable()
        stat["validation_parameters"]["threshold"] = None
        stat["author_input_needed"] = [{
            "path": "validation_parameters.threshold",
            "question": "AUTHOR_INPUT_NEEDED: define the threshold",
        }]
        stat["execution_readiness"] = {
            "status": "blocked", "blocked_by": ["validation_parameters.threshold"]
        }
        self.manifest["provenance"]["parameter_conflicts"] = [{
            "conflict_id": "threshold-conflict", "semantic_parameter": "threshold",
            "observations": [{"source_id": SOURCE_ID, "value": 2}],
            "resolution_status": "author_input_required",
            "resolution_or_author_question": "AUTHOR_INPUT_NEEDED: define the threshold",
        }]
        self.write_all()
        result = self.run_validator()
        self.assertIn(":parameter-conflict:", result.stdout)
        self.assertIn(":stat-blocking:", result.stdout)
        self.assertTrue(self.package_statistics_diagnostics(stat))

        del stat["validation_parameters"]["threshold"]
        stat["design_parameters"]["threshold"] = None
        stat["author_input_needed"][0]["path"] = "design_parameters.threshold"
        stat["execution_readiness"]["blocked_by"] = ["design_parameters.threshold"]
        self.write_all()
        result = self.run_validator()
        self.assertNotIn(":parameter-conflict:", result.stdout)
        self.assertNotIn(":stat-blocking:", result.stdout)
        self.assertEqual(self.package_statistics_diagnostics(stat), set())

    def test_roster_unclosed_and_context_without_resolution_are_rejected(self) -> None:
        family = self.roster_data["families"][0]
        family["semantic_acceptance"] = "not_claimed"
        family["review_items"][0]["status"] = "required"
        family["source_context_issues"] = [{"issue_id": "context-1", "manifest_path": "modules.preprocessing.scope"}]
        self.write_all()
        result = self.run_validator()
        self.assertIn(":semantic-acceptance:", result.stdout)
        self.assertIn(":review-item:", result.stdout)
        self.assertIn(":context-resolution:", result.stdout)

    def test_source_locator_mismatch_and_module_handoff_mismatch_are_rejected(self) -> None:
        self.manifest["provenance"]["sources"][0]["content_sha256"] = "c" * 64
        self.manifest["provenance"]["sources"][0]["repository_id"] = "/absolute/repo-a"
        viz = self.manifest["modules"]["visualization"]
        viz.update({
            "applicability": "applicable", "reason": None,
            "steps": [{
                "id": "VIZ-01", "title": "Render normalized responses", "input": "plot_ready_data",
                "operation": "Map response to the vertical axis", "output": "plot_object",
                "condition": "Axis roles are mapped", "stop": "response is absent", "parameters": {},
            }],
            "column_roles": {"response": "vertical axis"},
            "input_contract": {"roles": {"plot_ready_data": {
                "required_columns": ["response"], "unique_key": ["sample_id"]
            }}},
            "output_contract": {"roles": {"plot_object": {
                "required_columns": [], "unique_key": []
            }}},
        })
        self.write_all()
        result = self.run_validator()
        self.assertIn(":source-binding:", result.stdout)
        self.assertIn(":source-portability:", result.stdout)
        self.assertIn(":module-handoff:", result.stdout)

    def test_disallowed_operation_leak_and_unsupported_step_are_rejected(self) -> None:
        blocked = dict(self.provenance_rows[0])
        blocked.update({"operation_id": "op-blocked", "action": "blocked_unresolved"})
        self.provenance_rows.append(blocked)
        self.write_tables()
        self.manifest["bindings"] = self.bindings()
        self.manifest["operation_step_coverage"][0]["operation_id"] = "op-blocked"
        self.manifest["modules"]["preprocessing"]["steps"].append({
            "id": "PREP-02", "title": "Check normalized identifier uniqueness",
            "input": "analysis_ready_data keyed by sample_id", "operation": "Count duplicate sample_id values",
            "output": "A duplicate-count diagnostic", "condition": "Identifier normalization completed",
            "stop": "Any duplicate remains", "parameters": {},
        })
        self.write_all()
        result = self.run_validator()
        self.assertIn(":operation-leak:", result.stdout)
        self.assertIn(":step-support:", result.stdout)

    def test_unresolved_parameter_conflict_requires_null_question_and_block(self) -> None:
        self.manifest["provenance"]["parameter_conflicts"] = [{
            "conflict_id": "conflict-1", "semantic_parameter": "threshold",
            "observations": [{"source_id": SOURCE_ID, "value": 2}],
            "resolution_status": "unresolved", "resolution_or_author_question": "choose later",
        }]
        self.write_all()
        self.assertIn(":parameter-conflict:", self.run_validator().stdout)

    def test_diagnostics_are_sorted_and_reproducible(self) -> None:
        self.manifest["description"] = "Review one source-confirmed operation"
        self.manifest["bindings"]["catalog_sha256"] = "0" * 64
        self.roster_data["families"][0]["semantic_acceptance"] = "not_claimed"
        self.write_all()
        first = self.run_validator()
        second = self.run_validator()
        self.assertEqual((first.returncode, first.stdout, first.stderr), (second.returncode, second.stdout, second.stderr))
        lines = first.stdout.splitlines()
        self.assertEqual(lines, sorted(lines))
        self.assertEqual(first.returncode, 1)

    def test_usage_error_returns_two(self) -> None:
        result = subprocess.run(["python3", str(VALIDATOR)], text=True, capture_output=True, check=False)
        self.assertEqual(result.returncode, 2)


if __name__ == "__main__":
    unittest.main()
