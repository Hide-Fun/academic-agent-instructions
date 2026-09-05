from __future__ import annotations

import copy
import json
import shutil
import sqlite3
import subprocess
import sys
import tempfile
import unittest
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from unittest.mock import patch


SKILL = Path(__file__).resolve().parents[1]
SCRIPTS = SKILL / "scripts"
sys.path.insert(0, str(SCRIPTS))

from common import canonical_json, sha256_value  # noqa: E402
from discovery import board_snapshot, publish_record, resolve_proposal  # noqa: E402
from runtime_store import connect_runtime, sync_operations  # noqa: E402


def run_script(
    name: str,
    root: Path,
    *arguments: str,
    check: bool = True,
    input_text: str | None = None,
) -> subprocess.CompletedProcess[str]:
    return subprocess.run(
        [sys.executable, str(SCRIPTS / name), "--root", str(root), *arguments],
        check=check,
        input=input_text,
        capture_output=True,
        text=True,
    )


def operation(operation_id: str, dependencies: list[str] | None = None) -> dict:
    return {
        "id": operation_id,
        "objective": f"Complete {operation_id}",
        "capabilities": ["workspace.read"],
        "evidence_requirements": [],
        "verification": {"required": False, "mode": "none", "criterion": ""},
        "dependencies": dependencies or [],
        "parallel_safe": True,
        "execution_class": "epistemic",
        "stop_conditions": ["Required input is absent."],
        "output_contract": "Return result and evidence references.",
    }


def parse_contract(output: str) -> dict:
    text = output.split("OPERATION_CONTRACT:\n", 1)[1].split(
        "\nRETURN_REQUIREMENT:", 1
    )[0]
    return json.loads(text)


class DiscoveryWorkflowTests(unittest.TestCase):
    def initialize(
        self,
        root: Path,
        *,
        operations: list[dict] | None = None,
        max_open: int = 16,
        max_adopted: int = 8,
    ) -> dict:
        run_script("init_workspace.py", root, "--goal", "discovery test")
        workflow_path = root / ".collective" / "workflow.json"
        workflow = json.loads(workflow_path.read_text(encoding="utf-8"))
        workflow["operations"] = operations or [operation("O001")]
        workflow["discovery_policy"] = {
            "max_open_proposals": max_open,
            "max_adopted_operations": max_adopted,
        }
        workflow_path.write_text(
            json.dumps(workflow, ensure_ascii=False, sort_keys=True, indent=2) + "\n",
            encoding="utf-8",
        )
        return workflow

    def seed_runtime(
        self,
        root: Path,
        workflow: dict,
        *,
        instances: dict[str, str] | None = None,
    ) -> None:
        connection = connect_runtime(root)
        try:
            sync_operations(connection, workflow)
            connection.execute(
                "INSERT OR IGNORE INTO evidence(id, record_json) VALUES(?, ?)",
                (
                    "E001",
                    canonical_json(
                        {
                            "id": "E001",
                            "kind": "source_reference",
                            "sha256": "e" * 64,
                            "summary": "Evidence for a discovery signal.",
                            "producer_operation_id": "O001",
                            "producer_instance_id": None,
                        }
                    ),
                ),
            )
            for instance_id, operation_id in (instances or {}).items():
                connection.execute(
                    """
                    INSERT OR IGNORE INTO instances(id, operation_id, status)
                    VALUES(?, ?, 'DONE')
                    """,
                    (instance_id, operation_id),
                )
            connection.commit()
        finally:
            connection.close()

    def signal(
        self,
        workflow: dict,
        signal_id: str = "S001",
        *,
        kind: str = "question",
        evidence_ids: list[str] | None = None,
    ) -> dict:
        return {
            "id": signal_id,
            "kind": kind,
            "summary": f"Discovery signal {signal_id}",
            "producer_operation_id": "O001",
            "baseline_sha256": sha256_value(workflow["baseline"]),
            "evidence_ids": evidence_ids or [],
            "related_operation_ids": ["O001"],
        }

    def proposal(
        self,
        workflow: dict,
        proposal_id: str = "P001",
        operation_id: str = "O002",
        *,
        signal_id: str = "S001",
        dependencies: list[str] | None = None,
    ) -> dict:
        return {
            "id": proposal_id,
            "producer_operation_id": "O001",
            "baseline_sha256": sha256_value(workflow["baseline"]),
            "signal_ids": [signal_id],
            "goal_contribution": f"Use {signal_id} to extend the accepted plan.",
            "estimated_cost": "one bounded operation",
            "operation": operation(
                operation_id,
                dependencies if dependencies is not None else ["O001"],
            ),
        }

    def publish_signal_and_proposal(
        self,
        root: Path,
        workflow: dict,
        proposal_id: str = "P001",
        operation_id: str = "O002",
    ) -> dict:
        signal = self.signal(workflow)
        publish_record(root, "signal", signal)
        proposal = self.proposal(workflow, proposal_id, operation_id)
        publish_record(root, "proposal", proposal)
        return proposal

    def assert_value_error(self, function, term: str) -> None:
        with self.assertRaises(ValueError) as caught:
            function()
        self.assertIn(term.lower(), str(caught.exception).lower())

    def test_proposal_becomes_runnable_only_after_adoption_and_dependency_completion(self) -> None:
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            workflow = self.initialize(root)
            self.publish_signal_and_proposal(root, workflow)

            before = json.loads(run_script("select_runnable.py", root, "--json").stdout)
            self.assertEqual([item["id"] for item in before], ["O001"])

            resolve_proposal(
                root,
                proposal_id="P001",
                decision="accept",
                reason="The signal identifies required work.",
                expected_revision=1,
            )
            blocked_claim = run_script(
                "runtime_operation.py",
                root,
                "claim",
                "--id",
                "O002",
                "--instance-id",
                "I002",
                "--holder",
                "root",
                check=False,
            )
            self.assertNotEqual(blocked_claim.returncode, 0)
            self.assertIn("incomplete dependencies", blocked_claim.stderr)

            run_script(
                "runtime_operation.py",
                root,
                "claim",
                "--id",
                "O001",
                "--instance-id",
                "I001",
                "--holder",
                "root",
            )
            run_script(
                "runtime_operation.py",
                root,
                "finish",
                "--id",
                "O001",
                "--instance-id",
                "I001",
                "--status",
                "DONE",
            )
            after = json.loads(run_script("select_runnable.py", root, "--json").stdout)
            self.assertEqual([item["id"] for item in after], ["O002"])

    def test_publication_rejects_invalid_references_evidence_instance_and_raw_fields(self) -> None:
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            workflow = self.initialize(root, operations=[operation("O001"), operation("OALT")])
            self.seed_runtime(root, workflow, instances={"IALT": "OALT"})
            base = self.signal(workflow)
            cases = [
                ({**base, "id": "S-no-evidence", "kind": "observation"}, "evidence"),
                ({**base, "id": "S-bad-evidence", "evidence_ids": ["E404"]}, "unknown evidence"),
                ({**base, "id": "S-bad-producer", "producer_operation_id": "O404"}, "producer"),
                (
                    {**base, "id": "S-bad-instance", "producer_instance_id": "IALT"},
                    "does not belong",
                ),
                ({**base, "id": "S-raw", "raw_output": "unbounded log"}, "unknown fields"),
            ]
            for record, term in cases:
                with self.subTest(record=record["id"]):
                    self.assert_value_error(lambda record=record: publish_record(root, "signal", record), term)

            publish_record(root, "signal", base)
            missing_signal = self.proposal(workflow, "P-missing-signal", "O002", signal_id="S404")
            unknown_dependency = self.proposal(
                workflow,
                "P-unknown-dependency",
                "O003",
                dependencies=["O404"],
            )
            self.assert_value_error(
                lambda: publish_record(root, "proposal", missing_signal), "unknown signals"
            )
            self.assert_value_error(
                lambda: publish_record(root, "proposal", unknown_dependency), "unknown operation"
            )

    def test_immutable_ids_and_exact_publication_and_resolution_retries(self) -> None:
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            workflow = self.initialize(root)
            signal = self.signal(workflow)
            first = publish_record(root, "signal", signal)
            retry = publish_record(root, "signal", copy.deepcopy(signal))
            self.assertTrue(first["created"])
            self.assertFalse(retry["created"])
            self.assert_value_error(
                lambda: publish_record(root, "signal", {**signal, "summary": "changed"}),
                "conflicting signal id",
            )

            proposal = self.proposal(workflow)
            publish_record(root, "proposal", proposal)
            first_resolution = resolve_proposal(
                root,
                proposal_id="P001",
                decision="accept",
                reason="Adopt exact proposal.",
                expected_revision=1,
            )
            retry_resolution = resolve_proposal(
                root,
                proposal_id="P001",
                decision="accept",
                reason="Adopt exact proposal.",
                expected_revision=1,
            )
            self.assertTrue(first_resolution["created"])
            self.assertFalse(retry_resolution["created"])
            self.assertEqual(first_resolution["resolution"], retry_resolution["resolution"])

    def test_stale_expected_revision_conflicts_and_terminal_decisions_are_final(self) -> None:
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            workflow = self.initialize(root)
            self.publish_signal_and_proposal(root, workflow)
            deferred = resolve_proposal(
                root,
                proposal_id="P001",
                decision="defer",
                reason="Await one prerequisite.",
                expected_revision=1,
            )
            self.assertEqual(deferred["workflow_revision"], 2)
            self.assert_value_error(
                lambda: resolve_proposal(
                    root,
                    proposal_id="P001",
                    decision="accept",
                    reason="Prerequisite arrived.",
                    expected_revision=1,
                ),
                "revision mismatch",
            )
            accepted = resolve_proposal(
                root,
                proposal_id="P001",
                decision="accept",
                reason="Prerequisite arrived.",
                expected_revision=2,
            )
            self.assertEqual(accepted["workflow_revision"], 3)
            self.assert_value_error(
                lambda: resolve_proposal(
                    root,
                    proposal_id="P001",
                    decision="reject",
                    reason="Change the terminal decision.",
                    expected_revision=3,
                ),
                "terminal resolution",
            )
            with self.assertRaises(ValueError):
                resolve_proposal(
                    root,
                    proposal_id="P001",
                    decision="defer",
                    reason="Await one prerequisite.",
                    expected_revision=1,
                )
            final = json.loads((root / ".collective" / "workflow.json").read_text())
            self.assertEqual(len(final["proposal_resolutions"]), 2)
            self.assertEqual(board_snapshot(root)["proposals"][0]["status"], "accept")

    def test_stale_baseline_blocks_publication_and_adoption_but_allows_rejection(self) -> None:
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            workflow = self.initialize(root)
            self.publish_signal_and_proposal(root, workflow)
            workflow_path = root / ".collective" / "workflow.json"
            changed = json.loads(workflow_path.read_text(encoding="utf-8"))
            changed["baseline"]["goal"] = "revised discovery test"
            changed["workflow_revision"] = 2
            workflow_path.write_text(json.dumps(changed), encoding="utf-8")

            self.assert_value_error(
                lambda: publish_record(root, "signal", self.signal(workflow, "S002")),
                "current baseline",
            )
            self.assert_value_error(
                lambda: publish_record(
                    root,
                    "proposal",
                    self.proposal(workflow, "P002", "O003"),
                ),
                "current baseline",
            )
            self.assert_value_error(
                lambda: resolve_proposal(
                    root,
                    proposal_id="P001",
                    decision="accept",
                    reason="Attempt stale adoption.",
                    expected_revision=2,
                ),
                "stale baseline",
            )
            rejected = resolve_proposal(
                root,
                proposal_id="P001",
                decision="reject",
                reason="The baseline changed.",
                expected_revision=2,
            )
            self.assertEqual(rejected["workflow_revision"], 3)

    def test_merge_of_duplicate_operation_does_not_add_an_operation(self) -> None:
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            workflow = self.initialize(root)
            publish_record(root, "signal", self.signal(workflow))
            publish_record(
                root,
                "proposal",
                self.proposal(workflow, operation_id="O001", dependencies=[]),
            )
            self.assert_value_error(
                lambda: resolve_proposal(
                    root,
                    proposal_id="P001",
                    decision="accept",
                    reason="Would duplicate an operation.",
                    expected_revision=1,
                ),
                "already exists",
            )
            merged = resolve_proposal(
                root,
                proposal_id="P001",
                decision="merge",
                reason="The existing operation already covers this work.",
                expected_revision=1,
                operation_id="O001",
            )
            result = json.loads((root / ".collective" / "workflow.json").read_text())
            self.assertEqual(merged["resolution"]["operation_id"], "O001")
            self.assertEqual([item["id"] for item in result["operations"]], ["O001"])

    def test_open_and_adopted_operation_limits(self) -> None:
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            workflow = self.initialize(root, max_open=1, max_adopted=1)
            publish_record(root, "signal", self.signal(workflow))
            publish_record(root, "proposal", self.proposal(workflow, "P001", "O002"))
            self.assert_value_error(
                lambda: publish_record(root, "proposal", self.proposal(workflow, "P002", "O003")),
                "max_open_proposals",
            )
            resolve_proposal(
                root,
                proposal_id="P001",
                decision="accept",
                reason="Use the single adoption slot.",
                expected_revision=1,
            )
            publish_record(root, "proposal", self.proposal(workflow, "P002", "O003"))
            self.assert_value_error(
                lambda: resolve_proposal(
                    root,
                    proposal_id="P002",
                    decision="accept",
                    reason="Would exceed the adoption limit.",
                    expected_revision=2,
                ),
                "max_adopted_operations",
            )

    def test_concurrent_publications_respect_open_limit(self) -> None:
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            workflow = self.initialize(root, max_open=1)
            publish_record(root, "signal", self.signal(workflow))
            command = [
                sys.executable,
                str(SCRIPTS / "discovery_board.py"),
                "--root",
                str(root),
                "propose",
            ]
            processes = [
                subprocess.Popen(command, stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True)
                for _ in range(2)
            ]
            proposals = [self.proposal(workflow, "P001", "O002"), self.proposal(workflow, "P002", "O003")]
            with ThreadPoolExecutor(max_workers=2) as pool:
                futures = [pool.submit(process.communicate, json.dumps(proposal))
                           for process, proposal in zip(processes, proposals)]
                results = [future.result() for future in futures]
            returncodes = [process.returncode for process in processes]

            self.assertEqual(returncodes.count(0), 1, results)
            self.assertEqual(sum(code != 0 for code in returncodes), 1, results)
            self.assertEqual(len(board_snapshot(root)["proposals"]), 1)

    def test_concurrent_resolutions_preserve_operations_and_revision(self) -> None:
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            workflow = self.initialize(root)
            publish_record(root, "signal", self.signal(workflow))
            publish_record(root, "proposal", self.proposal(workflow, "P001", "O002"))
            publish_record(root, "proposal", self.proposal(workflow, "P002", "O003"))
            base_command = [sys.executable, str(SCRIPTS / "discovery_board.py"), "--root", str(root), "resolve"]
            commands = [
                base_command + ["--proposal-id", proposal_id, "--decision", "accept", "--reason", f"Adopt {proposal_id}", "--expected-revision", "1"]
                for proposal_id in ("P001", "P002")
            ]
            processes = [subprocess.Popen(command, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True) for command in commands]
            results = [process.communicate() for process in processes]
            returncodes = [process.returncode for process in processes]
            self.assertEqual(returncodes.count(0), 1, results)
            loser = returncodes.index(next(code for code in returncodes if code != 0))
            losing_proposal = ("P001", "P002")[loser]

            retry = run_script(
                "discovery_board.py",
                root,
                "resolve",
                "--proposal-id",
                losing_proposal,
                "--decision",
                "accept",
                "--reason",
                f"Adopt {losing_proposal}",
                "--expected-revision",
                "2",
            )
            self.assertEqual(retry.returncode, 0)
            final = json.loads((root / ".collective" / "workflow.json").read_text())
            self.assertEqual(final["workflow_revision"], 3)
            self.assertEqual({item["id"] for item in final["operations"]}, {"O001", "O002", "O003"})
            self.assertEqual(len(final["proposal_resolutions"]), 2)

    def test_board_pagination_is_stable_and_reports_totals(self) -> None:
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            workflow = self.initialize(root)
            for suffix in ("003", "001", "002"):
                publish_record(root, "signal", self.signal(workflow, f"S{suffix}"))
                publish_record(
                    root,
                    "proposal",
                    self.proposal(
                        workflow,
                        f"P{suffix}",
                        f"O1{suffix}",
                        signal_id=f"S{suffix}",
                    ),
                )

            first = board_snapshot(root, limit=2)
            second = board_snapshot(root, limit=2, offset=2)
            self.assertEqual(first["total_signals"], 3)
            self.assertEqual(first["total_proposals"], 3)
            self.assertEqual(first["next_offset"], 2)
            self.assertEqual([item["id"] for item in first["signals"]], ["S001", "S002"])
            self.assertEqual([item["id"] for item in first["proposals"]], ["P001", "P002"])
            self.assertIsNone(second["next_offset"])
            self.assertEqual([item["id"] for item in second["signals"]], ["S003"])
            self.assertEqual([item["id"] for item in second["proposals"]], ["P003"])

    def test_checkpoint_handoff_reexports_discovery_state_byte_identically(self) -> None:
        with tempfile.TemporaryDirectory() as first_temp, tempfile.TemporaryDirectory() as second_temp:
            first = Path(first_temp)
            second = Path(second_temp)
            workflow = self.initialize(first)
            self.publish_signal_and_proposal(first, workflow)
            resolve_proposal(
                first,
                proposal_id="P001",
                decision="defer",
                reason="Preserve a portable decision.",
                expected_revision=1,
            )
            run_script("export_checkpoint.py", first)
            exported = (first / ".collective" / "checkpoint.json").read_bytes()

            (second / ".collective").mkdir()
            for name in ("workflow.json", "checkpoint.json", "evidence-index.jsonl"):
                shutil.copy2(first / ".collective" / name, second / ".collective" / name)
            run_script("init_workspace.py", second, "--goal", "ignored")
            run_script("export_checkpoint.py", second)
            self.assertEqual(exported, (second / ".collective" / "checkpoint.json").read_bytes())
            restored_workflow = json.loads((second / ".collective" / "workflow.json").read_text())
            snapshot = board_snapshot(second)
            self.assertEqual([item["id"] for item in snapshot["signals"]], ["S001"])
            self.assertEqual([item["id"] for item in snapshot["proposals"]], ["P001"])
            self.assertEqual(snapshot["proposals"][0]["status"], "defer")
            self.assertEqual(restored_workflow["proposal_resolutions"][0]["decision"], "defer")

    def test_malformed_checkpoint_discovery_refs_are_rejected_before_restore(self) -> None:
        with tempfile.TemporaryDirectory() as first_temp, tempfile.TemporaryDirectory() as second_temp:
            first = Path(first_temp)
            second = Path(second_temp)
            workflow = self.initialize(first)
            self.seed_runtime(first, workflow)
            publish_record(first, "signal", self.signal(workflow, kind="observation", evidence_ids=["E001"]))
            run_script("export_checkpoint.py", first)
            checkpoint_path = first / ".collective" / "checkpoint.json"
            checkpoint = json.loads(checkpoint_path.read_text())
            checkpoint["signals"][0]["evidence_ids"] = ["E404"]
            payload = {key: value for key, value in checkpoint.items() if key != "checkpoint_sha256"}
            checkpoint["checkpoint_sha256"] = sha256_value(payload)
            checkpoint_path.write_text(json.dumps(checkpoint), encoding="utf-8")

            (second / ".collective").mkdir()
            for name in ("workflow.json", "checkpoint.json", "evidence-index.jsonl"):
                shutil.copy2(first / ".collective" / name, second / ".collective" / name)
            result = run_script("init_workspace.py", second, "--goal", "ignored", check=False)
            self.assertNotEqual(result.returncode, 0)
            self.assertIn("unknown evidence", result.stderr.lower())
            database = second / ".collective" / "runtime" / "state.sqlite3"
            with sqlite3.connect(database) as connection:
                self.assertEqual(connection.execute("SELECT count(*) FROM journal").fetchone()[0], 0)
                self.assertEqual(connection.execute("SELECT count(*) FROM evidence").fetchone()[0], 0)

    def test_legacy_state_without_discovery_fields_remains_unchanged(self) -> None:
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            self.initialize(root)
            workflow_path = root / ".collective" / "workflow.json"
            workflow = json.loads(workflow_path.read_text())
            workflow.pop("discovery_policy")
            workflow.pop("proposal_resolutions", None)
            workflow_path.write_text(json.dumps(workflow), encoding="utf-8")
            run_script("export_checkpoint.py", root)
            checkpoint = json.loads((root / ".collective" / "checkpoint.json").read_text())
            self.assertNotIn("signals", checkpoint)
            self.assertNotIn("proposals", checkpoint)
            after = json.loads(workflow_path.read_text())
            self.assertNotIn("discovery_policy", after)
            self.assertNotIn("proposal_resolutions", after)
            run_script("validate_workspace.py", root)

    def test_compiled_contract_shares_no_signals_by_default_and_only_selected_context(self) -> None:
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            workflow = self.initialize(root)
            publish_record(root, "signal", self.signal(workflow, "S001"))
            publish_record(root, "signal", self.signal(workflow, "S002"))

            default_contract = parse_contract(run_script("compile_operation.py", root, "--id", "O001").stdout)
            selected_contract = parse_contract(
                run_script(
                    "compile_operation.py",
                    root,
                    "--id",
                    "O001",
                    "--signal-id",
                    "S002",
                ).stdout
            )
            self.assertEqual(default_contract["baseline_sha256"], sha256_value(workflow["baseline"]))
            self.assertEqual(default_contract["baseline"], workflow["baseline"])
            self.assertEqual(default_contract["execution_workspace"]["root"], str(root.resolve()))
            self.assertEqual(default_contract["execution_workspace"]["temporary_artifacts"], ".collective/artifacts/temporary/")
            self.assertEqual(default_contract["execution_workspace"]["accepted_artifacts"], ".collective/artifacts/accepted/")
            self.assertEqual(default_contract["shared_signals"], [])
            self.assertEqual(default_contract["context_exposure"]["signal_ids"], [])
            self.assertEqual([item["id"] for item in selected_contract["shared_signals"]], ["S002"])
            self.assertEqual(selected_contract["context_exposure"]["signal_ids"], ["S002"])

            unknown = run_script(
                "compile_operation.py",
                root,
                "--id",
                "O001",
                "--signal-id",
                "S404",
                check=False,
            )
            self.assertNotEqual(unknown.returncode, 0)
            self.assertIn("unknown signal id", unknown.stdout.lower())

    def test_failed_atomic_write_leaves_proposal_pending_and_can_retry(self) -> None:
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            workflow = self.initialize(root)
            publish_record(root, "signal", self.signal(workflow))
            publish_record(root, "proposal", self.proposal(workflow))
            path = root / ".collective" / "workflow.json"
            before = path.read_bytes()
            request = dict(proposal_id="P001", decision="accept", reason="Required check", expected_revision=1)
            with patch("discovery.write_json_atomic", side_effect=OSError("simulated write failure")):
                with self.assertRaises(OSError):
                    resolve_proposal(root, **request)
            self.assertEqual(path.read_bytes(), before)
            self.assertEqual(board_snapshot(root)["proposals"][0]["status"], "pending")
            self.assertTrue(resolve_proposal(root, **request)["created"])


if __name__ == "__main__":
    unittest.main()
