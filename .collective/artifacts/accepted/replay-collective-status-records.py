#!/usr/bin/env python3
"""Stage the bounded C068/C071 recovery; never publish into the source root.

Requires an explicitly hash-pinned, frozen source snapshot and the supplied
collective-orchestrator scripts. Uses only standard-library code and public
runtime APIs. Checkpoints are written only by the official exporter, or copied
byte-for-byte for the official import/export round trip. No direct SQL is used.
"""

from __future__ import annotations

import argparse
import copy
import hashlib
import json
import shutil
import subprocess
import sys
import tempfile
import time
from pathlib import Path


TARGET_CLAIMS = {"C068", "C071"}
PORTABLE_FILES = ("workflow.json", "checkpoint.json", "evidence-index.jsonl")


def require(condition: bool, message: str) -> None:
    if not condition:
        raise ValueError(message)


def file_hash(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def source_hashes(root: Path) -> dict[str, str]:
    paths = [root / ".collective" / name for name in PORTABLE_FILES]
    runtime = root / ".collective" / "runtime"
    if runtime.exists():
        require(not runtime.is_symlink(), "Source runtime must not be a symlink")
        paths.extend(sorted(runtime.rglob("*")))
    result = {}
    for path in paths:
        require(not path.is_symlink(), f"Source symlink is not supported: {path}")
        if path.is_dir():
            continue
        require(path.is_file(), f"Source must be a regular file: {path}")
        result[str(path.relative_to(root))] = file_hash(path)
    return result


def replay_order(workflow: dict, source: dict) -> list[tuple[dict, list[dict]]]:
    """Preflight all state transitions; reject ambiguous instance ordering."""
    specs = {record["id"]: record for record in workflow["operations"]}
    groups = {operation_id: [] for operation_id in specs}
    for instance in source["instances"]:
        groups[instance["operation_id"]].append(instance)
    pending = {}
    for state in source["operation_state"]:
        operation_id = state["operation_id"]
        instances = groups[operation_id]
        if state["status"] == "PENDING":
            require(not instances and state["last_instance_id"] is None
                    and state["result_ref"] is None,
                    f"Unreplayable pending state: {operation_id}")
            continue
        require(1 <= len(instances) <= 2,
                f"Unsupported/ambiguous instance count for {operation_id}")
        last = [item for item in instances if item["id"] == state["last_instance_id"]]
        require(len(last) == 1, f"Missing last instance for {operation_id}")
        prior = [item for item in instances if item["id"] != state["last_instance_id"]]
        for instance in prior:
            require(instance["status"] == "INTERRUPTED"
                    and instance["result_ref"] is None,
                    f"Prior instance cannot be replayed: {instance['id']}")
        final = last[0]
        require(final["status"] == state["status"]
                and final["result_ref"] == state["result_ref"],
                f"Operation/last-instance mismatch: {operation_id}")
        for instance in instances:
            require(instance["status"] in {"DONE", "BLOCKED", "STOPPED", "REJECTED", "INTERRUPTED"},
                    f"Unreplayable instance status: {instance['id']}")
            if instance["status"] == "INTERRUPTED":
                require(instance["result_ref"] is None,
                        f"Interrupted result cannot be reproduced: {instance['id']}")
        pending[operation_id] = (state, prior + last)
    order = []
    done = set()
    while pending:
        ready = sorted(operation_id for operation_id in pending
                       if all(dependency in done
                              for dependency in specs[operation_id]["dependencies"]))
        require(bool(ready), f"Historical dependencies cannot be replayed: {sorted(pending)}")
        for operation_id in ready:
            state, instances = pending.pop(operation_id)
            order.append((state, instances))
            if state["status"] == "DONE":
                done.add(operation_id)
    return order


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--source-root", required=True)
    parser.add_argument("--skill-dir", required=True)
    parser.add_argument("--expect-workflow-file-sha256", required=True)
    parser.add_argument("--expect-checkpoint-file-sha256", required=True)
    args = parser.parse_args()
    source_root = Path(args.source_root).resolve(strict=True)
    scripts = Path(args.skill_dir).resolve(strict=True) / "scripts"
    sys.dont_write_bytecode = True
    sys.path.insert(0, str(scripts))
    from common import load_workflow, sha256_value
    from runtime_store import (claim_operation, connect_runtime, finish_operation,
                               record_runtime, release_expired_leases,
                               sync_operations, validate_checkpoint)

    original_hashes = source_hashes(source_root)
    require(original_hashes[".collective/workflow.json"] == args.expect_workflow_file_sha256,
            "Frozen workflow file hash mismatch")
    require(original_hashes[".collective/checkpoint.json"] == args.expect_checkpoint_file_sha256,
            "Frozen checkpoint file hash mismatch")
    workflow = load_workflow(source_root)
    source = json.loads((source_root / ".collective/checkpoint.json").read_bytes())
    validate_checkpoint(source, workflow)
    require(workflow["workflow_revision"] == 56, "This bounded recovery requires revision 56")
    invalid = [claim for claim in source["claims"] if claim["status"] == "CONTRADICTED"]
    require({claim["id"] for claim in invalid} == TARGET_CLAIMS and len(invalid) == 2,
            "Expected exactly the two known invalid claims")
    require(all(claim["status"] in {"UNVERIFIED", "SUPPORTED", "VERIFIED", "REJECTED", "CONTRADICTED"}
                for claim in source["claims"]), "Unexpected additional invalid claim status")
    states = {record["operation_id"]: record for record in source["operation_state"]}
    require(states["O084"]["status"] == "INTERRUPTED"
            and states["O084"]["last_instance_id"] == "I084"
            and states["O085"]["status"] == "PENDING",
            "Expected frozen O084/I084 and pending O085")
    order = replay_order(workflow, source)
    diagnosis = {
        "id": "D084-status-enum-recovery",
        "blocker_id": "invalid-claim-status-C068-C071",
        "decision": "continue",
        "producer_operation_id": "O084",
        "producer_instance_id": "I084",
        "source_checkpoint_file_sha256": original_hashes[".collective/checkpoint.json"],
        "source_checkpoint_sha256": source["checkpoint_sha256"],
        "source_workflow_file_sha256": original_hashes[".collective/workflow.json"],
        "original_invalid_claims": copy.deepcopy(invalid),
        "corrections": [{"claim_id": claim_id, "field": "status",
                         "from": "CONTRADICTED", "to": "REJECTED"}
                        for claim_id in sorted(TARGET_CLAIMS)],
        "rationale": "The supplied claim schema represents contradicted claims as REJECTED. "
                     "Correct only the unsupported enum; retain both full original invalid records "
                     "here and preserve their scientific refutation, notes, evidence and verification links. "
                     "The insert-only public API requires isolated replay, followed by official export, "
                     "exact portable-payload comparison and empty-root import/export validation.",
        "volatile_state_limit": "Original timestamps, leases, heartbeats and events are not portable "
                                "and are not reconstructed; retain the original runtime unchanged in backup.",
    }
    require(all(item.get("id") != diagnosis["id"] for item in source["diagnoses"]),
            "Recovery diagnosis already exists")
    expected = copy.deepcopy(source)
    for claim in expected["claims"]:
        if claim["id"] in TARGET_CLAIMS:
            claim["status"] = "REJECTED"
    expected["diagnoses"].append(diagnosis)
    expected["checkpoint_sha256"] = sha256_value(
        {key: value for key, value in expected.items() if key != "checkpoint_sha256"})

    # Every writable root below is freshly allocated; there is no publish option.
    staging = Path(tempfile.mkdtemp(prefix="collective-status-replay-" )).resolve()
    roundtrip = Path(tempfile.mkdtemp(prefix="collective-status-roundtrip-")).resolve()
    for root in (staging, roundtrip):
        require(root != source_root and source_root not in root.parents,
                "Temporary roots must be outside the source workspace")
        (root / ".collective").mkdir()
        shutil.copyfile(source_root / ".collective/workflow.json", root / ".collective/workflow.json")
    print(json.dumps({"staging_root": str(staging), "roundtrip_root": str(roundtrip)}), flush=True)
    commands = []
    expirations = []

    def official(script_name: str, root: Path) -> None:
        command = [sys.executable, "-B", str(scripts / script_name), "--root", str(root)]
        result = subprocess.run(command, text=True, capture_output=True, check=False)
        commands.append({"argv": command, "returncode": result.returncode,
                         "stdout": result.stdout, "stderr": result.stderr})
        require(result.returncode == 0, f"Official command failed: {command}\n{result.stdout}{result.stderr}")
        require("WARNING:" not in result.stdout, f"Official command reported warning: {result.stdout}")

    try:
        connection = connect_runtime(staging)
        try:
            sync_operations(connection, workflow)
            for state, instances in order:
                for instance in instances:
                    interrupted = instance["status"] == "INTERRUPTED"
                    claim_operation(connection, workflow, operation_id=state["operation_id"],
                                    instance_id=instance["id"], holder="isolated-status-replay",
                                    lease_seconds=1 if interrupted else 60,
                                    agent_profile=instance["agent_profile"])
                    if interrupted:
                        # Genuine elapsed wall time, not a supplied/mocked expiry clock.
                        start = time.monotonic()
                        time.sleep(1.05)
                        released = release_expired_leases(connection)
                        require(released == [state["operation_id"]],
                                f"Unexpected real lease-release result: {released}")
                        expirations.append({"operation_id": state["operation_id"],
                                            "instance_id": instance["id"],
                                            "elapsed_seconds": time.monotonic() - start,
                                            "released": released})
                    else:
                        finish_operation(connection, operation_id=state["operation_id"],
                                         instance_id=instance["id"], status=instance["status"],
                                         result_ref=instance["result_ref"])
            for kind, key in (("evidence", "evidence"), ("claim", "claims"),
                              ("attempt", "attempts"), ("diagnosis", "diagnoses"),
                              ("goal_change", "goal_changes")):
                for record in source[key]:
                    value = copy.deepcopy(record)
                    if kind == "claim" and value["id"] in TARGET_CLAIMS:
                        value["status"] = "REJECTED"
                    record_runtime(connection, kind, value)
            record_runtime(connection, "diagnosis", diagnosis)
        finally:
            connection.close()
        official("export_checkpoint.py", staging)
        staged_checkpoint = staging / ".collective/checkpoint.json"
        actual = json.loads(staged_checkpoint.read_bytes())
        require(actual == expected, "Export differs beyond the two enums, diagnosis and derived checksum")
        require((staging / ".collective/evidence-index.jsonl").read_bytes()
                == (source_root / ".collective/evidence-index.jsonl").read_bytes(),
                "Portable evidence index changed")
        official("validate_workspace.py", staging)
        shutil.copyfile(staged_checkpoint, roundtrip / ".collective/checkpoint.json")
        require(staged_checkpoint.read_bytes() == (roundtrip / ".collective/checkpoint.json").read_bytes(),
                "Checkpoint byte copy failed")
        official("import_checkpoint.py", roundtrip)
        official("export_checkpoint.py", roundtrip)
        official("validate_workspace.py", roundtrip)
        for name in PORTABLE_FILES:
            require((staging / ".collective" / name).read_bytes()
                    == (roundtrip / ".collective" / name).read_bytes(),
                    f"Round-trip byte mismatch: {name}")
        require(json.loads((roundtrip / ".collective/checkpoint.json").read_bytes()) == actual,
                "Round-trip payload mismatch")
    finally:
        require(source_hashes(source_root) == original_hashes,
                "SOURCE CHANGED: stop publication and preserve both temporary roots")

    report = {
        "result": "PASS: staged only; source portable files and runtime files byte-unchanged",
        "source_root": str(source_root), "staging_root": str(staging), "roundtrip_root": str(roundtrip),
        "source_hashes_before_and_after": original_hashes,
        "source_checkpoint_sha256": source["checkpoint_sha256"],
        "staged_checkpoint_file_sha256": file_hash(staged_checkpoint),
        "staged_checkpoint_sha256": actual["checkpoint_sha256"],
        "helper_file_sha256": file_hash(Path(__file__).resolve()),
        "official_script_hashes": {path.name: file_hash(path) for path in sorted(scripts.glob("*.py"))},
        "verification": {"exact_adjusted_payload_equality": True,
                         "only_changes": ["claims[C068].status", "claims[C071].status",
                                          "diagnoses[append D084-status-enum-recovery]", "checkpoint_sha256"],
                         "source_evidence_index_byte_equality": True,
                         "roundtrip_all_portable_files_byte_equality": True,
                         "roundtrip_payload_equality": True,
                         "staged_and_roundtrip_official_validation": "PASS without warnings"},
        "portable_record_counts": {key: len(value) for key, value in actual.items() if isinstance(value, list)},
        "replayed_operation_order": [state["operation_id"] for state, _ in order],
        "replayed_instance_order": [instance["id"] for _, instances in order for instance in instances],
        "real_lease_expirations": expirations,
        "executed_official_commands": commands,
        "invocation": [sys.executable, "-B", str(Path(__file__).resolve()), *sys.argv[1:]],
        "volatile_state_limit": diagnosis["volatile_state_limit"],
        "remaining_actions": "Root must preserve the original runtime and portable snapshot recoverably, "
                             "verify source and staged hashes immediately before publication, publish only "
                             "the validated cache within its authorized boundary, officially export/validate, "
                             "then claim O084 as a new I084R and close it with recovery evidence. "
                             "This helper does not publish, resume live work, commit or remove any files.",
    }
    report_path = staging / "recovery-staging-report.json"
    report_path.write_text(json.dumps(report, ensure_ascii=False, sort_keys=True, indent=2) + "\n",
                           encoding="utf-8")
    print(json.dumps({"report": str(report_path), "report_sha256": file_hash(report_path),
                      "staged_checkpoint_file_sha256": report["staged_checkpoint_file_sha256"],
                      "staged_checkpoint_sha256": actual["checkpoint_sha256"],
                      "source_unchanged": True, "result": "PASS"}, sort_keys=True), flush=True)


if __name__ == "__main__":
    try:
        main()
    except (ValueError, OSError, KeyError) as error:
        raise SystemExit(str(error)) from error
