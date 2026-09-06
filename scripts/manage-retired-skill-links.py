#!/usr/bin/env python3
"""Back up explicitly selected, registered dangling personal Skill links only."""

from __future__ import annotations

import argparse
from contextlib import contextmanager
import datetime as dt
import json
import os
from pathlib import Path
import re
import stat
import subprocess
import sys
import tempfile

REPO_ROOT = Path(__file__).resolve().parents[1]
IMPLEMENTATION_ROOT = REPO_ROOT
MODES = ("retire-inspect", "retire-dry-run", "retire", "retire-validate", "retire-rollback")


def exists(path: Path) -> bool:
    return os.path.lexists(path)


def real_path(path: Path) -> Path:
    if not path.is_absolute() or ".." in path.parts:
        raise ValueError("use an unambiguous absolute path")
    for part in (path, *path.parents):
        if exists(part):
            info = part.lstat()
            if stat.S_ISLNK(info.st_mode) or getattr(info, "st_file_attributes", 0) & 0x400:
                raise ValueError(f"path contains a link or reparse point: {part}")
    return path.resolve()


def git_common(root: Path) -> Path:
    value = subprocess.run(["git", "rev-parse", "--git-common-dir"], cwd=root,
                           check=True, capture_output=True, text=True).stdout.strip()
    return (root / value).resolve()


def select_source(raw: str | None) -> None:
    global REPO_ROOT
    if raw is None:
        return
    if any(part in {".", ".."} for part in re.split(r"[\\/]", raw)):
        raise ValueError("use an unambiguous absolute source path")
    source = real_path(Path(raw))
    top = subprocess.run(["git", "rev-parse", "--show-toplevel"], cwd=source,
                         check=True, capture_output=True, text=True).stdout.strip()
    if Path(top).resolve() != source or git_common(source) != git_common(IMPLEMENTATION_ROOT):
        raise ValueError("source must be a checkout of the same Git repository")
    REPO_ROOT = source


def target_home(raw: str) -> Path:
    if any(part in {".", ".."} for part in re.split(r"[\\/]", raw)):
        raise ValueError("use an unambiguous absolute path")
    real_path(REPO_ROOT / ".agents" / "skills")
    home = real_path(Path(raw))
    if home == Path.home().resolve() or len(home.parts) <= 2 or home in {Path("/private/tmp"), Path("/private/var"), Path("/var/tmp")}:
        raise ValueError("CODEX_HOME is too broad")
    if home == REPO_ROOT or home in REPO_ROOT.parents or REPO_ROOT in home.parents:
        raise ValueError("CODEX_HOME and repository must not contain one another")
    if not home.is_dir() or not (home / "skills").is_dir():
        raise ValueError("retirement requires an existing CODEX_HOME/skills directory")
    real_path(home / "skills")
    real_path(home / "backups")
    real_path(home / "backups" / "retired-personal-skills")
    if exists(home / "AGENTS.override.md"):
        raise ValueError("AGENTS.override.md masks the managed instructions")
    return home


@contextmanager
def transaction_lock(home: Path):
    path = home / ".retired-skill-links.lock"
    descriptor = os.open(path, os.O_CREAT | os.O_EXCL | os.O_WRONLY, 0o600)
    identity = os.fstat(descriptor)
    try:
        yield
    finally:
        os.close(descriptor)
        if exists(path):
            current = path.lstat()
            if (current.st_dev, current.st_ino) == (identity.st_dev, identity.st_ino):
                path.unlink()


def registry() -> set[str]:
    data = json.loads((REPO_ROOT / "scripts" / "skill-consolidation-2026-09.json").read_text())
    names = [entry["name"] for entry in data["retired_skills"]]
    if any(not isinstance(name, str) or not re.fullmatch(r"[a-z0-9-]+", name) for name in names):
        raise ValueError("invalid retirement registry")
    return set(names)


def link_state(home: Path, name: str) -> str:
    source = REPO_ROOT / ".agents" / "skills" / name
    if exists(source):
        raise ValueError(f"retired source has reappeared: {name}")
    target = home / "skills" / name
    if not exists(target):
        return "absent"
    # Compare the stored destination, without resolving an arbitrary custom link.
    if target.is_symlink() and os.readlink(target) == str(source):
        return "retirable-link"
    return "protected-path"


def clean_commit() -> str:
    status = subprocess.run(["git", "status", "--porcelain"], cwd=REPO_ROOT,
                            check=True, capture_output=True, text=True).stdout
    if status:
        raise ValueError("source worktree must be clean before retirement")
    return subprocess.run(["git", "rev-parse", "HEAD"], cwd=REPO_ROOT, check=True,
                          capture_output=True, text=True).stdout.strip()


def write_record(backup: Path, record: dict) -> None:
    temporary = backup / "retirement.json.tmp"
    temporary.write_text(json.dumps(record, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    os.replace(temporary, backup / "retirement.json")


def retire(home: Path, names: list[str]) -> None:
    commit = clean_commit()
    implementation_status = subprocess.run(["git", "status", "--porcelain"], cwd=IMPLEMENTATION_ROOT,
                                           check=True, capture_output=True, text=True).stdout
    if implementation_status:
        raise ValueError("implementation worktree must be clean before retirement")
    states = {name: link_state(home, name) for name in names}
    if "protected-path" in states.values():
        raise ValueError("a selected path is not the exact registered dangling link; nothing changed")
    changed = [name for name in names if states[name] == "retirable-link"]
    if not changed:
        print("retired=0")
        return
    parent = home / "backups" / "retired-personal-skills"
    parent.mkdir(parents=True, exist_ok=True)
    real_path(parent)
    backup = Path(tempfile.mkdtemp(prefix=dt.datetime.now(dt.timezone.utc).strftime("%Y%m%dT%H%M%SZ-"), dir=parent))
    saved = backup / "existing"
    saved.mkdir()
    record = {"schema_version": 1, "codex_home": str(home), "source_repository": str(REPO_ROOT),
              "source_commit": commit, "state": "prepared", "names": changed,
              "destinations": {name: str(REPO_ROOT / ".agents" / "skills" / name) for name in changed}}
    write_record(backup, record)
    moved = []
    try:
        for name in changed:
            if link_state(home, name) != "retirable-link":
                raise ValueError(f"target changed before retirement: {name}")
            os.rename(home / "skills" / name, saved / name)
            moved.append(name)
        if any(exists(home / "skills" / name) for name in changed):
            raise ValueError("retired target was recreated during the operation")
        record["state"] = "completed"
        write_record(backup, record)
    except BaseException:
        incomplete = False
        for name in reversed(moved):
            target = home / "skills" / name
            try:
                if exists(target):
                    raise ValueError("recovery target occupied")
                os.rename(saved / name, target)
            except (OSError, ValueError):
                incomplete = True
        record["state"] = "recovery-incomplete" if incomplete else "recovered"
        write_record(backup, record)
        print(f"retirement failed; recovery={record['state']}; backup={backup}", file=sys.stderr)
        raise
    print(f"retired={len(changed)}\nbackup={backup}\nsource_commit={commit}")


def rollback(home: Path, raw_backup: str) -> None:
    if any(part in {".", ".."} for part in re.split(r"[\\/]", raw_backup)):
        raise ValueError("use an unambiguous absolute backup path")
    backup = real_path(Path(raw_backup))
    if backup.parent != home / "backups" / "retired-personal-skills" or not backup.is_dir():
        raise ValueError("backup must be a direct child of the retirement backup directory")
    metadata = real_path(backup / "retirement.json")
    real_path(backup / "existing")
    record = json.loads(metadata.read_text(encoding="utf-8"))
    names = record.get("names", [])
    if (record.get("schema_version") != 1 or record.get("codex_home") != str(home)
            or record.get("source_repository") != str(REPO_ROOT) or record.get("state") != "completed"
            or not isinstance(names, list) or not names or any(not isinstance(n, str) for n in names)
            or len(set(names)) != len(names) or not set(names) <= registry()):
        raise ValueError("backup metadata does not match this completed transaction")
    for name in names:
        saved = backup / "existing" / name
        expected = str(REPO_ROOT / ".agents" / "skills" / name)
        if (record.get("destinations", {}).get(name) != expected or not saved.is_symlink()
                or os.readlink(saved) != expected or exists(home / "skills" / name)):
            raise ValueError(f"backup or current target changed; refusing rollback: {name}")
    restored = []
    try:
        for name in names:
            target = home / "skills" / name
            if exists(target):
                raise ValueError(f"rollback target became occupied: {name}")
            os.rename(backup / "existing" / name, target)
            restored.append(name)
    except BaseException:
        for name in reversed(restored):
            target = home / "skills" / name
            saved = backup / "existing" / name
            if target.is_symlink() and os.readlink(target) == record["destinations"][name] and not exists(saved):
                os.rename(target, saved)
        print(f"rollback incomplete; inspect preserved backup={backup}", file=sys.stderr)
        raise
    record["state"] = "rolled-back"
    write_record(backup, record)
    print(f"rolled_back={backup}")


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("mode", choices=MODES)
    parser.add_argument("--codex-home", default=os.environ.get("CODEX_HOME", str(Path.home() / ".codex")))
    parser.add_argument("--skill", action="append", default=[])
    parser.add_argument("--backup")
    parser.add_argument("--source-repo", help="explicit same-repository checkout owning the links")
    args = parser.parse_args()
    try:
        if args.mode == "retire-rollback":
            if args.skill or not args.backup:
                raise ValueError("retire-rollback requires --backup and forbids --skill")
        elif args.backup or not args.skill:
            raise ValueError("retirement requires explicit --skill names and no --backup")
        select_source(args.source_repo)
        names = sorted(set(args.skill))
        if not set(names) <= registry():
            raise ValueError("unknown retired skill; nothing changed")
        home = target_home(args.codex_home)
        if args.mode == "retire-rollback":
            with transaction_lock(home):
                rollback(home, args.backup)
        elif args.mode == "retire":
            with transaction_lock(home):
                retire(home, names)
        else:
            states = {name: link_state(home, name) for name in names}
            for name, state in states.items():
                print(f"{state}\t{name}")
            if args.mode == "retire-validate" and any(state != "absent" for state in states.values()):
                raise ValueError("selected retired entries are not absent")
        return 0
    except (OSError, ValueError, subprocess.SubprocessError) as error:
        print(f"error: {error}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
