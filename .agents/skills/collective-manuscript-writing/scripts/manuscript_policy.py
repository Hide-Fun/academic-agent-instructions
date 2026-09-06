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


def compare_findings(group, members, manuscript, quoted_targets):
    """Validate a traceable semantic assessment, not the truth of its judgment."""
    comparison = group.get("comparison")
    if comparison is None:
        return [], None
    keys(comparison, {"same_problem", "remedies", "problem_reason", "remedy_reason",
                      "finding_relations", "edit_targets", "edit_instruction"}, "comparison")
    require(isinstance(comparison.get("same_problem"), str) and
            comparison["same_problem"] in {"same", "different", "uncertain"},
            "Compare problem identity explicitly")
    require(isinstance(comparison.get("remedies"), str) and
            comparison["remedies"] in {"compatible", "conflicting", "uncertain"},
            "Compare remedy compatibility explicitly")
    for field in ("problem_reason", "remedy_reason"):
        require(isinstance(comparison.get(field), str) and comparison[field].strip(),
                f"Comparison needs {field}")
    relations = comparison.get("finding_relations")
    require(isinstance(relations, list), "Comparison needs the original finding relations")
    covered = []
    for relation in relations:
        keys(relation, {"member", "reason"}, "finding relation")
        member = relation.get("member")
        require(isinstance(member, list) and len(member) == 2 and
                all(isinstance(value, str) for value in member), "Invalid relation member")
        require(isinstance(relation.get("reason"), str) and relation["reason"].strip(),
                "Every original finding needs a comparison reason")
        covered.append(tuple(member))
    require(len(covered) == len(set(covered)) and set(covered) == set(members),
            "Comparison must cover every original member exactly once")
    reasons = []
    if comparison["same_problem"] != "same":
        reasons.append("problem identity: " + comparison["same_problem"])
    if comparison["remedies"] != "compatible":
        reasons.append("remedy compatibility: " + comparison["remedies"])
    if reasons:
        return reasons, None
    instruction = comparison.get("edit_instruction")
    require(isinstance(instruction, str) and instruction.strip(), "Record the minimal compatible edit direction")
    targets = comparison.get("edit_targets")
    validate_targets(manuscript, targets)
    quoted_intervals = [(manuscript.index(q), manuscript.index(q) + len(q)) for q in quoted_targets]
    for target in targets:
        start = manuscript.index(target)
        require(any(left <= start and start + len(target) <= right for left, right in quoted_intervals),
                "Matching cannot expand edits outside the original quoted spans")
    return [], {"edit_targets": copy.deepcopy(targets), "edit_instruction": instruction}


def prepare_candidates(round_data, manuscript, evidence, reports, groups, history=(), resolution=None):
    """Preserve related findings without equating their quotations or remedies."""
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
            if "proposed_change" in finding:
                require(isinstance(finding["proposed_change"], str) and finding["proposed_change"].strip(),
                        "proposed_change must be nonempty text when supplied")
            findings[key] = finding
    require(isinstance(groups, list), "groups must be a list")
    policies = {}
    request_hash = digest({"input_hash": round_data["input_hash"], "reports": reports, "groups": groups})
    if resolution is not None:
        original = prepare_candidates(round_data, manuscript, evidence, reports, groups, history)
        groups, policies = resolved_groups(original, groups, resolution)
    used, issue_ids, candidates = set(), set(), []
    for group in groups:
        keys(group, {"issue_id", "members", "problem", "ambiguity", "comparison"}, "finding group")
        issue_id = identifier(group.get("issue_id"))
        require(issue_id not in issue_ids, "Duplicate issue ID")
        issue_ids.add(issue_id)
        members = [tuple(pair) for pair in group.get("members", [])]
        require(members and len(members) == len(set(members)), "Empty group or duplicated member")
        require(all(pair in findings and pair not in used for pair in members), "Unknown or reused finding")
        used.update(members)
        items = [findings[pair] for pair in members]
        first = items[0]
        targets = sorted({f["target"] for f in items})
        kinds = sorted({f["kind"] for f in items})
        criteria = sorted({f["criterion"] for f in items})
        proposals = sorted({f["proposed_change"] for f in items if f.get("proposed_change")})
        signals = []
        for values, label in ((targets, "different quoted spans"), (kinds, "different finding kinds"),
                              (criteria, "different review criteria"), (proposals, "different proposed changes")):
            if len(values) > 1:
                signals.append(label)
        for field in ("problem", "ambiguity"):
            if field in group:
                require(isinstance(group[field], str) and group[field].strip(), f"Empty group {field}")
        reasons, matching_policy = compare_findings(group, members, manuscript, targets)
        if len(kinds) > 1:
            reasons.append("different finding kinds")
        if group.get("ambiguity"):
            reasons.append(group["ambiguity"])
        refs = sorted({ref for f in items for ref in f.get("evidence_ids", [])})
        # Keep old single-target histories readable; multiple quotes are order-independent.
        scope = {"target": targets[0]} if len(targets) == 1 else {"targets": targets}
        context = digest({**scope, "evidence": {r: evidence[r] for r in refs}})
        old = [h for h in history if h["issue_id"] == issue_id]
        # Even changed model settings or unrelated prose do not reopen an issue.
        blocked = any(h["context_hash"] == context for h in old)
        policy = policies.get(issue_id)
        if policy and policy["action"] != "defer":
            require(len(kinds) == 1, "Split factual and editorial findings; user agreement cannot replace source checks")
            validate_targets(manuscript, policy["edit_targets"])
        missing_comparison = bool(signals and not group.get("comparison") and not reasons and not policy)
        status = ("HISTORY_BLOCKED" if blocked else "USER_DEFERRED" if policy and policy["action"] == "defer"
                  else "NEEDS_USER_DECISION" if reasons and not policy
                  else "NEEDS_MATCHING_ASSESSMENT" if missing_comparison else "CANDIDATE")
        candidate = {"issue_id": issue_id, "kind": kinds[0] if len(kinds) == 1 else "mixed",
                           "criterion": criteria[0] if len(criteria) == 1 else "mixed", "criteria": criteria,
                           "targets": targets, "problem": group.get("problem", first["problem"]), "evidence_ids": refs,
                           "context_hash": context, "history_blocked": blocked,
                           "members": [list(p) for p in members],
                           "original_findings": [{"operation_id": p[0], "finding": copy.deepcopy(findings[p])} for p in members],
                           "comparison_signals": signals, "ambiguity_reasons": reasons, "status": status,
                           "main_support": len({p[0] for p in members if p[0] in main_ids}),
                           "source": "main" if any(p[0] in main_ids for p in members) else "style"}
        candidate["edit_targets"] = (policy["edit_targets"] if policy and policy["action"] != "defer"
                                     else matching_policy["edit_targets"] if matching_policy and not reasons
                                     else targets if len(targets) == 1 and not reasons and not missing_comparison else [])
        if len(candidate["edit_targets"]) == 1:
            candidate["target"] = candidate["edit_targets"][0]  # Legacy single-patch readers.
        if policy:
            candidate["user_policy"] = copy.deepcopy(policy)
        if group.get("comparison") is not None:
            candidate["comparison"] = copy.deepcopy(group["comparison"])
        if matching_policy and not reasons and not policy:
            candidate["matching_policy"] = copy.deepcopy(matching_policy)
        if blocked:
            prior = next(h for h in reversed(old) if h["context_hash"] == context)
            prior_policy = prior.get("user_policy", prior.get("prior_user_policy"))
            if prior_policy:
                candidate["prior_user_policy"] = copy.deepcopy(prior_policy)
        candidates.append(candidate)
    require(used == set(findings), "Every original finding must appear in exactly one group")
    return {"schema_version": 1, "input_hash": round_data["input_hash"], "request_hash": request_hash,
            "issues": candidates,
            "needs_matching_assessment": [c["issue_id"] for c in candidates if c["status"] == "NEEDS_MATCHING_ASSESSMENT"],
            "needs_user_decision": [c["issue_id"] for c in candidates if c["status"] == "NEEDS_USER_DECISION"]}


def validate_targets(manuscript, targets):
    require(isinstance(targets, list) and targets and
            all(isinstance(t, str) and t.strip() and manuscript.count(t) == 1 for t in targets),
            "Edit targets must be nonempty, unique exact manuscript spans")
    intervals = sorted((manuscript.index(t), manuscript.index(t) + len(t)) for t in targets)
    require(all(a[1] <= b[0] for a, b in zip(intervals, intervals[1:])),
            "Edit targets must not overlap")


def resolved_groups(prepared, groups, resolution):
    """A recorded user decision partitions originals; it never creates a ballot."""
    require(resolution.get("input_hash") == prepared["input_hash"] and
            resolution.get("request_hash") == prepared["request_hash"], "Confirmation targets another request or input")
    confirmation = resolution.get("confirmation", {})
    require(confirmation.get("confirmed") is True, "Wait for the user's explicit confirmation")
    for field in ("user_response", "source_ref"):
        require(isinstance(confirmation.get(field), str) and confirmation[field].strip(),
                f"Confirmation needs the actual user's {field}")
    answers = resolution.get("resolutions")
    require(isinstance(answers, list), "resolutions must be a list")
    ids = [a.get("issue_id") for a in answers]
    # Explicit user decisions from older frozen clarification requests remain valid.
    pending = set(prepared["needs_user_decision"]) | set(prepared.get("needs_matching_assessment", []))
    require(len(ids) == len(set(ids)) and set(ids) == pending,
            "Confirm every pending issue exactly once, and no other issues")
    indexed = {a["issue_id"]: a for a in answers}
    output, policies = [], {}
    for group in groups:
        key = group["issue_id"]
        if key not in indexed:
            output.append(group)
            continue
        answer = indexed[key]
        keys(answer, {"issue_id", "action", "reason", "groups"}, "resolution")
        action = answer.get("action")
        require(action in {"merge", "split", "defer"}, "Choose merge, split or defer")
        require(isinstance(answer.get("reason"), str) and answer["reason"].strip(), "Record the chosen policy reason")
        if action == "defer":
            require(not answer.get("groups"), "Deferred issues cannot contain edit groups")
            output.append(group)
            policies[key] = {"action": action, "reason": answer["reason"]}
            continue
        children = answer.get("groups", [])
        require(isinstance(children, list) and (len(children) == 1 if action == "merge" else len(children) >= 2),
                "Merge needs one group; split needs at least two")
        require(action != "merge" or children[0].get("issue_id") == key, "A merged issue keeps its stable ID")
        original_members = {tuple(p) for p in group["members"]}
        partition = []
        for child in children:
            keys(child, {"issue_id", "members", "problem", "edit_targets", "edit_instruction"}, "confirmed group")
            child_id = identifier(child.get("issue_id"))
            require(child_id not in policies, "Duplicate confirmed issue ID")
            for field in ("problem", "edit_instruction"):
                require(isinstance(child.get(field), str) and child[field].strip(), f"Confirmed group needs {field}")
            partition += [tuple(p) for p in child.get("members", [])]
            output.append({f: child[f] for f in ("issue_id", "members", "problem")})
            policies[child_id] = {"action": action, "parent_issue_id": key, "reason": answer["reason"],
                                  "edit_targets": child.get("edit_targets"), "edit_instruction": child["edit_instruction"]}
        require(len(partition) == len(set(partition)) and set(partition) == original_members,
                "User resolution must partition the original members without adding, dropping or reusing findings")
    return output, policies


def decide(round_data, manuscript, evidence, reports, groups, additional=None, facts=None, history=(), resolution=None):
    """Count support for the confirmed problem, never votes for a particular remedy."""
    prepared = prepare_candidates(round_data, manuscript, evidence, reports, groups, history, resolution)
    require(not prepared["needs_matching_assessment"], "Complete the semantic matching assessment before voting")
    require(not prepared["needs_user_decision"], "Use grilling and confirm the pending issues before voting")
    candidates = prepared["issues"]
    expected = round_data["slots"]
    main_ids = expected["review_manuscript"]
    extra_candidates = {c["issue_id"] for c in candidates if c["source"] == "style"
                        and c["kind"] == "editorial" and c["status"] == "CANDIDATE"}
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
    fact_candidates = {c["issue_id"] for c in candidates if c["kind"] == "fact" and c["status"] == "CANDIDATE"}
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
        if candidate["status"] in {"HISTORY_BLOCKED", "USER_DEFERRED"}:
            status = candidate["status"]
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
    require(not decision.get("needs_matching_assessment"), "Complete semantic matching before editing")
    require(not decision.get("needs_user_decision"), "Wait for user confirmation before editing")
    require(not decision["unresolved"], "Resolve factual uncertainty before applying this batch")
    accepted = {i["issue_id"]: i for i in decision["issues"] if i["status"] == "ACCEPTED"}
    require(accepted, "No accepted edits")
    allowed = {(key, target) for key, item in accepted.items()
               for target in item.get("edit_targets", [item.get("target")])}
    require(isinstance(patches, list) and len(patches) == len(allowed), "Exactly one patch per accepted edit target is required")
    seen, intervals = set(), []
    for patch in patches:
        key = patch.get("issue_id")
        old, new = patch.get("old"), patch.get("new")
        require(isinstance(old, str) and (key, old) in allowed and (key, old) not in seen,
                "Unauthorized or duplicate patch")
        seen.add((key, old))
        require(manuscript.count(old) == 1,
                "Patch must stay within its accepted exact target")
        require(isinstance(new, str) and old != new, "Patch must make a real textual change")
        for prior in history:
            previous = prior.get("patches", [prior])
            if prior["issue_id"] == key and any(p.get("before") == new for p in previous):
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
    if decision.get("needs_matching_assessment"):
        return "MATCHING_INCOMPLETE"
    if decision.get("needs_user_decision"):
        return "WAITING_FOR_USER"
    if decision["unresolved"]:
        return "INFORMATION_MISSING"
    if decision["accepted"]:
        require(verified is True, "Accepted edits require independent verification")
        if any(i["status"] == "USER_DEFERRED" for i in decision["issues"]):
            return "STALLED"
        return "LIMIT_REACHED" if cycle >= max_cycles else "CONTINUE"
    if any(i["status"] in {"HISTORY_BLOCKED", "USER_DEFERRED"} for i in decision["issues"]):
        return "STALLED"
    return "CONVERGED"
