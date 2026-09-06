#!/usr/bin/env python3
"""Reproduce the static Issue 28 inventory from an immutable Git snapshot.

Signals are navigation aids, not diagnoses or behavioral evaluation scores.
No skills, installers, provider calls, or analysis helpers are executed.
"""

import argparse
from collections import Counter
import hashlib
import json
from pathlib import Path
import re
import subprocess


BASE = "9b494eba9ec4af7a8a0b343cb1ea2dc7833880ff"
SIGNALS = {
    "stop_or_confirmation": r"(?i)\b(?:stop|pause|confirm\w*|approval|permission)\b|確認|承認|停止",
    "delegation_or_independence": r"(?i)\b(?:subagents?|delegat\w*|parallel\w*|independen\w*|operators?)\b|委譲|サブエージェント|独立",
    "priority_or_scope": r"(?i)\b(?:precedence|priorit\w*|scope|authorit\w*|override\w*)\b|優先|上位|依頼範囲",
    "verification_or_budget": r"(?i)\b(?:verif\w*|tests?|budget\w*|limits?)\b|検証|上限",
}
EXTRA = {
    "README.md", "INSTALL.md", "AGENTS.md",
    ".github/github-issue-collaboration.json",
    ".codex/rules/github-issue-collaboration.rules",
    ".agents/skills/github-issue-collaboration/references/setup-and-authorization.md",
    ".agents/skills/github-issue-collaboration/references/autonomous-runtime.md",
    ".agents/skills/collective-manuscript-writing/references/architecture.md",
    ".agents/skills/collective-manuscript-writing/references/writing-policy.md",
    ".agents/skills/collective-manuscript-writing/references/grilling.md",
    ".agents/skills/collective-manuscript-writing/assets/manifest.example.json",
    ".agents/skills/collective-manuscript-writing/scripts/manuscript_policy.py",
    ".agents/skills/collective-manuscript-writing/scripts/manuscript_workflow.py",
    ".agents/skills/community-count-matrix-preparation/references/data_preprocessing_workflow.md",
    ".agents/skills/community-count-matrix-preparation/references/data_visualization_workflow.md",
    ".agents/skills/community-count-matrix-preparation/references/statistical_analysis_workflow.md",
}


def git(root, *args):
    return subprocess.check_output(["git", *args], cwd=root)


def category(path):
    if path in EXTRA:
        return "supporting_document"
    if re.fullmatch(r"\.agents/skills/[^/]+/SKILL\.md", path):
        return "personal_skill_entry"
    if path == "global/AGENTS.md.in" or path.startswith("global/docs/") and path.endswith(".md"):
        return "global_instruction"
    if path.startswith("templates/research-r/") and path.endswith(".md"):
        return "research_r_instruction"
    if path.startswith(".codex/agents/") and path.endswith(".toml"):
        return "subagent_profile"
    return None


def build(root, base):
    commit = git(root, "rev-parse", "--verify", base + "^{commit}").decode().strip()
    paths = git(root, "ls-tree", "-r", "--name-only", commit).decode().splitlines()
    missing = EXTRA - set(paths)
    if missing:
        raise ValueError(f"Missing audit sources: {sorted(missing)}")
    def blob(path):
        return git(root, "show", f"{commit}:{path}")
    prior_paths = [f"docs/skillopt-all-skills-{suffix}.json" for suffix in ("inventory", "results", "smoke")]
    prior_blobs = {p: blob(p) for p in prior_paths}
    inventory, results, smoke = [json.loads(prior_blobs[p]) for p in prior_paths]
    prior = {row["path"]: row for row in inventory["skills"]}
    evaluated = {row["path"]: row for row in results["results"]}
    smoked = {row["path"]: row for row in smoke["results"]}
    entries = []
    for path in sorted(paths):
        group = category(path)
        if group is None:
            continue
        data = blob(path)
        lines = data.decode("utf-8").splitlines()
        row = {"path": path, "category": group, "sha256": hashlib.sha256(data).hexdigest(),
               "bytes": len(data), "lines": len(lines),
               "signal_lines": {name: [i for i, line in enumerate(lines, 1) if re.search(pattern, line)]
                                for name, pattern in SIGNALS.items()}}
        if group == "personal_skill_entry":
            if path not in prior or path not in evaluated or path not in smoked:
                raise ValueError(f"SkillOpt coverage missing: {path}")
            row.update(skillopt_classification=evaluated[path]["classification"],
                       skillopt_hash_matches=all(row["sha256"] == r[path]["sha256"] for r in (prior, evaluated, smoked)),
                       skillopt_smoke_status=smoked[path]["status"],
                       behavior_review="not_evaluated_for_astra")
        entries.append(row)
    skill_entries = [e for e in entries if e["category"] == "personal_skill_entry"]
    if set(prior) != {e["path"] for e in skill_entries}:
        raise ValueError("SkillOpt inventory and audit entry sets differ")
    return {
        "schema_version": 1, "base_commit": commit, "issue": 28,
        "method": "git_snapshot_static_signal_scan; contextual findings are in astra-migration-audit.md",
        "limits": ["Signal presence is not a defect; absence is not proof of compatibility.",
                   "No Astra behavioral runs or complete dependency-closure review were performed.",
                   "External installed skills, plugin caches and effective runtime instruction chains are excluded."],
        "signal_patterns": SIGNALS,
        "skillopt_sources": [{"path": p, "sha256": hashlib.sha256(data).hexdigest()} for p, data in prior_blobs.items()],
        "summary": {"files": len(entries), "categories": dict(sorted(Counter(e["category"] for e in entries).items())),
                    "skillopt_hash_matches": sum(e["skillopt_hash_matches"] for e in skill_entries),
                    "skillopt_classifications": dict(sorted(Counter(e["skillopt_classification"] for e in skill_entries).items())),
                    "accepted_skillopt_edits": sum(r["n_accepted_edits"] for r in evaluated.values()),
                    "skill_entry_bytes": sum(e["bytes"] for e in skill_entries)},
        "files": entries,
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--base", default=BASE)
    parser.add_argument("--output", type=Path, default=Path("docs/astra-migration-audit-inventory.json"))
    parser.add_argument("--check", action="store_true", help="Compare the recorded inventory without writing")
    args = parser.parse_args()
    root = Path(__file__).resolve().parents[1]
    result = build(root, args.base)
    encoded = (json.dumps(result, ensure_ascii=False, indent=2) + "\n").encode()
    output = args.output if args.output.is_absolute() else root / args.output
    if args.check:
        if output.read_bytes() != encoded:
            raise SystemExit("Recorded inventory differs from the selected Git snapshot")
    else:
        output.write_bytes(encoded)
    print(json.dumps(result["summary"], ensure_ascii=False))


if __name__ == "__main__":
    main()
