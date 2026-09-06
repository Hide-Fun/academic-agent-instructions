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
                               digest, prepare_candidates, resolve_manifest)


def settled_comparison(members, targets):
    return {"same_problem": "same", "remedies": "compatible",
            "problem_reason": "Each finding identifies the unspecified measured contribution.",
            "remedy_reason": "State the observed response without changing claim strength or the paragraph's scope.",
            "finding_relations": [{"member": member, "reason": "This quotation locates the same vague contribution; the suggested direction is compatible."}
                                  for member in members],
            "edit_targets": targets, "edit_instruction": "Replace vague importance with the measured result."}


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
            resolve_manifest({"schema_version": 1, "operations": {"review_manuscript": {"count": 2}}})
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

    def ambiguous(self):
        groups = self.bundle((0, 1))
        groups[0]["ambiguity"] = "It is unclear whether naming the result or rewriting both sentences is justified."
        self.reports[0]["findings"][0]["proposed_change"] = "Name the measured result."
        self.reports[1]["findings"][0].update(target=self.text, proposed_change="Rewrite both sentences.")
        prepared = prepare_candidates(self.round, self.text, self.evidence, self.reports, groups)
        return groups, prepared

    def compared(self):
        groups = self.bundle((0, 1))
        self.reports[0]["findings"][0]["proposed_change"] = "Name the observed response."
        self.reports[1]["findings"][0].update(
            target=self.text, criterion="pacing", proposed_change="Replace the vague importance statement with the measured finding.")
        groups[0]["problem"] = "The measured contribution is unspecified."
        groups[0]["comparison"] = settled_comparison(groups[0]["members"], ["The result is important."])
        return groups

    def test_semantic_comparison_settles_paraphrases_without_user_consent_or_extra_votes(self):
        groups = self.compared()
        originals = copy.deepcopy(self.reports)
        prepared = prepare_candidates(self.round, self.text, self.evidence, self.reports, groups)
        self.assertEqual(prepared["needs_user_decision"], [])
        self.assertEqual(prepared["needs_matching_assessment"], [])
        issue = prepared["issues"][0]
        self.assertEqual(len(issue["comparison_signals"]), 3)
        self.assertEqual([f["finding"] for f in issue["original_findings"]],
                         [r["findings"][0] for r in originals[:2]])
        self.assertEqual(self.reports, originals)
        self.assertNotIn("user_policy", issue)
        self.assertEqual(issue["matching_policy"]["edit_targets"], ["The result is important."])
        decision = self.decide(groups)
        self.assertEqual((decision["issues"][0]["support"], decision["issues"][0]["threshold"]), (2, 2))
        self.assertEqual(apply_patches(self.text, decision, [{"issue_id": "I1", "old": "The result is important.",
                                                           "new": "The response increased."}]),
                         "The response increased. A second sentence.")

    def test_unassessed_text_differences_need_matching_not_an_interview(self):
        groups = self.compared()
        del groups[0]["comparison"]
        prepared = prepare_candidates(self.round, self.text, self.evidence, self.reports, groups)
        self.assertEqual(prepared["needs_matching_assessment"], ["I1"])
        self.assertEqual(prepared["needs_user_decision"], [])
        self.assertEqual(prepared["issues"][0]["edit_targets"], [])
        self.assertEqual(completion(prepared, 1, 3, False), "MATCHING_INCOMPLETE")
        with self.assertRaisesRegex(ValueError, "semantic matching"):
            self.decide(groups)
        # An actual, bound user response from an older frozen interview still works.
        self.assertEqual(self.decide(groups, resolution=self.confirmation(prepared, groups))["accepted"], ["I1"])

    def test_substantive_conflict_uncertainty_and_mixed_kinds_still_need_user(self):
        groups = self.compared()
        variants = []
        for field, value in [("same_problem", "different"), ("same_problem", "uncertain"),
                             ("remedies", "conflicting"), ("remedies", "uncertain")]:
            variant = copy.deepcopy(groups)
            variant[0]["comparison"][field] = value
            variants.append(variant)
        variant = copy.deepcopy(groups)
        variant[0]["ambiguity"] = "The remedies differ in causal strength and population scope."
        variants.append(variant)
        for variant in variants:
            with self.subTest(variant=variant):
                prepared = prepare_candidates(self.round, self.text, self.evidence, self.reports, variant)
                self.assertEqual(prepared["needs_user_decision"], ["I1"])
                self.assertEqual(prepared["issues"][0]["edit_targets"], [])
                with self.assertRaises(ValueError):
                    self.decide(variant)
        self.reports[1]["findings"][0]["kind"] = "fact"
        prepared = prepare_candidates(self.round, self.text, self.evidence, self.reports, groups)
        self.assertEqual(prepared["needs_user_decision"], ["I1"])

    def test_comparison_requires_every_original_and_bounded_edit_policy(self):
        groups = self.compared()
        variants = []
        for field, value in [("problem_reason", ""), ("remedy_reason", ""), ("same_problem", True),
                             ("finding_relations", []), ("edit_targets", [self.text, "The result is important."]),
                             ("edit_instruction", "")]:
            variant = copy.deepcopy(groups)
            variant[0]["comparison"][field] = value
            variants.append(variant)
        for variant in variants:
            with self.subTest(variant=variant), self.assertRaises(ValueError):
                self.decide(variant)
        self.reports[1]["findings"][0]["target"] = "The result is important."
        groups[0]["comparison"]["edit_targets"] = ["A second sentence."]
        with self.assertRaisesRegex(ValueError, "outside the original"):
            self.decide(groups)

    def test_comparison_does_not_promote_style_support_or_verify_facts(self):
        groups = self.compared()
        self.reports[3]["findings"] = self.reports[1]["findings"]
        self.reports[1]["findings"] = []
        groups[0]["members"][1] = ["S1", "F1"]
        groups[0]["comparison"] = settled_comparison(groups[0]["members"], ["The result is important."])
        decision = self.decide(groups)
        self.assertEqual(decision["accepted"], [])
        self.assertEqual(decision["issues"][0]["support"], 1)
        for report in self.reports:
            for finding in report["findings"]:
                finding["kind"] = "fact"
        with self.assertRaisesRegex(ValueError, "source verification"):
            self.decide(groups)

    def confirmation(self, prepared, groups):
        return {"input_hash": "frozen", "request_hash": prepared["request_hash"],
                "confirmation": {"confirmed": True, "source_ref": "test-user-message-1",
                                 "user_response": "Same issue; change these two sentences to specify the result."},
                "resolutions": [{"issue_id": "I1", "action": "merge", "reason": "One unspecified contribution",
                    "groups": [{"issue_id": "I1", "members": groups[0]["members"],
                                "problem": "Contribution is not stated", "edit_instruction": "Specify the result without generic emphasis.",
                                "edit_targets": ["The result is important.", "A second sentence."]}]}]}

    def test_distinct_quotes_and_remedies_are_preserved_pending_confirmation(self):
        groups, prepared = self.ambiguous()
        self.assertEqual(prepared["needs_user_decision"], ["I1"])
        self.assertEqual(completion(prepared, 1, 3, False), "WAITING_FOR_USER")
        originals = prepared["issues"][0]["original_findings"]
        self.assertEqual([f["finding"] for f in originals], [r["findings"][0] for r in self.reports[:2]])
        self.assertEqual(prepared["issues"][0]["edit_targets"], [])
        with self.assertRaises(ValueError):
            self.decide(groups)
        with self.assertRaises(ValueError):
            apply_patches(self.text, prepared, [])
        # Equal quotations do not erase conflicting remedies.
        self.reports[1]["findings"][0]["target"] = self.reports[0]["findings"][0]["target"]
        pending = prepare_candidates(self.round, self.text, self.evidence, self.reports, groups)
        self.assertEqual(pending["needs_user_decision"], ["I1"])

    def test_confirmed_scope_and_multiple_patches_do_not_choose_first_remedy(self):
        groups, prepared = self.ambiguous()
        decision = self.decide(groups, resolution=self.confirmation(prepared, groups))
        issue = decision["issues"][0]
        self.assertEqual((issue["support"], issue["threshold"]), (2, 2))
        patches = [{"issue_id": "I1", "old": "The result is important.", "new": "The response increased."},
                   {"issue_id": "I1", "old": "A second sentence.", "new": "The effect was consistent."}]
        self.assertEqual(apply_patches(self.text, decision, patches), "The response increased. The effect was consistent.")
        for bad in (patches[:1], patches + patches[:1], [{"issue_id": "I1", "old": self.text, "new": "Rewrite"}]):
            with self.assertRaises(ValueError):
                apply_patches(self.text, decision, bad)
        history = [{"issue_id": "I1", "patches": [{"before": "The effect was consistent.", "after": "A second sentence."}]}]
        with self.assertRaises(ValueError):
            apply_patches(self.text, decision, patches, history)

    def test_user_split_cannot_inherit_the_parent_majority(self):
        groups, prepared = self.ambiguous()
        resolution = self.confirmation(prepared, groups)
        answer = resolution["resolutions"][0]
        child = answer["groups"][0]
        answer.update(action="split", groups=[{**child, "issue_id": "I1a", "members": [groups[0]["members"][0]]},
                                              {**child, "issue_id": "I1b", "members": [groups[0]["members"][1]]}])
        decision = self.decide(groups, resolution=resolution)
        self.assertEqual(decision["accepted"], [])
        self.assertEqual([i["support"] for i in decision["issues"]], [1, 1])
        answer["groups"][1]["members"] = answer["groups"][0]["members"]
        with self.assertRaises(ValueError):
            self.decide(groups, resolution=resolution)

    def test_user_confirmation_does_not_verify_facts_or_add_votes(self):
        groups, prepared = self.ambiguous()
        # Two findings from one main reviewer plus style still produce one main vote.
        second = self.reports[1]["findings"].pop()
        second["id"] = "F2"
        self.reports[0]["findings"].append(second)
        groups[0]["members"][1] = ["R1", "F2"]
        self.reports[3]["findings"] = [copy.deepcopy(second)]
        groups[0]["members"].append(["S1", "F2"])
        prepared = prepare_candidates(self.round, self.text, self.evidence, self.reports, groups)
        decision = self.decide(groups, resolution=self.confirmation(prepared, groups))
        self.assertEqual(decision["issues"][0]["support"], 1)
        self.assertEqual(decision["accepted"], [])
        for report in self.reports:
            for f in report["findings"]:
                f["kind"] = "fact"
        prepared = prepare_candidates(self.round, self.text, self.evidence, self.reports, groups)
        with self.assertRaisesRegex(ValueError, "source verification"):
            self.decide(groups, resolution=self.confirmation(prepared, groups))
        self.round["slots"]["verify_sources"] = ["V1"]
        facts = [{"operation_id": "V1", "input_hash": "frozen", "status": "complete",
                  "decisions": {"I1": {"outcome": "unresolved", "reason": "Source unavailable"}}}]
        self.assertEqual(self.decide(groups, resolution=self.confirmation(prepared, groups), facts=facts)["unresolved"], ["I1"])

    def test_confirmation_requires_bound_request_explicit_answer_and_valid_scope(self):
        groups, prepared = self.ambiguous()
        valid = self.confirmation(prepared, groups)
        bad = []
        item = copy.deepcopy(valid); item["confirmation"]["confirmed"] = False; bad.append(item)
        item = copy.deepcopy(valid); item["confirmation"]["user_response"] = ""; bad.append(item)
        item = copy.deepcopy(valid); item["request_hash"] = "stale"; bad.append(item)
        item = copy.deepcopy(valid); item["resolutions"] = []; bad.append(item)
        item = copy.deepcopy(valid); item["resolutions"][0]["groups"][0]["edit_targets"] = ["not present"]; bad.append(item)
        item = copy.deepcopy(valid); item["resolutions"][0]["groups"][0]["edit_targets"] = [self.text, "A second sentence."]; bad.append(item)
        for value in bad:
            with self.subTest(value=value), self.assertRaises(ValueError):
                self.decide(groups, resolution=value)

    def test_confirmed_history_does_not_repeat_questions_for_quote_order_or_new_remedy(self):
        groups, prepared = self.ambiguous()
        decision = self.decide(groups, resolution=self.confirmation(prepared, groups))
        groups[0]["members"].reverse()
        self.reports[0]["findings"][0]["proposed_change"] = "Another remedy is not new evidence."
        self.text += " Unrelated text."
        current = prepare_candidates(self.round, self.text, self.evidence, self.reports, groups, decision["issues"])
        self.assertEqual(current["needs_user_decision"], [])
        self.assertEqual(current["issues"][0]["status"], "HISTORY_BLOCKED")
        self.assertEqual(current["issues"][0]["prior_user_policy"], decision["issues"][0]["user_policy"])
        repeated = prepare_candidates(self.round, self.text, self.evidence, self.reports, groups, current["issues"])
        self.assertEqual(repeated["issues"][0]["prior_user_policy"], decision["issues"][0]["user_policy"])
        self.evidence["E1"]["sha256"] = "changed"
        self.assertEqual(prepare_candidates(self.round, self.text, self.evidence, self.reports, groups, decision["issues"])["needs_user_decision"], ["I1"])

    def test_explicit_semantic_ambiguity_and_user_deferral_do_not_claim_convergence(self):
        groups = self.bundle((0, 1))
        groups[0]["ambiguity"] = "The same quotation may identify two different problems."
        prepared = prepare_candidates(self.round, self.text, self.evidence, self.reports, groups)
        resolution = self.confirmation(prepared, groups)
        resolution["resolutions"] = [{"issue_id": "I1", "action": "defer", "reason": "Author will revisit the argument."}]
        decision = self.decide(groups, resolution=resolution)
        self.assertEqual(decision["issues"][0]["status"], "USER_DEFERRED")
        self.assertEqual(completion(decision, 1, 3, False), "STALLED")
        # Completing a different accepted edit must not discard the deferred issue.
        decision["accepted"] = ["I2"]
        decision["issues"].append({"issue_id": "I2", "status": "ACCEPTED"})
        with self.assertRaises(ValueError):
            completion(decision, 1, 3, False)
        self.assertEqual(completion(decision, 1, 3, True), "STALLED")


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

    def test_survey_count_and_contract_follow_frozen_manifest(self):
        self.manifest.write_text(json.dumps({"schema_version": 1, "operations": {
            "survey_literature": {"count": 4}}}))
        self.freeze("--preparation")
        # Later edits to the source manifest must not change this round's contract.
        self.manifest.write_text(json.dumps({"schema_version": 1, "operations": {
            "survey_literature": {"count": 1}}}))
        operations = self.cli("plan", "--run-id", "paper", "--phase", "preparation")["operations"]
        surveys = [op for op in operations if op["manuscript"]["kind"] == "survey_literature"]
        self.assertEqual(len(surveys), 4)
        self.assertEqual(len({op["id"] for op in surveys}), 4)
        for op in surveys:
            contract = self.cli("contract", "--operation", op["id"])
            self.assertEqual(contract["manuscript"]["settings"]["count"], 4)
            self.assertTrue(contract["fresh_context"])
            self.assertIn("frozen manifest's configured number", contract["writing_policy"])
            self.assertNotIn("Run three independent literature surveys", contract["writing_policy"])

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


    def pending_fixture(self, matching_incomplete=False):
        self.manuscript.write_text("The result is important. A second sentence.")
        frozen = self.freeze()
        ops = self.cli("plan", "--run-id", "paper", "--phase", "review")["operations"]
        self.finish(ops)
        bundle = self.reports(ops, frozen["input_hash"], support=True)
        bundle["reports"][1]["findings"][0]["target"] = self.manuscript.read_text() if matching_incomplete else "A second sentence."
        if not matching_incomplete:
            bundle["groups"][0]["ambiguity"] = "It is unclear whether the separate sentences identify the same problem."
        path = self.put("bundle.json", bundle)
        pending = self.cli("prepare-decision", "--run-id", "paper", "--bundle", path)
        resolution = {"input_hash": frozen["input_hash"], "request_hash": pending["request_hash"],
                      "confirmation": {"confirmed": True, "user_response": "Treat as one issue and revise both sentences.",
                                       "source_ref": "synthetic-user-message-1"},
                      "resolutions": [{"issue_id": "I1", "action": "merge", "reason": "Same missing contribution",
                        "groups": [{"issue_id": "I1", "members": bundle["groups"][0]["members"], "problem": "Missing contribution",
                                    "edit_targets": ["The result is important.", "A second sentence."],
                                    "edit_instruction": "Specify the measured result and its consistency."}]}]}
        return frozen, path, pending, resolution

    def test_missing_comparison_resumes_without_rewriting_originals_or_restarting_reviews(self):
        frozen, path, pending, resolution = self.pending_fixture(matching_incomplete=True)
        rd = self.project / frozen["round"]
        self.assertEqual(pending["status"], "MATCHING_INCOMPLETE")
        self.assertEqual(pending["needs_user_decision"], [])
        self.assertFalse((rd / "clarification.json").exists())
        original_bytes = (rd / "matching-pending.json").read_bytes()
        self.assertEqual(self.cli("close", "--run-id", "paper")["status"], "MATCHING_INCOMPLETE")
        for phase in ("edit", "additional", "facts"):
            self.cli("plan", "--run-id", "paper", "--phase", phase, ok=False)
        self.cli("confirm", "--run-id", "paper", "--resolution", self.put("answer.json", resolution), ok=False)
        bundle = json.loads(path.read_text())
        altered = copy.deepcopy(bundle)
        altered["reports"][0]["findings"][0]["problem"] = "A different problem"
        self.cli("prepare-decision", "--run-id", "paper", "--bundle", self.put("altered.json", altered), ok=False)
        group = bundle["groups"][0]
        # The common problem must already be part of the frozen group; the comparison alone is appended.
        group["comparison"] = settled_comparison(group["members"], ["The result is important."])
        group["problem"] = "Unspecified contribution"
        self.cli("prepare-decision", "--run-id", "paper", "--bundle", self.put("altered-group.json", bundle), ok=False)
        del group["problem"]
        # This legacy minimal group has no explicit common problem; use its preserved first finding.
        path = self.put("compared.json", bundle)
        ready = self.cli("prepare-decision", "--run-id", "paper", "--bundle", path)
        self.assertEqual(ready["status"], "READY_FOR_DECISION")
        self.assertEqual((rd / "matching-pending.json").read_bytes(), original_bytes)
        self.assertFalse((rd / "user-confirmation.json").exists())
        record = json.loads((rd / "round.json").read_text())
        self.assertEqual(len(record["slots"]["review_manuscript"]), 3)
        self.assertEqual(record["edit_attempts"], [])
        decision = self.cli("decide", "--run-id", "paper", "--bundle", path)
        self.assertEqual(decision["accepted"], ["I1"])
        self.assertNotIn("user_policy", decision["issues"][0])
        self.assertEqual(decision["issues"][0]["matching_policy"]["edit_targets"], ["The result is important."])
        (rd / "matching-pending.json").write_text("{}")
        error = self.cli("close", "--run-id", "paper", ok=False)
        self.assertIn("Frozen matching-pending.json changed", error)

    def test_completed_comparison_with_conflicting_remedies_still_waits_for_user(self):
        frozen, path, pending, _ = self.pending_fixture(matching_incomplete=True)
        bundle = json.loads(path.read_text())
        group = bundle["groups"][0]
        group["comparison"] = settled_comparison(group["members"], ["The result is important."])
        group["comparison"]["remedies"] = "conflicting"
        group["comparison"]["remedy_reason"] = "The suggested causal claim exceeds the observed association."
        waiting = self.cli("prepare-decision", "--run-id", "paper", "--bundle", self.put("conflicting.json", bundle))
        self.assertEqual(waiting["status"], "WAITING_FOR_USER")
        self.assertEqual(waiting["needs_user_decision"], ["I1"])
        self.assertEqual(waiting["needs_matching_assessment"], [])
        self.assertEqual(self.cli("close", "--run-id", "paper")["status"], "WAITING_FOR_USER")
        self.assertFalse((self.project / frozen["round"] / "user-confirmation.json").exists())

    def test_legacy_frozen_interview_keeps_its_confirmation_path(self):
        frozen, path, pending, resolution = self.pending_fixture(matching_incomplete=True)
        rd = self.project / frozen["round"]
        original = json.loads(path.read_text())
        record = json.loads((rd / "round.json").read_text())
        del record["matching_pending_hash"]
        (rd / "matching-pending.json").unlink()
        legacy = copy.deepcopy(pending)
        legacy.pop("needs_matching_assessment")
        legacy["needs_user_decision"] = ["I1"]
        legacy["status"] = "WAITING_FOR_USER"
        legacy["issues"][0]["status"] = "NEEDS_USER_DECISION"
        for name, value, key in [("assessment-base.json", original, "assessment_base_hash"),
                                 ("clarification.json", legacy, "clarification_hash")]:
            (rd / name).write_text(json.dumps(value))
            record[key] = digest(value)
        record["adjudication_status"] = "WAITING_FOR_USER"
        (rd / "round.json").write_text(json.dumps(record))
        self.assertEqual(self.cli("prepare-decision", "--run-id", "paper", "--bundle", path)["status"], "WAITING_FOR_USER")
        self.cli("confirm", "--run-id", "paper", "--resolution", self.put("answer.json", resolution))
        self.assertEqual(self.cli("decide", "--run-id", "paper", "--bundle", path)["accepted"], ["I1"])

    def test_pending_grilling_can_resume_same_round_after_portable_restore(self):
        frozen, bundle, pending, resolution = self.pending_fixture()
        rd = self.project / frozen["round"]
        self.assertEqual(pending["status"], "WAITING_FOR_USER")
        self.assertFalse((rd / "decision.json").exists())
        original_bytes = (rd / "assessment-base.json").read_bytes()
        self.assertEqual(self.cli("decide", "--run-id", "paper", "--bundle", bundle)["status"], "WAITING_FOR_USER")
        self.assertEqual(self.cli("close", "--run-id", "paper")["status"], "WAITING_FOR_USER")
        for phase in ("edit", "additional", "facts"):
            self.cli("plan", "--run-id", "paper", "--phase", phase, ok=False)
        self.freeze_expect_failure()
        answer = self.put("answer.json", resolution)
        restored = self.base / "resumed"
        shutil.copytree(self.project, restored, ignore=shutil.ignore_patterns("runtime"))
        self.project = restored
        result = subprocess.run([sys.executable, "-B", str(self.core / "scripts/init_workspace.py"),
                                 "--root", str(restored), "--goal", "Restore pending interview"], capture_output=True, text=True)
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        confirmed = self.cli("confirm", "--run-id", "paper", "--resolution", answer)
        self.assertEqual(confirmed["status"], "READY_FOR_DECISION")
        self.cli("confirm", "--run-id", "paper", "--resolution", answer, ok=False)
        decision = self.cli("decide", "--run-id", "paper", "--bundle", bundle)
        self.assertEqual(decision["accepted"], ["I1"])
        self.assertEqual((restored / frozen["round"] / "assessment-base.json").read_bytes(), original_bytes)
        edit = self.cli("plan", "--run-id", "paper", "--phase", "edit")["operations"]
        contract = self.cli("contract", "--operation", edit[0]["id"])
        self.assertEqual(len(contract["decision"]["issues"][0]["edit_targets"]), 2)
        self.finish(edit)
        patches = self.put("patches.json", [{"issue_id": "I1", "old": "The result is important.", "new": "The response increased."},
                                            {"issue_id": "I1", "old": "A second sentence.", "new": "The effect was consistent."}])
        applied = self.cli("apply", "--run-id", "paper", "--patches", patches)
        verify = self.cli("plan", "--run-id", "paper", "--phase", "verify")["operations"]
        self.finish(verify)
        report = self.put("verification.json", {"operation_id": verify[0]["id"], "input_hash": frozen["input_hash"],
            "artifact_sha256": applied["sha256"], "status": "complete", "accepted_issues_resolved": True, "no_new_errors": True})
        self.assertEqual(self.cli("close", "--run-id", "paper", "--verification", report)["status"], "CONTINUE")
        state = json.loads((restored / frozen["round"]).parent.joinpath("state.json").read_text())
        self.assertEqual(len(state["rounds"]), 1)
        self.assertEqual(len(state["history"][0]["patches"]), 2)

    def test_unconfirmed_stale_or_changed_originals_cannot_resume(self):
        frozen, bundle, pending, resolution = self.pending_fixture()
        resolution["confirmation"]["confirmed"] = False
        self.cli("confirm", "--run-id", "paper", "--resolution", self.put("answer.json", resolution), ok=False)
        self.assertFalse((self.project / frozen["round"] / "user-confirmation.json").exists())
        resolution["confirmation"]["confirmed"] = True
        resolution["request_hash"] = "wrong"
        self.cli("confirm", "--run-id", "paper", "--resolution", self.put("answer.json", resolution), ok=False)
        altered = json.loads(bundle.read_text())
        altered["reports"][0]["findings"][0]["problem"] = "Silently replaced problem"
        self.cli("decide", "--run-id", "paper", "--bundle", self.put("changed.json", altered), ok=False)
        resolution["request_hash"] = pending["request_hash"]
        self.cli("confirm", "--run-id", "paper", "--resolution", self.put("answer.json", resolution))
        self.cli("decide", "--run-id", "paper", "--bundle", bundle)
        edit = self.cli("plan", "--run-id", "paper", "--phase", "edit")["operations"]
        (self.project / frozen["round"] / "user-confirmation.json").write_text("{}")
        self.cli("contract", "--operation", edit[0]["id"], ok=False)
        self.cli("apply", "--run-id", "paper", "--patches", self.put("patches.json", []), ok=False)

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
