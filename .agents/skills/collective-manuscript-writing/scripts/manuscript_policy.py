"""Domain policy for collective manuscripts; no model calls or external writes."""
from __future__ import annotations

import copy
import hashlib
import json
import re

KINDS = {
    "interpret_results": (1, "medium", False),
    "survey_literature": (3, "medium", False),
    "design_story": (1, "medium", False),
    "draft_manuscript": (1, "high", True),
    "review_manuscript": (3, "medium", False),
    "assess_prose_flow": (1, "medium", False),
    "match_findings": (1, "medium", False),
    "assess_additional_candidates": (3, "medium", False),
    "verify_sources": (1, "medium", False),
    "apply_accepted_edits": (1, "high", True),
    "verify_edits": (1, "medium", False),
}
CRITERIA = {"story", "evidence", "pacing"}
EFFORTS = {"none", "minimal", "low", "medium", "high", "xhigh", "max", "ultra"}


def require(condition, message):
    if not condition:
        raise ValueError(message)


def digest(value):
    return hashlib.sha256(json.dumps(value, sort_keys=True, ensure_ascii=False,
                                     separators=(",", ":")).encode()).hexdigest()


def text_hash(value):
    return hashlib.sha256(value.encode("utf-8")).hexdigest()


def identifier(value):
    require(isinstance(value, str) and re.fullmatch(r"[A-Za-z0-9][A-Za-z0-9_-]{0,79}", value),
            "IDs must be 1-80 ASCII letters, digits, underscores or hyphens")
    return value


def positive(value, label):
    require(type(value) is int and value > 0, f"{label} must be a positive integer")


def keys(value, allowed, label):
    require(isinstance(value, dict), f"{label} must be an object")
    require(not set(value) - set(allowed), f"Unknown {label} keys: {set(value) - set(allowed)}")


def resolve_manifest(raw):
    keys(raw, {"schema_version", "operator_defaults", "operation_defaults", "operations",
               "voting", "execution", "limits"}, "manifest")
    require(raw.get("schema_version") == 1, "manifest schema_version must be 1")
    base = {"model": "gpt-5.6-sol", "reasoning_effort": "medium"}
    keys(raw.get("operator_defaults", {}), base, "operator_defaults")
    base.update(raw.get("operator_defaults", {}))
    keys(raw.get("operation_defaults", {}), {"count"}, "operation_defaults")
    supplied = raw.get("operations", {})
    keys(supplied, KINDS, "operations")
    operations = {}
    for name, (count, effort, write) in KINDS.items():
        # Task-specific high is a deliberate default, not inherited medium.
        item = {**base, "count": raw.get("operation_defaults", {}).get("count", count)}
        if name in {"draft_manuscript", "apply_accepted_edits"}:
            item["reasoning_effort"] = effort
        keys(supplied.get(name, {}), {"model", "reasoning_effort", "count"}, name)
        item.update(supplied.get(name, {}))
        positive(item["count"], f"{name}.count")
        require(isinstance(item["model"], str) and item["model"].strip(), f"{name}: empty model")
        require(item["reasoning_effort"] in EFFORTS, f"{name}: invalid reasoning effort")
        if name not in {"survey_literature", "review_manuscript", "assess_prose_flow",
                        "assess_additional_candidates"}:
            require(item["count"] == 1, f"{name} is a single serialized transformation")
        if name in {"review_manuscript", "assess_additional_candidates"}:
            require(item["count"] >= 3, f"{name} needs at least 3 independent assessments")
        item["execution_class"] = "workspace_write" if write else "epistemic"
        operations[name] = item
    voting = {"rule": "strict_majority", "require_all_results": True}
    keys(raw.get("voting", {}), voting, "voting")
    voting.update(raw.get("voting", {}))
    require(voting == {"rule": "strict_majority", "require_all_results": True},
            "Only strict majority with all expected results is supported")
    execution = {"max_parallel_subagents": 3}
    keys(raw.get("execution", {}), execution, "execution")
    execution.update(raw.get("execution", {}))
    limits = {"max_cycles": 3, "max_edit_attempts": 2}
    keys(raw.get("limits", {}), limits, "limits")
    limits.update(raw.get("limits", {}))
    for key, value in {**execution, **limits}.items():
        positive(value, key)
    return {"schema_version": 1, "operations": operations, "voting": voting,
            "execution": execution, "limits": limits}


def suggested_profile(settings):
    if settings["model"] == "gpt-5.6-sol" and settings["reasoning_effort"] == "medium":
        return "collective_workspace" if settings["execution_class"] == "workspace_write" else "collective_readonly"
    return "default"


def check_dispatch(settings, model, effort, profile):
    require((model, effort) == (settings["model"], settings["reasoning_effort"]),
            "Dispatch settings differ from the frozen manifest")
    if profile in {"collective_readonly", "collective_workspace"}:
        require((model, effort) == ("gpt-5.6-sol", "medium"),
                "These fixed collective profiles cannot satisfy this model/effort")
        require(profile == suggested_profile(settings), "Execution profile mismatch")
    else:
        require(profile == "default", "Unrecognized profile; verify host support before extending")


def complete_reports(reports, expected, input_hash):
    require(isinstance(reports, list), "reports must be a list")
    require(len(reports) == len(expected), "Missing or extra assessments; do not shrink the electorate")
    result = {}
    for report in reports:
        op = report.get("operation_id")
        require(op in expected and op not in result, "Unknown or duplicate assessment slot")
        require(report.get("input_hash") == input_hash, "Assessment uses another input version")
        require(report.get("status") == "complete", "Incomplete assessment is not a no-change vote")
        result[op] = report
    return result


def decide(round_data, manuscript, evidence, reports, groups, additional=None, facts=None, history=()):
    """Count original independent findings; matching cannot manufacture votes."""
    expected = round_data["slots"]
    main_ids = expected["review_manuscript"]
    style_ids = expected["assess_prose_flow"]
    all_reports = complete_reports(reports, main_ids + style_ids, round_data["input_hash"])
    findings = {}
    for op, report in all_reports.items():
        require(isinstance(report.get("findings"), list), "findings must be a list (possibly empty)")
        for finding in report["findings"]:
            key = (op, identifier(finding.get("id")))
            require(key not in findings, "Duplicate finding ID")
            require(finding.get("kind") in {"editorial", "fact"}, "Invalid finding kind")
            require(finding.get("criterion") in CRITERIA, "Invalid criterion")
            for field in ("target", "problem", "impact"):
                require(isinstance(finding.get(field), str) and finding[field].strip(), f"Missing {field}")
            require(manuscript.count(finding["target"]) == 1, "Target must identify one exact manuscript span")
            refs = finding.get("evidence_ids", [])
            require(isinstance(refs, list) and all(ref in evidence for ref in refs), "Unknown evidence ID")
            findings[key] = finding
    require(isinstance(groups, list), "groups must be a list")
    used, issue_ids, candidates = set(), set(), []
    for group in groups:
        issue_id = identifier(group.get("issue_id"))
        require(issue_id not in issue_ids, "Duplicate issue ID")
        issue_ids.add(issue_id)
        members = [tuple(pair) for pair in group.get("members", [])]
        require(members and len(members) == len(set(members)), "Empty group or duplicated member")
        require(all(pair in findings and pair not in used for pair in members), "Unknown or reused finding")
        used.update(members)
        items = [findings[pair] for pair in members]
        first = items[0]
        require(all((f["kind"], f["criterion"], f["target"]) ==
                    (first["kind"], first["criterion"], first["target"]) for f in items),
                "Cannot combine different kinds, criteria or targets into one vote")
        refs = sorted({ref for f in items for ref in f.get("evidence_ids", [])})
        context = digest({"target": first["target"], "evidence": {r: evidence[r] for r in refs}})
        old = [h for h in history if h["issue_id"] == issue_id]
        # Even changed model settings or unrelated prose do not reopen an issue.
        blocked = any(h["context_hash"] == context for h in old)
        candidates.append({"issue_id": issue_id, "kind": first["kind"], "criterion": first["criterion"],
                           "target": first["target"], "problem": first["problem"], "evidence_ids": refs,
                           "context_hash": context, "history_blocked": blocked,
                           "members": [list(p) for p in members],
                           "main_support": len({p[0] for p in members if p[0] in main_ids}),
                           "source": "main" if any(p[0] in main_ids for p in members) else "style"})
    require(used == set(findings), "Every original finding must appear in exactly one group")
    extra_candidates = {c["issue_id"] for c in candidates if c["source"] == "style"
                        and c["kind"] == "editorial" and not c["history_blocked"]}
    panels = {}
    if extra_candidates:
        require("assess_additional_candidates" in expected, "Plan the one additional panel first")
        panels = complete_reports(additional or [], expected["assess_additional_candidates"], round_data["input_hash"])
        for panel in panels.values():
            require(set(panel.get("decisions", {})) == extra_candidates, "Panel must assess every additional candidate exactly once")
            for item in panel["decisions"].values():
                require(type(item.get("support")) is bool and isinstance(item.get("reason"), str)
                        and item["reason"].strip(), "Each ballot needs a boolean and a concrete reason")
    else:
        require(not additional, "Unexpected additional panel")
    fact_candidates = {c["issue_id"] for c in candidates if c["kind"] == "fact" and not c["history_blocked"]}
    fact_results = {}
    if fact_candidates:
        require("verify_sources" in expected, "Plan source verification first")
        checks = complete_reports(facts or [], expected["verify_sources"], round_data["input_hash"])
        fact_results = next(iter(checks.values())).get("decisions", {})
        require(set(fact_results) == fact_candidates, "Source check must cover every factual issue")
    else:
        require(not facts, "Unexpected source check")
    for candidate in candidates:
        candidate["support"] = candidate.pop("main_support")
        if candidate["history_blocked"]:
            status = "HISTORY_BLOCKED"
        elif candidate["kind"] == "fact":
            check = fact_results[candidate["issue_id"]]
            require(check.get("outcome") in {"verified", "rejected", "unresolved"}, "Invalid source-check outcome")
            require(isinstance(check.get("reason"), str) and check["reason"].strip(), "Missing source-check reason")
            if check["outcome"] == "verified":
                require(check.get("evidence_ids") and all(r in evidence for r in check["evidence_ids"]),
                        "Verified factual correction needs inspectable evidence")
            status = {"verified": "ACCEPTED", "rejected": "REJECTED", "unresolved": "UNRESOLVED"}[check["outcome"]]
            candidate["source_check"] = copy.deepcopy(check)
        else:
            count = len(main_ids)
            if candidate["source"] == "style":
                count = len(panels)
                candidate["support"] = sum(p["decisions"][candidate["issue_id"]]["support"] for p in panels.values())
            candidate["threshold"] = count // 2 + 1
            status = "ACCEPTED" if candidate["support"] >= candidate["threshold"] else "REJECTED"
        candidate["status"] = status
    return {"schema_version": 1, "input_hash": round_data["input_hash"], "issues": candidates,
            "accepted": [c["issue_id"] for c in candidates if c["status"] == "ACCEPTED"],
            "unresolved": [c["issue_id"] for c in candidates if c["status"] == "UNRESOLVED"]}


def apply_patches(manuscript, decision, patches, history=()):
    require(not decision["unresolved"], "Resolve factual uncertainty before applying this batch")
    accepted = {i["issue_id"]: i for i in decision["issues"] if i["status"] == "ACCEPTED"}
    require(accepted, "No accepted edits")
    require(isinstance(patches, list) and len(patches) == len(accepted), "Exactly one patch per accepted issue is required")
    seen, intervals = set(), []
    for patch in patches:
        key = patch.get("issue_id")
        require(key in accepted and key not in seen, "Unauthorized or duplicate patch")
        seen.add(key)
        old, new = patch.get("old"), patch.get("new")
        require(old == accepted[key]["target"] and manuscript.count(old) == 1,
                "Patch must stay within its accepted exact target")
        require(isinstance(new, str) and old != new, "Patch must make a real textual change")
        for prior in history:
            if prior["issue_id"] == key and prior.get("before") == new:
                require(prior.get("evidence_hash") != accepted[key].get("evidence_hash"),
                        "Do not undo an accepted edit without new relevant evidence")
        start = manuscript.index(old)
        intervals.append((start, start + len(old), new))
    intervals.sort()
    require(all(a[1] <= b[0] for a, b in zip(intervals, intervals[1:])),
            "Overlapping edits require a single independently assessed replacement")
    output = manuscript
    for start, end, new in reversed(intervals):
        output = output[:start] + new + output[end:]
    require(output != manuscript, "No net change")
    return output


def completion(decision, cycle, max_cycles, verified):
    if decision["unresolved"]:
        return "INFORMATION_MISSING"
    if decision["accepted"]:
        require(verified is True, "Accepted edits require independent verification")
        return "LIMIT_REACHED" if cycle >= max_cycles else "CONTINUE"
    if any(i["status"] == "HISTORY_BLOCKED" for i in decision["issues"]):
        return "STALLED"
    return "CONVERGED"
