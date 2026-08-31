"""Synthetic policy and CLI regressions; no model calls or scientific claims."""
import copy
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import unittest

SKILL = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(SKILL / "scripts"))
from manuscript_policy import (apply_patches, check_dispatch, completion, decide,
                               digest, resolve_manifest)


class PolicyTests(unittest.TestCase):
    def setUp(self):
        self.text = "The result is important. A second sentence."
        self.evidence = {"E1": {"locator": "results.csv", "sha256": "fixture"}}
        self.round = {"input_hash": "frozen", "slots": {
            "review_manuscript": ["R1", "R2", "R3"], "assess_prose_flow": ["S1"]}}
        self.reports = [{"operation_id": op, "input_hash": "frozen", "status": "complete", "findings": []}
                        for op in ["R1", "R2", "R3", "S1"]]

    def finding(self, target="The result is important.", kind="editorial"):
        return {"id": "F1", "kind": kind, "criterion": "story", "target": target,
                "problem": "Contribution is not stated", "impact": "Reader cannot identify the finding",
                "evidence_ids": ["E1"]}

    def bundle(self, support=(0, 1), kind="editorial"):
        for index in support:
            self.reports[index]["findings"] = [self.finding(kind=kind)]
        return [{"issue_id": "I1", "members": [[self.reports[i]["operation_id"], "F1"] for i in support]}]

    def decide(self, groups, **kwargs):
        return decide(self.round, self.text, self.evidence, self.reports, groups, **kwargs)

    def test_defaults_and_explicit_override(self):
        cfg = resolve_manifest({"schema_version": 1})
        self.assertEqual(cfg["operations"]["survey_literature"]["count"], 3)
        self.assertEqual(cfg["operations"]["draft_manuscript"]["reasoning_effort"], "high")
        self.assertEqual(cfg["operations"]["apply_accepted_edits"]["reasoning_effort"], "high")
        changed = resolve_manifest({"schema_version": 1, "operations": {
            "review_manuscript": {"count": 5, "model": "gpt-5.5", "reasoning_effort": "high"}}})
        self.assertEqual(changed["operations"]["review_manuscript"]["count"], 5)
        with self.assertRaises(ValueError):
            resolve_manifest({"schema_version": 1, "operations": {"apply_accepted_edits": {"count": 2}}})
        with self.assertRaises(ValueError):
            resolve_manifest({"schema_version": 1, "max_cylces": 3})

    def test_fixed_medium_profile_cannot_run_high(self):
        cfg = resolve_manifest({"schema_version": 1})["operations"]["draft_manuscript"]
        with self.assertRaises(ValueError):
            check_dispatch(cfg, "gpt-5.6-sol", "high", "collective_workspace")
        with self.assertRaises(ValueError):
            check_dispatch(cfg, "gpt-5.6-sol", "medium", "default")
        check_dispatch(cfg, "gpt-5.6-sol", "high", "default")

    def test_majority_and_no_change(self):
        self.assertEqual(self.decide([])["accepted"], [])
        groups = self.bundle((0,))
        self.assertEqual(self.decide(groups)["accepted"], [])
        groups = self.bundle((0, 1))
        self.assertEqual(self.decide(groups)["accepted"], ["I1"])

    def test_five_voters_require_three(self):
        self.round["slots"]["review_manuscript"] += ["R4", "R5"]
        self.reports += [{"operation_id": op, "input_hash": "frozen", "status": "complete", "findings": []} for op in ["R4", "R5"]]
        self.assertEqual(self.decide(self.bundle((0, 1)))["accepted"], [])
        self.assertEqual(self.decide(self.bundle((0, 1, 4)))["accepted"], ["I1"])

    def test_missing_duplicate_failed_or_stale_assessments_rejected(self):
        original = copy.deepcopy(self.reports)
        variants = [original[:-1], original + [original[0]]]
        stale = copy.deepcopy(original)
        stale[0]["input_hash"] = "other"
        variants.append(stale)
        failed = copy.deepcopy(original)
        failed[0]["status"] = "failed"
        variants.append(failed)
        duplicate = copy.deepcopy(original)
        duplicate[1]["operation_id"] = "R1"
        variants.append(duplicate)
        for value in variants:
            with self.subTest(value=value), self.assertRaises(ValueError):
                decide(self.round, self.text, self.evidence, value, [])

    def test_matching_cannot_drop_or_invent_votes(self):
        groups = self.bundle((0, 1))
        with self.assertRaises(ValueError):
            self.decide([])
        invented = copy.deepcopy(groups)
        invented[0]["members"].append(["R3", "F1"])
        with self.assertRaises(ValueError):
            self.decide(invented)
        self.reports[1]["findings"][0]["target"] = "A second sentence."
        with self.assertRaises(ValueError):
            self.decide(groups)

    def test_style_finding_needs_its_own_complete_panel(self):
        groups = self.bundle((3,))
        with self.assertRaises(ValueError):
            self.decide(groups)
        self.round["slots"]["assess_additional_candidates"] = ["A1", "A2", "A3"]
        ballots = [{"operation_id": op, "input_hash": "frozen", "status": "complete",
                    "decisions": {"I1": {"support": i < 2, "reason": "Fixture reason"}}}
                   for i, op in enumerate(["A1", "A2", "A3"])]
        self.assertEqual(self.decide(groups, additional=ballots)["accepted"], ["I1"])
        with self.assertRaises(ValueError):
            self.decide(groups, additional=ballots[:-1])

    def test_main_minority_cannot_request_style_revote(self):
        groups = self.bundle((0, 3))
        self.assertEqual(self.decide(groups)["accepted"], [])
        with self.assertRaises(ValueError):
            self.decide(groups, additional=[{}])

    def test_single_factual_finding_is_checked_not_voted(self):
        groups = self.bundle((0,), "fact")
        with self.assertRaises(ValueError):
            self.decide(groups)
        self.round["slots"]["verify_sources"] = ["V1"]
        facts = [{"operation_id": "V1", "input_hash": "frozen", "status": "complete",
                  "decisions": {"I1": {"outcome": "verified", "reason": "Source checked", "evidence_ids": ["E1"]}}}]
        self.assertEqual(self.decide(groups, facts=facts)["accepted"], ["I1"])
        facts[0]["decisions"]["I1"]["outcome"] = "unresolved"
        decision = self.decide(groups, facts=facts)
        self.assertEqual(completion(decision, 1, 3, False), "INFORMATION_MISSING")

    def test_unchanged_issue_is_not_reopened_by_other_text(self):
        groups = self.bundle((0, 1))
        old = self.decide(groups)["issues"]
        self.text += " Unrelated new text."
        self.evidence["E2"] = {"summary": "Unrelated source"}
        current = self.decide(groups, history=old)
        self.assertEqual(current["issues"][0]["status"], "HISTORY_BLOCKED")
        self.assertEqual(completion(current, 2, 3, False), "STALLED")
        self.evidence["E1"]["sha256"] = "new-relevant-evidence"
        self.assertEqual(self.decide(groups, history=old)["accepted"], ["I1"])

    def test_only_accepted_nonoverlapping_changes(self):
        decision = self.decide(self.bundle((0, 1)))
        patches = [{"issue_id": "I1", "old": "The result is important.", "new": "The response increased."}]
        output = apply_patches(self.text, decision, patches)
        self.assertEqual(output, "The response increased. A second sentence.")
        with self.assertRaises(ValueError):
            apply_patches(self.text, decision, patches + [{"issue_id": "I2", "old": "A second sentence.", "new": "Other"}])
        with self.assertRaises(ValueError):
            apply_patches(self.text, decision, [{"issue_id": "I1", "old": self.text, "new": "Whole rewrite"}])

    def test_accepted_edit_cannot_be_reversed_without_new_evidence(self):
        decision = self.decide(self.bundle((0, 1)))
        decision["issues"][0]["evidence_hash"] = "same"
        history = [{"issue_id": "I1", "before": "Old wording.", "evidence_hash": "same"}]
        patch = [{"issue_id": "I1", "old": "The result is important.", "new": "Old wording."}]
        with self.assertRaises(ValueError):
            apply_patches(self.text, decision, patch, history)
        decision["issues"][0]["evidence_hash"] = "changed"
        self.assertTrue(apply_patches(self.text, decision, patch, history).startswith("Old wording."))

    def test_completion_distinguishes_budget_and_success(self):
        decision = self.decide(self.bundle((0, 1)))
        with self.assertRaises(ValueError):
            completion(decision, 1, 3, False)
        self.assertEqual(completion(decision, 1, 3, True), "CONTINUE")
        self.assertEqual(completion(decision, 3, 3, True), "LIMIT_REACHED")


class CliTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory(prefix="manuscript-test-")
        self.addCleanup(self.tmp.cleanup)
        self.base = Path(self.tmp.name).resolve()
        self.project = self.base / "project"
        self.project.mkdir()
        # Staged skill tests can point to the real, read-only core dependency.
        self.core = Path(os.environ.get("MANUSCRIPT_TEST_CORE", str(SKILL.parent / "collective-orchestrator")))
        if not (self.core / "scripts/init_workspace.py").exists():
            self.skipTest("collective-orchestrator dependency not found")
        self.manifest = self.put("manifest.json", {"schema_version": 1})
        self.manuscript = self.base / "paper.md"
        self.manuscript.write_text("The result is important.\n", encoding="utf-8")
        self.evidence = self.put("evidence.json", {"E1": {"locator": "fixture.csv", "sha256": "fixture"}})

    def put(self, name, value):
        path = self.base / name
        path.write_text(json.dumps(value), encoding="utf-8")
        return path

    def cli(self, *args, ok=True):
        result = subprocess.run([sys.executable, "-B", str(SKILL / "scripts/manuscript_workflow.py"),
                                 "--root", str(self.project), "--orchestrator", str(self.core), *map(str, args)],
                                capture_output=True, text=True, timeout=30)
        if ok:
            self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
            return json.loads(result.stdout)
        self.assertNotEqual(result.returncode, 0)
        return result.stderr

    def freeze(self, *args):
        return self.cli("freeze", "--run-id", "paper", "--manifest", self.manifest,
                        "--manuscript", self.manuscript, "--evidence", self.evidence, *args)

    def finish(self, operations):
        for op in operations:
            script = self.core / "scripts/runtime_operation.py"
            common = [sys.executable, "-B", str(script), "--root", str(self.project)]
            for arguments in (["claim", "--id", op["id"], "--instance-id", "I-" + op["id"], "--holder", "test"],
                              ["finish", "--id", op["id"], "--instance-id", "I-" + op["id"], "--status", "DONE"]):
                result = subprocess.run(common + arguments, capture_output=True, text=True)
                self.assertEqual(result.returncode, 0, result.stdout + result.stderr)

    def reports(self, operations, input_hash, support=False):
        reports, members = [], []
        for op in operations:
            kind = op["manuscript"]["kind"]
            if kind not in {"review_manuscript", "assess_prose_flow"}:
                continue
            finding = []
            if support and kind == "review_manuscript" and len(members) < 2:
                finding = [{"id": "F1", "kind": "editorial", "criterion": "story", "target": "The result is important.",
                            "problem": "Unspecified contribution", "impact": "Reader misses the result", "evidence_ids": ["E1"]}]
                members.append([op["id"], "F1"])
            reports.append({"operation_id": op["id"], "input_hash": input_hash, "status": "complete", "findings": finding})
        return {"reports": reports, "groups": [{"issue_id": "I1", "members": members}] if members else []}

    def test_no_change_round_and_copied_checkout_restore(self):
        frozen = self.freeze()
        operations = self.cli("plan", "--run-id", "paper", "--phase", "review")["operations"]
        self.finish(operations)
        bundle = self.put("bundle.json", self.reports(operations, frozen["input_hash"]))
        self.cli("decide", "--run-id", "paper", "--bundle", bundle)
        self.assertEqual(self.cli("close", "--run-id", "paper")["status"], "CONVERGED")
        restored = self.base / "restored"
        shutil.copytree(self.project, restored, ignore=shutil.ignore_patterns("runtime"))
        result = subprocess.run([sys.executable, "-B", str(self.core / "scripts/init_workspace.py"),
                                 "--root", str(restored), "--goal", "Restore existing state"], capture_output=True, text=True)
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        result = subprocess.run([sys.executable, "-B", str(self.core / "scripts/validate_workspace.py"),
                                 "--root", str(restored)], capture_output=True, text=True)
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        self.assertTrue((restored / frozen["round"] / "decision.json").exists())

    def test_edit_and_independent_verification_then_next_round(self):
        frozen = self.freeze()
        ops = self.cli("plan", "--run-id", "paper", "--phase", "review")["operations"]
        self.finish(ops)
        bundle = self.put("bundle.json", self.reports(ops, frozen["input_hash"], support=True))
        self.cli("decide", "--run-id", "paper", "--bundle", bundle)
        self.cli("decide", "--run-id", "paper", "--bundle", bundle, ok=False)
        edit = self.cli("plan", "--run-id", "paper", "--phase", "edit")["operations"]
        self.cli("contract", "--operation", edit[0]["id"], "--actual-model", "gpt-5.6-sol",
                 "--actual-effort", "high", "--actual-profile", "collective_workspace", ok=False)
        contract = self.cli("contract", "--operation", edit[0]["id"], "--actual-model", "gpt-5.6-sol",
                            "--actual-effort", "high", "--actual-profile", "default")
        self.assertEqual(contract["operator_reasoning_effort"], "high")
        self.finish(edit)
        patches = self.put("patches.json", [{"issue_id": "I1", "old": "The result is important.", "new": "The response increased."}])
        applied = self.cli("apply", "--run-id", "paper", "--patches", patches)
        self.cli("close", "--run-id", "paper", ok=False)
        verify = self.cli("plan", "--run-id", "paper", "--phase", "verify")["operations"]
        self.finish(verify)
        report = self.put("verification.json", {"operation_id": verify[0]["id"], "input_hash": frozen["input_hash"],
                         "artifact_sha256": applied["sha256"], "status": "complete", "accepted_issues_resolved": True, "no_new_errors": True})
        self.assertEqual(self.cli("close", "--run-id", "paper", "--verification", report)["status"], "CONTINUE")
        self.assertEqual(self.manuscript.read_text(), "The result is important.\n")
        self.manuscript = self.project / applied["artifact_ref"]
        second = self.freeze()
        self.assertNotEqual(second["input_hash"], frozen["input_hash"])
        self.assertTrue(second["round"].endswith("round-002"))

    def test_freeze_rejects_inflight_changes_and_frozen_input_mutation(self):
        frozen = self.freeze()
        self.freeze_expect_failure()
        copied = self.project / frozen["round"] / "manifest.json"
        copied.write_text("{}")
        self.cli("plan", "--run-id", "paper", "--phase", "review", ok=False)

    def test_symlink_state_directory_is_never_followed(self):
        outside = self.base / "outside"
        outside.mkdir()
        (self.project / ".collective").symlink_to(outside, target_is_directory=True)
        self.freeze_expect_failure()
        self.assertEqual(list(outside.iterdir()), [])

    def test_relative_inputs_use_project_root(self):
        for source in (self.manifest, self.manuscript, self.evidence):
            shutil.copy(source, self.project / source.name)
        result = self.cli("freeze", "--run-id", "relative", "--manifest", "manifest.json",
                          "--manuscript", "paper.md", "--evidence", "evidence.json")
        self.assertTrue(result["round"].endswith("round-001"))

    def test_preparation_can_stop_when_information_is_missing(self):
        self.freeze("--preparation")
        result = self.cli("close", "--run-id", "paper", "--stop", "INFORMATION_MISSING", "--reason", "Fixture source absent")
        self.assertEqual(result["status"], "INFORMATION_MISSING")

    def test_decision_cannot_be_changed_after_voting(self):
        frozen = self.freeze()
        operations = self.cli("plan", "--run-id", "paper", "--phase", "review")["operations"]
        self.finish(operations)
        bundle = self.put("bundle.json", self.reports(operations, frozen["input_hash"]))
        self.cli("decide", "--run-id", "paper", "--bundle", bundle)
        decision_path = self.project / frozen["round"] / "decision.json"
        decision = json.loads(decision_path.read_text())
        decision["accepted"] = ["injected"]
        decision_path.write_text(json.dumps(decision))
        self.cli("close", "--run-id", "paper", ok=False)

    def freeze_expect_failure(self):
        self.cli("freeze", "--run-id", "paper", "--manifest", self.manifest,
                 "--manuscript", self.manuscript, "--evidence", self.evidence, ok=False)

    def test_preparation_produces_three_surveys_and_high_draft(self):
        self.freeze("--preparation")
        ops = self.cli("plan", "--run-id", "paper", "--phase", "preparation")["operations"]
        surveys = [o for o in ops if o["manuscript"]["kind"] == "survey_literature"]
        self.assertEqual(len(surveys), 3)
        draft = next(o for o in ops if o["manuscript"]["kind"] == "draft_manuscript")
        self.assertEqual(draft["manuscript"]["settings"]["reasoning_effort"], "high")
        self.finish(ops)
        self.assertEqual(self.cli("close", "--run-id", "paper")["status"], "PREPARED")
        self.assertTrue(self.freeze()["round"].endswith("round-001"))


if __name__ == "__main__":
    unittest.main()
