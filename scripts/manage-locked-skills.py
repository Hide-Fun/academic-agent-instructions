#!/usr/bin/env python3
"""Install and validate commit-pinned official and third-party Codex Skills."""

from __future__ import annotations

import argparse
import datetime as dt
import hashlib
import json
import os
from pathlib import Path, PurePosixPath
import re
import shutil
import stat
import subprocess
import sys
import tarfile
import tempfile
import urllib.request


REPO_ROOT = Path(__file__).resolve().parent.parent
DEFAULT_LOCK = REPO_ROOT / "skills.lock.json"
NAME_RE = re.compile(r"^[a-z0-9][a-z0-9-]*$")
SHA_RE = re.compile(r"^[0-9a-f]{64}$")
COMMIT_RE = re.compile(r"^[0-9a-f]{40}$")
GITHUB_RE = re.compile(
    r"^https://github\.com/(?P<owner>[A-Za-z0-9_.-]+)/(?P<repo>[A-Za-z0-9_.-]+?)(?:\.git)?$"
)
WINDOWS_RESERVED = {
    "CON",
    "PRN",
    "AUX",
    "NUL",
    *(f"COM{number}" for number in range(1, 10)),
    *(f"LPT{number}" for number in range(1, 10)),
}
MAX_ARCHIVE_BYTES = 512 * 1024 * 1024
MAX_EXTRACTED_BYTES = 2 * 1024 * 1024 * 1024


class SkillManagementError(RuntimeError):
    pass


def fail(message: str) -> None:
    raise SkillManagementError(message)


def path_exists(path: Path) -> bool:
    return os.path.lexists(path)


def remove_exact_path(path: Path) -> None:
    if path.is_symlink() or path.is_file():
        path.unlink()
    elif path.is_dir():
        shutil.rmtree(path)
    elif path_exists(path):
        fail(f"unsupported filesystem object: {path}")


def is_within(path: Path, parent: Path) -> bool:
    try:
        path.relative_to(parent)
        return True
    except ValueError:
        return False


def resolve_codex_home(raw: str | None) -> Path:
    if raw:
        candidate = Path(raw).expanduser()
    elif os.environ.get("CODEX_HOME"):
        candidate = Path(os.environ["CODEX_HOME"]).expanduser()
    else:
        candidate = Path.home() / ".codex"
    if not candidate.is_absolute():
        fail(f"CODEX_HOME must be absolute: {candidate}")
    if any(part in {".", ".."} for part in candidate.parts):
        fail(f"CODEX_HOME must not contain ambiguous path components: {candidate}")
    if candidate.is_symlink():
        fail(f"CODEX_HOME must not be a symbolic link: {candidate}")
    resolved = candidate.resolve(strict=False)
    forbidden = {
        Path("/"),
        Path.home().resolve(),
        Path("/Applications"),
        Path("/Library"),
        Path("/System"),
        Path("/Users"),
        Path("/bin"),
        Path("/etc"),
        Path("/opt"),
        Path("/sbin"),
        Path("/tmp"),
        Path("/usr"),
        Path("/var"),
    }
    if resolved in forbidden:
        fail(f"CODEX_HOME is too broad: {resolved}")
    repository = REPO_ROOT.resolve()
    if is_within(resolved, repository) or is_within(repository, resolved):
        fail("CODEX_HOME and the source repository must not contain one another")
    if path_exists(resolved) and not resolved.is_dir():
        fail(f"CODEX_HOME is not a directory: {resolved}")
    return resolved


def validate_relative_path(raw: object, label: str) -> str:
    if not isinstance(raw, str) or not raw:
        fail(f"{label} must be a non-empty string")
    path = PurePosixPath(raw)
    if path.is_absolute() or any(part in {"", ".", ".."} for part in path.parts):
        fail(f"{label} is not a safe relative path: {raw}")
    if any("\\" in part or ":" in part or "\0" in part for part in path.parts):
        fail(f"{label} is not portable across supported platforms: {raw}")
    return path.as_posix()


def load_lock(path: Path) -> dict:
    try:
        data = json.loads(path.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as exc:
        fail(f"cannot read Skill lock file {path}: {exc}")
    if data.get("schema_version") != 1:
        fail("unsupported skills.lock.json schema_version")
    if data.get("tree_hash") != "sha256-tree-v1":
        fail("unsupported Skill tree hash algorithm")
    system_skills = data.get("system_skills")
    if not isinstance(system_skills, list) or not system_skills:
        fail("system_skills must be a non-empty list")
    if len(set(system_skills)) != len(system_skills):
        fail("system_skills contains duplicate names")
    for name in system_skills:
        if not isinstance(name, str) or not NAME_RE.fullmatch(name):
            fail(f"invalid system Skill name: {name!r}")

    seen_sources: set[str] = set()
    seen_skills: set[str] = set()
    sources = data.get("sources")
    if not isinstance(sources, list) or not sources:
        fail("sources must be a non-empty list")
    for source in sources:
        if not isinstance(source, dict):
            fail("each source must be an object")
        source_id = source.get("id")
        if not isinstance(source_id, str) or not NAME_RE.fullmatch(source_id):
            fail(f"invalid source id: {source_id!r}")
        if source_id in seen_sources:
            fail(f"duplicate source id: {source_id}")
        seen_sources.add(source_id)
        if source.get("classification") not in {"official", "external"}:
            fail(f"invalid classification for source {source_id}")
        repository = source.get("repository")
        if not isinstance(repository, str) or not GITHUB_RE.fullmatch(repository):
            fail(f"source {source_id} must use a GitHub HTTPS repository URL")
        commit = source.get("commit")
        if not isinstance(commit, str) or not COMMIT_RE.fullmatch(commit):
            fail(f"source {source_id} must use a full lowercase commit SHA")
        if "license_path" in source:
            source["license_path"] = validate_relative_path(
                source["license_path"], f"license_path for source {source_id}"
            )
        skills = source.get("skills")
        if not isinstance(skills, list) or not skills:
            fail(f"source {source_id} has no skills")
        for skill in skills:
            if not isinstance(skill, dict):
                fail(f"source {source_id} contains a non-object Skill entry")
            name = skill.get("name")
            if not isinstance(name, str) or not NAME_RE.fullmatch(name):
                fail(f"invalid Skill name in source {source_id}: {name!r}")
            if name in seen_skills:
                fail(f"duplicate locked Skill name: {name}")
            seen_skills.add(name)
            skill["path"] = validate_relative_path(
                skill.get("path"), f"path for Skill {name}"
            )
            digest = skill.get("sha256")
            if not isinstance(digest, str) or not SHA_RE.fullmatch(digest):
                fail(f"invalid sha256 for Skill {name}")
            expected_frontmatter = skill.get("frontmatter_name", name)
            if not isinstance(expected_frontmatter, str) or not NAME_RE.fullmatch(
                expected_frontmatter
            ):
                fail(f"invalid frontmatter_name for Skill {name}")

    dependencies = data.get("runtime_dependencies", [])
    if not isinstance(dependencies, list):
        fail("runtime_dependencies must be a list")
    for dependency in dependencies:
        if not isinstance(dependency, dict) or dependency.get("skill") not in seen_skills:
            fail("runtime dependency refers to an unknown Skill")
        commands = dependency.get("commands")
        if not isinstance(commands, list) or not commands:
            fail("runtime dependency commands must be a non-empty list")
        for command in commands:
            if not isinstance(command, str) or not re.fullmatch(r"[A-Za-z0-9_.+-]+", command):
                fail(f"invalid runtime dependency command: {command!r}")
    return data


def iter_skills(lock: dict):
    for source in lock["sources"]:
        for skill in source["skills"]:
            yield source, skill


def tree_hash(root: Path) -> str:
    if not root.is_dir() or root.is_symlink():
        fail(f"Skill tree is missing or is a symbolic link: {root}")
    files: list[tuple[str, Path]] = []
    for current, directory_names, file_names in os.walk(root, followlinks=False):
        current_path = Path(current)
        for name in directory_names:
            entry = current_path / name
            if entry.is_symlink():
                fail(f"Skill tree contains a symbolic link: {entry}")
        for name in file_names:
            entry = current_path / name
            entry_stat = entry.lstat()
            if stat.S_ISLNK(entry_stat.st_mode):
                fail(f"Skill tree contains a symbolic link: {entry}")
            if not stat.S_ISREG(entry_stat.st_mode):
                fail(f"Skill tree contains a non-regular file: {entry}")
            files.append((entry.relative_to(root).as_posix(), entry))
    digest = hashlib.sha256()
    for relative, entry in sorted(files):
        digest.update(relative.encode("utf-8"))
        digest.update(b"\0")
        digest.update(hashlib.sha256(entry.read_bytes()).digest())
    return digest.hexdigest()


def frontmatter_name(skill_root: Path) -> str:
    skill_file = skill_root / "SKILL.md"
    if not skill_file.is_file() or skill_file.is_symlink():
        fail(f"SKILL.md is missing or is a symbolic link: {skill_file}")
    try:
        text = skill_file.read_text(encoding="utf-8")
    except UnicodeDecodeError as exc:
        fail(f"SKILL.md is not UTF-8: {skill_file}: {exc}")
    if not text.startswith("---\n"):
        fail(f"SKILL.md has no YAML frontmatter: {skill_file}")
    closing = text.find("\n---", 4)
    if closing < 0:
        fail(f"SKILL.md has unterminated YAML frontmatter: {skill_file}")
    frontmatter = text[4:closing]
    match = re.search(
        r"(?m)^name:\s*['\"]?([^'\"\r\n]+?)['\"]?\s*$", frontmatter
    )
    if not match:
        fail(f"SKILL.md has no simple name field: {skill_file}")
    return match.group(1).strip()


def verify_skill_tree(path: Path, skill: dict) -> None:
    actual_name = frontmatter_name(path)
    expected_name = skill.get("frontmatter_name", skill["name"])
    if actual_name != expected_name:
        fail(
            f"frontmatter name mismatch for {skill['name']}: "
            f"expected {expected_name}, got {actual_name}"
        )
    actual_hash = tree_hash(path)
    if actual_hash != skill["sha256"]:
        fail(
            f"tree hash mismatch for {skill['name']}: "
            f"expected {skill['sha256']}, got {actual_hash}"
        )


def archive_url(source: dict) -> str:
    match = GITHUB_RE.fullmatch(source["repository"])
    assert match
    return (
        f"https://codeload.github.com/{match.group('owner')}/"
        f"{match.group('repo')}/tar.gz/{source['commit']}"
    )


def archive_filename(source: dict) -> str:
    return f"{source['id']}-{source['commit']}.tar.gz"


def download_archive(url: str, destination: Path) -> None:
    temporary = destination.with_name(destination.name + ".partial")
    if path_exists(temporary):
        remove_exact_path(temporary)
    request = urllib.request.Request(url, headers={"User-Agent": "academic-agent-skill-setup/1"})
    try:
        with urllib.request.urlopen(request, timeout=60) as response, temporary.open("wb") as output:
            total = 0
            while True:
                chunk = response.read(1024 * 1024)
                if not chunk:
                    break
                total += len(chunk)
                if total > MAX_ARCHIVE_BYTES:
                    fail(f"download exceeds {MAX_ARCHIVE_BYTES} bytes: {url}")
                output.write(chunk)
        os.replace(temporary, destination)
    except SkillManagementError:
        if path_exists(temporary):
            remove_exact_path(temporary)
        raise
    except Exception as exc:
        if path_exists(temporary):
            remove_exact_path(temporary)
        fail(f"download failed for {url}: {exc}")


def safe_extract_archive(
    archive: Path, destination: Path, allowed_paths: list[str] | None = None
) -> None:
    destination.mkdir(parents=True)
    seen: set[str] = set()
    top_levels: set[str] = set()
    extracted_bytes = 0
    allowed = tuple(allowed_paths or [])

    def selected(relative: str) -> bool:
        return not allowed or any(
            relative == prefix or relative.startswith(prefix + "/") for prefix in allowed
        )

    try:
        tar = tarfile.open(archive, mode="r:gz")
    except (OSError, tarfile.TarError) as exc:
        fail(f"invalid tar archive {archive}: {exc}")
    with tar:
        members = tar.getmembers()
        for member in members:
            pure = PurePosixPath(member.name)
            if pure.is_absolute() or any(part in {"", ".", ".."} for part in pure.parts):
                fail(f"unsafe archive member path: {member.name}")
            relative = PurePosixPath(*pure.parts[1:]).as_posix() if len(pure.parts) > 1 else ""
            if not selected(relative):
                continue
            for part in pure.parts[1:]:
                stem = part.rstrip(" .").split(".", 1)[0].upper()
                if (
                    "\\" in part
                    or ":" in part
                    or "\0" in part
                    or part.endswith((" ", "."))
                    or stem in WINDOWS_RESERVED
                ):
                    fail(f"archive member is not portable: {member.name}")
            if member.issym() or member.islnk():
                fail(f"archive contains a link: {member.name}")
            if not (member.isdir() or member.isfile()):
                fail(f"archive contains an unsupported object: {member.name}")
            top_levels.add(pure.parts[0])
            extracted_bytes += member.size
            if extracted_bytes > MAX_EXTRACTED_BYTES:
                fail(f"archive expands beyond {MAX_EXTRACTED_BYTES} bytes")
        if len(top_levels) != 1:
            fail(f"archive must have exactly one top-level directory: {archive}")
        for member in members:
            pure = PurePosixPath(member.name)
            relative_parts = pure.parts[1:]
            if not relative_parts:
                continue
            relative = PurePosixPath(*relative_parts).as_posix()
            if not selected(relative):
                continue
            if relative in seen:
                fail(f"archive contains a duplicate path: {relative}")
            seen.add(relative)
            target = destination.joinpath(*relative_parts)
            if member.isdir():
                target.mkdir(parents=True, exist_ok=True)
                continue
            target.parent.mkdir(parents=True, exist_ok=True)
            source_file = tar.extractfile(member)
            if source_file is None:
                fail(f"cannot read archive member: {member.name}")
            with source_file, target.open("wb") as output:
                shutil.copyfileobj(source_file, output)
            if os.name != "nt":
                target.chmod(member.mode & 0o777)


def get_archive(source: dict, download_root: Path, cache: Path | None, offline: bool) -> Path:
    filename = archive_filename(source)
    if cache is not None:
        cache.mkdir(parents=True, exist_ok=True)
        archive = cache / filename
    else:
        archive = download_root / filename
    if archive.is_file() and not archive.is_symlink():
        return archive
    if offline:
        fail(f"archive is missing from the offline cache: {archive}")
    print(f"download\t{source['id']}\t{archive_url(source)}")
    download_archive(archive_url(source), archive)
    return archive


def stage_locked_skills(
    lock: dict, stage_root: Path, cache: Path | None, offline: bool
) -> Path:
    downloads = stage_root / "downloads"
    sources_root = stage_root / "sources"
    staged_skills = stage_root / "skills"
    downloads.mkdir()
    sources_root.mkdir()
    staged_skills.mkdir()
    for source in lock["sources"]:
        archive = get_archive(source, downloads, cache, offline)
        extracted = sources_root / source["id"]
        selected_paths = [skill["path"] for skill in source["skills"]]
        if source.get("license_path"):
            selected_paths.append(source["license_path"])
        safe_extract_archive(archive, extracted, selected_paths)
        license_file = (
            extracted.joinpath(*PurePosixPath(source["license_path"]).parts)
            if source.get("license_path")
            else None
        )
        if license_file is not None and (
            not license_file.is_file() or license_file.is_symlink()
        ):
            fail(f"locked source license is missing: {license_file}")
        for skill in source["skills"]:
            source_skill = extracted.joinpath(*PurePosixPath(skill["path"]).parts)
            if not source_skill.is_dir() or source_skill.is_symlink():
                fail(f"locked Skill path is missing: {source_skill}")
            target = staged_skills / skill["name"]
            shutil.copytree(source_skill, target, symlinks=False)
            if license_file is not None:
                bundled_license = target / "UPSTREAM-LICENSE.txt"
                if path_exists(bundled_license):
                    fail(f"Skill already contains reserved license path: {bundled_license}")
                shutil.copy2(license_file, bundled_license)
            verify_skill_tree(target, skill)
            print(f"staged\t{skill['name']}\t{source['commit']}")
    return staged_skills


def skill_state(target: Path, expected_hash: str) -> tuple[str, str | None]:
    if not path_exists(target):
        return "missing", None
    if target.is_symlink():
        return "different-link", os.readlink(target)
    if not target.is_dir():
        return "existing-path", None
    try:
        actual = tree_hash(target)
    except SkillManagementError as exc:
        return "invalid", str(exc)
    if actual == expected_hash:
        return "ok", actual
    return "different", actual


def print_runtime_dependencies(lock: dict) -> None:
    for dependency in lock.get("runtime_dependencies", []):
        for command in dependency["commands"]:
            state = "available" if shutil.which(command) else "missing-optional"
            print(f"runtime-{state}\t{dependency['skill']}\t{command}")


def system_supplies(codex_home: Path, skill: dict) -> bool:
    """Prefer a real, same-name system Skill; never mutate app-owned trees."""
    root = codex_home / "skills"
    system = root / ".system"
    candidate = system / skill["name"]
    if any(p.is_symlink() for p in (root, system, candidate)):
        fail("system Skill path must not contain symbolic links")
    if not path_exists(candidate):
        return False
    if frontmatter_name(candidate) != skill.get("frontmatter_name", skill["name"]):
        fail(f"system Skill name mismatch: {skill['name']}")
    return True


def inspect_or_dry_run(lock: dict, codex_home: Path, dry_run: bool) -> None:
    skills_root = codex_home / "skills"
    print(f"codex_home={codex_home}")
    print(f"lock_file={DEFAULT_LOCK}")
    for source, skill in iter_skills(lock):
        if system_supplies(codex_home, skill):
            present = path_exists(skills_root / skill["name"])
            print(f"{'system-conflict-retire-explicitly' if present else 'system-preferred'}\t{skill['name']}")
            continue
        state, detail = skill_state(skills_root / skill["name"], skill["sha256"])
        if dry_run:
            action = "keep" if state == "ok" else ("install" if state == "missing" else "backup-and-install")
            print(f"{action}\t{skill['name']}\t{source['commit']}")
        else:
            fields = [state, skill["name"], source["classification"], source["commit"]]
            if detail:
                fields.append(detail)
            print("\t".join(fields))
    for name in lock["system_skills"]:
        skill_file = skills_root / ".system" / name / "SKILL.md"
        state = "system-ok" if skill_file.is_file() else "system-missing"
        print(f"{state}\t{name}")
    print_runtime_dependencies(lock)


def validate_installed(lock: dict, codex_home: Path) -> None:
    skills_root = codex_home / "skills"
    failures: list[str] = []
    checked = 0
    for _source, skill in iter_skills(lock):
        if system_supplies(codex_home, skill):
            if path_exists(skills_root / skill["name"]):
                failures.append(f"duplicate standalone Skill requires explicit retirement: {skill['name']}")
            else:
                print(f"system-preferred\t{skill['name']}")
                checked += 1
            continue
        target = skills_root / skill["name"]
        try:
            verify_skill_tree(target, skill)
            print(f"ok\t{skill['name']}")
            checked += 1
        except SkillManagementError as exc:
            failures.append(str(exc))
            print(f"invalid\t{skill['name']}\t{exc}", file=sys.stderr)
    for name in lock["system_skills"]:
        skill_file = skills_root / ".system" / name / "SKILL.md"
        if skill_file.is_file() and not skill_file.is_symlink():
            print(f"system-ok\t{name}")
        elif name not in {s["name"] for _, s in iter_skills(lock)}:
            failures.append(f"system Skill is unavailable: {name}")
            print(f"system-missing\t{name}", file=sys.stderr)
    print_runtime_dependencies(lock)
    if failures:
        fail(f"{len(failures)} locked or system Skill validation(s) failed")
    print(f"validated={checked}")


def require_clean_repository() -> str:
    result = subprocess.run(
        ["git", "-C", str(REPO_ROOT), "status", "--porcelain"],
        check=False,
        capture_output=True,
        text=True,
    )
    if result.returncode != 0:
        fail("cannot inspect the source Git worktree")
    if result.stdout.strip():
        fail("source Git worktree is dirty; commit or preserve changes before install")
    commit = subprocess.run(
        ["git", "-C", str(REPO_ROOT), "rev-parse", "HEAD"],
        check=True,
        capture_output=True,
        text=True,
    ).stdout.strip()
    if not COMMIT_RE.fullmatch(commit):
        fail("cannot resolve source repository commit")
    return commit


def unique_backup_root(parent: Path) -> Path:
    timestamp = dt.datetime.now(dt.timezone.utc).strftime("%Y%m%dT%H%M%SZ")
    candidate = parent / timestamp
    suffix = 0
    while path_exists(candidate):
        suffix += 1
        candidate = parent / f"{timestamp}-{suffix}"
    return candidate


def acquire_lock(codex_home: Path) -> tuple[int, Path]:
    lock_path = codex_home / ".locked-skills-management.lock"
    try:
        descriptor = os.open(lock_path, os.O_CREAT | os.O_EXCL | os.O_WRONLY, 0o600)
    except FileExistsError:
        fail(f"another locked Skill operation may be running: {lock_path}")
    os.write(descriptor, f"pid={os.getpid()}\n".encode("utf-8"))
    return descriptor, lock_path


def install_locked_skills(
    lock: dict, codex_home: Path, cache: Path | None, offline: bool
) -> None:
    source_commit = require_clean_repository()
    codex_home.mkdir(parents=False, exist_ok=True)
    if codex_home.is_symlink():
        fail(f"CODEX_HOME must not be a symbolic link: {codex_home}")
    skills_root = codex_home / "skills"
    if path_exists(skills_root):
        if not skills_root.is_dir() or skills_root.is_symlink():
            fail(f"skills target must be a real directory: {skills_root}")
    else:
        skills_root.mkdir()
    fallback_names = {s["name"] for _, s in iter_skills(lock)}
    for name in lock["system_skills"]:
        if name not in fallback_names and not (skills_root / ".system" / name / "SKILL.md").is_file():
            fail(f"required Codex system Skill is unavailable: {name}")

    selected = []
    for source in lock["sources"]:
        remaining = []
        for skill in source["skills"]:
            if system_supplies(codex_home, skill):
                if path_exists(skills_root / skill["name"]):
                    fail(f"retire duplicate explicitly before install: {skill['name']}")
                print(f"system-preferred\t{skill['name']}")
            else:
                remaining.append(skill)
        if remaining:
            selected.append(dict(source, skills=remaining))
    lock = dict(lock, sources=selected)

    descriptor, operation_lock = acquire_lock(codex_home)
    stage_root = Path(tempfile.mkdtemp(prefix=".locked-skills-stage-", dir=codex_home))
    try:
        staged_skills = stage_locked_skills(lock, stage_root, cache, offline)
        changes: list[dict] = []
        for source, skill in iter_skills(lock):
            target = skills_root / skill["name"]
            state, _detail = skill_state(target, skill["sha256"])
            if state != "ok":
                changes.append(
                    {
                        "name": skill["name"],
                        "frontmatter_name": skill.get("frontmatter_name", skill["name"]),
                        "sha256": skill["sha256"],
                        "source": source["id"],
                        "commit": source["commit"],
                        "had_existing": path_exists(target),
                    }
                )
        if not changes:
            print(f"already_installed={sum(1 for _ in iter_skills(lock))}")
            return

        backup_parent = codex_home / "backups" / "locked-skills"
        backup_parent.mkdir(parents=True, exist_ok=True)
        if backup_parent.is_symlink():
            fail(f"backup parent must be a real directory: {backup_parent}")
        backup_root = unique_backup_root(backup_parent)
        existing_root = backup_root / "existing"
        existing_root.mkdir(parents=True)
        metadata = {
            "schema_version": 1,
            "installed_at": dt.datetime.now(dt.timezone.utc).isoformat(),
            "codex_home": str(codex_home),
            "source_repository": str(REPO_ROOT),
            "source_commit": source_commit,
            "lock_file_sha256": hashlib.sha256(DEFAULT_LOCK.read_bytes()).hexdigest(),
            "changes": changes,
        }
        (backup_root / "metadata.json").write_text(
            json.dumps(metadata, ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
        )

        started: list[dict] = []
        try:
            for change in changes:
                name = change["name"]
                target = skills_root / name
                saved = existing_root / name
                if path_exists(target):
                    shutil.move(str(target), str(saved))
                started.append(change)
                os.replace(staged_skills / name, target)
                verify_skill_tree(
                    target,
                    {
                        "name": name,
                        "frontmatter_name": change["frontmatter_name"],
                        "sha256": change["sha256"],
                    },
                )
        except Exception:
            recovery_incomplete = False
            for change in reversed(started):
                name = change["name"]
                target = skills_root / name
                saved = existing_root / name
                try:
                    if path_exists(target):
                        remove_exact_path(target)
                    if path_exists(saved):
                        shutil.move(str(saved), str(target))
                except Exception as recovery_error:
                    recovery_incomplete = True
                    print(f"recovery-failed\t{name}\t{recovery_error}", file=sys.stderr)
            if recovery_incomplete:
                print(f"preserved_backup={backup_root}", file=sys.stderr)
            raise
        (backup_root / "completed").touch()
        print(f"installed={len(changes)}")
        print(f"backup={backup_root}")
        print(f"codex_home={codex_home}")
    finally:
        shutil.rmtree(stage_root, ignore_errors=True)
        os.close(descriptor)
        try:
            operation_lock.unlink()
        except FileNotFoundError:
            pass


def resolve_backup(codex_home: Path, raw: str) -> Path:
    backup = Path(raw).expanduser()
    if not backup.is_absolute():
        fail("backup path must be absolute")
    try:
        backup = backup.resolve(strict=True)
    except OSError as exc:
        fail(f"backup does not exist: {exc}")
    try:
        parent = (codex_home / "backups" / "locked-skills").resolve(strict=True)
    except OSError as exc:
        fail(f"locked Skill backup directory does not exist: {exc}")
    if backup.parent != parent or backup.is_symlink():
        fail(f"backup is not a direct child of {parent}")
    return backup


def rollback_locked_skills(codex_home: Path, raw_backup: str) -> None:
    backup = resolve_backup(codex_home, raw_backup)
    if not (backup / "completed").is_file():
        fail(f"backup is incomplete: {backup}")
    if (backup / "rolled-back").exists():
        fail(f"backup was already rolled back: {backup}")
    try:
        metadata = json.loads((backup / "metadata.json").read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as exc:
        fail(f"backup metadata is invalid: {exc}")
    if metadata.get("codex_home") != str(codex_home):
        fail("backup metadata names a different CODEX_HOME")
    changes = metadata.get("changes")
    if not isinstance(changes, list) or not changes:
        fail("backup metadata contains no changes")
    skills_root = codex_home / "skills"
    for change in changes:
        name = change.get("name")
        expected_hash = change.get("sha256")
        if not isinstance(name, str) or not NAME_RE.fullmatch(name):
            fail("backup metadata contains an invalid Skill name")
        target = skills_root / name
        if target.is_symlink() or not target.is_dir():
            fail(f"current target changed since install: {target}")
        if tree_hash(target) != expected_hash:
            fail(f"current target content changed since install: {target}")
    descriptor, operation_lock = acquire_lock(codex_home)
    rollback_store = backup / "rolled-back-installed"
    rollback_store.mkdir()
    started: list[dict] = []
    try:
        try:
            for change in changes:
                name = change["name"]
                target = skills_root / name
                saved = backup / "existing" / name
                rolled_back_copy = rollback_store / name
                os.replace(target, rolled_back_copy)
                started.append(change)
                if path_exists(saved):
                    os.replace(saved, target)
        except Exception:
            recovery_incomplete = False
            for change in reversed(started):
                name = change["name"]
                target = skills_root / name
                saved = backup / "existing" / name
                rolled_back_copy = rollback_store / name
                try:
                    if path_exists(target):
                        os.replace(target, saved)
                    if path_exists(rolled_back_copy):
                        os.replace(rolled_back_copy, target)
                except Exception as recovery_error:
                    recovery_incomplete = True
                    print(
                        f"rollback-recovery-failed\t{name}\t{recovery_error}",
                        file=sys.stderr,
                    )
            if recovery_incomplete:
                print(f"preserved_backup={backup}", file=sys.stderr)
            raise
        (backup / "rolled-back").touch()
        print(f"rolled_back={backup}")
    finally:
        os.close(descriptor)
        try:
            operation_lock.unlink()
        except FileNotFoundError:
            pass


def require_real_chain(path: Path) -> None:
    for part in (path, *path.parents):
        if not path_exists(part):
            continue
        info = part.lstat()
        if stat.S_ISLNK(info.st_mode) or getattr(info, "st_file_attributes", 0) & 0x400:
            fail(f"symbolic link or reparse point is not allowed: {part}")


def retirement(lock: dict, codex_home: Path, name: str, apply: bool) -> None:
    """Move exactly one verified duplicate out of discovery, never delete it."""
    skills = {s["name"]: s for _, s in iter_skills(lock)}
    if name not in skills:
        fail("retirement requires an explicit locked Skill name")
    require_real_chain(codex_home / "skills" / name)
    require_real_chain(codex_home / "skills" / ".system" / name)
    if not system_supplies(codex_home, skills[name]):
        fail("retirement requires an available same-name system Skill")
    target = codex_home / "skills" / name
    if not path_exists(target):
        print(f"already-system-only\t{name}")
        return
    verify_skill_tree(target, skills[name])
    if not apply:
        print(f"backup-and-retire\t{name}\tsystem-retained")
        return
    commit = require_clean_repository()
    parent = codex_home / "backups" / "retired-locked-skills"
    require_real_chain(parent)
    descriptor, operation_lock = acquire_lock(codex_home)
    backup = None
    moved = False
    try:
        # Recheck inside the operation lock.
        verify_skill_tree(target, skills[name])
        if not system_supplies(codex_home, skills[name]):
            fail("system Skill disappeared before retirement")
        parent.mkdir(parents=True, exist_ok=True)
        backup = unique_backup_root(parent)
        backup.mkdir()
        record = {"schema_version": 1, "codex_home": str(codex_home),
                  "name": name, "sha256": skills[name]["sha256"],
                  "source_commit": commit,
                  "frontmatter_name": skills[name].get("frontmatter_name", name)}
        (backup / "metadata.json").write_text(json.dumps(record) + "\n", encoding="utf-8")
        os.replace(target, backup / name)
        moved = True
        verify_skill_tree(backup / name, skills[name])
        (backup / "completed").touch()
        print(f"retired={name}\nbackup={backup}")
    except Exception:
        if moved and backup is not None:
            if path_exists(target):
                print(f"recovery-blocked; preserved_backup={backup}", file=sys.stderr)
            else:
                os.replace(backup / name, target)
        raise
    finally:
        os.close(descriptor)
        operation_lock.unlink()


def rollback_retirement(codex_home: Path, raw_backup: str) -> None:
    backup = Path(raw_backup).expanduser()
    if not backup.is_absolute():
        fail("backup path must be absolute")
    require_real_chain(backup)
    parent = codex_home / "backups" / "retired-locked-skills"
    if backup.resolve().parent != parent.resolve():
        fail("not a retired locked Skill backup")
    if not (backup / "completed").is_file() or path_exists(backup / "rolled-back"):
        fail("retirement backup is incomplete or already restored")
    require_real_chain(backup / "metadata.json")
    data = json.loads((backup / "metadata.json").read_text(encoding="utf-8"))
    name = data.get("name")
    if (data.get("schema_version") != 1 or data.get("codex_home") != str(codex_home)
            or not isinstance(name, str) or not NAME_RE.fullmatch(name)
            or not isinstance(data.get("sha256"), str)
            or not SHA_RE.fullmatch(data["sha256"])):
        fail("invalid retirement metadata")
    target = codex_home / "skills" / name
    require_real_chain(target)
    verify_skill_tree(backup / name, data)
    if path_exists(target):
        fail("restore destination is occupied")
    descriptor, operation_lock = acquire_lock(codex_home)
    moved = False
    try:
        if path_exists(target):
            fail("restore destination became occupied")
        os.replace(backup / name, target)
        moved = True
        verify_skill_tree(target, data)
        (backup / "rolled-back").touch()
        print(f"restored={name}\nbackup={backup}")
    except Exception:
        if moved and not path_exists(backup / name):
            os.replace(target, backup / name)
        raise
    finally:
        os.close(descriptor)
        operation_lock.unlink()


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Manage commit-pinned official and third-party Codex Skills."
    )
    parser.add_argument(
        "mode",
        choices=[
            "hash-tree",
            "verify-lock",
            "inspect",
            "dry-run",
            "install",
            "validate",
            "rollback",
            "retire-inspect",
            "retire-dry-run",
            "retire",
            "retire-rollback",
        ],
    )
    parser.add_argument("--codex-home")
    parser.add_argument("--lock", default=str(DEFAULT_LOCK))
    parser.add_argument("--source-cache")
    parser.add_argument("--offline", action="store_true")
    parser.add_argument("--backup")
    parser.add_argument("--tree")
    parser.add_argument("--skill", action="append", help="Select a locked Skill by name; repeat for multiple names")
    return parser.parse_args()


def main() -> int:
    args = parse_args()
    if args.skill and args.mode in {"hash-tree", "rollback", "retire-rollback"}:
        fail("--skill is not valid for hash-tree, rollback or retire-rollback")
    if args.mode == "hash-tree":
        if not args.tree:
            fail("--tree is required for hash-tree")
        print(tree_hash(Path(args.tree).expanduser().resolve(strict=True)))
        return 0
    if args.tree:
        fail("--tree is valid only with hash-tree")
    if args.mode in {"rollback", "retire-rollback"} and not args.backup:
        fail("--backup is required for rollback")
    if args.mode not in {"rollback", "retire-rollback"} and args.backup:
        fail("--backup is valid only with rollback")
    if args.mode in {"retire", "retire-inspect", "retire-dry-run"}:
        if not args.skill:
            fail("--skill is required for retirement")
        if len(args.skill) != 1:
            fail("exactly one --skill is required for retirement")
    try:
        lock_path = Path(args.lock).expanduser().resolve(strict=True)
    except OSError as exc:
        fail(f"lock file does not exist: {exc}")
    lock = load_lock(lock_path)
    if args.skill:
        selected = set(args.skill)
        known = {skill["name"] for _, skill in iter_skills(lock)}
        if selected - known:
            fail("unknown locked Skills: " + ", ".join(sorted(selected - known)))
        lock["sources"] = [
            {**source, "skills": [skill for skill in source["skills"] if skill["name"] in selected]}
            for source in lock["sources"]
            if any(skill["name"] in selected for skill in source["skills"])
        ]
        lock["runtime_dependencies"] = [
            dep for dep in lock["runtime_dependencies"] if dep["skill"] in selected
        ]
    if args.mode == "verify-lock":
        print(f"sources={len(lock['sources'])}")
        print(f"locked_skills={sum(1 for _ in iter_skills(lock))}")
        print(f"system_skills={len(lock['system_skills'])}")
        return 0
    codex_home = resolve_codex_home(args.codex_home)
    cache = Path(args.source_cache).expanduser().resolve(strict=False) if args.source_cache else None
    if cache is not None and cache.is_symlink():
        fail(f"source cache must not be a symbolic link: {cache}")
    if args.mode == "inspect":
        inspect_or_dry_run(lock, codex_home, dry_run=False)
    elif args.mode == "dry-run":
        inspect_or_dry_run(lock, codex_home, dry_run=True)
    elif args.mode == "validate":
        validate_installed(lock, codex_home)
    elif args.mode == "install":
        if lock_path != DEFAULT_LOCK.resolve():
            fail("install accepts only the repository skills.lock.json")
        install_locked_skills(lock, codex_home, cache, args.offline)
    elif args.mode == "rollback":
        rollback_locked_skills(codex_home, args.backup)
    elif args.mode in {"retire", "retire-inspect", "retire-dry-run"}:
        retirement(lock, codex_home, args.skill[0], args.mode == "retire")
    elif args.mode == "retire-rollback":
        rollback_retirement(codex_home, args.backup)
    return 0


if __name__ == "__main__":
    try:
        raise SystemExit(main())
    except SkillManagementError as exc:
        print(f"error: {exc}", file=sys.stderr)
        raise SystemExit(1)
