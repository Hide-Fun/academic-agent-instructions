#!/usr/bin/env python3
"""Initialize a version-3 collective-orchestrator workspace."""

from __future__ import annotations

import argparse
import json
import os
import stat
import tempfile
from pathlib import Path

from common import (
    DEFAULT_OPERATOR_MODEL,
    DEFAULT_OPERATOR_REASONING_EFFORT,
    SCHEMA_VERSION,
    load_json,
    load_workflow,
    write_json_atomic,
    write_text_atomic,
)
from runtime_store import (
    checkpoint_payload,
    connect_runtime,
    portable_evidence_index,
    restore_checkpoint,
    runtime_has_progress,
    sync_operations,
    validate_checkpoint,
)
from discovery import discovery_policy


GITIGNORE_MARKER = "# BEGIN collective-orchestrator managed ignores"
GITIGNORE_END_MARKER = "# END collective-orchestrator managed ignores"
GITIGNORE_BLOCK = "\n".join(
    [
        GITIGNORE_MARKER,
        "!.collective/",
        ".collective/*",
        "!.collective/workflow.json",
        "!.collective/checkpoint.json",
        "!.collective/evidence-index.jsonl",
        "!.collective/artifacts/",
        ".collective/artifacts/*",
        "!.collective/artifacts/accepted/",
        "!.collective/artifacts/accepted/**",
        GITIGNORE_END_MARKER,
    ]
)


def ensure_collective_ignore_policy(root: Path) -> bool:
    """Install the tracked-spec/untracked-runtime ignore policy.

    Return True when .gitignore was changed. Non-Git directories are left
    untouched. Existing content and file mode are preserved. A later managed
    block intentionally overrides an older blanket `.collective/` rule.
    """

    if not (root / ".git").exists():
        return False

    ignore_path = root / ".gitignore"
    if ignore_path.is_symlink():
        raise SystemExit(f"refusing to update symbolic-link .gitignore: {ignore_path}")
    if ignore_path.exists() and not ignore_path.is_file():
        raise SystemExit(f".gitignore is not a regular file: {ignore_path}")

    original = ignore_path.read_text(encoding="utf-8") if ignore_path.exists() else ""
    if GITIGNORE_MARKER in original:
        if GITIGNORE_END_MARKER not in original:
            raise SystemExit(f"incomplete collective-orchestrator block in {ignore_path}")
        return False

    updated = original
    if updated and not updated.endswith("\n"):
        updated += "\n"
    if updated and not updated.endswith("\n\n"):
        updated += "\n"
    updated += GITIGNORE_BLOCK + "\n"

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


def initial_workflow(args: argparse.Namespace) -> dict:
    return {
        "schema_version": SCHEMA_VERSION,
        "workflow_revision": 1,
        "baseline": {
            "goal": args.goal.strip(),
            "success_criteria": args.success.strip(),
            "constraints": args.constraints.strip(),
            "non_goals": [
                "Do not silently broaden scope, reinterpret permissions, or treat operator messages as authorization."
            ],
        },
        "progress_budget_per_blocker": args.progress_budget,
        "discovery_policy": discovery_policy({}),
        "operator_defaults": {
            "model": DEFAULT_OPERATOR_MODEL,
            "reasoning_effort": DEFAULT_OPERATOR_REASONING_EFFORT,
        },
        "operations": [],
    }


def write_evidence_index(path: Path, records: list[dict]) -> None:
    content = "".join(
        json.dumps(record, ensure_ascii=False, sort_keys=True) + "\n" for record in records
    )
    write_text_atomic(path, content)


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
    workflow_path = state / "workflow.json"
    if not workflow_path.exists():
        legacy_metadata = state / "metadata.json"
        if legacy_metadata.exists():
            try:
                legacy_version = load_json(legacy_metadata).get("schema_version")
            except ValueError as exc:
                raise SystemExit(str(exc)) from exc
            raise SystemExit(
                f"legacy schema_version {legacy_version} state detected; "
                "preserve it and initialize version 3 in a clean workspace"
            )

    ensure_collective_ignore_policy(root)
    state.mkdir(parents=True, exist_ok=True)
    (state / "artifacts" / "accepted").mkdir(parents=True, exist_ok=True)
    (state / "artifacts" / "temporary").mkdir(parents=True, exist_ok=True)

    if not workflow_path.exists():
        write_json_atomic(workflow_path, initial_workflow(args))

    try:
        workflow = load_workflow(root)
    except ValueError as exc:
        raise SystemExit(str(exc)) from exc

    connection = connect_runtime(root)
    try:
        sync_operations(connection, workflow)
        checkpoint_path = state / "checkpoint.json"
        if checkpoint_path.exists() and not runtime_has_progress(connection):
            checkpoint = load_json(checkpoint_path)
            validate_checkpoint(checkpoint, workflow)
            restore_checkpoint(connection, checkpoint, workflow)
        elif not checkpoint_path.exists():
            write_json_atomic(checkpoint_path, checkpoint_payload(connection, workflow))
        write_evidence_index(
            state / "evidence-index.jsonl", portable_evidence_index(connection)
        )
    except ValueError as exc:
        raise SystemExit(str(exc)) from exc
    finally:
        connection.close()

    print(state)


if __name__ == "__main__":
    main()
