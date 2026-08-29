#!/usr/bin/env python3
"""Initialize a version-2 collective-orchestrator workspace."""

from __future__ import annotations

import argparse
import hashlib
import json
import os
import stat
import tempfile
from datetime import datetime, timezone
from pathlib import Path


GITIGNORE_COMMENT = "# Local collective-orchestrator state."
GITIGNORE_ENTRY = ".collective/"


def utc_now() -> str:
    return datetime.now(timezone.utc).isoformat()


def sha256_text(text: str) -> str:
    return hashlib.sha256(text.encode("utf-8")).hexdigest()


def ensure_collective_ignored(root: Path) -> bool:
    """Ensure a Git project ignores local collective-orchestrator state.

    Return True when .gitignore was changed. Non-Git directories are left
    untouched. Existing content and file mode are preserved.
    """

    if not (root / ".git").exists():
        return False

    ignore_path = root / ".gitignore"
    if ignore_path.is_symlink():
        raise SystemExit(f"refusing to update symbolic-link .gitignore: {ignore_path}")
    if ignore_path.exists() and not ignore_path.is_file():
        raise SystemExit(f".gitignore is not a regular file: {ignore_path}")

    original = ignore_path.read_text(encoding="utf-8") if ignore_path.exists() else ""
    last_collective_rule: bool | None = None
    for raw_line in original.splitlines():
        line = raw_line.strip()
        if line in {GITIGNORE_ENTRY, f"/{GITIGNORE_ENTRY}"}:
            last_collective_rule = True
        elif line in {f"!{GITIGNORE_ENTRY}", f"!/{GITIGNORE_ENTRY}"}:
            last_collective_rule = False

    if last_collective_rule is True:
        return False

    updated = original
    if updated and not updated.endswith("\n"):
        updated += "\n"
    if updated and not updated.endswith("\n\n"):
        updated += "\n"
    updated += f"{GITIGNORE_COMMENT}\n{GITIGNORE_ENTRY}\n"

    existing_mode = stat.S_IMODE(ignore_path.stat().st_mode) if ignore_path.exists() else None
    temporary_path: Path | None = None
    try:
        with tempfile.NamedTemporaryFile(
            mode="w",
            encoding="utf-8",
            dir=root,
            prefix=".gitignore.collective.",
            delete=False,
        ) as handle:
            handle.write(updated)
            temporary_path = Path(handle.name)
        os.chmod(temporary_path, existing_mode if existing_mode is not None else 0o644)
        os.replace(temporary_path, ignore_path)
    finally:
        if temporary_path is not None and temporary_path.exists():
            temporary_path.unlink()
    return True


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
    ensure_collective_ignored(root)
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
