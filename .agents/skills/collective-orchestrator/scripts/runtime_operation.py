#!/usr/bin/env python3
"""Claim, renew, finish, or recover operation leases."""

from __future__ import annotations

import argparse
import json
from pathlib import Path

from common import load_workflow
from runtime_store import (
    claim_operation,
    connect_runtime,
    finish_operation,
    heartbeat,
    operation_statuses,
    release_expired_leases,
    sync_operations,
)


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--root", default=".")
    subparsers = parser.add_subparsers(dest="command", required=True)

    claim = subparsers.add_parser("claim")
    claim.add_argument("--id", required=True)
    claim.add_argument("--instance-id", required=True)
    claim.add_argument("--holder", required=True)
    claim.add_argument("--lease-seconds", type=int, default=900)
    claim.add_argument("--agent-profile")

    renew = subparsers.add_parser("heartbeat")
    renew.add_argument("--id", required=True)
    renew.add_argument("--instance-id", required=True)
    renew.add_argument("--lease-seconds", type=int, default=900)

    finish = subparsers.add_parser("finish")
    finish.add_argument("--id", required=True)
    finish.add_argument("--instance-id", required=True)
    finish.add_argument(
        "--status", required=True, choices=["DONE", "BLOCKED", "STOPPED", "REJECTED"]
    )
    finish.add_argument("--result-ref")

    subparsers.add_parser("release-expired")
    subparsers.add_parser("status")
    args = parser.parse_args()

    root = Path(args.root).resolve()
    try:
        workflow = load_workflow(root)
        connection = connect_runtime(root)
        try:
            sync_operations(connection, workflow)
            if args.command == "claim":
                claim_operation(
                    connection,
                    workflow,
                    operation_id=args.id,
                    instance_id=args.instance_id,
                    holder=args.holder,
                    lease_seconds=args.lease_seconds,
                    agent_profile=args.agent_profile,
                )
            elif args.command == "heartbeat":
                heartbeat(
                    connection,
                    operation_id=args.id,
                    instance_id=args.instance_id,
                    lease_seconds=args.lease_seconds,
                )
            elif args.command == "finish":
                finish_operation(
                    connection,
                    operation_id=args.id,
                    instance_id=args.instance_id,
                    status=args.status,
                    result_ref=args.result_ref,
                )
            elif args.command == "release-expired":
                print(json.dumps(release_expired_leases(connection), ensure_ascii=False))
                return
            elif args.command == "status":
                release_expired_leases(connection)
                print(json.dumps(operation_statuses(connection), ensure_ascii=False, sort_keys=True, indent=2))
                return
        finally:
            connection.close()
    except ValueError as exc:
        raise SystemExit(str(exc)) from exc

    print(f"{args.command}: {getattr(args, 'id', '')}")


if __name__ == "__main__":
    main()
