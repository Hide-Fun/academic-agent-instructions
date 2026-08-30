#!/usr/bin/env python3
"""Promote only the accepted generated batch, refusing every existing target."""

from __future__ import annotations

import argparse
import hashlib
import json
import os
import stat
from pathlib import Path


HERE = Path(__file__).resolve().parent
REPO = HERE.parents[2]
TARGET = REPO / ".agents" / "skills"
INDEX = "atomic-analysis-acceptance-index.json"
REPORT = "atomic-analysis-acceptance-report.md"
PACKAGE_FILES = {
    "SKILL.md", "agents/openai.yaml", "references/source_provenance.json",
    "references/data_preprocessing_workflow.md", "references/data_preprocessing_params.json",
    "references/data_visualization_workflow.md", "references/data_visualization_params.json",
    "references/statistical_analysis_workflow.md", "references/statistical_analysis_params.json",
    "scripts/quick_validate.py", "tests/contract_test.py",
}
PACKAGE_DIRS = {"agents", "references", "scripts", "tests"}


def require(condition: bool, message: str) -> None:
    if not condition:
        raise ValueError(message)


def tree_hash(files: dict[str, bytes]) -> str:
    digest = hashlib.sha256()
    for name, data in sorted(files.items()):
        digest.update(name.encode() + b"\0" + hashlib.sha256(data).hexdigest().encode("ascii") + b"\n")
    return digest.hexdigest()


def regular_file(path: Path) -> bytes:
    require(stat.S_ISREG(path.lstat().st_mode), f"not a regular file: {path}")
    return path.read_bytes()


def read_package(root: Path) -> dict[str, bytes]:
    require(stat.S_ISDIR(root.lstat().st_mode), f"not a real directory: {root}")
    files = {}
    directories = set()
    for parent, names, filenames in os.walk(root, followlinks=False):
        for name in names:
            path = Path(parent) / name
            require(stat.S_ISDIR(path.lstat().st_mode), f"unexpected directory/link: {path}")
            directories.add(path.relative_to(root).as_posix())
        for name in filenames:
            path = Path(parent) / name
            files[path.relative_to(root).as_posix()] = regular_file(path)
    require(set(files) == PACKAGE_FILES and directories == PACKAGE_DIRS, f"unexpected package tree: {root.name}")
    return files


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--generated-root", required=True, type=Path)
    parser.add_argument("--promote", action="store_true", help="write after the complete no-collision preflight; default is check-only")
    args = parser.parse_args()
    source = args.generated_root
    require(source.is_absolute() and source.resolve() == source and not source.is_symlink(), "generated root must be a literal resolved absolute directory")
    require(source != TARGET and TARGET not in source.parents, "generated source must be separate from managed target")
    require(TARGET.resolve() == TARGET and stat.S_ISDIR(TARGET.lstat().st_mode), "managed target must be a real repository directory")
    batch = json.loads(regular_file(HERE / "atomic-analysis-skill-batch.json"))
    index_bytes = regular_file(source / INDEX)
    index = json.loads(index_bytes)
    expected_names = batch["create_new_families"]
    actual_names = [row["family_id"] for row in index["families"]]
    require(actual_names == expected_names and len(set(actual_names)) == 66, "generated family set differs from accepted batch")
    require(index["bindings"] == batch["bindings"] and index["create_new_count"] == 66, "generated index bindings/count differ")
    require({p.name for p in source.iterdir()} == set(actual_names) | {INDEX, REPORT}, "unexpected generated root entries")
    packages = {}
    for row in index["families"]:
        name = row["family_id"]
        files = read_package(source / name)
        require(tree_hash(files) == row["tree_sha256"], f"generated tree hash differs: {name}")
        provenance = json.loads(files["references/source_provenance.json"])
        require(provenance["bindings"] == batch["bindings"], f"package bindings differ: {name}")
        packages[name] = files
        require(not os.path.lexists(TARGET / name), f"target already exists: {name}")
    artifacts = {INDEX: index_bytes, REPORT: regular_file(source / REPORT)}
    for name in artifacts:
        require(not os.path.lexists(HERE / name), f"accepted artifact already exists: {name}")
    print(f"preflight: families={len(packages)} files={sum(len(files) for files in packages.values())} existing_target_collisions=0")
    if not args.promote:
        return
    # mkdir and exclusive file creation refuse races instead of overwriting.
    # A failure preserves any newly created partial tree for inspection.
    for name, files in packages.items():
        destination = TARGET / name
        destination.mkdir()
        for directory in sorted(PACKAGE_DIRS):
            (destination / directory).mkdir()
        for relative, data in sorted(files.items()):
            with (destination / relative).open("xb") as handle:
                handle.write(data)
        require(read_package(destination) == files, f"post-placement mismatch: {name}")
    for name, data in artifacts.items():
        with (HERE / name).open("xb") as handle:
            handle.write(data)
    print("promoted: 66 new packages and2 acceptance artifacts; no existing file overwritten")


if __name__ == "__main__":
    main()
