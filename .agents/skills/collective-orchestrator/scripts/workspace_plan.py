#!/usr/bin/env python3
"""Plan a writable collective workspace without probing or changing the filesystem."""

from __future__ import annotations

import argparse
import hashlib
import json
import os
import re
import stat
import subprocess
import sys
from dataclasses import dataclass
from pathlib import Path, PurePath
from typing import Sequence


SAFE_BRANCH = re.compile(r"^(?!/)(?!.*(?:\.\.|//|@\{|\\))[A-Za-z0-9][A-Za-z0-9._/-]{0,199}$")
SAFE_COMMIT = re.compile(r"^[0-9a-f]{40}(?:[0-9a-f]{24})?$")


class ContractError(ValueError):
    """Raised when planner input or discovered repository state is unsafe."""


@dataclass(frozen=True)
class Boundary:
    path: Path
    writable: bool


@dataclass(frozen=True)
class Worktree:
    path: Path
    branch: str | None
    head: str


def _run_git(root: Path, *args: str, allow_not_repo: bool = False) -> str | None:
    result = subprocess.run(
        ["git", "--no-optional-locks", "-C", str(root), *args],
        check=False,
        capture_output=True,
        text=True,
        env={**os.environ, "LC_ALL": "C", "LANG": "C"},
    )
    if result.returncode == 0:
        return result.stdout
    if (
        allow_not_repo
        and result.returncode == 128
        and "not a git repository" in result.stderr.lower()
    ):
        return None
    message = result.stderr.strip() or result.stdout.strip() or "git command failed"
    raise ContractError(message)


def _is_reparse(path: Path) -> bool:
    if path.is_symlink():
        return True
    try:
        attributes = path.lstat().st_file_attributes
    except (AttributeError, FileNotFoundError, OSError):
        return False
    return bool(attributes & getattr(stat, "FILE_ATTRIBUTE_REPARSE_POINT", 0x400))


def _absolute_canonical(value: str | Path, label: str) -> Path:
    raw = Path(value)
    if not raw.is_absolute():
        raise ContractError(f"{label} must be an absolute path: {raw}")
    absolute = Path(os.path.abspath(raw))
    resolved = absolute.resolve(strict=False)
    if absolute != resolved:
        raise ContractError(f"{label} contains a symbolic-link or reparse component: {raw}")
    current = Path(absolute.anchor)
    for part in absolute.parts[1:]:
        current /= part
        if current.exists() or current.is_symlink():
            if _is_reparse(current):
                raise ContractError(
                    f"{label} contains a symbolic-link or reparse component: {current}"
                )
    return resolved


def _root_canonical(value: str | Path) -> Path:
    raw = Path(value)
    return _absolute_canonical(raw if raw.is_absolute() else Path.cwd() / raw, "root")


def _relative(value: str, label: str) -> Path:
    path = PurePath(value)
    if path.is_absolute() or not path.parts or any(part in {"", ".", ".."} for part in path.parts):
        raise ContractError(f"{label} must be a normalized project-relative path: {value}")
    return Path(*path.parts)


def _within(base: Path, target: Path) -> bool:
    try:
        target.relative_to(base)
        return True
    except ValueError:
        return False


def _boundaries(writable: Sequence[str], read_only: Sequence[str]) -> list[Boundary]:
    by_path: dict[Path, bool] = {}
    for values, permission, label in (
        (writable, True, "writable root"),
        (read_only, False, "read-only root"),
    ):
        for value in values:
            path = _absolute_canonical(value, label)
            prior = by_path.get(path)
            if prior is not None and prior != permission:
                raise ContractError(f"conflicting declarations for filesystem boundary: {path}")
            by_path[path] = permission
    return [Boundary(path, permission) for path, permission in by_path.items()]


def _is_declared_writable(target: Path, boundaries: Sequence[Boundary]) -> bool:
    matches = [boundary for boundary in boundaries if _within(boundary.path, target)]
    if not matches:
        return False
    depth = max(len(boundary.path.parts) for boundary in matches)
    most_specific = [boundary for boundary in matches if len(boundary.path.parts) == depth]
    permissions = {boundary.writable for boundary in most_specific}
    if len(permissions) != 1:
        raise ContractError(f"ambiguous filesystem boundary for path: {target}")
    return permissions.pop()


def _subtree_is_declared_writable(
    target: Path, boundaries: Sequence[Boundary], *, broad: bool
) -> bool:
    if not _is_declared_writable(target, boundaries):
        return False
    if not broad:
        return True
    return not any(
        not boundary.writable
        and boundary.path != target
        and _within(target, boundary.path)
        for boundary in boundaries
    )


def _required_paths(workspace: Path, relative_paths: Sequence[Path]) -> list[Path]:
    required: list[Path] = []
    for relative in relative_paths:
        candidate = workspace / relative
        canonical = _absolute_canonical(candidate, "required write path")
        if not _within(workspace, canonical):
            raise ContractError(f"required write path escapes workspace: {relative}")
        if canonical not in required:
            required.append(canonical)
    return required


def _broad_targets(
    required: Sequence[Path], relative_paths: Sequence[Path]
) -> list[tuple[Path, bool]]:
    targets: list[tuple[Path, bool]] = []
    for target, relative in zip(required, relative_paths, strict=True):
        broad = relative != Path(".gitignore") and (
            relative == Path(".collective") or not target.is_file()
        )
        targets.append((target, broad))
    return targets


def _parse_worktrees(payload: str) -> list[Worktree]:
    records: list[Worktree] = []
    current: dict[str, str] = {}
    for field in payload.split("\0"):
        if not field:
            continue
        if field.startswith("worktree ") and current:
            records.append(_worktree_record(current))
            current = {}
        key, _, value = field.partition(" ")
        current[key] = value
    if current:
        records.append(_worktree_record(current))
    return records


def _worktree_record(record: dict[str, str]) -> Worktree:
    if "worktree" not in record or "HEAD" not in record:
        raise ContractError("git worktree list returned an incomplete record")
    path = _absolute_canonical(record["worktree"], "registered worktree")
    head = record["HEAD"].lower()
    if not SAFE_COMMIT.fullmatch(head):
        raise ContractError("git worktree list returned an invalid HEAD")
    branch_value = record.get("branch")
    branch = None
    if branch_value:
        prefix = "refs/heads/"
        if not branch_value.startswith(prefix):
            raise ContractError("registered worktree has an unexpected branch ref")
        branch = branch_value[len(prefix) :]
    return Worktree(path, branch, head)


def _safe_branch(value: str) -> str:
    components = value.split("/")
    if (
        not SAFE_BRANCH.fullmatch(value)
        or value.endswith(("/", ".", ".lock"))
        or any(
            component.startswith((".", "-"))
            or component.endswith((".", ".lock"))
            for component in components
        )
    ):
        raise ContractError(f"unsafe branch name: {value}")
    return value


def _destination(worktree_root: Path, branch: str) -> Path:
    readable = re.sub(r"[^A-Za-z0-9._-]+", "-", branch).strip("-.")[:56]
    digest = hashlib.sha256(branch.encode("utf-8")).hexdigest()[:10]
    return worktree_root / f"{readable or 'collective'}-{digest}"


def _registered_destination_problem(
    source: Path, destination: Path, item: Worktree, branch: str | None
) -> str | None:
    if not destination.is_dir():
        return "registered_worktree_destination_missing"
    top_text = _run_git(
        destination, "rev-parse", "--show-toplevel", allow_not_repo=True
    )
    if top_text is None:
        return "registered_destination_is_not_git_repository"
    top = _absolute_canonical(top_text.strip(), "registered destination Git root")
    if top != destination:
        return "registered_destination_git_root_mismatch"
    source_common = _absolute_canonical(
        _run_git(
            source, "rev-parse", "--path-format=absolute", "--git-common-dir"
        ).strip(),
        "source Git common directory",
    )
    destination_common = _absolute_canonical(
        _run_git(
            destination, "rev-parse", "--path-format=absolute", "--git-common-dir"
        ).strip(),
        "destination Git common directory",
    )
    if source_common != destination_common:
        return "registered_worktree_common_git_dir_mismatch"
    current_ref = _run_git(
        destination, "rev-parse", "--symbolic-full-name", "HEAD"
    ).strip()
    expected_ref = f"refs/heads/{branch}" if branch else "HEAD"
    if current_ref != expected_ref:
        return "registered_worktree_current_branch_mismatch"
    current_head = _run_git(destination, "rev-parse", "HEAD").strip().lower()
    if current_head != item.head:
        return "registered_worktree_head_mismatch"
    return None


def _setup(reason: str, source: Path, relative_paths: Sequence[Path], **extra: object) -> dict:
    result: dict[str, object] = {
        "ok": False,
        "action": "setup_required",
        "reason": reason,
        "source_root": str(source),
        "workspace": None,
        "required_paths": [str(path) for path in relative_paths],
    }
    result.update(extra)
    return result


def _plan_workspace(
    root: str | Path,
    write_paths: Sequence[str],
    writable_roots: Sequence[str],
    read_only_roots: Sequence[str] = (),
    worktree_root: str | Path | None = None,
    branch: str | None = None,
) -> dict:
    """Return a read-only workspace plan derived from declared runtime boundaries."""
    requested_root = _root_canonical(root)
    if not requested_root.is_dir():
        raise ContractError(f"root is not an existing directory: {requested_root}")
    git_root_text = _run_git(requested_root, "rev-parse", "--show-toplevel", allow_not_repo=True)
    is_git = git_root_text is not None
    if is_git:
        source = _absolute_canonical(git_root_text.strip(), "Git repository root")
        if requested_root != source:
            raise ContractError(f"root must be the actual Git repository root: {source}")
    else:
        source = requested_root

    relative_paths = [_relative(path, "write path") for path in write_paths]
    if Path(".collective") not in relative_paths:
        relative_paths.append(Path(".collective"))
    if is_git:
        for automatic in (Path(".gitignore"),):
            if automatic not in relative_paths:
                relative_paths.append(automatic)
    boundaries = _boundaries(writable_roots, read_only_roots)
    current_required = _required_paths(source, relative_paths)
    if not writable_roots:
        return _setup("no_declared_writable_root", source, current_required)

    if worktree_root is None:
        if all(
            _subtree_is_declared_writable(path, boundaries, broad=broad)
            for path, broad in _broad_targets(current_required, relative_paths)
        ):
            result = {
                "ok": True,
                "action": "use_current",
                "reason": "all_required_paths_declared_writable",
                "source_root": str(source),
                "workspace": str(source),
                "required_paths": [str(path) for path in current_required],
                "git": is_git,
            }
            if is_git:
                result["source_dirty"] = bool(
                    _run_git(source, "status", "--porcelain=v1").strip()
                )
            return result
        return _setup("current_workspace_not_declared_writable", source, current_required)

    if not is_git:
        return _setup("worktree_requires_git_repository", source, current_required)
    approved_root = _absolute_canonical(worktree_root, "worktree root")
    head = _run_git(source, "rev-parse", "HEAD").strip().lower()
    if not SAFE_COMMIT.fullmatch(head):
        raise ContractError("source HEAD is not a full commit ID")
    dirty = bool(_run_git(source, "status", "--porcelain=v1").strip())
    selected_branch = _safe_branch(branch or f"codex/collective-{head[:12]}")
    destination = _absolute_canonical(_destination(approved_root, selected_branch), "worktree destination")
    if not _within(approved_root, destination):
        raise ContractError("worktree destination escapes the approved worktree root")
    destination_required = _required_paths(destination, relative_paths)
    target_checks = [(destination, True), *_broad_targets(destination_required, relative_paths)]
    if not all(
        _subtree_is_declared_writable(path, boundaries, broad=broad)
        for path, broad in target_checks
    ):
        return _setup(
            "worktree_destination_not_declared_writable",
            source,
            destination_required,
            branch=selected_branch,
            destination=str(destination),
            head=head,
            source_dirty=dirty,
        )

    worktree_output = _run_git(source, "worktree", "list", "--porcelain", "-z")
    worktrees = _parse_worktrees(worktree_output)
    at_destination = [item for item in worktrees if item.path == destination]
    on_branch = [item for item in worktrees if item.branch == selected_branch]
    if at_destination:
        item = at_destination[0]
        if item.branch != selected_branch:
            return _setup(
                "destination_registered_for_different_branch",
                source,
                destination_required,
                branch=selected_branch,
                destination=str(destination),
                registered_branch=item.branch,
            )
        problem = _registered_destination_problem(
            source, destination, item, selected_branch
        )
        if problem is not None:
            return _setup(
                problem,
                source,
                destination_required,
                branch=selected_branch,
                destination=str(destination),
            )
        return {
            "ok": True,
            "action": "use_worktree",
            "reason": "matching_registered_worktree",
            "source_root": str(source),
            "workspace": str(destination),
            "required_paths": [str(path) for path in destination_required],
            "branch": selected_branch,
            "head": item.head,
            "source_head": head,
            "source_dirty": dirty,
            "git": True,
        }
    if destination.exists():
        return _setup(
            "destination_exists_but_is_not_registered_worktree",
            source,
            destination_required,
            branch=selected_branch,
            destination=str(destination),
        )
    if on_branch:
        return _setup(
            "branch_already_checked_out_elsewhere",
            source,
            destination_required,
            branch=selected_branch,
            existing_workspace=str(on_branch[0].path),
        )
    branch_refs = _run_git(
        source,
        "for-each-ref",
        "--format=%(refname)",
        f"refs/heads/{selected_branch}",
    )
    if branch_refs.strip():
        return _setup(
            "branch_exists_without_matching_registered_worktree",
            source,
            destination_required,
            branch=selected_branch,
            destination=str(destination),
        )
    return {
        "ok": True,
        "action": "use_worktree",
        "reason": "create_dedicated_worktree",
        "source_root": str(source),
        "workspace": str(destination),
        "required_paths": [str(path) for path in destination_required],
        "branch": selected_branch,
        "head": head,
        "source_dirty": dirty,
        "git": True,
        "cwd": str(source),
        "argv": [
            "git",
            "worktree",
            "add",
            "-b",
            selected_branch,
            str(destination),
            head,
        ],
    }


def plan_workspace(
    root: str | Path,
    write_paths: Sequence[str],
    writable_roots: Sequence[str],
    read_only_roots: Sequence[str] = (),
    worktree_root: str | Path | None = None,
    branch: str | None = None,
    *,
    project_root: str | Path,
) -> dict:
    """Anchor location selection to the user's project, not any writable folder."""
    project = _root_canonical(project_root)
    requested = _root_canonical(root)
    if not project.is_dir():
        raise ContractError(f"project root is not an existing directory: {project}")
    if requested != project:
        project_top = _run_git(project, "rev-parse", "--show-toplevel", allow_not_repo=True)
        if project_top is None or _root_canonical(project_top.strip()) != project:
            raise ContractError("root must match the declared project root or its registered worktree")
        worktrees = _parse_worktrees(_run_git(project, "worktree", "list", "--porcelain", "-z"))
        matching = [item for item in worktrees if item.path == requested]
        if len(matching) != 1:
            raise ContractError("root is outside the declared project and its registered worktrees")
        item = matching[0]
        problem = _registered_destination_problem(project, requested, item, item.branch)
        if problem:
            raise ContractError(f"project worktree mismatch: {problem}")
    result = _plan_workspace(
        requested, write_paths, writable_roots, read_only_roots, worktree_root, branch
    )
    result["project_root"] = str(project)
    return result


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", required=True)
    parser.add_argument("--project-root", required=True, help="Actual task project from user/runtime context; never infer from skill location")
    parser.add_argument("--write-path", action="append", default=[])
    parser.add_argument("--writable-root", action="append", default=[])
    parser.add_argument("--read-only-root", action="append", default=[])
    parser.add_argument("--worktree-root")
    parser.add_argument("--branch")
    return parser


def main(argv: Sequence[str] | None = None) -> int:
    args = build_parser().parse_args(argv)
    try:
        result = plan_workspace(
            args.root,
            args.write_path,
            args.writable_root,
            args.read_only_root,
            args.worktree_root,
            args.branch,
            project_root=args.project_root,
        )
    except ContractError as exc:
        print(json.dumps({"ok": False, "error": str(exc)}, sort_keys=True), file=sys.stderr)
        return 2
    stream = sys.stdout if result["ok"] else sys.stderr
    print(json.dumps(result, sort_keys=True), file=stream)
    return 0 if result["ok"] else 3


if __name__ == "__main__":
    raise SystemExit(main())
