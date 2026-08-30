from __future__ import annotations

import csv
import hashlib
import json
import subprocess
import tempfile
import unittest
from collections.abc import Callable
from pathlib import Path


ROOT = Path(__file__).resolve().parents[2]
AUTHOR = ROOT / "scripts" / "author-atomic-analysis-manifests.py"
GENERATOR = ROOT / "scripts" / "generate-atomic-analysis-skill.py"
SEMANTIC_VALIDATOR = ROOT / "scripts" / "validate-atomic-analysis-manifest-semantics.py"
CATALOG_FIELDS = """canonical_family module_scope action existing_skill source_units
operation_count semantic_contract implementation_variants author_input_needed
execution_readiness blocked_by verification_status notes""".split()
PROVENANCE_FIELDS = """operation_id source_unit source_unit_role initial_family
canonical_family disposition action module repo_root relative_path line_start line_end
repository_revision content_sha256 tracked_state operation_summary
source_confirmed_parameters author_input_needed evidence_note""".split()


def compact(value: object) -> str:
    return json.dumps(value, ensure_ascii=False, sort_keys=True, separators=(",", ":"))


def write_tsv(path: Path, fields: list[str], rows: list[dict[str, str]]) -> None:
    with path.open("w", newline="", encoding="utf-8") as handle:
        writer = csv.DictWriter(handle, fields, delimiter="\t", lineterminator="\n")
        writer.writeheader()
        writer.writerows(rows)


def question(field: str, text: str) -> dict[str, object]:
    return {"field": field, "question": text, "value": None}


class AuthorAtomicAnalysisManifestsTests(unittest.TestCase):
    def setUp(self) -> None:
        self.temporary = tempfile.TemporaryDirectory()
        self.base = Path(self.temporary.name)
        self.sources = self.base / "sources"
        (self.sources / "repo-a" / "analysis").mkdir(parents=True)
        (self.sources / "repo-b").mkdir(parents=True)
        self.prep_source = self.sources / "repo-a" / "analysis" / "prepare.py"
        self.stat_source = self.sources / "repo-b" / "model.R"
        self.prep_source.write_text("first\nsecond\nthird\n", encoding="utf-8")
        self.stat_source.write_text("alpha\nbeta\n", encoding="utf-8")
        self.catalog = self.base / "catalog.tsv"
        self.provenance = self.base / "provenance.tsv"
        self.contract = self.base / "contract.md"
        self.verification = self.base / "verification.md"
        self.contract.write_text("contract\n", encoding="utf-8")
        self.verification.write_text("independent verification\n", encoding="utf-8")
        self.provenance_rows = [
            self.operation(
                "op-prep",
                "portable-preparation",
                "PREP",
                "repo-a",
                "analysis/prepare.py",
                self.prep_source,
                {"threshold": 2, "input_file": "/Users/person/data.csv"},
                [question("input_schema", "Define the input role schema.")],
            ),
            self.operation(
                "op-stat",
                "blocked-statistical-analysis",
                "STAT",
                "repo-b",
                "model.R",
                self.stat_source,
                {"method": "source_engine"},
                [question("experimental_unit", "Define the independent experimental unit.")],
            ),
        ]
        self.catalog_rows = [
            self.family_row("portable-preparation", "PREP", [self.provenance_rows[0]], "review_required"),
            self.family_row("blocked-statistical-analysis", "STAT", [self.provenance_rows[1]], "blocked"),
        ]
        self.write_inputs()

    def tearDown(self) -> None:
        self.temporary.cleanup()

    def operation(
        self,
        operation_id: str,
        family: str,
        module: str,
        repo: str,
        relative: str,
        source: Path,
        parameters: dict,
        questions: list[dict[str, object]],
        *,
        action: str = "create_new",
    ) -> dict[str, str]:
        return {
            "operation_id": operation_id,
            "source_unit": f"unit::{operation_id}",
            "source_unit_role": "primary",
            "initial_family": family,
            "canonical_family": family,
            "disposition": "keep" if action == "create_new" else "blocked_unresolved",
            "action": action,
            "module": module,
            "repo_root": repo,
            "relative_path": relative,
            "line_start": "1",
            "line_end": str(len(source.read_bytes().splitlines())),
            "repository_revision": "a" * 40,
            "content_sha256": hashlib.sha256(source.read_bytes()).hexdigest(),
            "tracked_state": "tracked",
            "operation_summary": "Static operation evidence",
            "source_confirmed_parameters": compact(parameters),
            "author_input_needed": compact(questions),
            "evidence_note": "fixture evidence",
        }

    def family_row(
        self, family: str, modules: str, operations: list[dict[str, str]], readiness: str
    ) -> dict[str, str]:
        questions: list[dict[str, object]] = []
        seen: set[str] = set()
        for operation in operations:
            for item in json.loads(operation["author_input_needed"]):
                identity = compact(item)
                if identity not in seen:
                    seen.add(identity)
                    questions.append(item)
        variants = {
            operation["operation_id"]: {
                "evidence_order": index,
                "module": operation["module"],
                "source_confirmed_parameters": json.loads(operation["source_confirmed_parameters"]),
                "source_locator": (
                    f"{operation['repo_root']}/{operation['relative_path']}:"
                    f"{operation['line_start']}-{operation['line_end']}"
                ),
                "source_unit": operation["source_unit"],
                "stage_summary": operation["operation_summary"],
                "variant_relationship": "source_bound_stage",
            }
            for index, operation in enumerate(operations, 1)
        }
        return {
            "canonical_family": family,
            "module_scope": modules,
            "action": "create_new",
            "existing_skill": "",
            "source_units": ";".join(sorted({operation["source_unit"] for operation in operations})),
            "operation_count": str(len(operations)),
            "semantic_contract": "Fixture contract",
            "implementation_variants": compact(variants),
            "author_input_needed": compact(questions),
            "execution_readiness": readiness,
            "blocked_by": compact([item["question"] for item in questions]),
            "verification_status": "fixture_verified",
            "notes": "fixture",
        }

    def write_inputs(self) -> None:
        write_tsv(self.catalog, CATALOG_FIELDS, self.catalog_rows)
        write_tsv(self.provenance, PROVENANCE_FIELDS, self.provenance_rows)

    def run_author(self, output: Path) -> subprocess.CompletedProcess[str]:
        return subprocess.run(
            [
                "python3",
                str(AUTHOR),
                "--catalog",
                str(self.catalog),
                "--operation-provenance",
                str(self.provenance),
                "--packaging-contract",
                str(self.contract),
                "--verification",
                str(self.verification),
                "--source-root",
                str(self.sources),
                "--output-root",
                str(output),
            ],
            text=True,
            capture_output=True,
            check=False,
        )

    def test_two_runs_are_byte_identical_complete_and_generator_valid(self) -> None:
        first = self.base / "first"
        second = self.base / "second"
        one = self.run_author(first)
        two = self.run_author(second)
        self.assertEqual(one.returncode, 0, one.stderr)
        self.assertEqual((two.returncode, two.stdout, two.stderr), (0, one.stdout, one.stderr))
        first_files = {path.name: path.read_bytes() for path in first.iterdir()}
        second_files = {path.name: path.read_bytes() for path in second.iterdir()}
        self.assertEqual(first_files, second_files)
        self.assertEqual(
            set(first_files),
            {"portable-preparation.json", "blocked-statistical-analysis.json", "review-roster.json"},
        )
        all_operations: set[str] = set()
        for manifest_path in sorted(first.glob("*.json")):
            if manifest_path.name == "review-roster.json":
                continue
            manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
            operation_ids = {item["operation_id"] for item in manifest["operation_step_coverage"]}
            variant_ids = {
                operation_id
                for variant in manifest["provenance"]["implementation_variants"]
                for operation_id in variant["operation_ids"]
            }
            self.assertEqual(operation_ids, variant_ids)
            all_operations.update(operation_ids)
            checked = subprocess.run(
                ["python3", str(GENERATOR), "--manifest", str(manifest_path), "--check-manifest"],
                text=True,
                capture_output=True,
                check=False,
            )
            self.assertEqual((checked.returncode, checked.stdout, checked.stderr), (0, "", ""))
        self.assertEqual(all_operations, {"op-prep", "op-stat"})

    def test_bindings_are_real_hashes_and_blocked_stat_shape_is_exact(self) -> None:
        output = self.base / "drafts"
        result = self.run_author(output)
        self.assertEqual(result.returncode, 0, result.stderr)
        manifest = json.loads((output / "blocked-statistical-analysis.json").read_text(encoding="utf-8"))
        self.assertEqual(
            manifest["bindings"],
            {
                "catalog_sha256": hashlib.sha256(self.catalog.read_bytes()).hexdigest(),
                "operation_provenance_sha256": hashlib.sha256(self.provenance.read_bytes()).hexdigest(),
                "packaging_contract_sha256": hashlib.sha256(self.contract.read_bytes()).hexdigest(),
                "verification_sha256": hashlib.sha256(self.verification.read_bytes()).hexdigest(),
            },
        )
        statistics = manifest["modules"]["statistics"]
        null_paths = [f"design_parameters.{key}" for key, value in statistics["design_parameters"].items() if value is None]
        self.assertEqual(statistics["execution_readiness"], {"status": "blocked", "blocked_by": null_paths})
        self.assertEqual(
            [item["path"] for item in statistics["author_input_needed"]],
            null_paths,
        )
        self.assertEqual(
            statistics["author_input_needed"][0]["question"],
            "AUTHOR_INPUT_NEEDED: Define the independent experimental unit.",
        )

    def test_unsafe_context_is_rostered_as_null_and_absent_from_package_text_and_params(self) -> None:
        unsafe_question = "Select the input file version."
        self.provenance_rows[0]["author_input_needed"] = compact(
            [question("input_file_version", unsafe_question)]
        )
        self.catalog_rows[0] = self.family_row(
            "portable-preparation", "PREP", [self.provenance_rows[0]], "review_required"
        )
        self.write_inputs()
        output = self.base / "drafts"
        result = self.run_author(output)
        self.assertEqual(result.returncode, 0, result.stderr)
        manifest_path = output / "portable-preparation.json"
        manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
        step_parameters = manifest["modules"]["preprocessing"]["steps"][0]["parameters"]
        self.assertEqual(step_parameters, {"threshold": 2})
        decisions = manifest["modules"]["preprocessing"]["validation_parameters"]["author_decisions"]
        self.assertTrue(decisions and set(decisions.values()) == {None})
        roster = json.loads((output / "review-roster.json").read_text(encoding="utf-8"))
        family = next(item for item in roster["families"] if item["family"] == "portable-preparation")
        self.assertEqual(len(family["source_context_issues"]), 2)
        self.assertIn(unsafe_question, {item.get("source_question") for item in family["source_context_issues"]})
        package_root = self.base / "packages"
        package_root.mkdir()
        generated = subprocess.run(
            ["python3", str(GENERATOR), "--manifest", str(manifest_path), "--output-root", str(package_root)],
            text=True,
            capture_output=True,
            check=False,
        )
        self.assertEqual(generated.returncode, 0, generated.stderr)
        package = package_root / "portable-preparation"
        checked_bytes = [
            (package / "SKILL.md").read_bytes(),
            *(path.read_bytes() for path in sorted((package / "references").glob("*_workflow.md"))),
            *(path.read_bytes() for path in sorted((package / "references").glob("*_params.json"))),
        ]
        rendered = b"\n".join(checked_bytes).decode("utf-8").lower()
        for forbidden in (
            "/users/", "input_file", "data.csv", "select the input file version", "sheet", "dpi", "figure", "panel"
        ):
            self.assertNotIn(forbidden, rendered)

    def test_source_path_hash_and_line_checks_reject_without_output(self) -> None:
        mutations = [
            ("relative_path", "missing.py", "not a regular"),
            ("content_sha256", "0" * 64, "hash mismatch"),
            ("line_end", "999", "line bounds"),
        ]
        for index, (field, value, message) in enumerate(mutations):
            with self.subTest(field=field):
                original = self.provenance_rows[0][field]
                self.provenance_rows[0][field] = value
                self.write_inputs()
                output = self.base / f"bad-{index}"
                result = self.run_author(output)
                self.assertEqual(result.returncode, 2)
                self.assertIn(message, result.stderr)
                self.assertFalse(output.exists())
                self.provenance_rows[0][field] = original
        self.write_inputs()

    def test_target_collision_refuses_without_partial_writes(self) -> None:
        output = self.base / "existing"
        output.mkdir()
        sentinel = output / "sentinel"
        sentinel.write_text("preserve\n", encoding="utf-8")
        result = self.run_author(output)
        self.assertEqual(result.returncode, 2)
        self.assertIn("already exists", result.stderr)
        self.assertEqual(list(output.iterdir()), [sentinel])
        self.assertEqual(sentinel.read_text(encoding="utf-8"), "preserve\n")

    def test_mismatched_membership_and_blocked_or_excluded_leakage_are_rejected(self) -> None:
        excluded = self.operation(
            "op-excluded",
            "portable-preparation",
            "PREP",
            "repo-a",
            "analysis/prepare.py",
            self.prep_source,
            {},
            [question("excluded_decision", "Excluded question must not leak.")],
            action="blocked_unresolved",
        )
        self.provenance_rows.append(excluded)
        variants = json.loads(self.catalog_rows[0]["implementation_variants"])
        variants[excluded["operation_id"]] = {
            "evidence_order": 2,
            "module": excluded["module"],
            "source_confirmed_parameters": {},
            "source_locator": (
                f"{excluded['repo_root']}/{excluded['relative_path']}:"
                f"{excluded['line_start']}-{excluded['line_end']}"
            ),
            "source_unit": excluded["source_unit"],
            "stage_summary": excluded["operation_summary"],
            "variant_relationship": "source_bound_stage",
        }
        self.catalog_rows[0]["implementation_variants"] = compact(variants)
        self.catalog_rows[0]["operation_count"] = "2"
        self.catalog_rows[0]["source_units"] += ";" + excluded["source_unit"]
        self.write_inputs()
        output = self.base / "leak"
        result = self.run_author(output)
        self.assertEqual(result.returncode, 2)
        self.assertRegex(result.stderr, r"(?:operation count|source-unit|operation membership) mismatch")
        self.assertFalse(output.exists())

    def test_structured_question_order_and_duplicate_fields_are_preserved_for_review(self) -> None:
        ordered = [
            question("shared_role", "Define the first shared role."),
            question("shared_role", "Define the second shared role."),
            question("later_choice", "Define the later choice."),
        ]
        self.provenance_rows[0]["author_input_needed"] = compact(ordered)
        self.catalog_rows[0] = self.family_row(
            "portable-preparation", "PREP", [self.provenance_rows[0]], "review_required"
        )
        self.write_inputs()
        output = self.base / "ordered"
        result = self.run_author(output)
        self.assertEqual(result.returncode, 0, result.stderr)
        manifest = json.loads((output / "portable-preparation.json").read_text(encoding="utf-8"))
        items = manifest["modules"]["preprocessing"]["author_input_needed"]
        self.assertEqual(
            [item["question"] for item in items[:3]],
            [f"AUTHOR_INPUT_NEEDED: {item['question']}" for item in ordered],
        )
        self.assertEqual(items[0]["path"], "validation_parameters.author_decisions.shared_role")
        self.assertRegex(
            items[1]["path"], r"^validation_parameters\.author_decisions\.shared_role_[0-9a-f]{8}$"
        )
        self.assertEqual(items[2]["path"], "validation_parameters.author_decisions.later_choice")
        self.assertEqual(
            json.loads(self.catalog_rows[0]["blocked_by"]),
            [item["question"] for item in ordered],
        )
        roster = json.loads((output / "review-roster.json").read_text(encoding="utf-8"))
        family = next(item for item in roster["families"] if item["family"] == "portable-preparation")
        self.assertEqual(len(family["author_field_collisions"]), 1)
        self.assertEqual(family["author_field_collisions"][0]["field"], "shared_role")
        self.assertEqual(
            family["author_field_collisions"][0]["questions"],
            [item["question"] for item in ordered[:2]],
        )

    def test_module_boundary_keys_are_rostered_without_leaking_into_scaffold_parameters(self) -> None:
        self.provenance_rows[0]["source_confirmed_parameters"] = compact(
            {"coordinate_source": "supplied", "nested": {"formula": "response ~ group"}, "threshold": 2}
        )
        self.provenance_rows[0]["author_input_needed"] = compact(
            [question("coordinate_finiteness_policy", "Define coordinate finiteness policy.")]
        )
        self.catalog_rows[0] = self.family_row(
            "portable-preparation", "PREP", [self.provenance_rows[0]], "review_required"
        )
        self.write_inputs()
        output = self.base / "module-keys"
        authored = self.run_author(output)
        self.assertEqual(authored.returncode, 0, authored.stderr)
        manifest_path = output / "portable-preparation.json"
        manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
        self.assertEqual(
            manifest["modules"]["preprocessing"]["steps"][0]["parameters"], {"threshold": 2}
        )
        roster = json.loads((output / "review-roster.json").read_text(encoding="utf-8"))
        family = next(item for item in roster["families"] if item["family"] == "portable-preparation")
        self.assertEqual(len(family["source_context_issues"]), 3)
        checked = subprocess.run(
            ["python3", str(GENERATOR), "--manifest", str(manifest_path), "--check-manifest"],
            text=True,
            capture_output=True,
            check=False,
        )
        self.assertEqual(checked.returncode, 0, checked.stderr)

    def test_stage_steps_follow_evidence_order_not_operation_id(self) -> None:
        first = self.operation(
            "op-z-stage",
            "ordered-preparation",
            "PREP",
            "repo-a",
            "analysis/prepare.py",
            self.prep_source,
            {"stage": 1},
            [question("first_role", "Define the first stage role.")],
        )
        second = self.operation(
            "op-a-stage",
            "ordered-preparation",
            "PREP",
            "repo-a",
            "analysis/prepare.py",
            self.prep_source,
            {"stage": 2},
            [question("second_role", "Define the second stage role.")],
        )
        self.provenance_rows = [second, first]
        self.catalog_rows = [
            self.family_row("ordered-preparation", "PREP", [first, second], "review_required")
        ]
        self.write_inputs()
        output = self.base / "stages"
        result = self.run_author(output)
        self.assertEqual(result.returncode, 0, result.stderr)
        manifest = json.loads((output / "ordered-preparation.json").read_text(encoding="utf-8"))
        coverage = {
            item["operation_id"]: item["canonical_step_ids"]
            for item in manifest["operation_step_coverage"]
        }
        self.assertEqual(coverage["op-z-stage"], ["PREP-01"])
        self.assertEqual(coverage["op-a-stage"], ["PREP-02"])
        self.assertEqual(
            [item["operation_ids"][0] for item in manifest["provenance"]["implementation_variants"]],
            ["op-z-stage", "op-a-stage"],
        )

    def test_alternatives_are_unordered_and_marked_as_nonsequential(self) -> None:
        first = self.provenance_rows[0]
        second = self.operation(
            "op-prep-alternative",
            "portable-preparation",
            "PREP",
            "repo-a",
            "analysis/prepare.py",
            self.prep_source,
            {"threshold": 3},
            [question("alternative_scope", "Define the alternative applicability scope.")],
        )
        self.provenance_rows = [first, second]
        row = self.family_row(
            "portable-preparation", "PREP", [first, second], "review_required"
        )
        variants = json.loads(row["implementation_variants"])
        for variant in variants.values():
            variant["evidence_order"] = None
            variant["variant_relationship"] = "alternative"
        row["implementation_variants"] = compact(variants)
        self.catalog_rows = [row]
        self.write_inputs()
        output = self.base / "alternatives"
        result = self.run_author(output)
        self.assertEqual(result.returncode, 0, result.stderr)
        manifest = json.loads((output / "portable-preparation.json").read_text(encoding="utf-8"))
        steps = manifest["modules"]["preprocessing"]["steps"]
        self.assertTrue(all("applicability branch" in item["condition"] for item in steps))
        applicability = [
            item["applicability"] for item in manifest["provenance"]["implementation_variants"]
        ]
        self.assertTrue(all("not a sequential stage" in item for item in applicability))

    def test_malformed_structured_questions_locators_and_orders_are_rejected(self) -> None:
        cases: list[tuple[str, Callable[[], None], str]] = []

        def bad_question() -> None:
            self.catalog_rows[0]["author_input_needed"] = compact(
                [{"field": "input_schema", "question": "Define schema."}]
            )

        def bad_locator() -> None:
            variants = json.loads(self.catalog_rows[0]["implementation_variants"])
            variants["op-prep"]["source_locator"] = "repo-a/wrong.py:1-3"
            self.catalog_rows[0]["implementation_variants"] = compact(variants)

        def bad_order() -> None:
            variants = json.loads(self.catalog_rows[0]["implementation_variants"])
            variants["op-prep"]["evidence_order"] = None
            self.catalog_rows[0]["implementation_variants"] = compact(variants)

        cases.extend(
            [
                ("question", bad_question, "exactly field, question, and value"),
                ("locator", bad_locator, "operation variant mismatch"),
                ("order", bad_order, "stage order is invalid"),
            ]
        )
        original = json.loads(json.dumps(self.catalog_rows))
        for index, (label, mutate, expected) in enumerate(cases):
            with self.subTest(label=label):
                self.catalog_rows = json.loads(json.dumps(original))
                mutate()
                self.write_inputs()
                output = self.base / f"malformed-{index}"
                result = self.run_author(output)
                self.assertEqual(result.returncode, 2)
                self.assertIn(expected, result.stderr)
                self.assertFalse(output.exists())

    def test_scaffold_remains_explicitly_unaccepted_by_semantic_lint(self) -> None:
        output = self.base / "semantic-drafts"
        authored = self.run_author(output)
        self.assertEqual(authored.returncode, 0, authored.stderr)
        checked = subprocess.run(
            [
                "python3",
                str(SEMANTIC_VALIDATOR),
                "--manifest-root",
                str(output),
                "--catalog",
                str(self.catalog),
                "--operation-provenance",
                str(self.provenance),
                "--packaging-contract",
                str(self.contract),
                "--verification",
                str(self.verification),
                "--review-roster",
                str(output / "review-roster.json"),
            ],
            text=True,
            capture_output=True,
            check=False,
        )
        self.assertEqual(checked.returncode, 1)
        self.assertIn("scaffold-text", checked.stdout)
        self.assertIn("semantic-acceptance", checked.stdout)


if __name__ == "__main__":
    unittest.main()
