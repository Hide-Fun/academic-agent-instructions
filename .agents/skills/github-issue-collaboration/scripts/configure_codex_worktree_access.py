#!/usr/bin/env python3
"""Safely register the configured collaboration worktree as a writable root."""

from __future__ import annotations

import argparse
import json
import os
import re
import secrets
import shutil
import stat
import tempfile
import tomllib
from datetime import datetime, timezone
from pathlib import Path, PurePosixPath
from typing import Any


class ConfigurationError(RuntimeError):
    """Raised when the existing configuration cannot be changed safely."""


def safe_relative(value: Any, field: str) -> PurePosixPath:
    if not isinstance(value, str) or not value:
        raise ConfigurationError(f"{field} must be a non-empty relative path")
    path = PurePosixPath(value)
    if path.is_absolute() or any(part in {"", ".", ".."} for part in path.parts):
        raise ConfigurationError(f"{field} must be a normalized relative path")
    return path


def ensure_no_symlink_components(start: Path, destination: Path, label: str) -> None:
    start = start.resolve(strict=True)
    try:
        relative = destination.relative_to(start)
    except ValueError as exc:
        raise ConfigurationError(f"{label} must remain below {start}") from exc
    current = start
    for part in relative.parts:
        current = current / part
        if current.is_symlink():
            raise ConfigurationError(f"{label} contains a symbolic link: {current}")
        if not current.exists():
            break


def load_worktree_root(repo_root: Path) -> Path:
    manifest_path = repo_root / ".github" / "github-issue-collaboration.json"
    try:
        payload = json.loads(manifest_path.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as exc:
        raise ConfigurationError("cannot read the collaboration manifest") from exc
    if not isinstance(payload, dict):
        raise ConfigurationError("collaboration manifest must be a JSON object")
    relative = safe_relative(payload.get("worktree_root"), "worktree_root")
    worktree_root = repo_root.parent.joinpath(*relative.parts)
    ensure_no_symlink_components(repo_root.parent, worktree_root, "worktree_root")
    return worktree_root


def resolve_codex_home(value: str | None) -> Path:
    raw = value or os.environ.get("CODEX_HOME")
    home = Path(raw).expanduser() if raw else Path.home() / ".codex"
    if not home.is_absolute():
        raise ConfigurationError("CODEX_HOME must be an absolute path")
    if home.is_symlink():
        raise ConfigurationError("CODEX_HOME must not be a symbolic link")
    if not home.is_dir():
        raise ConfigurationError("CODEX_HOME must be an existing directory")
    return home.resolve(strict=True)


def parse_config(text: str) -> dict[str, Any]:
    if not text.strip():
        return {}
    try:
        parsed = tomllib.loads(text)
    except tomllib.TOMLDecodeError as exc:
        raise ConfigurationError("config.toml is not valid TOML") from exc
    if not isinstance(parsed, dict):
        raise ConfigurationError("config.toml must contain a TOML document")
    return parsed


def add_top_level_sandbox_mode(text: str) -> str:
    table = re.search(r"(?m)^\s*\[", text)
    offset = table.start() if table else len(text)
    prefix, suffix = text[:offset], text[offset:]
    if prefix and not prefix.endswith("\n"):
        prefix += "\n"
    addition = 'sandbox_mode = "workspace-write"\n'
    if suffix and prefix and not prefix.endswith("\n\n"):
        addition += "\n"
    return prefix + addition + suffix


def section_span(text: str, name: str) -> tuple[int, int] | None:
    header = re.search(rf"(?m)^\s*\[{re.escape(name)}\]\s*(?:#.*)?$", text)
    if header is None:
        return None
    next_header = re.search(r"(?m)^\s*\[", text[header.end() :])
    end = header.end() + next_header.start() if next_header else len(text)
    return header.start(), end


def find_array_assignment(
    text: str, start: int, end: int, key: str
) -> tuple[int, int] | None:
    match = re.search(rf"(?m)^[ \t]*{re.escape(key)}\s*=", text[start:end])
    if match is None:
        return None
    assignment_start = start + match.start()
    value_start = start + match.end()
    bracket = text.find("[", value_start, end)
    if bracket < 0:
        raise ConfigurationError(f"{key} must use an array value")

    quote: str | None = None
    escaped = False
    depth = 0
    index = bracket
    while index < end:
        character = text[index]
        if quote is not None:
            if quote == '"' and escaped:
                escaped = False
            elif quote == '"' and character == "\\":
                escaped = True
            elif character == quote:
                quote = None
        elif character in {'"', "'"}:
            quote = character
        elif character == "#":
            newline = text.find("\n", index, end)
            if newline < 0:
                break
            index = newline
        elif character == "[":
            depth += 1
        elif character == "]":
            depth -= 1
            if depth == 0:
                return assignment_start, index + 1
        index += 1
    raise ConfigurationError(f"cannot locate the end of {key}")


def render_roots(roots: list[str]) -> str:
    lines = ["writable_roots = ["]
    lines.extend(f"  {json.dumps(root, ensure_ascii=False)}," for root in roots)
    lines.append("]")
    return "\n".join(lines)


def update_config(text: str, worktree_root: Path) -> tuple[str, bool]:
    parsed = parse_config(text)
    sandbox_mode = parsed.get("sandbox_mode")
    if sandbox_mode not in {None, "workspace-write"}:
        raise ConfigurationError(
            "sandbox_mode is already set to a value other than workspace-write"
        )
    workspace = parsed.get("sandbox_workspace_write")
    if workspace is not None and not isinstance(workspace, dict):
        raise ConfigurationError("sandbox_workspace_write must be a TOML table")
    roots = [] if workspace is None else workspace.get("writable_roots", [])
    if not isinstance(roots, list) or not all(isinstance(item, str) for item in roots):
        raise ConfigurationError(
            "sandbox_workspace_write.writable_roots must be an array of strings"
        )

    target = str(worktree_root)
    if target in roots and sandbox_mode == "workspace-write":
        return text, False
    updated = add_top_level_sandbox_mode(text) if sandbox_mode is None else text

    if target not in roots:
        roots = [*roots, target]
        span = section_span(updated, "sandbox_workspace_write")
        if span is None:
            if workspace is not None:
                raise ConfigurationError(
                    "sandbox_workspace_write uses an unsupported dotted or inline representation"
                )
            if updated and not updated.endswith("\n"):
                updated += "\n"
            if updated and not updated.endswith("\n\n"):
                updated += "\n"
            updated += "[sandbox_workspace_write]\n" + render_roots(roots) + "\n"
        else:
            assignment = find_array_assignment(
                updated, span[0], span[1], "writable_roots"
            )
            if assignment is None:
                insert_at = span[1]
                prefix, suffix = updated[:insert_at], updated[insert_at:]
                if prefix and not prefix.endswith("\n"):
                    prefix += "\n"
                updated = prefix + render_roots(roots) + "\n" + suffix
            else:
                updated = (
                    updated[: assignment[0]]
                    + render_roots(roots)
                    + updated[assignment[1] :]
                )

    verified = parse_config(updated)
    verified_roots = verified.get("sandbox_workspace_write", {}).get(
        "writable_roots", []
    )
    if (
        verified.get("sandbox_mode") != "workspace-write"
        or target not in verified_roots
    ):
        raise ConfigurationError("updated config failed verification")
    return updated, updated != text


def backup_config(codex_home: Path, config_path: Path) -> Path | None:
    if not config_path.exists():
        return None
    timestamp = datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%SZ")
    backup_dir = (
        codex_home
        / "backups"
        / "github-issue-collaboration"
        / (f"{timestamp}-{secrets.token_hex(4)}")
    )
    backup_dir.mkdir(mode=0o700, parents=True, exist_ok=False)
    backup_path = backup_dir / "config.toml"
    shutil.copy2(config_path, backup_path, follow_symlinks=False)
    os.chmod(backup_path, 0o600)
    return backup_path


def atomic_write(config_path: Path, text: str) -> None:
    mode = stat.S_IMODE(config_path.stat().st_mode) if config_path.exists() else 0o600
    descriptor, temporary_name = tempfile.mkstemp(
        prefix=".config.toml.", suffix=".tmp", dir=config_path.parent
    )
    temporary = Path(temporary_name)
    try:
        with os.fdopen(descriptor, "w", encoding="utf-8", newline="") as handle:
            handle.write(text)
            handle.flush()
            os.fsync(handle.fileno())
        os.chmod(temporary, mode)
        os.replace(temporary, config_path)
    finally:
        if temporary.exists():
            temporary.unlink()


def command(args: argparse.Namespace) -> dict[str, Any]:
    repo_root = Path(args.repo_root).resolve(strict=True)
    if not (repo_root / ".git").exists():
        raise ConfigurationError("repo root must be a Git checkout or worktree")
    worktree_root = load_worktree_root(repo_root)
    codex_home = resolve_codex_home(args.codex_home)
    config_path = codex_home / "config.toml"
    if config_path.is_symlink():
        raise ConfigurationError("config.toml must not be a symbolic link")
    if config_path.exists() and not config_path.is_file():
        raise ConfigurationError("config.toml must be a regular file")

    original = config_path.read_text(encoding="utf-8") if config_path.exists() else ""
    updated, changed = update_config(original, worktree_root)
    backup_path: Path | None = None
    if args.mode == "install" and changed:
        backup_path = backup_config(codex_home, config_path)
        atomic_write(config_path, updated)

    return {
        "ok": True,
        "mode": args.mode,
        "codex_home": str(codex_home),
        "config_path": str(config_path),
        "worktree_root": str(worktree_root),
        "changed": changed if args.mode == "install" else False,
        "change_required": changed,
        "backup_path": str(backup_path) if backup_path else None,
        "restart_required": changed,
    }


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("mode", choices=("inspect", "install"))
    parser.add_argument("--repo-root", required=True)
    parser.add_argument("--codex-home")
    args = parser.parse_args()
    try:
        result = command(args)
    except (ConfigurationError, OSError, UnicodeError) as exc:
        print(json.dumps({"ok": False, "error": str(exc)}, ensure_ascii=False))
        return 1
    print(json.dumps(result, ensure_ascii=False, sort_keys=True))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
