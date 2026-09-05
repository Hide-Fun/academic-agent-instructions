#!/usr/bin/env python3
"""Export portable deterministic state from the local runtime."""

from __future__ import annotations

import argparse
import json
from pathlib import Path

from common import load_workflow, write_json_atomic, write_text_atomic
from runtime_store import (
    checkpoint_payload,
    connect_runtime,
    portable_evidence_index,
    sync_operations,
)


def write_evidence_index(path: Path, records: list[dict]) -> None:
    content = "".join(
        json.dumps(record, ensure_ascii=False, sort_keys=True) + "\n" for record in records
    )
    write_text_atomic(path, content)


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--root", default=".")
    args = parser.parse_args()

    root = Path(args.root).resolve()
    try:
        connection = connect_runtime(root)
        try:
            # Serialize with discovery publication and adoption, then read the
            # workflow so the snapshot cannot mix two planning revisions.
            connection.execute("BEGIN IMMEDIATE")
            workflow = load_workflow(root)
            sync_operations(connection, workflow, commit=False)
            write_json_atomic(
                root / ".collective" / "checkpoint.json",
                checkpoint_payload(connection, workflow),
            )
            write_evidence_index(
                root / ".collective" / "evidence-index.jsonl",
                portable_evidence_index(connection),
            )
            connection.commit()
        finally:
            connection.close()
    except ValueError as exc:
        raise SystemExit(str(exc)) from exc

    print(root / ".collective" / "checkpoint.json")


if __name__ == "__main__":
    main()
