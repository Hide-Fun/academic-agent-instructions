from __future__ import annotations

import copy
import json
import subprocess
import tempfile
import unittest
from pathlib import Path


REPOSITORY_ROOT = Path(__file__).resolve().parents[2]
GENERATOR = REPOSITORY_ROOT / "scripts" / "generate-atomic-analysis-skill.py"


def module(applicable: bool, prefix: str, *, statistics: bool = False) -> dict:
    value = {
        "applicability": "applicable" if applicable else "out_of_scope",
        "reason": None if applicable else "This analysis family does not perform this module.",
        "scope": "Validate semantic roles and prepare a reusable analysis object.",
        "input_contract_text": "Input roles must be explicitly mapped before execution.",
        "steps": [],
        "output_contract_text": "The output has explicit semantic roles.",
        "completion_text": "All declared contract checks pass.",
        "out_of_scope_text": "Operations outside this module are not performed.",
        "author_input_needed_text": "No unresolved author decision is recorded.",
        "column_roles": {},
        "input_contract": {},
        "output_contract": {},
        "validation_parameters": {},
        "author_input_needed": [],
    }
    if applicable:
        value["steps"] = [
            {
                "id": f"{prefix}-01",
                "title": "Validate semantic roles",
                "input": "A role-addressed input object",
                "operation": "Validate all required semantic roles",
                "output": "A validated role-addressed object",
                "condition": "The role mapping is explicit",
                "stop": "A required semantic role is absent",
                "parameters": {},
            }
        ]
    if statistics:
        value["execution_readiness"] = {
            "status": "ready" if applicable else "not_applicable",
            "blocked_by": [],
        }
        value["design_parameters"] = {}
    return value


def valid_manifest() -> dict:
    return {
        "manifest_schema_version": "1.1",
        "bindings": {
            "catalog_sha256": "1" * 64,
            "operation_provenance_sha256": "2" * 64,
            "packaging_contract_sha256": "3" * 64,
            "verification_sha256": "4" * 64,
        },
        "name": "semantic-role-preparation",
        "description": "Prepare analysis data through explicit semantic roles. Use when a reusable family requires deterministic role validation.",
        "display_name": "Semantic Role Preparation",
        "short_description": "Prepare data through explicit semantic roles",
        "default_prompt": "Use $semantic-role-preparation to validate and prepare role-addressed analysis data.",
        "modules": {
            "preprocessing": module(True, "PREP"),
            "visualization": module(False, "VIZ"),
            "statistics": module(False, "STAT", statistics=True),
        },
        "operation_step_coverage": [
            {
                "operation_id": "op-synthetic-1",
                "canonical_step_ids": ["PREP-01"],
                "evidence_source_ids": ["source-synthetic-1"],
            }
        ],
        "provenance": {
            "sources": [
                {
                    "source_id": "source-synthetic-1",
                    "repository_id": "synthetic-source",
                    "repository_revision": None,
                    "relative_path": "analysis/prepare.py",
                    "content_sha256": "a" * 64,
                    "role": "implementation",
                    "evidence": "Static synthetic evidence for generator contract testing.",
                }
            ],
            "family_decisions": [
                {
                    "candidate_family_id": "semantic-role-preparation",
                    "decision": "create_new",
                    "existing_skill": None,
                    "matched_contracts": [],
                    "unmatched_contracts": ["No equivalent existing Skill contract."],
                    "evidence_source_ids": ["source-synthetic-1"],
                }
            ],
            "implementation_variants": [
                {
                    "variant_id": "variant-synthetic-1",
                    "operation_ids": ["op-synthetic-1"],
                    "evidence_source_ids": ["source-synthetic-1"],
                    "compatibility": "compatible",
                    "applicability": "Default implementation for the declared semantic roles.",
                }
            ],
            "parameter_conflicts": [],
        },
    }


class GenerateAtomicAnalysisSkillTests(unittest.TestCase):
    def setUp(self) -> None:
        self.temporary = tempfile.TemporaryDirectory()
        self.base = Path(self.temporary.name)

    def tearDown(self) -> None:
        self.temporary.cleanup()

    def generate(self, manifest: dict, output_name: str = "out") -> subprocess.CompletedProcess[str]:
        output = self.base / output_name
        output.mkdir(exist_ok=True)
        manifest_path = self.base / f"{output_name}.json"
        manifest_path.write_text(json.dumps(manifest, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
        return subprocess.run(
            ["python3", str(GENERATOR), "--manifest", str(manifest_path), "--output-root", str(output)],
            text=True,
            capture_output=True,
            check=False,
        )

    def test_generation_is_byte_deterministic_and_package_tests_pass(self) -> None:
        first = self.generate(valid_manifest(), "first")
        second = self.generate(valid_manifest(), "second")
        self.assertEqual(first.returncode, 0, first.stderr)
        self.assertEqual(second.returncode, 0, second.stderr)
        self.assertEqual(first.stdout, second.stdout)
        first_root = self.base / "first" / "semantic-role-preparation"
        second_root = self.base / "second" / "semantic-role-preparation"
        first_files = {p.relative_to(first_root): p.read_bytes() for p in first_root.rglob("*") if p.is_file()}
        second_files = {p.relative_to(second_root): p.read_bytes() for p in second_root.rglob("*") if p.is_file()}
        self.assertEqual(first_files, second_files)
        quick = subprocess.run(
            ["python3", str(first_root / "scripts" / "quick_validate.py")],
            text=True,
            capture_output=True,
            check=False,
        )
        contract = subprocess.run(
            ["python3", str(first_root / "tests" / "contract_test.py")],
            text=True,
            capture_output=True,
            check=False,
        )
        self.assertEqual((quick.returncode, quick.stdout, quick.stderr), (0, "", ""))
        self.assertEqual(contract.returncode, 0, contract.stdout + contract.stderr)

    def test_missing_required_field_fails_without_output(self) -> None:
        manifest = valid_manifest()
        del manifest["description"]
        result = self.generate(manifest)
        self.assertEqual(result.returncode, 2)
        self.assertIn("missing required field", result.stderr)
        self.assertFalse((self.base / "out" / manifest["name"]).exists())

    def test_check_manifest_validates_without_output_root(self) -> None:
        manifest_path = self.base / "manifest.json"
        manifest_path.write_text(json.dumps(valid_manifest()) + "\n", encoding="utf-8")
        result = subprocess.run(
            ["python3", str(GENERATOR), "--manifest", str(manifest_path), "--check-manifest"],
            text=True,
            capture_output=True,
            check=False,
        )
        self.assertEqual((result.returncode, result.stdout, result.stderr), (0, "", ""))

    def test_variant_and_provenance_linkage_are_enforced(self) -> None:
        manifest = valid_manifest()
        manifest["provenance"]["implementation_variants"][0]["evidence_source_ids"] = ["missing"]
        result = self.generate(manifest)
        self.assertEqual(result.returncode, 2)
        self.assertIn("unknown source_id", result.stderr)

    def test_coverage_must_equal_variant_operations(self) -> None:
        manifest = valid_manifest()
        manifest["operation_step_coverage"][0]["operation_id"] = "op-other"
        result = self.generate(manifest)
        self.assertEqual(result.returncode, 2)
        self.assertIn("must equal implementation variant operation IDs", result.stderr)

    def test_unsafe_context_value_fails_without_publishing(self) -> None:
        manifest = valid_manifest()
        manifest["modules"]["preprocessing"]["steps"][0]["parameters"] = {
            "input_path": "/Users/example/private.tsv"
        }
        result = self.generate(manifest)
        self.assertEqual(result.returncode, 2)
        self.assertIn("generated package failed validation", result.stderr)
        self.assertFalse((self.base / "out" / manifest["name"]).exists())

    def test_legacy_unversioned_manifest_remains_supported(self) -> None:
        manifest = valid_manifest()
        del manifest["manifest_schema_version"]
        del manifest["bindings"]
        del manifest["operation_step_coverage"]
        manifest["provenance"]["sources"][0].pop("source_id")
        manifest["provenance"].pop("implementation_variants")
        result = self.generate(manifest)
        self.assertEqual(result.returncode, 0, result.stderr)

    def test_bad_step_id_fails(self) -> None:
        manifest = valid_manifest()
        manifest["modules"]["preprocessing"]["steps"][0]["id"] = "PREP-02"
        result = self.generate(manifest)
        self.assertEqual(result.returncode, 2)
        self.assertIn("must be PREP-01", result.stderr)

    def test_existing_target_is_never_overwritten(self) -> None:
        output = self.base / "out"
        target = output / valid_manifest()["name"]
        target.mkdir(parents=True)
        sentinel = target / "sentinel"
        sentinel.write_text("preserve\n", encoding="utf-8")
        result = self.generate(valid_manifest())
        self.assertEqual(result.returncode, 2)
        self.assertEqual(sentinel.read_text(encoding="utf-8"), "preserve\n")

    def test_out_of_scope_module_rejects_steps_and_scientific_settings(self) -> None:
        with_step = valid_manifest()
        with_step["modules"]["visualization"]["steps"] = [
            {
                "id": "VIZ-01",
                "title": "Draw layer",
                "input": "Plot-ready data",
                "operation": "Draw one layer",
                "output": "A plot object",
                "condition": "Plot roles exist",
                "stop": "A plot role is absent",
                "parameters": {},
            }
        ]
        result = self.generate(with_step, "step")
        self.assertEqual(result.returncode, 2)
        self.assertIn("steps must be empty", result.stderr)

        extra = valid_manifest()
        extra["modules"]["visualization"]["plot_layers"] = ["point"]
        result = self.generate(extra, "extra")
        self.assertEqual(result.returncode, 2)
        self.assertIn("unsupported field", result.stderr)


if __name__ == "__main__":
    unittest.main()
