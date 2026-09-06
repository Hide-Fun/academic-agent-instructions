#!/usr/bin/env python3
"""Prepare and evaluate every repository-owned Skill with Microsoft SkillOpt.

Raw session-derived tasks and model output stay in caller-selected temporary
directories. Tracked inventory and result files contain paths, hashes, counts,
scores, gate decisions, and edit summaries without transcript text.
"""

from __future__ import annotations

import argparse
from datetime import datetime, timezone
import hashlib
import importlib
import json
from pathlib import Path
import re
import subprocess
import sys
from typing import Any


REPO_ROOT = Path(__file__).resolve().parents[1]
POLICY_PATH = Path(__file__).with_suffix(".json")
SKILLS_ROOT = REPO_ROOT / ".agents" / "skills"
SAFE_NAME = re.compile(r"^[a-z0-9]+(?:-[a-z0-9]+)*$")
TOKEN_RE = re.compile(r"[a-z0-9][a-z0-9.-]{2,}")
STOPWORDS = {
    "agent", "agents", "analysis", "codex", "data", "file", "files",
    "for", "output", "outputs", "project", "request", "skill", "skills", "task",
    "tasks", "use", "using", "workflow",
}


def load_json(path: Path) -> dict[str, Any]:
    with path.open(encoding="utf-8") as handle:
        value = json.load(handle)
    if not isinstance(value, dict):
        raise ValueError(f"JSON object required: {path}")
    return value


def write_json(path: Path, value: Any) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(
        json.dumps(value, ensure_ascii=False, indent=2, sort_keys=True) + "\n",
        encoding="utf-8",
    )


def sha256(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def skill_files() -> list[Path]:
    files = sorted(SKILLS_ROOT.glob("*/SKILL.md"))
    if not files:
        raise ValueError(f"no Skills found under {SKILLS_ROOT}")
    for path in files:
        if not SAFE_NAME.fullmatch(path.parent.name):
            raise ValueError(f"unsafe Skill name: {path.parent.name}")
        if path.is_symlink() or path.parent.is_symlink():
            raise ValueError(f"Skill sources must not be symbolic links: {path}")
    return files


def inventory() -> dict[str, Any]:
    policy = load_json(POLICY_PATH)
    rows = [
        {
            "name": path.parent.name,
            "path": path.relative_to(REPO_ROOT).as_posix(),
            "sha256": sha256(path),
        }
        for path in skill_files()
    ]
    return {
        "schema_version": 1,
        "generated_at": datetime.now(timezone.utc).isoformat().replace("+00:00", "Z"),
        "skillopt_repository": policy["skillopt_repository"],
        "skillopt_commit": policy["skillopt_commit"],
        "skill_count": len(rows),
        "skills": rows,
    }


def add_skillopt_to_path(root: Path) -> None:
    package = root / "skillopt_sleep" / "__init__.py"
    if not package.is_file():
        raise ValueError(f"SkillOpt source checkout is invalid: {root}")
    sys.path.insert(0, str(root))


def frontmatter_description(text: str) -> str:
    match = re.search(r"(?m)^description:\s*(.+?)\s*$", text)
    if not match:
        return ""
    return match.group(1).strip().strip('"\'')


def tokens(text: str) -> set[str]:
    return {
        token for token in TOKEN_RE.findall(text.lower())
        if token not in STOPWORDS and not token.isdigit()
    }


def relevance_score(skill_name: str, skill_text: str, task: Any) -> int:
    """Require explicit or multi-token evidence before exposing a task to a backend."""
    haystack = "\n".join(
        [str(getattr(task, "intent", "")), str(getattr(task, "context_excerpt", ""))]
    ).lower()
    if skill_name in haystack or skill_name.replace("-", " ") in haystack:
        return 100
    name_tokens = tokens(skill_name.replace("-", " "))
    description_tokens = tokens(frontmatter_description(skill_text))
    task_tokens = tokens(haystack)
    name_hits = name_tokens & task_tokens
    description_hits = description_tokens & task_tokens
    distinctive_description_hits = description_hits - name_tokens
    required_name_hits = max(2, (len(name_tokens) * 3 + 3) // 4)
    if (
        len(name_tokens) >= 2
        and len(name_hits) >= required_name_hits
        and distinctive_description_hits
    ):
        return 20 + len(description_hits)
    if len(name_tokens) == 1 and name_hits and len(distinctive_description_hits) >= 2:
        return 10 + len(description_hits)
    return 0


def command_inventory(args: argparse.Namespace) -> int:
    write_json(args.output.resolve(), inventory())
    print(f"inventory={args.output.resolve()}")
    return 0


def command_scan(args: argparse.Namespace) -> int:
    policy = load_json(POLICY_PATH)
    skillopt_root = args.skillopt_root.resolve()
    add_skillopt_to_path(skillopt_root)
    harvest_module = importlib.import_module("skillopt_sleep.harvest_codex")
    mine_module = importlib.import_module("skillopt_sleep.mine")
    tasks_module = importlib.import_module("skillopt_sleep.tasks_file")
    types_module = importlib.import_module("skillopt_sleep.types")

    digests = harvest_module.harvest_codex(
        str(args.codex_home.resolve() / "archived_sessions"), scope="all", limit=0
    )
    task_limit = int(policy["max_tasks_per_skill"])
    session_limit = int(policy["max_source_sessions_per_skill"])
    minimum = int(policy["minimum_reviewable_tasks"])
    tasks_root = args.tasks_root.resolve()
    rows: list[dict[str, Any]] = []

    for skill_path in skill_files():
        name = skill_path.parent.name
        skill_text = skill_path.read_text(encoding="utf-8")
        ranked = []
        sequence = 0
        for digest in digests:
            for prompt in digest.user_prompts:
                task_id = "task_" + hashlib.sha256(
                    f"{digest.project}::{prompt}".encode("utf-8")
                ).hexdigest()[:12]
                task = types_module.TaskRecord(
                    id=task_id,
                    project=digest.project,
                    intent=prompt,
                    outcome="unknown",
                    source_sessions=[digest.session_id],
                    origin="real",
                    skill_hint=name,
                )
                ranked.append((relevance_score(name, skill_text, task), sequence, task))
                sequence += 1
        ranked.sort(key=lambda item: (-item[0], item[1]))
        selected = []
        sessions: set[str] = set()
        task_ids: set[str] = set()
        for score, _index, task in ranked:
            if score <= 0:
                break
            if task.id in task_ids:
                continue
            source_sessions = list(getattr(task, "source_sessions", []) or [])
            new_sessions = set(source_sessions) - sessions
            if new_sessions and len(sessions | new_sessions) > session_limit:
                continue
            selected.append(task)
            task_ids.add(task.id)
            sessions.update(source_sessions)
            if len(selected) >= task_limit:
                break
        selected = mine_module.assign_splits(selected, val_fraction=0.34, seed=42)
        draft_path = tasks_root / name / "tasks.json"
        classification = "review_required" if len(selected) >= minimum else "insufficient_data"
        if selected:
            payload = tasks_module.make_tasks_payload(
                selected,
                project=str(REPO_ROOT),
                transcript_source="codex",
                n_sessions=len(sessions),
                target_skill_path=str(skill_path.resolve()),
            )
            payload["reviewed"] = False
            write_json(draft_path, payload)
        rows.append(
            {
                "name": name,
                "path": skill_path.relative_to(REPO_ROOT).as_posix(),
                "sha256": sha256(skill_path),
                "classification": classification,
                "n_sessions": len(sessions),
                "n_tasks": len(selected),
                "task_draft": str(draft_path) if selected else "",
            }
        )

    result = {
        "schema_version": 1,
        "generated_at": datetime.now(timezone.utc).isoformat().replace("+00:00", "Z"),
        "skillopt_commit": policy["skillopt_commit"],
        "skill_count": len(rows),
        "harvested_session_count": len(digests),
        "limits": {
            "sessions_per_skill": session_limit,
            "tasks_per_skill": task_limit,
            "edit_budget": int(policy["edit_budget"]),
        },
        "results": rows,
    }
    write_json(args.output.resolve(), result)
    print(f"scan={args.output.resolve()} skills={len(rows)} sessions={len(digests)}")
    return 0


def parse_backend_json(stdout: str) -> dict[str, Any]:
    start = stdout.find("{")
    if start < 0:
        raise ValueError("SkillOpt did not return JSON")
    value = json.loads(stdout[start:])
    if not isinstance(value, dict):
        raise ValueError("SkillOpt JSON result must be an object")
    return value


def safe_edit_summary(edit: Any) -> dict[str, str]:
    if not isinstance(edit, dict):
        return {"target": "", "kind": "unknown"}
    return {
        "target": str(edit.get("target") or edit.get("path") or ""),
        "kind": str(edit.get("kind") or edit.get("action") or "edit"),
    }


def command_smoke(args: argparse.Namespace) -> int:
    policy = load_json(POLICY_PATH)
    runner = args.skillopt_root.resolve() / "plugins" / "run-sleep.sh"
    if not runner.is_file():
        raise ValueError(f"SkillOpt runner is missing: {runner}")
    archive_dir = args.codex_home.resolve() / "archived_sessions"
    if not archive_dir.is_dir() or any(archive_dir.glob("*.jsonl")):
        raise ValueError("mock smoke requires an empty archived_sessions directory")
    rows = []
    for skill_path in skill_files():
        name = skill_path.parent.name
        command = [
            "bash", str(runner), "dry-run", "--project", str(REPO_ROOT),
            "--backend", "mock", "--source", "codex",
            "--target-skill-path", str(skill_path.resolve()),
            "--claude-home", str(args.state_root.resolve() / name / ".claude"),
            "--codex-home", str(args.codex_home.resolve()),
            "--max-sessions", str(policy["max_source_sessions_per_skill"]),
            "--max-tasks", str(policy["max_tasks_per_skill"]),
            "--edit-budget", str(policy["edit_budget"]), "--json",
        ]
        completed = subprocess.run(
            command, cwd=args.skillopt_root.resolve(), capture_output=True,
            text=True, timeout=args.timeout, check=False,
        )
        status = "pass"
        if completed.returncode != 0:
            status = "fail"
        else:
            try:
                parse_backend_json(completed.stdout)
            except (ValueError, json.JSONDecodeError):
                status = "fail"
        rows.append(
            {
                "name": name,
                "path": skill_path.relative_to(REPO_ROOT).as_posix(),
                "sha256": sha256(skill_path),
                "status": status,
                "exit_code": completed.returncode,
            }
        )
    write_json(
        args.output.resolve(),
        {
            "schema_version": 1,
            "generated_at": datetime.now(timezone.utc).isoformat().replace("+00:00", "Z"),
            "skillopt_commit": policy["skillopt_commit"],
            "backend": "mock",
            "provider_calls": 0,
            "session_fixture": "empty archived_sessions directory",
            "results": rows,
        },
    )
    failures = sum(row["status"] != "pass" for row in rows)
    print(f"smoke={args.output.resolve()} skills={len(rows)} failures={failures}")
    return 1 if failures else 0


def command_evaluate(args: argparse.Namespace) -> int:
    policy = load_json(POLICY_PATH)
    scan = load_json(args.scan.resolve())
    approved_root = args.approved_tasks_root.resolve()
    raw_root = args.raw_output_root.resolve()
    state_root = args.state_root.resolve()
    runner = args.skillopt_root.resolve() / "plugins" / "run-sleep.sh"
    if not runner.is_file():
        raise ValueError(f"SkillOpt runner is missing: {runner}")
    rows = []
    for row in scan.get("results", []):
        name = str(row["name"])
        public_row = {key: value for key, value in row.items() if key != "task_draft"}
        approved = approved_root / name / "tasks.json"
        if not approved.is_file():
            rows.append(
                {
                    **public_row,
                    "classification": "insufficient_data",
                    "reason": "fewer than two reviewed relevant tasks",
                    "baseline": None,
                    "candidate": None,
                    "held_out_baseline": None,
                    "held_out_candidate": None,
                    "gate_action": "not_run",
                    "n_accepted_edits": 0,
                    "n_rejected_edits": 0,
                    "edit_summary": [],
                }
            )
            continue
        task_payload = load_json(approved)
        if task_payload.get("reviewed") is not True:
            raise ValueError(f"tasks are not explicitly reviewed: {approved}")
        expected_target = (REPO_ROOT / row["path"]).resolve()
        if Path(str(task_payload.get("target_skill_path", ""))).resolve() != expected_target:
            raise ValueError(f"task target does not match inventory: {name}")
        command = [
            "bash", str(runner), "dry-run", "--project", str(REPO_ROOT),
            "--backend", "codex", "--source", "codex",
            "--target-skill-path", str(expected_target),
            "--tasks-file", str(approved),
            "--claude-home", str(state_root / name / ".claude"),
            "--codex-home", str(args.codex_home.resolve()),
            "--max-sessions", str(policy["max_source_sessions_per_skill"]),
            "--max-tasks", str(policy["max_tasks_per_skill"]),
            "--edit-budget", str(policy["edit_budget"]), "--progress", "--json",
        ]
        completed = subprocess.run(
            command, cwd=args.skillopt_root.resolve(), capture_output=True,
            text=True, timeout=args.timeout, check=False,
        )
        raw_dir = raw_root / name
        raw_dir.mkdir(parents=True, exist_ok=True)
        (raw_dir / "stdout.txt").write_text(completed.stdout, encoding="utf-8")
        (raw_dir / "stderr.txt").write_text(completed.stderr, encoding="utf-8")
        if completed.returncode != 0:
            rows.append({**public_row, "classification": "execution_failure", "exit_code": completed.returncode})
            continue
        outcome = parse_backend_json(completed.stdout)
        accepted = bool(outcome.get("accepted"))
        rows.append(
            {
                **public_row,
                "classification": "adoption_candidate" if accepted else "gate_rejected",
                "baseline": outcome.get("baseline"),
                "candidate": outcome.get("candidate"),
                "held_out_baseline": outcome.get("baseline"),
                "held_out_candidate": outcome.get("candidate"),
                "gate_action": str(outcome.get("gate_action") or ""),
                "n_accepted_edits": int(outcome.get("n_accepted_edits") or 0),
                "n_rejected_edits": int(outcome.get("n_rejected_edits") or 0),
                "edit_summary": [safe_edit_summary(edit) for edit in outcome.get("edits", [])],
            }
        )
    write_json(
        args.output.resolve(),
        {
            "schema_version": 1,
            "generated_at": datetime.now(timezone.utc).isoformat().replace("+00:00", "Z"),
            "skillopt_commit": policy["skillopt_commit"],
            "auto_adopt": False,
            "results": rows,
        },
    )
    print(f"evaluation={args.output.resolve()} skills={len(rows)}")
    return 0


def parser() -> argparse.ArgumentParser:
    result = argparse.ArgumentParser()
    subparsers = result.add_subparsers(dest="command", required=True)
    inventory_parser = subparsers.add_parser("inventory")
    inventory_parser.add_argument("--output", type=Path, required=True)
    inventory_parser.set_defaults(handler=command_inventory)
    scan_parser = subparsers.add_parser("scan")
    scan_parser.add_argument("--skillopt-root", type=Path, required=True)
    scan_parser.add_argument("--codex-home", type=Path, required=True)
    scan_parser.add_argument("--tasks-root", type=Path, required=True)
    scan_parser.add_argument("--output", type=Path, required=True)
    scan_parser.set_defaults(handler=command_scan)
    smoke_parser = subparsers.add_parser("smoke")
    smoke_parser.add_argument("--skillopt-root", type=Path, required=True)
    smoke_parser.add_argument("--codex-home", type=Path, required=True)
    smoke_parser.add_argument("--state-root", type=Path, required=True)
    smoke_parser.add_argument("--output", type=Path, required=True)
    smoke_parser.add_argument("--timeout", type=int, default=120)
    smoke_parser.set_defaults(handler=command_smoke)
    evaluate_parser = subparsers.add_parser("evaluate")
    evaluate_parser.add_argument("--skillopt-root", type=Path, required=True)
    evaluate_parser.add_argument("--codex-home", type=Path, required=True)
    evaluate_parser.add_argument("--scan", type=Path, required=True)
    evaluate_parser.add_argument("--approved-tasks-root", type=Path, required=True)
    evaluate_parser.add_argument("--state-root", type=Path, required=True)
    evaluate_parser.add_argument("--raw-output-root", type=Path, required=True)
    evaluate_parser.add_argument("--output", type=Path, required=True)
    evaluate_parser.add_argument("--timeout", type=int, default=1200)
    evaluate_parser.set_defaults(handler=command_evaluate)
    return result


def main() -> int:
    args = parser().parse_args()
    try:
        return int(args.handler(args))
    except (OSError, ValueError, subprocess.SubprocessError) as error:
        print(f"error: {error}", file=sys.stderr)
        return 2


if __name__ == "__main__":
    raise SystemExit(main())
