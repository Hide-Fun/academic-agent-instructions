from __future__ import annotations

import contextlib
import copy
import hashlib
import io
import json
import os
import runpy
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from unittest import mock


REPOSITORY_ROOT = Path(__file__).resolve().parents[2]
SCRIPTS = REPOSITORY_ROOT / "scripts"
CHECKER_PATH = SCRIPTS / "check-atomic-analysis-skills.py"
CHECKER = runpy.run_path(str(CHECKER_PATH))
GENERATOR = runpy.run_path(str(SCRIPTS / "generate-atomic-analysis-skill.py"))
BATCH = runpy.run_path(str(SCRIPTS / "batch-generate-atomic-analysis-skills.py"))
FIXTURE = runpy.run_path(str(Path(__file__).with_name("test_generate_atomic_analysis_skill.py")))


def file_map(root: Path) -> dict[str, bytes]:
    return {path.relative_to(root).as_posix(): path.read_bytes() for path in root.rglob("*") if path.is_file()}


class CheckAtomicAnalysisSkillsTests(unittest.TestCase):
    def setUp(self) -> None:
        self.temporary = tempfile.TemporaryDirectory(prefix="atomic-integration-test-")
        self.addCleanup(self.temporary.cleanup)
        self.root = Path(self.temporary.name).resolve() / "repository"
        self.skills = self.root / ".agents/skills"
        self.skills.mkdir(parents=True)
        (self.root / "scripts").mkdir()
        for name in ("generate-atomic-analysis-skill.py", "atomic-analysis-skill-validator.py"):
            shutil.copyfile(SCRIPTS / name, self.root / "scripts" / name)
        self.manifest = FIXTURE["valid_manifest"]()
        self.name = self.manifest["name"]
        self.package = self.add_package(self.name)
        self.index_path = self.root / CHECKER["DEFAULT_INDEX"]
        self.index_path.parent.mkdir(parents=True, exist_ok=True)
        self.index = {
            "schema_version": "1.0",
            "bindings": self.manifest["bindings"],
            "create_new_count": 1,
            "families": [{"family_id": self.name, "tree_sha256": BATCH["tree_hash"](file_map(self.package))}],
        }
        self.write_index()

    def add_package(self, name: str) -> Path:
        manifest = copy.deepcopy(self.manifest)
        manifest["name"] = name
        manifest["default_prompt"] = f"Use ${name} to validate semantic roles."
        manifest["provenance"]["family_decisions"][0]["candidate_family_id"] = name
        package = self.skills / name
        package.mkdir()
        GENERATOR["write_package"](
            package, manifest, (SCRIPTS / "atomic-analysis-skill-validator.py").read_bytes()
        )
        return package

    def write_index(self, data: dict | None = None) -> None:
        self.index_path.write_text(json.dumps(self.index if data is None else data) + "\n", encoding="utf-8")

    def rehash(self) -> None:
        self.index["families"][0]["tree_sha256"] = BATCH["tree_hash"](file_map(self.package))
        self.write_index()

    def run_main(self, *arguments: str) -> tuple[int, str, str]:
        stdout, stderr = io.StringIO(), io.StringIO()
        with contextlib.redirect_stdout(stdout), contextlib.redirect_stderr(stderr):
            code = CHECKER["main"](["--root", str(self.root), *arguments])
        return code, stdout.getvalue(), stderr.getvalue()

    def assert_preflight_failure(self, rule: str, *arguments: str) -> str:
        with mock.patch.object(subprocess, "run") as execution:
            code, stdout, stderr = self.run_main(*arguments)
        self.assertEqual(code, 1, stderr)
        self.assertEqual(stdout, "")
        self.assertIn(f":{rule}:", stderr)
        execution.assert_not_called()
        return stderr

    def test_approved_fixture_passes_cli_deterministically_without_tree_changes(self) -> None:
        before = file_map(self.root)
        outputs = []
        for _ in range(2):
            result = subprocess.run(
                [sys.executable, "-B", str(CHECKER_PATH), "--root", str(self.root)],
                capture_output=True, text=True, check=False,
            )
            self.assertEqual(result.returncode, 0, result.stderr)
            self.assertEqual(result.stderr, "")
            outputs.append(result.stdout)
        self.assertEqual(outputs, ["atomic-analysis-skills: accepted=1 quick_validate=1 contract_test=1\n"] * 2)
        self.assertEqual(file_map(self.root), before)
        self.assertFalse(list(self.root.rglob("__pycache__")))

    def test_hash_matches_batch_hex_digest_recipe(self) -> None:
        files = file_map(self.package)
        self.assertEqual(CHECKER["tree_hash"](files), BATCH["tree_hash"](files))
        digest = hashlib.sha256()
        for relative, content in sorted(files.items()):
            digest.update(relative.encode() + b"\0" + hashlib.sha256(content).hexdigest().encode() + b"\n")
        self.assertEqual(CHECKER["tree_hash"](files), digest.hexdigest())

    def test_original_isotope_references_and_original_tests_are_never_executed(self) -> None:
        original = self.skills / "isotope-data-processing"
        (original / "references").mkdir(parents=True)
        (original / "tests").mkdir()
        (original / "references" / "workflow.md").write_text("original workflow\n")
        (original / "references" / "parameters.json").write_text("{}\n")
        (original / "tests" / "contract_test.py").write_text("raise RuntimeError('original test must not run')\n")
        before = file_map(original)
        code, stdout, stderr = self.run_main()
        self.assertEqual(code, 0, stderr)
        self.assertIn("accepted=1", stdout)
        self.assertEqual(file_map(original), before)

    def test_explicit_relative_and_absolute_index_inside_root(self) -> None:
        for argument in (CHECKER["DEFAULT_INDEX"], str(self.index_path)):
            with self.subTest(argument=argument), mock.patch.object(subprocess, "run", return_value=mock.Mock(returncode=0)) as execution:
                self.assertEqual(self.run_main("--index", argument)[0], 0)
                self.assertEqual(execution.call_count, 2)

    def test_index_schema_counts_bindings_and_hashes(self) -> None:
        cases = []
        for value in (None, [], {}, {**self.index, "unexpected": 1}):
            cases.append((value, "index-schema"))
        for key, value, rule in (
            ("schema_version", "1.1", "index-schema"),
            ("bindings", {}, "index-bindings"),
            ("bindings", {**self.index["bindings"], "catalog_sha256": "A" * 64}, "index-bindings"),
            ("create_new_count", True, "index-count"),
            ("create_new_count", -1, "index-count"),
            ("create_new_count", 2, "index-count"),
            ("families", {}, "index-families"),
            ("families", [{"family_id": self.name}], "index-family"),
            ("families", [{"family_id": self.name, "tree_sha256": "z" * 64}], "index-tree-hash"),
        ):
            cases.append(({**self.index, key: value}, rule))
        for data, rule in cases:
            with self.subTest(data=data):
                self.index_path.write_text(json.dumps(data), encoding="utf-8")
                self.assert_preflight_failure(rule)

    def test_index_order_duplicates_and_unsafe_family_names(self) -> None:
        for names in (["z-last", "a-first"], [self.name, self.name]):
            data = copy.deepcopy(self.index)
            data["families"] = [{"family_id": name, "tree_sha256": "a" * 64} for name in names]
            data["create_new_count"] = len(names)
            self.write_index(data)
            self.assert_preflight_failure("index-order")
        for name in ("../escape", "/escape", "nested/name", "Uppercase", "a\\b", "a:b", "a..b", "", "a" * 64, 1):
            with self.subTest(name=name):
                data = copy.deepcopy(self.index)
                data["families"][0]["family_id"] = name
                self.write_index(data)
                self.assert_preflight_failure("unsafe-family")

    def test_index_missing_duplicate_keys_invalid_json_and_unsafe_paths(self) -> None:
        self.assert_preflight_failure("missing-path", "--index", "missing.json")
        for value in ("../outside.json", "./index.json", "a//b", "a\\b", "/outside.json"):
            with self.subTest(value=value):
                self.assert_preflight_failure("unsafe-path", "--index", value)
        self.index_path.write_text('{"schema_version":"1.0","schema_version":"1.0"}')
        self.assert_preflight_failure("json-duplicate-key")
        self.index_path.write_text("{")
        self.assert_preflight_failure("json-syntax")
        self.index_path.write_bytes(b"\xff")
        self.assert_preflight_failure("json-syntax")

    def test_missing_package_and_extra_package_are_rejected(self) -> None:
        hidden = self.root / "missing-package"
        self.package.rename(hidden)
        self.assert_preflight_failure("closure-missing")
        hidden.rename(self.package)
        self.add_package("unaccepted-family")
        error = self.assert_preflight_failure("closure-extra")
        self.assertIn(".agents/skills/unaccepted-family:", error)

    def test_either_marker_detects_unaccepted_atomic_package(self) -> None:
        for marker in ("provenance", "six-references"):
            with self.subTest(marker=marker):
                extra = self.skills / f"extra-{marker}"
                (extra / "references").mkdir(parents=True)
                if marker == "provenance":
                    (extra / CHECKER["PROVENANCE"]).write_text('{"schema_version":"1.1"}')
                else:
                    for relative in CHECKER["ATOMIC_REFS"]:
                        (extra / relative).write_text("{}\n")
                self.assert_preflight_failure("closure-extra")
                shutil.rmtree(extra)

    def test_missing_required_file_and_extra_file_or_directory_are_rejected(self) -> None:
        required = self.package / "SKILL.md"
        content = required.read_bytes()
        required.unlink()
        self.assert_preflight_failure("package-missing")
        required.write_bytes(content)
        for relative in ("scripts/json.py", "tests/research_test.py", "README.md"):
            path = self.package / relative
            path.write_text("raise RuntimeError('never run')\n")
            self.rehash()
            self.assert_preflight_failure("package-allowlist")
            path.unlink()
        extra = self.package / "scripts" / "__pycache__"
        extra.mkdir()
        self.assert_preflight_failure("package-allowlist")

    def test_symlinked_package_ancestor_files_and_index_are_rejected(self) -> None:
        for path in (
            self.package / "tests" / "contract_test.py", self.package / "references",
            self.package, self.root / ".agents", self.index_path,
            self.root / "scripts" / "atomic-analysis-skill-validator.py",
            self.root / "scripts" / "generate-atomic-analysis-skill.py",
        ):
            with self.subTest(path=path.relative_to(self.root)):
                moved = self.root / "moved-target"
                path.rename(moved)
                path.symlink_to(moved, target_is_directory=moved.is_dir())
                self.assert_preflight_failure("symlink")
                path.unlink()
                moved.rename(path)

    def test_nonregular_file_is_rejected_without_read_or_execution(self) -> None:
        if not hasattr(os, "mkfifo"):
            self.skipTest("FIFO is unavailable on this platform")
        path = self.package / "SKILL.md"
        path.unlink()
        os.mkfifo(path)
        self.assert_preflight_failure("file-type")

    def test_tree_hash_validator_and_contract_bytes_are_enforced(self) -> None:
        path = self.package / "SKILL.md"
        path.write_bytes(path.read_bytes() + b"\n")
        self.assert_preflight_failure("tree-hash")
        self.rehash()
        for relative, rule in (("scripts/quick_validate.py", "validator-identity"), ("tests/contract_test.py", "contract-identity")):
            path = self.package / relative
            original = path.read_bytes()
            path.write_bytes(original + b"\nraise RuntimeError('never execute changed code')\n")
            self.rehash()
            self.assert_preflight_failure(rule)
            path.write_bytes(original)
            self.rehash()

    def test_provenance_schema_and_bindings_must_match_even_after_rehash(self) -> None:
        path = self.package / CHECKER["PROVENANCE"]
        original = json.loads(path.read_text())
        for field, value, rule in (
            ("schema_version", "1.0", "provenance-schema"),
            ("bindings", {**original["bindings"], "catalog_sha256": "f" * 64}, "provenance-bindings"),
        ):
            path.write_text(json.dumps({**original, field: value}))
            self.rehash()
            self.assert_preflight_failure(rule)

    def test_all_packages_preflight_before_first_execution(self) -> None:
        second = self.add_package("zz-last-family")
        self.index["families"].append({"family_id": second.name, "tree_sha256": BATCH["tree_hash"](file_map(second))})
        self.index["create_new_count"] = 2
        self.write_index()
        (second / "tests" / "contract_test.py").write_text("raise RuntimeError('never run')\n")
        self.assert_preflight_failure("contract-identity")

    def test_generator_is_not_executed_and_nonliteral_template_is_rejected(self) -> None:
        path = self.root / "scripts" / "generate-atomic-analysis-skill.py"
        original = path.read_text()
        path.write_text(original + "\nraise RuntimeError('generator module must not run')\n")
        with mock.patch.object(subprocess, "run", return_value=mock.Mock(returncode=0)):
            self.assertEqual(self.run_main()[0], 0)
        path.write_text("def contract_test_text():\n    return str('dynamic')\n")
        self.assert_preflight_failure("contract-template")

    def test_only_approved_commands_run_with_bytecode_disabled(self) -> None:
        with mock.patch.object(subprocess, "run", return_value=mock.Mock(returncode=0)) as execution:
            self.assertEqual(self.run_main()[0], 0)
        self.assertEqual(execution.call_count, 2)
        for call, relative in zip(execution.call_args_list, ("scripts/quick_validate.py", "tests/contract_test.py")):
            self.assertEqual(call.args[0], [sys.executable, "-I", "-B", str(self.package / relative)])
            self.assertEqual(call.kwargs["env"]["PYTHONDONTWRITEBYTECODE"], "1")
            self.assertEqual(call.kwargs["env"]["PYTHONSAFEPATH"], "1")
            self.assertNotIn("PYTHONPATH", call.kwargs["env"])

    def test_subprocess_failures_are_mocked_not_untrusted_test_replacements(self) -> None:
        for failures, relative in (
            ([mock.Mock(returncode=7)], "scripts/quick_validate.py"),
            ([mock.Mock(returncode=0), mock.Mock(returncode=8)], "tests/contract_test.py"),
        ):
            with self.subTest(relative=relative), mock.patch.object(subprocess, "run", side_effect=failures):
                code, stdout, stderr = self.run_main()
                self.assertEqual((code, stdout), (1, ""))
                self.assertIn(f"/{relative}:execution-failed:", stderr)

    def test_postflight_detects_unexpected_changes(self) -> None:
        def changed(*args: object, **kwargs: object) -> mock.Mock:
            path = self.package / "SKILL.md"
            path.write_bytes(path.read_bytes() + b"\n")
            return mock.Mock(returncode=0)

        with mock.patch.object(subprocess, "run", side_effect=changed):
            code, stdout, stderr = self.run_main()
        self.assertEqual((code, stdout), (1, ""))
        self.assertIn(":tree-hash:", stderr)


if __name__ == "__main__":
    unittest.main()
