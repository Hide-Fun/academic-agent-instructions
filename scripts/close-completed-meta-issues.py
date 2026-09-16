#!/usr/bin/env python3
"""Close explicitly registered meta issues after all registered children close."""
import argparse
import json
from pathlib import Path
import re
import subprocess


def load_registry(path):
    data = json.loads(Path(path).read_text(encoding="utf-8"))
    repo = data["repository"]
    if not isinstance(repo, str) or not re.fullmatch(r"[A-Za-z0-9_.-]+/[A-Za-z0-9_.-]+", repo):
        raise ValueError("invalid repository")
    groups = data["parents"]
    if not isinstance(groups, dict) or not groups:
        raise ValueError("parents must be nonempty")
    for parent, children in groups.items():
        if not re.fullmatch(r"[1-9][0-9]*", parent):
            raise ValueError("invalid parent")
        if not isinstance(children, list) or not children:
            raise ValueError("children must be nonempty")
        if any(type(n) is not int or n <= 0 for n in children):
            raise ValueError("invalid child")
        if len(set(children)) != len(children) or int(parent) in children:
            raise ValueError("duplicate or self-referencing child")
        if any(str(n) in groups for n in children):
            raise ValueError("nested meta issues are not supported")
    return repo, groups


def gh(*args):
    return subprocess.check_output(["gh", *args], text=True).strip()


def read_issue(repo, number):
    data = json.loads(gh("api", "--method", "GET", f"repos/{repo}/issues/{number}"))
    if data.get("number") != number or "pull_request" in data or data.get("state") not in {"open", "closed"}:
        raise ValueError(f"invalid issue response: {number}")
    return data


def reconcile(repo, groups, read=read_issue, close=None):
    results = []
    # Acquire every state before any write; a failed read cannot cause partial closure.
    snapshot = {n: read(repo, n) for n in sorted({int(p) for p in groups} | {n for ns in groups.values() for n in ns})}
    for parent, children in groups.items():
        number = int(parent)
        if snapshot[number]["state"] == "closed":
            results.append({"parent": number, "result": "already_closed"})
        elif not all(snapshot[n]["state"] == "closed" for n in children):
            results.append({"parent": number, "result": "children_open"})
        elif close is None:
            results.append({"parent": number, "result": "would_close"})
        else:
            # Recheck just before mutation; no retry after an uncertain write.
            if not all(read(repo, n)["state"] == "closed" for n in children):
                results.append({"parent": number, "result": "children_changed"})
                continue
            if read(repo, number)["state"] == "closed":
                results.append({"parent": number, "result": "already_closed"})
                continue
            close(repo, number)
            if read(repo, number)["state"] != "closed":
                raise RuntimeError(f"closure not confirmed: {number}")
            results.append({"parent": number, "result": "closed"})
    return results


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--registry", default=".github/meta-issues.json")
    parser.add_argument("--repo", required=True)
    parser.add_argument("--apply", action="store_true")
    args = parser.parse_args()
    repo, groups = load_registry(args.registry)
    if args.repo != repo:
        parser.error("repository does not match reviewed registry")
    close = (lambda r, n: gh("issue", "close", str(n), "--repo", r, "--reason", "completed")) if args.apply else None
    print(json.dumps(reconcile(repo, groups, close=close)))


if __name__ == "__main__":
    main()
