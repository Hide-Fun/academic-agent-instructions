#!/usr/bin/env python3
"""Record evidence, claims, diagnoses, and other volatile runtime records."""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

from runtime_store import connect_runtime, record_runtime


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--root", default=".")
    parser.add_argument(
        "--kind",
        required=True,
        choices=["evidence", "claim", "attempt", "diagnosis", "goal_change", "event"],
    )
    parser.add_argument("--file", help="JSON object file; omit to read stdin")
    args = parser.parse_args()

    try:
        text = Path(args.file).read_text(encoding="utf-8") if args.file else sys.stdin.read()
        record = json.loads(text)
        if not isinstance(record, dict):
            raise ValueError("record must be a JSON object")
        connection = connect_runtime(Path(args.root).resolve())
        try:
            record_runtime(connection, args.kind, record)
        finally:
            connection.close()
    except (OSError, json.JSONDecodeError, ValueError) as exc:
        raise SystemExit(str(exc)) from exc

    print(f"recorded {args.kind}")


if __name__ == "__main__":
    main()
