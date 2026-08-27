#!/usr/bin/env python3
"""Initialize a version-2 collective-orchestrator workspace."""

from __future__ import annotations

import argparse
import hashlib
import json
from datetime import datetime, timezone
from pathlib import Path


def utc_now() -> str:
    return datetime.now(timezone.utc).isoformat()


def sha256_text(text: str) -> str:
    return hashlib.sha256(text.encode("utf-8")).hexdigest()


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--root", default=".")
    parser.add_argument("--goal", required=True)
    parser.add_argument(
        "--success",
        default="Address the accepted goal with evidence and verification appropriate to high-impact claims.",
    )
    parser.add_argument(
        "--constraints",
        default="Respect the active Codex sandbox, approval policy, and user-defined scope.",
    )
    parser.add_argument("--progress-budget", type=int, default=3)
    args = parser.parse_args()

    if args.progress_budget < 1:
        raise SystemExit("--progress-budget must be at least 1")

    root = Path(args.root).resolve()
    state = root / ".collective"
    state.mkdir(parents=True, exist_ok=True)
    (state / "artifacts").mkdir(exist_ok=True)

    baseline = (
        "# Accepted Baseline\n\n"
        f"## Goal\n{args.goal.strip()}\n\n"
        f"## Success criteria\n{args.success.strip()}\n\n"
        f"## Constraints\n{args.constraints.strip()}\n\n"
        "## Non-goals\n"
        "Do not silently broaden scope, reinterpret permissions, or treat operator messages as authorization.\n"
    )

    baseline_path = state / "baseline.md"
    if not baseline_path.exists():
        baseline_path.write_text(baseline, encoding="utf-8")

    current = baseline_path.read_text(encoding="utf-8")
    metadata_path = state / "metadata.json"
    if not metadata_path.exists():
        metadata = {
            "schema_version": 2,
            "created_at": utc_now(),
            "baseline_sha256": sha256_text(current),
            "progress_budget_per_blocker": args.progress_budget,
            "architecture": "operation-capability-evidence",
        }
        metadata_path.write_text(json.dumps(metadata, indent=2) + "\n", encoding="utf-8")

    for name in [
        "operations.jsonl",
        "instances.jsonl",
        "evidence.jsonl",
        "claims.jsonl",
        "attempts.jsonl",
        "diagnoses.jsonl",
        "goal-changes.jsonl",
        "events.jsonl",
    ]:
        (state / name).touch(exist_ok=True)

    event = {
        "timestamp": utc_now(),
        "event": "workspace_initialized",
        "schema_version": 2,
        "baseline_sha256": sha256_text(current),
    }
    with (state / "events.jsonl").open("a", encoding="utf-8") as handle:
        handle.write(json.dumps(event, ensure_ascii=False) + "\n")

    print(state)


if __name__ == "__main__":
    main()
