from __future__ import annotations

import json
import shutil
import sqlite3
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path


SKILL = Path(__file__).resolve().parents[1]
SCRIPTS = SKILL / "scripts"


def run_script(name: str, root: Path, *arguments: str, check: bool = True):
    return subprocess.run(
        [sys.executable, str(SCRIPTS / name), "--root", str(root), *arguments],
        check=check,
        capture_output=True,
        text=True,
    )


def record_runtime(root: Path, kind: str, record: dict, *, check: bool = True):
    return subprocess.run(
        [
            sys.executable,
            str(SCRIPTS / "record_runtime.py"),
            "--root",
            str(root),
            "--kind",
            kind,
        ],
        input=json.dumps(record),
        check=check,
        capture_output=True,
        text=True,
    )


def operation(operation_id: str, dependencies: list[str]) -> dict:
    return {
        "id": operation_id,
        "objective": f"Complete {operation_id}",
        "capabilities": ["workspace.read"],
        "evidence_requirements": [],
        "verification": {"required": False, "mode": "none", "criterion": ""},
        "dependencies": dependencies,
        "parallel_safe": True,
        "execution_class": "epistemic",
        "stop_conditions": ["Required input is absent."],
        "output_contract": "Return result and evidence references.",
    }


class CheckpointHandoffTests(unittest.TestCase):
    def initialize(self, root: Path) -> None:
        run_script("init_workspace.py", root, "--goal", "handoff test")
        workflow_path = root / ".collective" / "workflow.json"
        workflow = json.loads(workflow_path.read_text(encoding="utf-8"))
        workflow["workflow_revision"] = 2
        workflow["operations"] = [operation("O001", []), operation("O002", ["O001"])]
        workflow_path.write_text(
            json.dumps(workflow, ensure_ascii=False, sort_keys=True, indent=2) + "\n",
            encoding="utf-8",
        )
        run_script("validate_plan.py", root)

    def test_replacement_root_restores_same_runnable_work(self) -> None:
        with tempfile.TemporaryDirectory() as first_temp, tempfile.TemporaryDirectory() as second_temp:
            first = Path(first_temp)
            second = Path(second_temp)
            self.initialize(first)

            run_script(
                "runtime_operation.py",
                first,
                "claim",
                "--id",
                "O001",
                "--instance-id",
                "I001",
                "--holder",
                "root-a",
            )
            run_script(
                "runtime_operation.py",
                first,
                "finish",
                "--id",
                "O001",
                "--instance-id",
                "I001",
                "--status",
                "DONE",
                "--result-ref",
                "artifacts/accepted/o001.txt",
            )
            run_script(
                "runtime_operation.py",
                first,
                "claim",
                "--id",
                "O002",
                "--instance-id",
                "I002",
                "--holder",
                "root-a",
            )
            run_script("export_checkpoint.py", first)
            exported = (first / ".collective" / "checkpoint.json").read_text(encoding="utf-8")

            (second / ".collective").mkdir()
            for name in ("workflow.json", "checkpoint.json", "evidence-index.jsonl"):
                shutil.copy2(first / ".collective" / name, second / ".collective" / name)

            run_script("init_workspace.py", second, "--goal", "ignored because workflow exists")
            runnable = json.loads(run_script("select_runnable.py", second, "--json").stdout)

            self.assertEqual([item["id"] for item in runnable], ["O002"])
            self.assertEqual(runnable[0]["runtime_status"], "INTERRUPTED")

            run_script("export_checkpoint.py", second)
            reexported = (second / ".collective" / "checkpoint.json").read_text(encoding="utf-8")
            self.assertEqual(exported, reexported)
            run_script("validate_workspace.py", second)

    def test_compiled_operation_uses_initialized_operator_defaults(self) -> None:
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            self.initialize(root)

            result = run_script("compile_operation.py", root, "--id", "O001")
            runnable = json.loads(run_script("select_runnable.py", root, "--json").stdout)

            self.assertIn("SUGGESTED_MODEL: gpt-5.6-sol", result.stdout)
            self.assertIn("SUGGESTED_REASONING_EFFORT: medium", result.stdout)
            contract_text = result.stdout.split("OPERATION_CONTRACT:\n", 1)[1].split(
                "\nRETURN_REQUIREMENT:", 1
            )[0]
            contract = json.loads(contract_text)
            self.assertEqual(contract["operator_model"], "gpt-5.6-sol")
            self.assertEqual(contract["operator_reasoning_effort"], "medium")
            self.assertEqual(runnable[0]["model"], "gpt-5.6-sol")
            self.assertEqual(runnable[0]["reasoning_effort"], "medium")

    def test_legacy_v3_workflow_without_defaults_uses_new_defaults(self) -> None:
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            self.initialize(root)
            workflow_path = root / ".collective" / "workflow.json"
            workflow = json.loads(workflow_path.read_text(encoding="utf-8"))
            workflow.pop("operator_defaults")
            workflow_path.write_text(json.dumps(workflow), encoding="utf-8")

            result = run_script("compile_operation.py", root, "--id", "O001")

            self.assertIn("SUGGESTED_MODEL: gpt-5.6-sol", result.stdout)
            self.assertIn("SUGGESTED_REASONING_EFFORT: medium", result.stdout)

    def test_checkpoint_excludes_absolute_evidence_locator(self) -> None:
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            self.initialize(root)
            record_runtime(
                root,
                "evidence",
                {
                    "id": "E001",
                    "kind": "source_reference",
                    "locator": "/private/tmp/local-only.txt",
                    "sha256": "a" * 64,
                    "summary": "Portable summary.",
                    "producer_operation_id": "O001",
                    "producer_instance_id": None,
                    "raw_output": "must remain local",
                },
            )

            run_script("export_checkpoint.py", root)
            checkpoint = json.loads(
                (root / ".collective" / "checkpoint.json").read_text(encoding="utf-8")
            )
            evidence = checkpoint["evidence"][0]
            index = json.loads(
                (root / ".collective" / "evidence-index.jsonl").read_text(encoding="utf-8")
            )

            self.assertNotIn("locator", evidence)
            self.assertNotIn("raw_output", evidence)
            self.assertEqual(evidence["sha256"], "a" * 64)
            self.assertNotIn("locator", index)

    def test_expired_lease_becomes_interrupted_and_runnable(self) -> None:
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            self.initialize(root)
            run_script(
                "runtime_operation.py",
                root,
                "claim",
                "--id",
                "O001",
                "--instance-id",
                "I001",
                "--holder",
                "root-a",
            )
            database = root / ".collective" / "runtime" / "state.sqlite3"
            with sqlite3.connect(database) as connection:
                connection.execute("UPDATE leases SET expires_at = 0")

            run_script("runtime_operation.py", root, "release-expired")
            runnable = json.loads(run_script("select_runnable.py", root, "--json").stdout)

            self.assertEqual([item["id"] for item in runnable], ["O001"])
            self.assertEqual(runnable[0]["runtime_status"], "INTERRUPTED")

    def test_second_claim_cannot_take_live_operation(self) -> None:
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            self.initialize(root)
            run_script(
                "runtime_operation.py",
                root,
                "claim",
                "--id",
                "O001",
                "--instance-id",
                "I001",
                "--holder",
                "root-a",
            )

            result = run_script(
                "runtime_operation.py",
                root,
                "claim",
                "--id",
                "O001",
                "--instance-id",
                "I002",
                "--holder",
                "root-b",
                check=False,
            )

            self.assertNotEqual(result.returncode, 0)
            self.assertIn("not claimable", result.stderr)

    def test_import_refuses_workflow_mismatch(self) -> None:
        with tempfile.TemporaryDirectory() as first_temp, tempfile.TemporaryDirectory() as second_temp:
            first = Path(first_temp)
            second = Path(second_temp)
            self.initialize(first)
            run_script("export_checkpoint.py", first)

            (second / ".collective").mkdir()
            for name in ("workflow.json", "checkpoint.json"):
                shutil.copy2(first / ".collective" / name, second / ".collective" / name)
            workflow_path = second / ".collective" / "workflow.json"
            workflow = json.loads(workflow_path.read_text(encoding="utf-8"))
            workflow["baseline"]["goal"] = "different goal"
            workflow_path.write_text(json.dumps(workflow), encoding="utf-8")

            result = run_script("import_checkpoint.py", second, check=False)

            self.assertNotEqual(result.returncode, 0)
            self.assertIn("different workflow.json", result.stderr)

    def test_import_refuses_to_overwrite_runtime_progress(self) -> None:
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            self.initialize(root)
            run_script(
                "runtime_operation.py",
                root,
                "claim",
                "--id",
                "O001",
                "--instance-id",
                "I001",
                "--holder",
                "root-a",
            )
            run_script("export_checkpoint.py", root)

            result = run_script("import_checkpoint.py", root, check=False)

            self.assertNotEqual(result.returncode, 0)
            self.assertIn("refusing to overwrite", result.stderr)


if __name__ == "__main__":
    unittest.main()
