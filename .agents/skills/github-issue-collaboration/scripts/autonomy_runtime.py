#!/usr/bin/env python3
"""Local state machine for autonomous GitHub Issue collaboration cycles.

This helper never invokes GitHub or Git.  It validates the repository-local
contract, records resumable cycle state, and makes retry/coordination decisions
that the calling agent then applies with visible, policy-checked commands.
"""

from __future__ import annotations

import argparse
import hashlib
import json
import os
import re
import secrets
import sys
import tempfile
from datetime import datetime, timezone
from pathlib import Path, PurePosixPath
from typing import Any


SCHEMA_VERSION = 1
DEFAULT_MANIFEST = PurePosixPath(".github/github-issue-collaboration.json")
DEFAULT_RULES = PurePosixPath(".codex/rules/github-issue-collaboration.rules")
DEFAULT_RUNTIME_ROOT = PurePosixPath("tmp/github-issue-collaboration")
TERMINAL_STAGES = {"complete"}
WAITING_STAGES = {"waiting_ci", "awaiting_final_check", "blocked", "reconcile_required"}
BASE_TRANSITIONS = {
    "created": {"exploring", "claimed", "blocked"},
    "exploring": {"issue_created", "complete", "blocked", "reconcile_required"},
    "issue_created": {"claimed", "complete", "blocked"},
    "claimed": {"synced", "blocked", "reconcile_required"},
    "synced": {"working", "blocked"},
    "working": {"verified", "waiting_ci", "blocked", "reconcile_required"},
    "waiting_ci": {"working", "verified", "merging", "merged", "blocked"},
    "verified": {"committed", "merging", "reported", "blocked"},
    "committed": {"pushed", "blocked", "reconcile_required"},
    "pushed": {"merging", "waiting_ci", "reported", "blocked", "reconcile_required"},
    "merging": {"merged", "waiting_ci", "blocked", "reconcile_required"},
    "merged": {"reported", "blocked"},
    "reported": {"awaiting_final_check", "complete", "blocked"},
    "awaiting_final_check": {"working", "complete", "blocked"},
    "blocked": set(),
    "reconcile_required": set(),
    "complete": set(),
}
OPERATION_KINDS = {"read", "state-set", "create", "comment", "push", "merge"}
OPERATION_RESULTS = {"confirmed", "absent", "uncertain"}
SAFE_REPOSITORY = re.compile(r"^[A-Za-z0-9_.-]+/[A-Za-z0-9_.-]+$")
SAFE_HOST = re.compile(r"^[A-Za-z0-9.-]+$")
SAFE_GIT_NAME = re.compile(r"^[A-Za-z0-9._/-]+$")
SAFE_AGENT = re.compile(r"^[A-Za-z0-9_.-]{1,80}$")
SAFE_CYCLE = re.compile(r"^[0-9]{8}T[0-9]{6}Z-(?:issue[0-9]+|explore)-[a-f0-9]{8}$")
SAFE_COMMIT = re.compile(r"^(?:[a-f0-9]{40}|[a-f0-9]{64})$")
SAFE_OPERATION_ID = re.compile(r"^[a-f0-9]{16}$")


class ContractError(ValueError):
    """Raised when the runtime contract would be violated."""


def utc_now() -> datetime:
    return datetime.now(timezone.utc)


def format_time(value: datetime) -> str:
    return value.astimezone(timezone.utc).isoformat().replace("+00:00", "Z")


def parse_time(value: str) -> datetime:
    if not isinstance(value, str) or not value:
        raise ContractError("timestamp must be a non-empty string")
    candidate = value[:-1] + "+00:00" if value.endswith("Z") else value
    try:
        parsed = datetime.fromisoformat(candidate)
    except ValueError as exc:
        raise ContractError(f"invalid timestamp: {value}") from exc
    if parsed.tzinfo is None:
        raise ContractError(f"timestamp must include a timezone: {value}")
    return parsed.astimezone(timezone.utc)


def emit(payload: dict[str, Any]) -> None:
    print(json.dumps(payload, ensure_ascii=False, sort_keys=True))


def canonical_bytes(payload: Any) -> bytes:
    return (
        json.dumps(payload, ensure_ascii=False, sort_keys=True, separators=(",", ":"))
        + "\n"
    ).encode("utf-8")


def digest_bytes(content: bytes) -> str:
    return hashlib.sha256(content).hexdigest()


def digest_file(path: Path) -> str:
    try:
        return digest_bytes(path.read_bytes())
    except OSError as exc:
        raise ContractError(f"cannot read file for hashing: {path}") from exc


def load_json(path: Path) -> dict[str, Any]:
    try:
        payload = json.loads(path.read_text(encoding="utf-8"))
    except FileNotFoundError as exc:
        raise ContractError(f"required JSON file does not exist: {path}") from exc
    except (OSError, json.JSONDecodeError) as exc:
        raise ContractError(f"cannot read valid JSON: {path}") from exc
    if not isinstance(payload, dict):
        raise ContractError(f"JSON root must be an object: {path}")
    return payload


def atomic_write_json(
    path: Path, payload: dict[str, Any], *, create_only: bool = False
) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    if create_only and path.exists():
        raise ContractError(f"refusing to replace existing file: {path}")
    temporary: Path | None = None
    try:
        with tempfile.NamedTemporaryFile(
            mode="wb", dir=path.parent, prefix=f".{path.name}.", delete=False
        ) as handle:
            temporary = Path(handle.name)
            handle.write(canonical_bytes(payload))
            handle.flush()
            os.fsync(handle.fileno())
        if create_only:
            try:
                os.link(temporary, path)
            except FileExistsError as exc:
                raise ContractError(
                    f"refusing to replace existing file: {path}"
                ) from exc
            temporary.unlink()
        else:
            os.replace(temporary, path)
        temporary = None
    finally:
        if temporary is not None:
            try:
                temporary.unlink()
            except FileNotFoundError:
                pass


def is_reparse_point(path: Path) -> bool:
    if path.is_symlink():
        return True
    try:
        attributes = path.lstat().st_file_attributes
    except (AttributeError, FileNotFoundError, OSError):
        return False
    flag = getattr(__import__("stat"), "FILE_ATTRIBUTE_REPARSE_POINT", 0x400)
    return bool(attributes & flag)


def ensure_within(base: Path, target: Path, label: str) -> None:
    base_resolved = base.resolve(strict=True)
    target_resolved = target.resolve(strict=False)
    try:
        target_resolved.relative_to(base_resolved)
    except ValueError as exc:
        raise ContractError(f"{label} resolves outside allowed root: {target}") from exc


def ensure_no_link_components(base: Path, target: Path, label: str) -> None:
    ensure_within(base, target, label)
    base_resolved = base.resolve(strict=True)
    try:
        relative = target.relative_to(base_resolved)
    except ValueError:
        try:
            relative = target.resolve(strict=False).relative_to(base_resolved)
        except ValueError as exc:
            raise ContractError(
                f"{label} is not relative to allowed root: {target}"
            ) from exc
    current = base_resolved
    for component in relative.parts:
        current = current / component
        if current.exists() or current.is_symlink():
            if is_reparse_point(current):
                raise ContractError(
                    f"{label} contains a link or reparse point: {current}"
                )
    ensure_within(base_resolved, target, label)


def repository_root(value: str) -> Path:
    path = Path(value).expanduser()
    try:
        resolved = path.resolve(strict=True)
    except OSError as exc:
        raise ContractError(f"repository root does not exist: {path}") from exc
    if not resolved.is_dir():
        raise ContractError(f"repository root is not a directory: {resolved}")
    return resolved


def safe_relative(value: str, label: str) -> PurePosixPath:
    if not isinstance(value, str) or not value or "\\" in value:
        raise ContractError(f"{label} must be a non-empty POSIX-style relative path")
    if any(part in {"", ".", ".."} for part in value.split("/")):
        raise ContractError(f"{label} must not contain empty or dot segments: {value}")
    path = PurePosixPath(value)
    if path.is_absolute() or any(part in {"", ".", ".."} for part in path.parts):
        raise ContractError(
            f"{label} must not be absolute or contain dot segments: {value}"
        )
    return path


def safe_git_name(value: str, label: str) -> str:
    if (
        not isinstance(value, str)
        or not SAFE_GIT_NAME.fullmatch(value)
        or value.startswith("-")
        or ".." in value
        or "//" in value
        or "@{" in value
        or value.endswith(("/", "."))
    ):
        raise ContractError(f"unsafe {label}: {value}")
    return value


def manifest_path(repo: Path, value: str | None) -> Path:
    relative = safe_relative(value or str(DEFAULT_MANIFEST), "manifest path")
    path = repo.joinpath(*relative.parts)
    ensure_no_link_components(repo, path, "manifest path")
    return path


def validate_manifest_payload(repo: Path, payload: dict[str, Any]) -> dict[str, Any]:
    expected = {
        "schema_version",
        "repository",
        "host",
        "remote",
        "base_branch",
        "push_remote",
        "rules_file",
        "rules_sha256",
        "runtime_root",
        "worktree_root",
        "autonomy",
        "created_at",
    }
    extra = set(payload) - expected
    missing = expected - set(payload)
    if missing or extra:
        raise ContractError(
            f"manifest keys differ from schema; missing={sorted(missing)} extra={sorted(extra)}"
        )
    if payload["schema_version"] != SCHEMA_VERSION:
        raise ContractError("unsupported manifest schema_version")
    if not isinstance(payload["repository"], str) or not SAFE_REPOSITORY.fullmatch(
        payload["repository"]
    ):
        raise ContractError("repository must be OWNER/REPO")
    if not isinstance(payload["host"], str) or not SAFE_HOST.fullmatch(payload["host"]):
        raise ContractError("host is invalid")
    for key in ("remote", "base_branch", "push_remote"):
        if not isinstance(payload[key], str):
            raise ContractError(f"{key} must be a string")
        safe_git_name(payload[key], key)
    rules_relative = safe_relative(payload["rules_file"], "rules_file")
    runtime_relative = safe_relative(payload["runtime_root"], "runtime_root")
    if runtime_relative.parts[0] == ".codex":
        raise ContractError("runtime_root must stay outside protected .codex")
    rules_path = repo.joinpath(*rules_relative.parts)
    ensure_no_link_components(repo, rules_path, "rules_file")
    if not isinstance(payload["rules_sha256"], str) or not re.fullmatch(
        r"[a-f0-9]{64}", payload["rules_sha256"]
    ):
        raise ContractError("rules_sha256 must be a lowercase SHA-256 digest")
    if digest_file(rules_path) != payload["rules_sha256"]:
        raise ContractError("rules file hash does not match manifest")
    runtime_path = repo.joinpath(*runtime_relative.parts)
    ensure_no_link_components(repo, runtime_path, "runtime_root")
    worktree_root = payload["worktree_root"]
    if worktree_root is not None:
        worktree_relative = safe_relative(worktree_root, "worktree_root")
        worktree_path = repo.parent.joinpath(*worktree_relative.parts)
        ensure_no_link_components(repo.parent, worktree_path, "worktree_root")
    autonomy = payload["autonomy"]
    if not isinstance(autonomy, dict) or set(autonomy) != {
        "max_items_per_cycle",
        "max_minutes_per_cycle",
        "execute_created_issue_same_cycle",
        "read_retry_limit",
    }:
        raise ContractError("autonomy settings differ from schema")
    for key in ("max_items_per_cycle", "max_minutes_per_cycle", "read_retry_limit"):
        value = autonomy[key]
        if not isinstance(value, int) or isinstance(value, bool) or value < 1:
            raise ContractError(f"{key} must be a positive integer")
    if autonomy["read_retry_limit"] < 2:
        raise ContractError("read_retry_limit must allow the sandbox fallback attempt")
    if not isinstance(autonomy["execute_created_issue_same_cycle"], bool):
        raise ContractError("execute_created_issue_same_cycle must be boolean")
    parse_time(payload["created_at"])
    return payload


def load_manifest(repo: Path, value: str | None) -> tuple[Path, dict[str, Any]]:
    path = manifest_path(repo, value)
    payload = load_json(path)
    return path, validate_manifest_payload(repo, payload)


def manifest_digest(path: Path) -> str:
    return digest_file(path)


def command_manifest_init(args: argparse.Namespace) -> dict[str, Any]:
    repo = repository_root(args.repo_root)
    output = manifest_path(repo, args.manifest)
    rules_relative = safe_relative(args.rules_file, "rules_file")
    rules_path = repo.joinpath(*rules_relative.parts)
    ensure_no_link_components(repo, rules_path, "rules_file")
    safe_git_name(args.remote, "remote")
    safe_git_name(args.base_branch, "base_branch")
    safe_git_name(args.push_remote, "push_remote")
    if not SAFE_REPOSITORY.fullmatch(args.repository):
        raise ContractError("repository must be OWNER/REPO")
    if not SAFE_HOST.fullmatch(args.host):
        raise ContractError("host is invalid")
    runtime = safe_relative(args.runtime_root, "runtime_root")
    if runtime.parts[0] == ".codex":
        raise ContractError("runtime_root must stay outside protected .codex")
    worktree_root = None
    if args.worktree_root:
        worktree_root = str(safe_relative(args.worktree_root, "worktree_root"))
    payload = {
        "schema_version": SCHEMA_VERSION,
        "repository": args.repository,
        "host": args.host,
        "remote": args.remote,
        "base_branch": args.base_branch,
        "push_remote": args.push_remote,
        "rules_file": str(rules_relative),
        "rules_sha256": digest_file(rules_path),
        "runtime_root": str(runtime),
        "worktree_root": worktree_root,
        "autonomy": {
            "max_items_per_cycle": args.max_items,
            "max_minutes_per_cycle": args.max_minutes,
            "execute_created_issue_same_cycle": args.execute_created_issue_same_cycle,
            "read_retry_limit": args.read_retry_limit,
        },
        "created_at": format_time(utc_now()),
    }
    validate_manifest_payload(repo, payload)
    ensure_no_link_components(repo, output.parent, "manifest parent")
    atomic_write_json(output, payload, create_only=True)
    ensure_no_link_components(repo, output, "manifest path")
    return {"ok": True, "manifest": str(output), "config": payload}


def command_manifest_validate(args: argparse.Namespace) -> dict[str, Any]:
    repo = repository_root(args.repo_root)
    path, payload = load_manifest(repo, args.manifest)
    return {
        "ok": True,
        "manifest": str(path),
        "manifest_sha256": manifest_digest(path),
        "config": payload,
    }


def cycle_runtime_root(repo: Path, manifest: dict[str, Any]) -> Path:
    relative = safe_relative(manifest["runtime_root"], "runtime_root")
    root = repo.joinpath(*relative.parts)
    ensure_no_link_components(repo, root, "runtime_root")
    if root.exists() and not root.is_dir():
        raise ContractError("runtime_root exists but is not a directory")
    return root


def normalize_issue(value: str) -> tuple[int | None, str]:
    if value == "explore":
        return None, "explore"
    if not value.isdigit() or int(value) < 1:
        raise ContractError("issue must be a positive integer or 'explore'")
    issue = int(value)
    return issue, f"issue{issue}"


def validate_head(value: str) -> str:
    if not isinstance(value, str) or not SAFE_COMMIT.fullmatch(value):
        raise ContractError("head must be a full lowercase Git object ID")
    return value


def create_cycle_id(issue_slug: str, now: datetime) -> str:
    return f"{now.strftime('%Y%m%dT%H%M%SZ')}-{issue_slug}-{secrets.token_hex(4)}"


def validate_cycle_id(value: str) -> str:
    if not isinstance(value, str) or not SAFE_CYCLE.fullmatch(value):
        raise ContractError(f"invalid cycle_id: {value}")
    return value


def validate_cycle_owner(
    repo: Path,
    manifest: dict[str, Any],
    cycle_name: str,
    owner: dict[str, Any],
) -> None:
    owner_keys = {
        "schema_version",
        "cycle_id",
        "repository",
        "worktree_root",
        "issue",
        "agent",
        "created_at",
    }
    if set(owner) != owner_keys:
        raise ContractError("cycle owner differs from schema")
    if owner["schema_version"] != SCHEMA_VERSION:
        raise ContractError("cycle owner uses an unsupported schema_version")
    if owner["cycle_id"] != cycle_name:
        raise ContractError("cycle owner identity does not match directory")
    if owner["repository"] != manifest["repository"]:
        raise ContractError("cycle repository does not match manifest")
    if (
        not isinstance(owner["worktree_root"], str)
        or Path(owner["worktree_root"]).resolve(strict=False) != repo
    ):
        raise ContractError("cycle worktree does not match current repository root")
    if owner["issue"] is not None and (
        not isinstance(owner["issue"], int)
        or isinstance(owner["issue"], bool)
        or owner["issue"] < 1
    ):
        raise ContractError("owner issue is invalid")
    if not isinstance(owner["agent"], str) or not SAFE_AGENT.fullmatch(owner["agent"]):
        raise ContractError("owner agent is invalid")
    parse_time(owner["created_at"])


def validate_cycle_documents(
    repo: Path,
    manifest: dict[str, Any],
    cycle_name: str,
    owner: dict[str, Any],
    state: dict[str, Any],
    *,
    require_current_budget: bool = True,
) -> None:
    state_keys = {
        "schema_version",
        "cycle_id",
        "manifest_sha256",
        "origin",
        "issue",
        "agent",
        "head_before",
        "stage",
        "resume_stage",
        "created_at",
        "updated_at",
        "budget",
        "completed_items",
        "operations",
        "history",
    }
    validate_cycle_owner(repo, manifest, cycle_name, owner)
    if set(state) != state_keys:
        raise ContractError("cycle documents differ from schema")
    if state["schema_version"] != SCHEMA_VERSION:
        raise ContractError("cycle documents use an unsupported schema_version")
    if state["cycle_id"] != cycle_name:
        raise ContractError("cycle identity does not match directory")

    if state["origin"] not in {"issue", "explore"}:
        raise ContractError("cycle origin is invalid")
    if not isinstance(state["manifest_sha256"], str) or not re.fullmatch(
        r"[a-f0-9]{64}", state["manifest_sha256"]
    ):
        raise ContractError("cycle manifest_sha256 is invalid")
    if state["issue"] is not None and (
        not isinstance(state["issue"], int)
        or isinstance(state["issue"], bool)
        or state["issue"] < 1
    ):
        raise ContractError("cycle issue is invalid")
    if state["origin"] == "issue" and state["issue"] is None:
        raise ContractError("issue-origin cycle has no issue")
    if state["agent"] != owner["agent"]:
        raise ContractError("cycle agent does not match owner")
    validate_head(state["head_before"])
    if state["stage"] not in BASE_TRANSITIONS:
        raise ContractError("cycle has an unknown stage")
    if (
        state["resume_stage"] is not None
        and state["resume_stage"] not in BASE_TRANSITIONS
    ):
        raise ContractError("cycle has an unknown resume stage")
    if state["stage"] in {"blocked", "reconcile_required"}:
        if state["resume_stage"] in {None, "blocked", "reconcile_required"}:
            raise ContractError("recoverable cycle has no valid resume stage")
    elif state["resume_stage"] is not None:
        raise ContractError("non-recovery cycle unexpectedly has a resume stage")
    parse_time(state["created_at"])
    parse_time(state["updated_at"])
    if state["created_at"] != owner["created_at"]:
        raise ContractError("cycle creation timestamps do not match")
    if require_current_budget and state["budget"] != manifest["autonomy"]:
        raise ContractError("cycle budget does not match manifest")

    if not isinstance(state["completed_items"], list):
        raise ContractError("completed_items must be an array")
    completed_issues = set()
    for item in state["completed_items"]:
        if not isinstance(item, dict) or set(item) != {"issue", "completed_at"}:
            raise ContractError("completed item differs from schema")
        issue = item["issue"]
        if (
            not isinstance(issue, int)
            or isinstance(issue, bool)
            or issue < 1
            or issue in completed_issues
        ):
            raise ContractError("completed item issue is invalid or duplicated")
        completed_issues.add(issue)
        parse_time(item["completed_at"])

    if not isinstance(state["operations"], list):
        raise ContractError("operations must be an array")
    operation_ids = set()
    operation_keys = {
        "id",
        "sequence",
        "kind",
        "target",
        "status",
        "attempts",
        "marker",
        "remote_id",
        "created_at",
        "updated_at",
    }
    for expected_sequence, operation in enumerate(state["operations"], start=1):
        if not isinstance(operation, dict) or set(operation) != operation_keys:
            raise ContractError("operation differs from schema")
        operation_id = operation["id"]
        if (
            not isinstance(operation_id, str)
            or not SAFE_OPERATION_ID.fullmatch(operation_id)
            or operation_id in operation_ids
        ):
            raise ContractError("operation ID is invalid or duplicated")
        operation_ids.add(operation_id)
        if operation["sequence"] != expected_sequence:
            raise ContractError("operation sequence is invalid")
        if operation["kind"] not in OPERATION_KINDS:
            raise ContractError("operation kind is invalid")
        if (
            not isinstance(operation["target"], str)
            or not operation["target"]
            or len(operation["target"]) > 300
            or "\n" in operation["target"]
        ):
            raise ContractError("operation target is invalid")
        if operation["status"] not in {"pending", *OPERATION_RESULTS}:
            raise ContractError("operation status is invalid")
        if (
            not isinstance(operation["attempts"], int)
            or isinstance(operation["attempts"], bool)
            or operation["attempts"] < 1
        ):
            raise ContractError("operation attempts is invalid")
        expected_marker = (
            None
            if operation["kind"] == "read"
            else operation_marker(cycle_name, operation_id)
        )
        if operation["marker"] != expected_marker:
            raise ContractError("operation marker is invalid")
        if operation["remote_id"] is not None and (
            not isinstance(operation["remote_id"], str)
            or not operation["remote_id"]
            or len(operation["remote_id"]) > 300
            or "\n" in operation["remote_id"]
        ):
            raise ContractError("operation remote_id is invalid")
        if (
            operation["status"] == "confirmed"
            and operation["kind"] != "read"
            and operation["remote_id"] is None
        ):
            raise ContractError("confirmed write-like operation has no remote evidence")
        parse_time(operation["created_at"])
        parse_time(operation["updated_at"])

    if not isinstance(state["history"], list) or not state["history"]:
        raise ContractError("history must be a non-empty array")
    for event in state["history"]:
        if not isinstance(event, dict) or set(event) != {"stage", "at", "note"}:
            raise ContractError("history event differs from schema")
        if event["stage"] not in BASE_TRANSITIONS or not isinstance(event["note"], str):
            raise ContractError("history event is invalid")
        parse_time(event["at"])


def command_cycle_init(args: argparse.Namespace) -> dict[str, Any]:
    repo = repository_root(args.repo_root)
    manifest_file, manifest = load_manifest(repo, args.manifest)
    if not SAFE_AGENT.fullmatch(args.agent):
        raise ContractError("agent must be a public-safe identifier")
    issue, issue_slug = normalize_issue(args.issue)
    validate_head(args.head)
    now = utc_now()
    cycle_id = create_cycle_id(issue_slug, now)
    runtime_root = cycle_runtime_root(repo, manifest)
    runtime_root.mkdir(parents=True, exist_ok=True)
    ensure_no_link_components(repo, runtime_root, "runtime_root")
    cycle_dir = runtime_root / cycle_id
    cycle_dir.mkdir(exist_ok=False)
    ensure_no_link_components(repo, cycle_dir, "cycle directory")
    created_at = format_time(now)
    owner = {
        "schema_version": SCHEMA_VERSION,
        "cycle_id": cycle_id,
        "repository": manifest["repository"],
        "worktree_root": str(repo),
        "issue": issue,
        "agent": args.agent,
        "created_at": created_at,
    }
    state = {
        "schema_version": SCHEMA_VERSION,
        "cycle_id": cycle_id,
        "manifest_sha256": manifest_digest(manifest_file),
        "origin": "explore" if issue is None else "issue",
        "issue": issue,
        "agent": args.agent,
        "head_before": args.head,
        "stage": "created",
        "resume_stage": None,
        "created_at": created_at,
        "updated_at": created_at,
        "budget": manifest["autonomy"],
        "completed_items": [],
        "operations": [],
        "history": [
            {"stage": "created", "at": created_at, "note": "cycle initialized"}
        ],
    }
    atomic_write_json(cycle_dir / "owner.json", owner, create_only=True)
    atomic_write_json(cycle_dir / "state.json", state, create_only=True)
    return {
        "ok": True,
        "cycle_id": cycle_id,
        "cycle_dir": str(cycle_dir),
        "state": state,
    }


def load_cycle(
    repo: Path,
    manifest_file: Path,
    manifest: dict[str, Any],
    cycle_value: str,
    *,
    allow_stale_manifest: bool = False,
) -> tuple[Path, dict[str, Any], dict[str, Any]]:
    runtime_root = cycle_runtime_root(repo, manifest)
    candidate_input = Path(cycle_value)
    if not candidate_input.is_absolute():
        candidate_input = repo / candidate_input
    ensure_no_link_components(runtime_root, candidate_input, "cycle directory")
    candidate = candidate_input.resolve(strict=False)
    if candidate.parent != runtime_root.resolve(strict=True):
        raise ContractError("cycle directory must be a direct child of runtime_root")
    validate_cycle_id(candidate.name)
    owner = load_json(candidate / "owner.json")
    state = load_json(candidate / "state.json")
    validate_cycle_documents(
        repo,
        manifest,
        candidate.name,
        owner,
        state,
        require_current_budget=not allow_stale_manifest,
    )
    if (
        not allow_stale_manifest
        and state.get("manifest_sha256") != manifest_digest(manifest_file)
    ):
        raise ContractError(
            "manifest changed after cycle creation; reconcile setup first"
        )
    return candidate, owner, state


def cycle_context(
    args: argparse.Namespace,
) -> tuple[Path, Path, dict[str, Any], Path, dict[str, Any]]:
    repo = repository_root(args.repo_root)
    manifest_file, manifest = load_manifest(repo, args.manifest)
    cycle_dir, _, state = load_cycle(repo, manifest_file, manifest, args.cycle_dir)
    return repo, manifest_file, manifest, cycle_dir, state


def save_state(repo: Path, cycle_dir: Path, state: dict[str, Any]) -> None:
    state["updated_at"] = format_time(utc_now())
    ensure_no_link_components(repo, cycle_dir, "cycle directory")
    atomic_write_json(cycle_dir / "state.json", state)
    ensure_no_link_components(repo, cycle_dir, "cycle directory")


def command_cycle_show(args: argparse.Namespace) -> dict[str, Any]:
    _, _, _, cycle_dir, state = cycle_context(args)
    return {"ok": True, "cycle_dir": str(cycle_dir), "state": state}


def command_cycle_list(args: argparse.Namespace) -> dict[str, Any]:
    repo = repository_root(args.repo_root)
    manifest_file, manifest = load_manifest(repo, args.manifest)
    runtime_root = cycle_runtime_root(repo, manifest)
    if not runtime_root.exists():
        return {"ok": True, "cycles": []}
    cycles = []
    for candidate in sorted(runtime_root.iterdir()):
        if not SAFE_CYCLE.fullmatch(candidate.name):
            continue
        if not candidate.is_dir():
            raise ContractError(f"cycle path is not a directory: {candidate.name}")
        ensure_no_link_components(runtime_root, candidate, "cycle directory")
        try:
            owner = load_json(candidate / "owner.json")
            validate_cycle_owner(repo, manifest, candidate.name, owner)
        except ContractError as exc:
            raise ContractError(
                f"invalid cycle directory {candidate.name}: {exc}"
            ) from exc
        if args.agent and owner["agent"] != args.agent:
            continue
        try:
            _, owner, state = load_cycle(
                repo,
                manifest_file,
                manifest,
                str(candidate),
                allow_stale_manifest=True,
            )
        except ContractError as exc:
            raise ContractError(
                f"invalid cycle directory {candidate.name}: {exc}"
            ) from exc
        if args.active_only and state["stage"] in TERMINAL_STAGES:
            continue
        if args.active_only:
            if state["manifest_sha256"] != manifest_digest(manifest_file):
                raise ContractError(
                    f"active cycle {candidate.name} was created under a different "
                    "manifest; reconcile that agent's cycle first"
                )
            if state["budget"] != manifest["autonomy"]:
                raise ContractError(
                    f"active cycle {candidate.name} budget differs from manifest"
                )
        cycles.append(
            {
                "cycle_id": candidate.name,
                "cycle_dir": str(candidate),
                "issue": state["issue"],
                "agent": state["agent"],
                "stage": state["stage"],
                "updated_at": state["updated_at"],
            }
        )
    cycles.sort(key=lambda item: (item["updated_at"], item["cycle_id"]))
    return {"ok": True, "cycles": cycles}


def allowed_transition(state: dict[str, Any], target: str) -> bool:
    current = state["stage"]
    if current in {"blocked", "reconcile_required"}:
        return target in {state.get("resume_stage"), "complete"}
    return target in BASE_TRANSITIONS[current]


def append_history(state: dict[str, Any], stage: str, note: str | None) -> None:
    state["history"].append(
        {"stage": stage, "at": format_time(utc_now()), "note": note or ""}
    )


def command_transition(args: argparse.Namespace) -> dict[str, Any]:
    repo, _, _, cycle_dir, state = cycle_context(args)
    current = state["stage"]
    if current != args.expect:
        raise ContractError(
            f"stage compare-and-set failed: expected {args.expect}, found {current}"
        )
    if args.to not in BASE_TRANSITIONS:
        raise ContractError(f"unknown target stage: {args.to}")
    if not allowed_transition(state, args.to):
        raise ContractError(f"invalid stage transition: {current} -> {args.to}")
    if (
        args.to == "complete"
        and state["issue"] is not None
        and not any(
            item["issue"] == state["issue"] for item in state["completed_items"]
        )
    ):
        raise ContractError("complete the current issue before completing the cycle")
    if args.to in {"blocked", "reconcile_required"} and current != args.to:
        state["resume_stage"] = current
    elif current in {"blocked", "reconcile_required"}:
        state["resume_stage"] = None
    state["stage"] = args.to
    append_history(state, args.to, args.note)
    save_state(repo, cycle_dir, state)
    return {"ok": True, "cycle_dir": str(cycle_dir), "state": state}


def command_adopt_created_issue(args: argparse.Namespace) -> dict[str, Any]:
    repo, _, _, cycle_dir, state = cycle_context(args)
    if state["origin"] != "explore" or state["issue"] is not None:
        raise ContractError("cycle did not originate as an unassigned exploration")
    if state["stage"] != "exploring":
        raise ContractError("created issue can only be adopted from exploring stage")
    issue, _ = normalize_issue(args.issue)
    if issue is None:
        raise ContractError("adopted issue must be a positive integer")
    state["issue"] = issue
    state["stage"] = "issue_created"
    append_history(state, "issue_created", args.note or f"adopted issue {issue}")
    save_state(repo, cycle_dir, state)
    return {
        "ok": True,
        "continue_same_cycle": state["budget"]["execute_created_issue_same_cycle"],
        "state": state,
    }


def operation_marker(cycle_id: str, operation_id: str) -> str:
    return f"<!-- github-issue-collaboration cycle={cycle_id} op={operation_id} -->"


def command_prepare_operation(args: argparse.Namespace) -> dict[str, Any]:
    repo, _, _, cycle_dir, state = cycle_context(args)
    if args.kind not in OPERATION_KINDS:
        raise ContractError(f"unknown operation kind: {args.kind}")
    if not args.target or len(args.target) > 300 or "\n" in args.target:
        raise ContractError("operation target must be a short single-line identifier")
    for operation in state["operations"]:
        if operation["kind"] == args.kind and operation["target"] == args.target:
            return {
                "ok": True,
                "reused": True,
                "operation": operation,
                "marker": operation.get("marker"),
            }
    sequence = len(state["operations"]) + 1
    operation_id = digest_bytes(
        f"{state['cycle_id']}:{sequence}:{args.kind}:{args.target}".encode("utf-8")
    )[:16]
    marker = (
        None
        if args.kind == "read"
        else operation_marker(state["cycle_id"], operation_id)
    )
    operation = {
        "id": operation_id,
        "sequence": sequence,
        "kind": args.kind,
        "target": args.target,
        "status": "pending",
        "attempts": 1,
        "marker": marker,
        "remote_id": None,
        "created_at": format_time(utc_now()),
        "updated_at": format_time(utc_now()),
    }
    state["operations"].append(operation)
    save_state(repo, cycle_dir, state)
    return {"ok": True, "reused": False, "operation": operation, "marker": marker}


def find_operation(state: dict[str, Any], operation_id: str) -> dict[str, Any]:
    matches = [
        operation
        for operation in state["operations"]
        if operation["id"] == operation_id
    ]
    if len(matches) != 1:
        raise ContractError(f"operation not found uniquely: {operation_id}")
    return matches[0]


def command_resolve_operation(args: argparse.Namespace) -> dict[str, Any]:
    repo, _, _, cycle_dir, state = cycle_context(args)
    if args.result not in OPERATION_RESULTS:
        raise ContractError(f"invalid operation result: {args.result}")
    operation = find_operation(state, args.operation)
    current = operation["status"]
    if current == "confirmed":
        if args.result != "confirmed" or args.remote_id != operation["remote_id"]:
            raise ContractError("confirmed operation evidence is immutable")
        return {"ok": True, "reused": True, "operation": operation}
    if current == "absent" and args.result == "uncertain":
        raise ContractError("reconciled absent operation cannot become uncertain")
    if (
        args.result == "confirmed"
        and operation["kind"] != "read"
        and not args.remote_id
    ):
        raise ContractError(
            "confirmed write-like operation requires remote_id evidence"
        )
    if args.remote_id is not None and (
        not args.remote_id or len(args.remote_id) > 300 or "\n" in args.remote_id
    ):
        raise ContractError("remote_id must be a short single-line identifier")
    operation["status"] = args.result
    operation["remote_id"] = args.remote_id
    operation["updated_at"] = format_time(utc_now())
    save_state(repo, cycle_dir, state)
    return {"ok": True, "operation": operation}


def command_retry_operation(args: argparse.Namespace) -> dict[str, Any]:
    repo, _, _, cycle_dir, state = cycle_context(args)
    operation = find_operation(state, args.operation)
    if operation["status"] != "absent":
        raise ContractError("only a reconciled-absent operation may be retried")
    retry_limit = {
        "read": state["budget"]["read_retry_limit"],
        "state-set": 3,
        "create": 2,
        "comment": 2,
        "push": 2,
        "merge": 2,
    }[operation["kind"]]
    if operation["attempts"] >= retry_limit:
        raise ContractError("operation retry limit is exhausted")
    operation["status"] = "pending"
    operation["attempts"] += 1
    operation["updated_at"] = format_time(utc_now())
    save_state(repo, cycle_dir, state)
    return {"ok": True, "operation": operation, "marker": operation.get("marker")}


def retry_decision(
    kind: str, attempt: int, sandbox_limited: bool, reconciliation: str, read_limit: int
) -> dict[str, Any]:
    if kind not in OPERATION_KINDS:
        raise ContractError(f"unknown operation kind: {kind}")
    if attempt < 1:
        raise ContractError("attempt must be positive")
    if read_limit < 2:
        raise ContractError("read_retry_limit must allow the sandbox fallback attempt")
    if reconciliation not in {"none", "unknown", "absent", "confirmed"}:
        raise ContractError("invalid reconciliation state")
    if reconciliation == "confirmed":
        return {
            "action": "continue",
            "reason": "effect_confirmed",
            "backoff_seconds": 0,
        }
    if kind == "read":
        if sandbox_limited and attempt == 1:
            return {
                "action": "retry_outside_sandbox",
                "reason": "sandbox_may_block_read",
                "backoff_seconds": 0,
            }
        if attempt < read_limit:
            return {
                "action": "retry_read",
                "reason": "bounded_transient_read_failure",
                "backoff_seconds": min(2 ** (attempt - 1), 8),
            }
        return {"action": "stop", "reason": "read_retry_limit", "backoff_seconds": 0}
    if reconciliation in {"none", "unknown"}:
        return {
            "action": "reconcile",
            "reason": "write_effect_unknown",
            "backoff_seconds": 0,
        }
    if kind == "state-set" and attempt < 3:
        return {
            "action": "retry_after_absence",
            "reason": "idempotent_state_still_absent",
            "backoff_seconds": min(2 ** (attempt - 1), 4),
        }
    if kind in {"create", "comment", "push", "merge"} and attempt < 2:
        return {
            "action": "retry_after_absence",
            "reason": "marker_or_remote_ref_absent",
            "backoff_seconds": 1,
        }
    return {"action": "stop", "reason": "write_retry_limit", "backoff_seconds": 0}


def command_retry_plan(args: argparse.Namespace) -> dict[str, Any]:
    decision = retry_decision(
        args.kind,
        args.attempt,
        args.sandbox_limited,
        args.reconciliation,
        args.read_retry_limit,
    )
    return {"ok": True, "kind": args.kind, "attempt": args.attempt, **decision}


def command_claim_winner(args: argparse.Namespace) -> dict[str, Any]:
    try:
        claims = json.loads(Path(args.claims_file).read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as exc:
        raise ContractError("cannot read claims JSON") from exc
    if not isinstance(claims, list) or not claims:
        raise ContractError("claims JSON must be a non-empty array")
    normalized = []
    seen = set()
    for claim in claims:
        if not isinstance(claim, dict) or set(claim) != {"cycle_id", "created_at"}:
            raise ContractError("each claim must contain only cycle_id and created_at")
        cycle_id = validate_cycle_id(claim["cycle_id"])
        if cycle_id in seen:
            raise ContractError(f"duplicate cycle_id in claims: {cycle_id}")
        seen.add(cycle_id)
        created_at = parse_time(claim["created_at"])
        normalized.append((created_at, cycle_id, claim["created_at"]))
    normalized.sort(key=lambda item: (item[0], item[1]))
    winner = normalized[0]
    if args.current_cycle is not None:
        validate_cycle_id(args.current_cycle)
    current_wins = args.current_cycle is None or args.current_cycle == winner[1]
    return {
        "ok": True,
        "winner": {"cycle_id": winner[1], "created_at": winner[2]},
        "current_cycle_wins": current_wins,
    }


def budget_decision(state: dict[str, Any], now: datetime) -> dict[str, Any]:
    stage = state["stage"]
    if stage in TERMINAL_STAGES:
        return {"continue": False, "reason": "cycle_complete"}
    if stage in WAITING_STAGES:
        return {"continue": False, "reason": stage}
    budget = state["budget"]
    elapsed_minutes = max(
        0.0, (now - parse_time(state["created_at"])).total_seconds() / 60.0
    )
    if len(state["completed_items"]) >= budget["max_items_per_cycle"]:
        return {
            "continue": False,
            "reason": "item_budget_exhausted",
            "elapsed_minutes": round(elapsed_minutes, 3),
        }
    if elapsed_minutes >= budget["max_minutes_per_cycle"]:
        return {
            "continue": False,
            "reason": "time_budget_exhausted",
            "elapsed_minutes": round(elapsed_minutes, 3),
        }
    if (
        state["origin"] == "explore"
        and state["issue"] is not None
        and not budget["execute_created_issue_same_cycle"]
        and not state["completed_items"]
    ):
        return {
            "continue": False,
            "reason": "same_cycle_execution_disabled",
            "elapsed_minutes": round(elapsed_minutes, 3),
        }
    return {
        "continue": True,
        "reason": "within_budget",
        "elapsed_minutes": round(elapsed_minutes, 3),
        "remaining_items": budget["max_items_per_cycle"]
        - len(state["completed_items"]),
    }


def command_budget(args: argparse.Namespace) -> dict[str, Any]:
    _, _, _, _, state = cycle_context(args)
    now = parse_time(args.now) if args.now else utc_now()
    return {"ok": True, **budget_decision(state, now)}


def command_complete_item(args: argparse.Namespace) -> dict[str, Any]:
    repo, _, _, cycle_dir, state = cycle_context(args)
    issue, _ = normalize_issue(args.issue)
    if issue is None:
        raise ContractError("completed item must be an issue number")
    if state["stage"] != "reported":
        raise ContractError("an item can only be completed from reported stage")
    if state["issue"] != issue:
        raise ContractError("completed issue does not match the current cycle item")
    existing = [item for item in state["completed_items"] if item["issue"] == issue]
    if existing:
        return {"ok": True, "reused": True, "item": existing[0], "state": state}
    item = {"issue": issue, "completed_at": format_time(utc_now())}
    state["completed_items"].append(item)
    save_state(repo, cycle_dir, state)
    return {"ok": True, "reused": False, "item": item, "state": state}


def command_next_item(args: argparse.Namespace) -> dict[str, Any]:
    repo, _, _, cycle_dir, state = cycle_context(args)
    if state["stage"] != "reported":
        raise ContractError("next item can only start from reported stage")
    current_issue = state["issue"]
    if current_issue is None or not any(
        item["issue"] == current_issue for item in state["completed_items"]
    ):
        raise ContractError("complete the current issue before starting the next item")
    decision = budget_decision(state, utc_now())
    if not decision["continue"]:
        raise ContractError(
            f"cycle budget does not allow another item: {decision['reason']}"
        )
    issue, _ = normalize_issue(args.issue)
    if issue is None:
        raise ContractError("next item must be an issue number")
    if issue == current_issue or any(
        item["issue"] == issue for item in state["completed_items"]
    ):
        raise ContractError("next issue is already current or completed")
    validate_head(args.head)
    state["issue"] = issue
    state["head_before"] = args.head
    state["stage"] = "created"
    state["resume_stage"] = None
    append_history(state, "created", args.note or f"started next issue {issue}")
    save_state(repo, cycle_dir, state)
    return {"ok": True, "state": state, "budget": budget_decision(state, utc_now())}


def slugify(value: str) -> str:
    slug = re.sub(r"[^a-z0-9]+", "-", value.lower()).strip("-")
    if not slug:
        raise ContractError("slug must contain an ASCII letter or digit")
    return slug[:48].rstrip("-")


def command_merge_plan(args: argparse.Namespace) -> dict[str, Any]:
    repo = repository_root(args.repo_root)
    _, manifest = load_manifest(repo, args.manifest)
    if args.pr < 1:
        raise ContractError("pull request number must be positive")
    base = safe_git_name(args.base, "pull request base branch")
    if base != manifest["base_branch"]:
        raise ContractError("pull request base branch does not match manifest")
    head_branch = safe_git_name(args.head_branch, "pull request head branch")
    expected_head_branch = safe_git_name(
        args.expected_head_branch, "expected head branch"
    )
    if head_branch != expected_head_branch:
        raise ContractError("pull request head branch does not match working branch")
    validate_head(args.head)
    validate_head(args.expected_head)
    if args.head != args.expected_head:
        raise ContractError("pull request head commit changed after verification")
    if args.state != "OPEN":
        raise ContractError("pull request is not open")
    if args.is_draft:
        raise ContractError("draft pull request cannot be merged")
    if args.cross_repository:
        raise ContractError("cross-repository pull request is outside the cycle")
    if args.mergeable != "MERGEABLE":
        raise ContractError("pull request is not currently mergeable")
    if args.merge_state_status not in {"CLEAN", "UNSTABLE", "HAS_HOOKS", "BLOCKED"}:
        raise ContractError("pull request merge state is not safe to submit")
    if args.checks != "pass":
        raise ContractError("pull request checks are not all successful or skipped")
    if args.review_decision not in {"NONE", "APPROVED"}:
        raise ContractError("pull request review requirements are not satisfied")
    allowed_methods = set(args.allowed_method)
    if args.method not in allowed_methods:
        raise ContractError("selected merge method is not enabled by the repository")
    method_flag = f"--{args.method}"
    operation_target = f"pr:{args.pr}:merge:{args.head}"
    return {
        "ok": True,
        "action": "merge_or_enqueue",
        "operation": {"kind": "merge", "target": operation_target},
        "argv": [
            "gh",
            "pr",
            "merge",
            "--match-head-commit",
            args.head,
            method_flag,
            str(args.pr),
            "--repo",
            manifest["repository"],
        ],
        "postcondition": {
            "repository": manifest["repository"],
            "pr": args.pr,
            "expected_head": args.head,
            "accepted_states": ["MERGED", "QUEUED"],
        },
    }


def command_worktree_plan(args: argparse.Namespace) -> dict[str, Any]:
    repo = repository_root(args.repo_root)
    _, manifest = load_manifest(repo, args.manifest)
    issue, _ = normalize_issue(args.issue)
    if issue is None:
        raise ContractError("worktree plan requires an issue number")
    if manifest["worktree_root"] is None:
        return {
            "ok": True,
            "auto_create": False,
            "reason": "worktree_root_not_configured",
        }
    slug = slugify(args.slug)
    root_relative = safe_relative(manifest["worktree_root"], "worktree_root")
    root = repo.parent.joinpath(*root_relative.parts)
    ensure_no_link_components(repo.parent, root, "worktree_root")
    destination = root / f"issue-{issue}-{slug}"
    ensure_no_link_components(repo.parent, destination, "worktree destination")
    branch = f"codex/issue-{issue}-{slug}"
    return {
        "ok": True,
        "auto_create": True,
        "branch": branch,
        "destination": str(destination),
        "exists": destination.exists(),
        "action": "inspect_existing" if destination.exists() else "create",
    }


def add_common(parser: argparse.ArgumentParser, *, cycle: bool = False) -> None:
    parser.add_argument("--repo-root", required=True)
    parser.add_argument("--manifest")
    if cycle:
        parser.add_argument("--cycle-dir", required=True)


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description=__doc__)
    subparsers = parser.add_subparsers(dest="command", required=True)

    manifest_init = subparsers.add_parser("manifest-init")
    add_common(manifest_init)
    manifest_init.add_argument("--repository", required=True)
    manifest_init.add_argument("--host", default="github.com")
    manifest_init.add_argument("--remote", required=True)
    manifest_init.add_argument("--base-branch", required=True)
    manifest_init.add_argument("--push-remote", required=True)
    manifest_init.add_argument("--rules-file", default=str(DEFAULT_RULES))
    manifest_init.add_argument("--runtime-root", default=str(DEFAULT_RUNTIME_ROOT))
    manifest_init.add_argument("--worktree-root")
    manifest_init.add_argument("--max-items", type=int, default=1)
    manifest_init.add_argument("--max-minutes", type=int, default=60)
    manifest_init.add_argument("--read-retry-limit", type=int, default=2)
    same_cycle = manifest_init.add_mutually_exclusive_group()
    same_cycle.add_argument(
        "--execute-created-issue-same-cycle",
        dest="execute_created_issue_same_cycle",
        action="store_true",
    )
    same_cycle.add_argument(
        "--no-execute-created-issue-same-cycle",
        dest="execute_created_issue_same_cycle",
        action="store_false",
    )
    manifest_init.set_defaults(
        execute_created_issue_same_cycle=True, handler=command_manifest_init
    )

    manifest_validate = subparsers.add_parser("manifest-validate")
    add_common(manifest_validate)
    manifest_validate.set_defaults(handler=command_manifest_validate)

    cycle_init = subparsers.add_parser("cycle-init")
    add_common(cycle_init)
    cycle_init.add_argument("--issue", required=True)
    cycle_init.add_argument("--agent", required=True)
    cycle_init.add_argument("--head", required=True)
    cycle_init.set_defaults(handler=command_cycle_init)

    cycle_show = subparsers.add_parser("cycle-show")
    add_common(cycle_show, cycle=True)
    cycle_show.set_defaults(handler=command_cycle_show)

    cycle_list = subparsers.add_parser("cycle-list")
    add_common(cycle_list)
    cycle_list.add_argument("--agent")
    cycle_list.add_argument("--active-only", action="store_true")
    cycle_list.set_defaults(handler=command_cycle_list)

    transition = subparsers.add_parser("transition")
    add_common(transition, cycle=True)
    transition.add_argument("--expect", required=True)
    transition.add_argument("--to", required=True)
    transition.add_argument("--note")
    transition.set_defaults(handler=command_transition)

    adopt = subparsers.add_parser("adopt-created-issue")
    add_common(adopt, cycle=True)
    adopt.add_argument("--issue", required=True)
    adopt.add_argument("--note")
    adopt.set_defaults(handler=command_adopt_created_issue)

    prepare = subparsers.add_parser("prepare-operation")
    add_common(prepare, cycle=True)
    prepare.add_argument("--kind", required=True, choices=sorted(OPERATION_KINDS))
    prepare.add_argument("--target", required=True)
    prepare.set_defaults(handler=command_prepare_operation)

    resolve = subparsers.add_parser("resolve-operation")
    add_common(resolve, cycle=True)
    resolve.add_argument("--operation", required=True)
    resolve.add_argument("--result", required=True, choices=sorted(OPERATION_RESULTS))
    resolve.add_argument("--remote-id")
    resolve.set_defaults(handler=command_resolve_operation)

    retry_operation = subparsers.add_parser("retry-operation")
    add_common(retry_operation, cycle=True)
    retry_operation.add_argument("--operation", required=True)
    retry_operation.set_defaults(handler=command_retry_operation)

    retry_plan = subparsers.add_parser("retry-plan")
    retry_plan.add_argument("--kind", required=True, choices=sorted(OPERATION_KINDS))
    retry_plan.add_argument("--attempt", type=int, required=True)
    retry_plan.add_argument("--sandbox-limited", action="store_true")
    retry_plan.add_argument(
        "--reconciliation",
        choices=["none", "unknown", "absent", "confirmed"],
        default="none",
    )
    retry_plan.add_argument("--read-retry-limit", type=int, default=2)
    retry_plan.set_defaults(handler=command_retry_plan)

    claims = subparsers.add_parser("claim-winner")
    claims.add_argument("--claims-file", required=True)
    claims.add_argument("--current-cycle")
    claims.set_defaults(handler=command_claim_winner)

    budget = subparsers.add_parser("budget")
    add_common(budget, cycle=True)
    budget.add_argument("--now")
    budget.set_defaults(handler=command_budget)

    complete_item = subparsers.add_parser("complete-item")
    add_common(complete_item, cycle=True)
    complete_item.add_argument("--issue", required=True)
    complete_item.set_defaults(handler=command_complete_item)

    next_item = subparsers.add_parser("next-item")
    add_common(next_item, cycle=True)
    next_item.add_argument("--issue", required=True)
    next_item.add_argument("--head", required=True)
    next_item.add_argument("--note")
    next_item.set_defaults(handler=command_next_item)

    merge_plan = subparsers.add_parser("merge-plan")
    add_common(merge_plan)
    merge_plan.add_argument("--pr", type=int, required=True)
    merge_plan.add_argument(
        "--state", choices=["OPEN", "CLOSED", "MERGED"], required=True
    )
    merge_plan.add_argument("--base", required=True)
    merge_plan.add_argument("--head-branch", required=True)
    merge_plan.add_argument("--expected-head-branch", required=True)
    merge_plan.add_argument("--head", required=True)
    merge_plan.add_argument("--expected-head", required=True)
    merge_plan.add_argument("--is-draft", action="store_true")
    merge_plan.add_argument("--cross-repository", action="store_true")
    merge_plan.add_argument(
        "--mergeable", choices=["MERGEABLE", "CONFLICTING", "UNKNOWN"], required=True
    )
    merge_plan.add_argument("--merge-state-status", required=True)
    merge_plan.add_argument(
        "--checks", choices=["pass", "pending", "fail"], required=True
    )
    merge_plan.add_argument(
        "--review-decision",
        choices=["NONE", "APPROVED", "CHANGES_REQUESTED", "REVIEW_REQUIRED"],
        required=True,
    )
    merge_plan.add_argument(
        "--method", choices=["merge", "squash", "rebase"], required=True
    )
    merge_plan.add_argument(
        "--allowed-method",
        choices=["merge", "squash", "rebase"],
        action="append",
        required=True,
    )
    merge_plan.set_defaults(handler=command_merge_plan)

    worktree = subparsers.add_parser("worktree-plan")
    add_common(worktree)
    worktree.add_argument("--issue", required=True)
    worktree.add_argument("--slug", required=True)
    worktree.set_defaults(handler=command_worktree_plan)
    return parser


def main(argv: list[str] | None = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)
    try:
        payload = args.handler(args)
    except (ContractError, OSError) as exc:
        print(
            json.dumps(
                {"ok": False, "error": str(exc)}, ensure_ascii=False, sort_keys=True
            ),
            file=sys.stderr,
        )
        return 2
    emit(payload)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
