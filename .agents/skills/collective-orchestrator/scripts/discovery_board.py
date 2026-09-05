#!/usr/bin/env python3
"""Publish and resolve collective discovery records."""

from __future__ import annotations

import argparse
import json
import sqlite3
import sys
from pathlib import Path


from discovery import board_snapshot, publish_record, resolve_proposal


def _read_record(path: str | None) -> dict:
    text = Path(path).read_text(encoding="utf-8") if path else sys.stdin.read()
    try:
        value = json.loads(text)
    except json.JSONDecodeError as exc:
        source = path or "stdin"
        raise ValueError(f"Invalid JSON in {source}: {exc}") from exc
    if not isinstance(value, dict):
        raise ValueError("record must be a JSON object")
    return value


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--root", default=".")
    subparsers = parser.add_subparsers(dest="command", required=True)

    publish = subparsers.add_parser("publish")
    publish.add_argument("--file")

    propose = subparsers.add_parser("propose")
    propose.add_argument("--file")

    listing = subparsers.add_parser("list")
    listing.add_argument("--related-operation")
    listing.add_argument(
        "--kind",
        choices=["signal", "proposal", "observation", "question", "contradiction", "help_needed"],
    )
    listing.add_argument("--limit", type=int, default=20)
    listing.add_argument("--offset", type=int, default=0)

    resolve = subparsers.add_parser("resolve")
    resolve.add_argument("--proposal-id", required=True)
    resolve.add_argument("--decision", required=True, choices=["accept", "merge", "defer", "reject"])
    resolve.add_argument("--reason", required=True)
    resolve.add_argument("--expected-revision", required=True, type=int)
    resolve.add_argument("--operation-id")

    args = parser.parse_args()
    root = Path(args.root).resolve()
    try:
        if args.command == "publish":
            result = publish_record(root, "signal", _read_record(args.file))
        elif args.command == "propose":
            result = publish_record(root, "proposal", _read_record(args.file))
        elif args.command == "list":
            result = board_snapshot(
                root,
                related_operation=args.related_operation,
                kind=args.kind,
                limit=args.limit,
                offset=args.offset,
            )
        else:
            result = resolve_proposal(
                root,
                proposal_id=args.proposal_id,
                decision=args.decision,
                reason=args.reason,
                expected_revision=args.expected_revision,
                operation_id=args.operation_id,
            )
    except (OSError, sqlite3.Error, ValueError) as exc:
        raise SystemExit(str(exc)) from exc
    print(json.dumps(result, ensure_ascii=False, sort_keys=True, indent=2))


if __name__ == "__main__":
    main()
