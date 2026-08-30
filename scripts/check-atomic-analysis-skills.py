#!/usr/bin/env python3
"""Check accepted spec-only atomic Skills offline, never original analysis code.

The acceptance index, central validator and generator are trusted repository
inputs, not a signature or an operating-system sandbox. All packages pass a
closed-file-set and byte-identity preflight before any package code executes.
"""

from __future__ import annotations

import argparse
import ast
import hashlib
import json
import os
import re
import stat
import subprocess
import sys
from pathlib import Path
from typing import Any


# Historical acceptance remains immutable; this index is the current distribution.
DEFAULT_INDEX = "scripts/atomic-analysis-active-index.json"
SKILLS = ".agents/skills"
VALIDATOR = "scripts/atomic-analysis-skill-validator.py"
GENERATOR = "scripts/generate-atomic-analysis-skill.py"
BINDING_KEYS = [
    "catalog_sha256", "operation_provenance_sha256",
    "packaging_contract_sha256", "verification_sha256",
]
ATOMIC_REFS = tuple(
    f"references/{stem}_{suffix}"
    for stem in ("data_preprocessing", "data_visualization", "statistical_analysis")
    for suffix in ("workflow.md", "params.json")
)
PROVENANCE = "references/source_provenance.json"
PACKAGE_FILES = frozenset((
    "SKILL.md", "agents/openai.yaml", *ATOMIC_REFS, PROVENANCE,
    "scripts/quick_validate.py", "tests/contract_test.py",
))
PACKAGE_DIRS = frozenset(("agents", "references", "scripts", "tests"))


class CheckError(ValueError):
    pass


def fail(path: str, rule: str, message: str) -> None:
    raise CheckError(f"{path}:{rule}:{message}")


def safe_relative(value: str) -> bool:
    return bool(value) and not any(c in value for c in "\\:\0") and not value.startswith("~") and all(
        part not in {"", ".", ".."} for part in value.split("/")
    )


def checked_path(root: Path, relative: str, *, directory: bool = False) -> Path:
    if not safe_relative(relative):
        fail(".", "unsafe-path", "expected a safe repository-relative POSIX path")
    current = root
    parts = relative.split("/")
    for index, part in enumerate(parts):
        current = current / part
        label = "/".join(parts[:index + 1])
        try:
            mode = current.lstat().st_mode
        except FileNotFoundError:
            fail(label, "missing-path", "required path does not exist")
        if stat.S_ISLNK(mode):
            fail(label, "symlink", "symbolic links are not permitted")
        need_directory = index < len(parts) - 1 or directory
        if not (stat.S_ISDIR(mode) if need_directory else stat.S_ISREG(mode)):
            fail(label, "file-type", "expected a directory" if need_directory else "expected a regular file")
    return current


def read_json(path: Path, label: str) -> Any:
    def unique_object(pairs: list[tuple[str, Any]]) -> dict[str, Any]:
        result: dict[str, Any] = {}
        for key, value in pairs:
            if key in result:
                fail(label, "json-duplicate-key", "duplicate object keys are not permitted")
            result[key] = value
        return result

    try:
        return json.loads(path.read_text(encoding="utf-8"), object_pairs_hook=unique_object)
    except (UnicodeError, json.JSONDecodeError):
        fail(label, "json-syntax", "expected valid UTF-8 JSON")


def hash_string(value: Any) -> bool:
    return isinstance(value, str) and re.fullmatch(r"[0-9a-f]{64}", value) is not None


def load_index(root: Path, relative: str) -> dict[str, Any]:
    data = read_json(checked_path(root, relative), relative)
    if not isinstance(data, dict) or list(data) != [
        "schema_version", "bindings", "create_new_count", "families"
    ]:
        fail(relative, "index-schema", "expected schema_version, bindings, create_new_count, families in order")
    if data["schema_version"] != "1.0":
        fail(relative, "index-schema", "schema_version must be 1.0")
    bindings = data["bindings"]
    if not isinstance(bindings, dict) or list(bindings) != BINDING_KEYS or not all(
        hash_string(value) for value in bindings.values()
    ):
        fail(relative, "index-bindings", "expected the four ordered lowercase SHA-256 bindings")
    records = data["families"]
    if not isinstance(records, list):
        fail(relative, "index-families", "families must be an array")
    names = []
    for number, record in enumerate(records):
        label = f"{relative}#families[{number}]"
        if not isinstance(record, dict) or list(record) != ["family_id", "tree_sha256"]:
            fail(label, "index-family", "expected family_id then tree_sha256")
        name = record["family_id"]
        if not isinstance(name, str) or len(name) >= 64 or not re.fullmatch(r"[a-z0-9]+(?:-[a-z0-9]+)*", name):
            fail(label, "unsafe-family", "family_id must be lowercase kebab-case shorter than 64 characters")
        if not hash_string(record["tree_sha256"]):
            fail(label, "index-tree-hash", "tree_sha256 must be lowercase 64-hex")
        names.append(name)
    if names != sorted(set(names)):
        fail(relative, "index-order", "family IDs must be sorted and unique")
    if type(data["create_new_count"]) is not int or data["create_new_count"] != len(records):
        fail(relative, "index-count", "create_new_count must equal the family count")
    return data


def contract_template(root: Path) -> bytes:
    """Extract only the reviewed literal; never import or execute the generator."""
    path = checked_path(root, GENERATOR)
    try:
        tree = ast.parse(path.read_bytes(), filename=GENERATOR)
    except (SyntaxError, UnicodeError):
        fail(GENERATOR, "contract-template", "generator must be valid Python")
    functions = [node for node in tree.body if isinstance(node, ast.FunctionDef) and node.name == "contract_test_text"]
    if len(functions) != 1 or len(functions[0].body) != 1:
        fail(GENERATOR, "contract-template", "expected one literal-only contract_test_text function")
    statement = functions[0].body[0]
    if not isinstance(statement, ast.Return) or not isinstance(statement.value, ast.Constant) or not isinstance(statement.value.value, str):
        fail(GENERATOR, "contract-template", "contract_test_text must return a string literal")
    return statement.value.value.encode("utf-8")


def atomic_packages(root: Path) -> set[str]:
    """Detect v1.1 provenance OR all six references, not old isotope references."""
    skills = checked_path(root, SKILLS, directory=True)
    found: set[str] = set()
    for child in sorted(skills.iterdir()):
        label = f"{SKILLS}/{child.name}"
        mode = child.lstat().st_mode
        if stat.S_ISLNK(mode):
            fail(label, "symlink", "symbolic links are not permitted")
        if not stat.S_ISDIR(mode):
            continue
        refs = child / "references"
        if not refs.exists() and not refs.is_symlink():
            continue
        checked_path(root, f"{label}/references", directory=True)
        present: set[str] = set()
        provenance: Any = None
        for relative in (*ATOMIC_REFS, PROVENANCE):
            path = child / relative
            if path.exists() or path.is_symlink():
                checked_path(root, f"{label}/{relative}")
                present.add(relative)
                if relative == PROVENANCE:
                    provenance = read_json(path, f"{label}/{relative}")
        if set(ATOMIC_REFS) <= present or (isinstance(provenance, dict) and provenance.get("schema_version") == "1.1"):
            found.add(child.name)
    return found


def package_files(root: Path, name: str) -> dict[str, bytes]:
    label = f"{SKILLS}/{name}"
    package = checked_path(root, label, directory=True)
    files: dict[str, bytes] = {}

    def visit(directory: Path) -> None:
        for path in sorted(directory.iterdir()):
            relative = path.relative_to(package).as_posix()
            path_label = f"{label}/{relative}"
            mode = path.lstat().st_mode
            if stat.S_ISLNK(mode):
                fail(path_label, "symlink", "symbolic links are not permitted")
            if stat.S_ISDIR(mode):
                if relative not in PACKAGE_DIRS:
                    fail(path_label, "package-allowlist", "unexpected directory in spec-only package")
                visit(path)
            elif stat.S_ISREG(mode):
                if relative not in PACKAGE_FILES:
                    fail(path_label, "package-allowlist", "unexpected file in spec-only package")
                files[relative] = path.read_bytes()
            else:
                fail(path_label, "file-type", "expected a regular file or directory")

    visit(package)
    for relative in sorted(PACKAGE_FILES - files.keys()):
        fail(f"{label}/{relative}", "package-missing", "required package file is absent")
    return files


def tree_hash(files: dict[str, bytes]) -> str:
    """Same relative-NUL-hex-LF recipe as batch-generate-atomic-analysis-skills."""
    digest = hashlib.sha256()
    for relative, content in sorted(files.items()):
        digest.update(relative.encode("utf-8") + b"\0")
        digest.update(hashlib.sha256(content).hexdigest().encode("ascii") + b"\n")
    return digest.hexdigest()


def preflight(root: Path, index: dict[str, Any]) -> None:
    expected = {item["family_id"] for item in index["families"]}
    actual = atomic_packages(root)
    for name in sorted(expected - actual):
        fail(f"{SKILLS}/{name}", "closure-missing", "accepted atomic package is missing or lacks its markers")
    for name in sorted(actual - expected):
        fail(f"{SKILLS}/{name}", "closure-extra", "atomic package is not in the acceptance index")
    validator = checked_path(root, VALIDATOR).read_bytes()
    contract = contract_template(root)
    for record in index["families"]:
        name = record["family_id"]
        label = f"{SKILLS}/{name}"
        files = package_files(root, name)
        if files["scripts/quick_validate.py"] != validator:
            fail(f"{label}/scripts/quick_validate.py", "validator-identity", "bytes differ from the central validator")
        if files["tests/contract_test.py"] != contract:
            fail(f"{label}/tests/contract_test.py", "contract-identity", "bytes differ from the current generator template")
        provenance = read_json(root / label / PROVENANCE, f"{label}/{PROVENANCE}")
        if not isinstance(provenance, dict) or provenance.get("schema_version") != "1.1":
            fail(f"{label}/{PROVENANCE}", "provenance-schema", "accepted packages require provenance schema 1.1")
        if provenance.get("bindings") != index["bindings"]:
            fail(f"{label}/{PROVENANCE}", "provenance-bindings", "bindings differ from the acceptance index")
        if tree_hash(files) != record["tree_sha256"]:
            fail(label, "tree-hash", "package tree differs from its accepted SHA-256")


def check(root: Path, index_relative: str) -> int:
    index = load_index(root, index_relative)
    preflight(root, index)
    environment = os.environ.copy()
    for key in ("PYTHONPATH", "PYTHONHOME", "PYTHONSTARTUP"):
        environment.pop(key, None)
    environment["PYTHONDONTWRITEBYTECODE"] = "1"
    environment["PYTHONSAFEPATH"] = "1"
    for record in index["families"]:
        for relative in ("scripts/quick_validate.py", "tests/contract_test.py"):
            label = f"{SKILLS}/{record['family_id']}/{relative}"
            result = subprocess.run(
                [sys.executable, "-I", "-B", str(root / label)],
                cwd=root, env=environment, capture_output=True, text=True, check=False,
            )
            if result.returncode != 0:
                fail(label, "execution-failed", f"approved static check exited with status {result.returncode}")
    # Assert that static checks did not add bytecode or change the accepted trees.
    preflight(root, index)
    return len(index["families"])


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", required=True, type=Path)
    parser.add_argument("--index", default=DEFAULT_INDEX, help="index path relative to --root (or absolute within it)")
    args = parser.parse_args(argv)
    try:
        root = args.root.absolute()
        for ancestor in (root, *root.parents):
            if ancestor.is_symlink():
                fail(".", "symlink", "repository root and its ancestors must not be symbolic links")
        if not root.is_dir():
            fail(".", "root-directory", "repository root must be an existing directory")
        index_relative = args.index
        if Path(index_relative).is_absolute():
            try:
                index_relative = Path(index_relative).relative_to(root).as_posix()
            except ValueError:
                fail(".", "unsafe-path", "acceptance index must be inside the repository root")
        count = check(root, index_relative)
        print(f"atomic-analysis-skills: accepted={count} quick_validate={count} contract_test={count}")
        return 0
    except CheckError as exc:
        print(str(exc), file=sys.stderr)
        return 1
    except OSError as exc:
        print(f".:filesystem:{type(exc).__name__}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
