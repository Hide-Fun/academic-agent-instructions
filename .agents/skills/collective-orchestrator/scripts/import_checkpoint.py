#!/usr/bin/env python3
"""Restore volatile runtime state from a portable checkpoint."""

from __future__ import annotations

import argparse
from pathlib import Path

from common import load_json, load_workflow
from runtime_store import connect_runtime, restore_checkpoint, sync_operations


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--root", default=".")
    args = parser.parse_args()

    root = Path(args.root).resolve()
    try:
        workflow = load_workflow(root)
        checkpoint = load_json(root / ".collective" / "checkpoint.json")
        connection = connect_runtime(root)
        try:
            sync_operations(connection, workflow)
            restore_checkpoint(connection, checkpoint, workflow)
        finally:
            connection.close()
    except ValueError as exc:
        raise SystemExit(str(exc)) from exc

    print(root / ".collective" / "runtime" / "state.sqlite3")


if __name__ == "__main__":
    main()
