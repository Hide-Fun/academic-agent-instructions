#!/usr/bin/env python3
"""Deterministically generate and cross-check an explicit batch of atomic Skills."""

from __future__ import annotations

import argparse
import hashlib
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path, PurePosixPath
from typing import Any


SCHEMA_VERSION = "1.0"
INDEX_NAME = "atomic-analysis-acceptance-index.json"
REPORT_NAME = "atomic-analysis-acceptance-report.md"
BINDING_KEYS = [
    "catalog_sha256",
    "operation_provenance_sha256",
    "packaging_contract_sha256",
    "verification_sha256",
]


class BatchError(ValueError):
    pass


def fail(message: str) -> None:
    raise BatchError(message)


def json_bytes(value: Any) -> bytes:
    return (json.dumps(value, ensure_ascii=False, indent=2) + "\n").encode("utf-8")


def file_map(root: Path) -> dict[str, bytes]:
    return {
        path.relative_to(root).as_posix(): path.read_bytes()
        for path in sorted(root.rglob("*"))
        if path.is_file()
    }


def tree_hash(files: dict[str, bytes]) -> str:
    digest = hashlib.sha256()
    for relative, content in sorted(files.items()):
        digest.update(relative.encode("utf-8") + b"\0")
        digest.update(hashlib.sha256(content).hexdigest().encode("ascii") + b"\n")
    return digest.hexdigest()


def safe_manifest_path(base: Path, relative: Any) -> Path:
    if not isinstance(relative, str) or not relative:
        fail("manifest path must be a nonempty relative POSIX path")
    pure = PurePosixPath(relative)
    if pure.is_absolute() or ".." in pure.parts or "\\" in relative:
        fail("manifest path must be a safe relative POSIX path")
    path = base / pure
    if not path.is_file():
        fail(f"manifest does not exist: {relative}")
    return path


def load_batch(path: Path) -> tuple[dict[str, Any], list[tuple[str, Path]]]:
    data = json.loads(path.read_text(encoding="utf-8"))
    if not isinstance(data, dict) or list(data) != [
        "schema_version", "bindings", "create_new_families", "manifests"
    ]:
        fail("batch must contain schema_version, bindings, create_new_families, then manifests")
    if data["schema_version"] != SCHEMA_VERSION:
        fail(f"batch schema_version must equal {SCHEMA_VERSION}")
    bindings = data["bindings"]
    if not isinstance(bindings, dict) or list(bindings) != BINDING_KEYS:
        fail("batch bindings have an invalid shape")
    if any(not isinstance(value, str) or not re.fullmatch(r"[0-9a-f]{64}", value) for value in bindings.values()):
        fail("batch binding hashes must be lowercase 64-hex")
    expected = data["create_new_families"]
    if (
        not isinstance(expected, list)
        or any(not isinstance(item, str) or not item for item in expected)
        or expected != sorted(set(expected))
    ):
        fail("create_new_families must be a sorted unique nonempty-string array")
    records = data["manifests"]
    if not isinstance(records, list):
        fail("manifests must be an array")
    resolved: list[tuple[str, Path]] = []
    for index, record in enumerate(records):
        if not isinstance(record, dict) or list(record) != ["family_id", "manifest"]:
            fail(f"manifests[{index}] must contain family_id then manifest")
        family_id = record["family_id"]
        if not isinstance(family_id, str) or not re.fullmatch(r"[a-z0-9]+(?:-[a-z0-9]+)*", family_id):
            fail(f"manifests[{index}].family_id is invalid")
        resolved.append((family_id, safe_manifest_path(path.parent, record["manifest"])))
    actual = [family_id for family_id, _ in resolved]
    if len(actual) != len(set(actual)) or set(actual) != set(expected):
        fail("manifest family IDs must exactly equal create_new_families")
    return data, sorted(resolved)


def run_generator(generator: Path, manifest: Path, *arguments: str) -> subprocess.CompletedProcess[str]:
    return subprocess.run(
        [sys.executable, str(generator), "--manifest", str(manifest), *arguments],
        text=True,
        capture_output=True,
        check=False,
    )


def preflight(
    batch: dict[str, Any], records: list[tuple[str, Path]], roots: tuple[Path, Path], generator: Path
) -> None:
    if roots[0].resolve() == roots[1].resolve():
        fail("output roots must be distinct")
    for root in roots:
        if not root.is_dir():
            fail("both output roots must be existing directories")
        for family_id, _ in records:
            if (root / family_id).exists():
                fail(f"target collision: {family_id}")
        for artifact in (INDEX_NAME, REPORT_NAME):
            if (root / artifact).exists():
                fail(f"target collision: {artifact}")
    for family_id, manifest_path in records:
        manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
        if manifest.get("name") != family_id:
            fail(f"manifest name does not match family_id: {family_id}")
        if manifest.get("bindings") != batch["bindings"]:
            fail(f"manifest bindings do not match batch bindings: {family_id}")
        checked = run_generator(generator, manifest_path, "--check-manifest")
        if checked.returncode != 0:
            detail = (checked.stderr or checked.stdout).splitlines()
            fail(f"manifest check failed for {family_id}: {detail[0] if detail else 'no diagnostic'}")


def write_acceptance(stage: Path, batch: dict[str, Any], records: list[tuple[str, Path]]) -> None:
    families = []
    for family_id, _ in records:
        files = file_map(stage / family_id)
        families.append({"family_id": family_id, "tree_sha256": tree_hash(files)})
    index = {
        "schema_version": SCHEMA_VERSION,
        "bindings": batch["bindings"],
        "create_new_count": len(records),
        "families": families,
    }
    (stage / INDEX_NAME).write_bytes(json_bytes(index))
    lines = [
        "# Atomic analysis Skill acceptance report",
        "",
        f"- Schema version: `{SCHEMA_VERSION}`",
        f"- Complete create_new set: `{len(records)}` families",
        "- Manifest preflight: passed",
        "- Two-root byte equivalence: passed",
        "- Package validator: passed for every family",
        "",
        "| Family | Tree SHA-256 |",
        "|---|---|",
    ]
    lines.extend(f"| `{item['family_id']}` | `{item['tree_sha256']}` |" for item in families)
    (stage / REPORT_NAME).write_text("\n".join(lines) + "\n", encoding="utf-8", newline="\n")


def generate_batch(
    batch: dict[str, Any], records: list[tuple[str, Path]], roots: tuple[Path, Path], generator: Path
) -> str:
    preflight(batch, records, roots, generator)
    stages = tuple(Path(tempfile.mkdtemp(prefix=".atomic-batch.tmp-", dir=root)) for root in roots)
    try:
        for stage in stages:
            for family_id, manifest_path in records:
                generated = run_generator(generator, manifest_path, "--output-root", str(stage))
                if generated.returncode != 0:
                    detail = (generated.stderr or generated.stdout).splitlines()
                    fail(f"generation failed for {family_id}: {detail[0] if detail else 'no diagnostic'}")
            write_acceptance(stage, batch, records)
        first_files = file_map(stages[0])
        second_files = file_map(stages[1])
        if first_files != second_files:
            fail("two-root byte equivalence failed")
        preflight(batch, records, roots, generator)
        for stage, root in zip(stages, roots):
            for family_id, _ in records:
                os.rename(stage / family_id, root / family_id)
            os.rename(stage / INDEX_NAME, root / INDEX_NAME)
            os.rename(stage / REPORT_NAME, root / REPORT_NAME)
        return tree_hash(first_files)
    finally:
        for stage in stages:
            if stage.exists():
                shutil.rmtree(stage)


def parse_args(argv: list[str]) -> argparse.Namespace:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--batch", required=True, type=Path)
    parser.add_argument("--output-root-a", required=True, type=Path)
    parser.add_argument("--output-root-b", required=True, type=Path)
    parser.add_argument(
        "--generator",
        type=Path,
        default=Path(__file__).with_name("generate-atomic-analysis-skill.py"),
    )
    return parser.parse_args(argv)


def main(argv: list[str] | None = None) -> int:
    args = parse_args(sys.argv[1:] if argv is None else argv)
    try:
        batch, records = load_batch(args.batch)
        digest = generate_batch(
            batch, records, (args.output_root_a, args.output_root_b), args.generator
        )
        print(digest)
        return 0
    except (OSError, UnicodeError, json.JSONDecodeError, BatchError) as exc:
        print(f"batch-error: {exc}", file=sys.stderr)
        return 2


if __name__ == "__main__":
    raise SystemExit(main())
