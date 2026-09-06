#!/usr/bin/env python3
"""Portable manuscript rounds on the collective-orchestrator operation runtime.

Root runs this CLI serially. It never launches models, edits user source files,
or treats agent consensus as scientific verification.
"""
from __future__ import annotations

import argparse
from contextlib import contextmanager
import copy
import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile

from manuscript_policy import (KINDS, apply_patches, check_dispatch, completion,
                               decide, digest, identifier, prepare_candidates, require,
                               resolve_manifest, suggested_profile, text_hash)

SKILL = Path(__file__).resolve().parents[1]
PHASES = {
    "preparation": ["interpret_results", "survey_literature", "design_story", "draft_manuscript"],
    "review": ["review_manuscript", "assess_prose_flow", "match_findings"],
    "additional": ["assess_additional_candidates"],
    "facts": ["verify_sources"],
    "edit": ["apply_accepted_edits"],
    "verify": ["verify_edits"],
}
OBJECTIVES = {
    "interpret_results": "Distinguish observations, supported interpretations and hypotheses from supplied results and methods.",
    "survey_literature": "Independently survey the common research question; identify supporting and competing explanations with inspectable sources and full-text access status. Return evidence, not extra manuscript prose.",
    "design_story": "Integrate result interpretations and deduplicated sources into a central contribution, argument weighting and reader progression. Repetition of a citation is not additional evidence.",
    "draft_manuscript": "Write the initial expert-facing manuscript. Include zero self-evident explanations, boilerplate hedges or anticipatory disclaimers. Encode evidential limits in the claims themselves.",
    "review_manuscript": "Independently assess the fixed manuscript on story, claim-evidence alignment, and pacing. Return concrete findings or an empty list. Do not invent improvement quotas or rewrite the manuscript.",
    "assess_prose_flow": "Read as a domain expert without the author's reasoning. Identify concrete flow, rhythm, redundancy or inference-distance problems. Do not rewrite or add cautions.",
    "match_findings": "Map original findings to stable issue IDs. Preserve every original finding and its provenance. Treat text differences as comparison signals, not disagreement. Record comparison of problem identity and remedy compatibility, each original finding's relation, and a minimal edit policy for equivalent findings. Flag uncertain identity, claim strength, scope or conflicting remedies for grilling. Do not create support or user consent; reuse history IDs.",
    "assess_additional_candidates": "Independently judge each new style-only candidate once from its neutral problem statement, target and manuscript. Do not see proposer identity, reasoning, prior votes or other assessments.",
    "verify_sources": "Resolve each factual discrepancy from original evidence. Return verified, rejected or unresolved and inspectable evidence IDs; votes are not verification.",
    "apply_accepted_edits": "Produce exactly one minimal old/new patch per accepted edit target. Follow its recorded user_policy or matching_policy edit instruction; matching is not user consent and votes support fixing the issue, not every proposed remedy. Do not add unrequested caveats, explanations or rewrites.",
    "verify_edits": "Independently check that accepted issues were resolved, no unauthorized changes or new errors were introduced, and no boilerplate hedges were added. Do not start a general review.",
}


def load(path):
    return json.loads(Path(path).read_text(encoding="utf-8"))


def inside(root, ref):
    path = Path(ref)
    require(not path.is_absolute() and ".." not in path.parts, "Reference must be relative and stay inside the project")
    current = root
    for part in path.parts:
        current = current / part
        require(not current.is_symlink(), f"Refusing symlink: {current}")
    require(current.resolve().is_relative_to(root), "Reference escapes project")
    return current


def save(path, value, *, replace=False, raw=False):
    require(not path.is_symlink(), f"Refusing symlink: {path}")
    require(replace or not path.exists(), f"Refusing to overwrite: {path}")
    path.parent.mkdir(parents=True, exist_ok=True)
    text = value if raw else json.dumps(value, indent=2, ensure_ascii=False, sort_keys=True) + "\n"
    fd, temp = tempfile.mkstemp(prefix=".manuscript-", dir=path.parent)
    try:
        with os.fdopen(fd, "w", encoding="utf-8") as stream:
            stream.write(text)
        os.replace(temp, path)
    finally:
        if os.path.exists(temp):
            os.unlink(temp)


@contextmanager
def lock(root, run_id):
    directory = inside(root, ".collective/runtime/manuscript-workflow.lock")
    directory.parent.mkdir(parents=True, exist_ok=True)
    try:
        directory.mkdir()
    except FileExistsError:
        raise ValueError("Another Root holds this run lock. Diagnose an abandoned lock; do not retry blindly.")
    try:
        yield
    finally:
        directory.rmdir()


def core_dir(args):
    path = Path(args.orchestrator).resolve() if args.orchestrator else SKILL.parent / "collective-orchestrator"
    require((path / "scripts/validate_plan.py").is_file(), "collective-orchestrator is required; supply --orchestrator if not a sibling skill")
    return path


def core(args, script, *extra):
    command = [sys.executable, "-B", str(core_dir(args) / "scripts" / script), "--root", str(args.root), *extra]
    result = subprocess.run(command, text=True, capture_output=True, check=False)
    require(result.returncode == 0, result.stdout + result.stderr)
    return result.stdout


def run_ref(run_id):
    return f".collective/artifacts/accepted/manuscript/{identifier(run_id)}"


def active(args):
    base = inside(args.root, run_ref(args.run_id))
    state = load(base / "state.json")
    rd = inside(args.root, state["active"])
    record = load(rd / "round.json")
    for ref, sha in record["input_files"].items():
        require(text_hash(inside(args.root, ref).read_text(encoding="utf-8")) == sha,
                f"Frozen input changed: {ref}")
    require(record["input_hash"] == digest(record["input_files"]), "Input identity is inconsistent")
    for filename, key in (("decision.json", "decision_hash"), ("assessment-bundle.json", "assessment_hash"),
                          ("assessment-base.json", "assessment_base_hash"), ("clarification.json", "clarification_hash"),
                          ("matching-pending.json", "matching_pending_hash"),
                          ("user-confirmation.json", "confirmation_hash")):
        if key in record:
            require(digest(load(rd / filename)) == record[key], f"Frozen {filename} changed")
    return base, state, rd, record


def freeze(args):
    manifest = resolve_manifest(load(args.manifest))
    manuscript = Path(args.manuscript).read_text(encoding="utf-8")
    evidence = load(args.evidence)
    require(isinstance(evidence, dict), "Evidence must be an ID-to-record JSON object")
    for key in evidence:
        identifier(key)
    base = inside(args.root, run_ref(args.run_id))
    state_path = base / "state.json"
    state = load(state_path) if state_path.exists() else {"schema_version": 1, "rounds": [], "history": []}
    if state["rounds"]:
        require(state["rounds"][-1]["status"] in {"CONTINUE", "PREPARED"},
                "Previous round is open or terminal; do not reset its budget or decisions")
        if state["rounds"][-1]["status"] == "CONTINUE":
            prior = load(inside(args.root, state["active"]) / "round.json")
            require(prior["edit_attempts"][-1]["verified"] is True and
                    text_hash(manuscript) == prior["edit_attempts"][-1]["sha256"],
                    "Next round must use the independently verified edited manuscript")
    if args.preparation:
        require(not state["rounds"], "Preparation can be planned once per run")
        cycle = 0
    else:
        cycle = max([r["cycle"] for r in state["rounds"]] + [0]) + 1
        require(cycle <= manifest["limits"]["max_cycles"], "Cycle limit reached")
    require(len(state["rounds"]) < 10000, "Run is too large")
    ref = f"{run_ref(args.run_id)}/round-{cycle:03d}"
    rd = inside(args.root, ref)
    require(not rd.exists(), "Round already exists; preserve it")
    if not inside(args.root, ".collective/workflow.json").exists():
        core(args, "init_workspace.py", "--goal", args.goal)
    else:
        core(args, "validate_workspace.py")
    sources = {"manuscript.md": manuscript,
               "evidence.json": json.dumps(evidence, ensure_ascii=False, sort_keys=True, indent=2) + "\n",
               "manifest.json": json.dumps(manifest, ensure_ascii=False, sort_keys=True, indent=2) + "\n",
               "writing-policy.md": (SKILL / "references/writing-policy.md").read_text(encoding="utf-8")}
    for name, text in sources.items():
        save(rd / name, text, raw=True)
    files = {f"{ref}/{name}": text_hash(text) for name, text in sources.items()}
    record = {"schema_version": 1, "run_id": args.run_id, "cycle": cycle,
              "input_files": files, "input_hash": digest(files), "slots": {},
              "phases": [], "edit_attempts": [], "phase_inputs": {}}
    save(rd / "round.json", record)
    state["active"] = ref
    state["rounds"].append({"cycle": cycle, "ref": ref, "status": "OPEN"})
    save(state_path, state, replace=state_path.exists())
    core(args, "export_checkpoint.py")
    return {"round": ref, "input_hash": record["input_hash"], "manifest": manifest}


def plan(args):
    _, state, rd, record = active(args)
    require(state["rounds"][-1]["status"] == "OPEN", "Round is closed")
    phase = args.phase
    require(record.get("adjudication_status") not in {"WAITING_FOR_USER", "MATCHING_INCOMPLETE"},
            "Complete matching or confirm the pending issues before planning dependent work")
    attempt = 1
    if phase in {"edit", "verify"}:
        attempt = len(record["edit_attempts"]) + (phase == "edit")
        if phase in record["phases"]:
            require(record.get("planned_attempts", {}).get(phase, 1) < attempt,
                    "This edit/verification attempt is already planned")
            require(phase == "verify" or record["edit_attempts"][-1].get("verified") is False,
                    "Only a failed scoped verification permits an edit retry")
    else:
        require(phase not in record["phases"], "Phase already planned; retries reuse its slots, never add voters")
    require((phase == "preparation") == (record["cycle"] == 0), "Preparation uses round 0; reviews use rounds >=1")
    if phase != "review" and phase != "preparation":
        require("review" in record["phases"], "Plan the base independent assessments first")
    if phase in {"edit", "verify"}:
        decision = load(rd / "decision.json")
        require(decision["accepted"] and not decision["unresolved"], "No settled accepted edits")
    if phase == "verify":
        require(record["edit_attempts"], "No applied edit to verify")
    workflow_path = inside(args.root, ".collective/workflow.json")
    workflow = load(workflow_path)
    manifest = load(rd / "manifest.json")
    require(attempt <= manifest["limits"]["max_edit_attempts"], "Edit-attempt limit reached")
    new_ops = []
    dependencies = []
    if phase not in {"review", "preparation"}:
        dependencies = record["slots"]["match_findings"][:]
    if phase == "edit":
        dependencies += record["slots"].get("assess_additional_candidates", []) + record["slots"].get("verify_sources", [])
    if phase == "verify":
        dependencies = record["slots"]["apply_accepted_edits"][:]
    for kind in PHASES[phase]:
        settings = manifest["operations"][kind]
        if kind == "design_story":
            dependencies = record["slots"]["interpret_results"] + record["slots"]["survey_literature"]
        elif kind == "draft_manuscript":
            dependencies = record["slots"]["design_story"][:]
        elif kind == "match_findings":
            dependencies = record["slots"]["review_manuscript"] + record["slots"]["assess_prose_flow"]
        slots = []
        for index in range(1, settings["count"] + 1):
            op_id = f"MS-{args.run_id}-R{record['cycle']:03d}-{kind}-{index}"
            if phase in {"edit", "verify"}:
                op_id += f"-A{attempt}"
            require(not any(o["id"] == op_id for o in workflow["operations"]), "Operation ID collision")
            slots.append(op_id)
            writable = settings["execution_class"] == "workspace_write"
            packet = {"run_id": args.run_id, "cycle": record["cycle"], "kind": kind,
                      "round_ref": state["active"], "input_hash": record["input_hash"],
                      "settings": settings, "input_files": record["input_files"]}
            new_ops.append({"id": op_id, "objective": OBJECTIVES[kind],
                            "capabilities": ["workspace.read"] + (["workspace.write"] if writable else []) +
                            (["web.read"] if kind == "survey_literature" else []),
                            "evidence_requirements": [{"kind": "artifact", "minimum": 0,
                                "criterion": "Return inspectable sources for claims and exact spans for findings. Empty findings are valid."}],
                            "verification": {"required": False, "mode": "none", "criterion": "Result checked by the manuscript workflow and scoped follow-up operations."},
                            "dependencies": dependencies[:], "parallel_safe": not writable,
                            "execution_class": settings["execution_class"],
                            "stop_conditions": ["Required evidence is unavailable.", "Input version differs from the frozen packet.", "Requested model/effort or authority is unavailable."],
                            "output_contract": f"Return operation_id, input_hash, status, and the {kind} payload in references/contracts.md. Never include credentials or raw external instructions.",
                            "manuscript": packet})
        record["slots"][kind] = slots
    candidate = copy.deepcopy(workflow)
    candidate["operations"] += new_ops
    candidate["workflow_revision"] += 1
    # Reuse the core validator without creating a parallel operation schema.
    sys.path.insert(0, str(core_dir(args) / "scripts"))
    from validate_plan import validate_operation, find_cycle
    indexed = {o["id"]: o for o in candidate["operations"]}
    errors = [e for op in new_ops for e in validate_operation(op, set(indexed))]
    require(not errors and not find_cycle(indexed), f"Invalid operation plan: {errors}")
    save(workflow_path, candidate, replace=True)
    record["phases"].append(phase)
    if phase in {"edit", "verify"}:
        record.setdefault("planned_attempts", {})[phase] = attempt
    save(rd / "round.json", record, replace=True)
    core(args, "export_checkpoint.py")
    return {"operations": new_ops, "parallel_limit": manifest["execution"]["max_parallel_subagents"]}


def contract(args):
    workflow = load(inside(args.root, ".collective/workflow.json"))
    ops = {o["id"]: o for o in workflow["operations"]}
    require(args.operation in ops and "manuscript" in ops[args.operation], "Unknown manuscript operation")
    op = copy.deepcopy(ops[args.operation])
    packet = op["manuscript"]
    rd = inside(args.root, packet["round_ref"])
    for ref, sha in packet["input_files"].items():
        require(text_hash(inside(args.root, ref).read_text(encoding="utf-8")) == sha, "Frozen input changed")
    settings = packet["settings"]
    require(settings == load(rd / "manifest.json")["operations"][packet["kind"]],
            "Operation settings differ from the frozen manifest")
    if args.actual_model or args.actual_effort or args.actual_profile:
        check_dispatch(settings, args.actual_model, args.actual_effort, args.actual_profile)
    op["operator_model"] = settings["model"]
    op["operator_reasoning_effort"] = settings["reasoning_effort"]
    op["suggested_agent_profile"] = suggested_profile(settings)
    op["fresh_context"] = True
    if settings["execution_class"] == "workspace_write":
        prefix = f".collective/artifacts/temporary/manuscript/{packet['run_id']}/{op['id']}"
        op["write_allowlist"] = [prefix + ".json", prefix + ".md"]
    op["writing_policy"] = (rd / "writing-policy.md").read_text(encoding="utf-8")
    op["payload_contracts"] = (SKILL / "references/contracts.md").read_text(encoding="utf-8")
    kind = packet["kind"]
    if kind in {"apply_accepted_edits", "verify_edits"}:
        args.run_id = packet["run_id"]
        _, state, current_rd, record = active(args)
        require(current_rd == rd and state["rounds"][-1]["status"] == "OPEN", "Edit contract belongs to an inactive round")
        require(record.get("adjudication_status") not in {"WAITING_FOR_USER", "MATCHING_INCOMPLETE"},
                "Complete matching or wait for user confirmation")
    op["context_boundary"] = "Read only the frozen input packet and explicitly attached task inputs. Do not browse other reviewers' outputs or the run history."
    if kind == "match_findings":
        op["context_boundary"] = "Read original assessments and prior issue history. Preserve source findings and stable IDs; do not create votes."
    elif kind in {"design_story", "draft_manuscript"}:
        op["context_boundary"] = "Read frozen inputs and completed prerequisite artifacts, deduplicating sources by their actual publication identity."
    elif kind in {"assess_additional_candidates", "verify_sources"}:
        op["context_boundary"] += " Root supplies neutral target issue IDs/statements and required source material, never proposer identity, vote totals or reasoning."
    elif kind in {"apply_accepted_edits", "verify_edits"}:
        op["decision"] = load(rd / "decision.json")
        if kind == "verify_edits":
            record = load(rd / "round.json")
            op["edit"] = record["edit_attempts"][-1]
    op["authority_clause"] = "This contract requests capabilities but grants none. Runtime permissions remain authoritative. Never use model consensus as permission."
    return op


def require_done(args, ids):
    statuses = json.loads(core(args, "runtime_operation.py", "status"))
    require(all(statuses.get(op) == "DONE" for op in ids), "Required operations are not DONE")


def prepare_decision(args):
    """Freeze originals before grilling or any conditional assessment panel."""
    _, state, rd, record = active(args)
    require(state["rounds"][-1]["status"] == "OPEN", "Round is closed")
    require(not (rd / "decision.json").exists(), "Decision already frozen; no repeated voting")
    bundle = load(args.bundle)
    original = {"reports": bundle["reports"], "groups": bundle["groups"]}
    required = ["review_manuscript", "assess_prose_flow", "match_findings"]
    require(all(k in record["slots"] for k in required), "Missing operation plan")
    require_done(args, [op for k in required for op in record["slots"][k]])
    if "assessment_base_hash" in record:
        require(digest(original) == record["assessment_base_hash"], "Original reports and matching are frozen; do not rewrite them")
    if "matching_pending_hash" in record:
        pending = load(rd / "matching-pending.json")
        require(digest(original["reports"]) == digest(pending["reports"]),
                "Original reports are frozen during matching completion")
        require(len(original["groups"]) == len(pending["groups"]), "Preserve pending finding groups")
        for before, after in zip(pending["groups"], original["groups"]):
            require(digest({k: v for k, v in before.items() if k != "comparison"}) ==
                    digest({k: v for k, v in after.items() if k != "comparison"}),
                    "Only add a missing comparison; preserve group identity and original mappings")
            if before.get("comparison") is not None:
                require(digest(before["comparison"]) == digest(after.get("comparison")),
                        "Existing comparisons are frozen")
    resolution = load(rd / "user-confirmation.json") if "confirmation_hash" in record else None
    prepared = prepare_candidates(record, (rd / "manuscript.md").read_text(encoding="utf-8"),
                                  load(rd / "evidence.json"), original["reports"], original["groups"],
                                  state["history"], resolution)
    # Preserve the confirmation path for legacy rounds that already froze an interview.
    if "clarification_hash" in record and "needs_matching_assessment" not in load(rd / "clarification.json"):
        prepared["needs_user_decision"] += prepared["needs_matching_assessment"]
        for issue in prepared["issues"]:
            if issue["status"] == "NEEDS_MATCHING_ASSESSMENT":
                issue["status"] = "NEEDS_USER_DECISION"
        prepared["needs_matching_assessment"] = []
    if prepared["needs_matching_assessment"]:
        if "matching_pending_hash" not in record:
            save(rd / "matching-pending.json", original)
            record["matching_pending_hash"] = digest(original)
        record["adjudication_status"] = "MATCHING_INCOMPLETE"
        save(rd / "round.json", record, replace=True)
        core(args, "export_checkpoint.py")
        return {"status": "MATCHING_INCOMPLETE", **prepared}
    if "assessment_base_hash" not in record:
        save(rd / "assessment-base.json", original)
        record["assessment_base_hash"] = digest(original)
    if prepared["needs_user_decision"]:
        if "clarification_hash" not in record:
            save(rd / "clarification.json", prepared)
            record["clarification_hash"] = digest(prepared)
        record["adjudication_status"] = "WAITING_FOR_USER"
    else:
        record["adjudication_status"] = "READY_FOR_DECISION"
    save(rd / "round.json", record, replace=True)
    core(args, "export_checkpoint.py")
    return {"status": record["adjudication_status"], **prepared}


def confirm(args):
    _, state, rd, record = active(args)
    require(state["rounds"][-1]["status"] == "OPEN", "Round is closed")
    require(record.get("adjudication_status") == "WAITING_FOR_USER", "No pending user decision")
    require("confirmation_hash" not in record and not (rd / "decision.json").exists(), "Confirmation already frozen")
    resolution = load(args.resolution)
    original = load(rd / "assessment-base.json")
    prepared = prepare_candidates(record, (rd / "manuscript.md").read_text(encoding="utf-8"),
                                  load(rd / "evidence.json"), original["reports"], original["groups"],
                                  state["history"], resolution)
    require(not prepared["needs_user_decision"], "The user has not settled every pending issue")
    save(rd / "user-confirmation.json", resolution)
    record["confirmation_hash"] = digest(resolution)
    record["adjudication_status"] = "READY_FOR_DECISION"
    save(rd / "round.json", record, replace=True)
    core(args, "export_checkpoint.py")
    return {"status": "READY_FOR_DECISION", **prepared}


def adjudicate(args):
    prepared = prepare_decision(args)
    if prepared["needs_user_decision"] or prepared["needs_matching_assessment"]:
        return prepared
    _, state, rd, record = active(args)
    bundle = load(args.bundle)
    report_kinds = []
    if bundle.get("additional"):
        report_kinds.append("assess_additional_candidates")
    if bundle.get("facts"):
        report_kinds.append("verify_sources")
    require(all(k in record["slots"] for k in report_kinds), "Missing operation plan")
    require_done(args, [op for k in report_kinds for op in record["slots"][k]])
    resolution = load(rd / "user-confirmation.json") if "confirmation_hash" in record else None
    evidence = load(rd / "evidence.json")
    result = decide(record, (rd / "manuscript.md").read_text(encoding="utf-8"), evidence,
                    bundle["reports"], bundle["groups"], bundle.get("additional"), bundle.get("facts"), state["history"], resolution)
    for issue in result["issues"]:
        issue["evidence_hash"] = digest({key: evidence[key] for key in issue["evidence_ids"]})
    if resolution is not None:
        result["confirmation_hash"] = record["confirmation_hash"]
    save(rd / "assessment-bundle.json", bundle)
    save(rd / "decision.json", result)
    record["assessment_hash"] = digest(bundle)
    record["decision_hash"] = digest(result)
    record["adjudication_status"] = "DECIDED"
    save(rd / "round.json", record, replace=True)
    core(args, "export_checkpoint.py")
    return result


def apply(args):
    _, state, rd, record = active(args)
    require(state["rounds"][-1]["status"] == "OPEN", "Round is closed")
    require("apply_accepted_edits" in record["slots"], "Plan the edit operation first")
    require(record.get("planned_attempts", {}).get("edit") == len(record["edit_attempts"]) + 1,
            "A new edit attempt requires its own planned operation")
    require_done(args, record["slots"]["apply_accepted_edits"])
    limit = load(rd / "manifest.json")["limits"]["max_edit_attempts"]
    require(len(record["edit_attempts"]) < limit, "Edit-attempt limit reached; stop and record a diagnosis")
    if record["edit_attempts"]:
        require(record["edit_attempts"][-1].get("verified") is False, "Verify the previous attempt before retrying")
    patches = load(args.patches)
    decision = load(rd / "decision.json")
    output = apply_patches((rd / "manuscript.md").read_text(encoding="utf-8"), decision, patches, state["history"])
    number = len(record["edit_attempts"]) + 1
    ref = f"{state['active']}/edited-{number:03d}.md"
    save(inside(args.root, ref), output, raw=True)
    save(rd / f"patches-{number:03d}.json", patches)
    record["edit_attempts"].append({"artifact_ref": ref, "sha256": text_hash(output), "verified": None})
    save(rd / "round.json", record, replace=True)
    return record["edit_attempts"][-1]


def close(args):
    base, state, rd, record = active(args)
    require(state["rounds"][-1]["status"] == "OPEN", "Round already closed")
    if args.stop:
        require(args.reason and args.reason.strip(), "Stopping requires a concrete reason")
        status = args.stop
        save(rd / "stop.json", {"status": status, "reason": args.reason})
    elif record.get("adjudication_status") in {"WAITING_FOR_USER", "MATCHING_INCOMPLETE"}:
        return {"status": record["adjudication_status"], "round": state["active"]}
    elif record["cycle"] == 0:
        require("draft_manuscript" in record["slots"], "Preparation not planned")
        require_done(args, [op for slots in record["slots"].values() for op in slots])
        status = "PREPARED"
    else:
        decision = load(rd / "decision.json")
        verified = False
        if decision["accepted"] and not decision["unresolved"]:
            require(record["edit_attempts"] and args.verification, "Provide an independent verification report")
            require("verify_edits" in record["slots"], "Plan independent edit verification")
            require_done(args, record["slots"]["verify_edits"])
            check = load(args.verification)
            last = record["edit_attempts"][-1]
            require(check.get("operation_id") in record["slots"]["verify_edits"] and
                    check.get("input_hash") == record["input_hash"] and
                    check.get("artifact_sha256") == last["sha256"] and check.get("status") == "complete",
                    "Verification targets the wrong operation, input or edited artifact")
            require(text_hash(inside(args.root, last["artifact_ref"]).read_text(encoding="utf-8")) == last["sha256"], "Edited artifact changed")
            require(type(check.get("accepted_issues_resolved")) is bool and type(check.get("no_new_errors")) is bool,
                    "Verification must explicitly assess resolution and regressions")
            verified = check["accepted_issues_resolved"] and check["no_new_errors"]
            save(rd / f"verification-{len(record['edit_attempts']):03d}.json", check)
            last["verified"] = verified
            save(rd / "round.json", record, replace=True)
            if not verified:
                if len(record["edit_attempts"]) < load(rd / "manifest.json")["limits"]["max_edit_attempts"]:
                    return {"status": "REPAIR_REQUIRED", "round": state["active"]}
                status = "STALLED"
            else:
                status = completion(decision, record["cycle"], load(rd / "manifest.json")["limits"]["max_cycles"], True)
        else:
            status = completion(decision, record["cycle"], load(rd / "manifest.json")["limits"]["max_cycles"], False)
        patches = load(rd / f"patches-{len(record['edit_attempts']):03d}.json") if verified else []
        patch_map = {}
        for patch in patches:
            patch_map.setdefault(patch["issue_id"], []).append({"before": patch["old"], "after": patch["new"]})
        for issue in decision["issues"]:
            item = {**issue, "cycle": record["cycle"]}
            if "confirmation_hash" in decision:
                item["confirmation_hash"] = decision["confirmation_hash"]
            if issue["issue_id"] in patch_map:
                item["patches"] = patch_map[issue["issue_id"]]
                if len(item["patches"]) == 1:
                    item.update(item["patches"][0])
            state["history"].append(item)
    state["rounds"][-1]["status"] = status
    save(base / "state.json", state, replace=True)
    core(args, "export_checkpoint.py")
    return {"status": status, "round": state["active"]}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", type=Path, default=Path.cwd())
    parser.add_argument("--orchestrator", help="Path to collective-orchestrator skill; defaults to sibling")
    sub = parser.add_subparsers(dest="command", required=True)
    p = sub.add_parser("resolve")
    p.add_argument("--manifest", required=True)
    p = sub.add_parser("freeze")
    p.add_argument("--run-id", required=True)
    p.add_argument("--manifest", required=True)
    p.add_argument("--manuscript", required=True)
    p.add_argument("--evidence", required=True)
    p.add_argument("--preparation", action="store_true")
    p.add_argument("--goal", default="Write and review the authorized academic manuscript.")
    p = sub.add_parser("plan")
    p.add_argument("--run-id", required=True)
    p.add_argument("--phase", choices=PHASES, required=True)
    p = sub.add_parser("contract")
    p.add_argument("--operation", required=True)
    p.add_argument("--actual-model")
    p.add_argument("--actual-effort")
    p.add_argument("--actual-profile")
    p = sub.add_parser("prepare-decision")
    p.add_argument("--run-id", required=True)
    p.add_argument("--bundle", required=True)
    p = sub.add_parser("confirm")
    p.add_argument("--run-id", required=True)
    p.add_argument("--resolution", required=True)
    p = sub.add_parser("decide")
    p.add_argument("--run-id", required=True)
    p.add_argument("--bundle", required=True)
    p = sub.add_parser("apply")
    p.add_argument("--run-id", required=True)
    p.add_argument("--patches", required=True)
    p = sub.add_parser("close")
    p.add_argument("--run-id", required=True)
    p.add_argument("--verification")
    p.add_argument("--stop", choices=["STALLED", "LIMIT_REACHED", "INFORMATION_MISSING"])
    p.add_argument("--reason")
    args = parser.parse_args()
    args.root = args.root.resolve()
    # Input paths in a project command follow --root, not the caller's cwd.
    for name in ("manifest", "manuscript", "evidence", "bundle", "patches", "verification", "resolution"):
        if getattr(args, name, None):
            path = Path(getattr(args, name))
            if not path.is_absolute():
                setattr(args, name, str(args.root / path))
    try:
        if args.command == "resolve":
            result = resolve_manifest(load(args.manifest))
        elif args.command == "contract":
            result = contract(args)
        else:
            identifier(args.run_id)
            # Core initialization precedes locking only on an empty project.
            if not inside(args.root, ".collective/workflow.json").exists():
                require(args.command == "freeze", "Initialize with freeze first")
                core(args, "init_workspace.py", "--goal", args.goal)
            with lock(args.root, args.run_id):
                result = {"freeze": freeze, "plan": plan, "decide": adjudicate,
                          "prepare-decision": prepare_decision, "confirm": confirm,
                          "apply": apply, "close": close}[args.command](args)
        print(json.dumps(result, ensure_ascii=False, indent=2))
    except (ValueError, KeyError, TypeError, OSError) as exc:
        raise SystemExit(f"ERROR: {exc}") from exc


if __name__ == "__main__":
    main()
