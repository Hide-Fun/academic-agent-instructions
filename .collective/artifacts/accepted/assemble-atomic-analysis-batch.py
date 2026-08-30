#!/usr/bin/env python3
"""Bind the independently accepted O079 content without changing its semantics."""

from __future__ import annotations

import argparse
import csv
import hashlib
import io
import json
from collections import Counter
from pathlib import Path


HERE = Path(__file__).resolve().parent
MANIFESTS = HERE / "atomic-analysis-manifests"
PREBINDING_DIGEST = "dc4712a31e35e7d16a870a47d1ffcc21092d462412e8d269574bbf992d9ef50b"
PARENT_BINDINGS = {
    "catalog_sha256": "05806e37fb61f6af0507972b8e704c0df727e1a60abf870185b20db6cc40e561",
    "operation_provenance_sha256": "32b590813daf5dd9241335d46a49cdff5ace7b5351a36e44b40482eeae471d1d",
    "packaging_contract_sha256": "7327616555b9b02229a4c117b2703502d9cd9463f691dd182a354e692f4c72d2",
    "verification_sha256": "babc0a0ee7e9128976df482d8af10ac74281a64346de38eb1d5b01092b7f64fe",
}
BINDING_ARTIFACTS = {
    "catalog_sha256": ("analysis-family-catalog-v12.tsv", "57b6a1d40e3fb8196c1af39bcdeea1473ce9f48bc615869d78ebc0a8fb93e3c4"),
    "operation_provenance_sha256": ("analysis-operation-provenance-v12.tsv", "51ebf74583857912f69d8526fcddcd3c6d280139293bcffca2a5823d3d1bba1f"),
    "packaging_contract_sha256": ("skill-packaging-contract.md", "7327616555b9b02229a4c117b2703502d9cd9463f691dd182a354e692f4c72d2"),
    "verification_sha256": ("analysis-family-catalog-v12-verification.md", "1e47d70a6cd4bad791ab5e42083c0f723c4cbe531be6a6b39f7ce1c8800d80b1"),
}
ROSTERS = {
    "atomic-analysis-review-preprocessing.json": "ac70c8b397e54508229520aae373e46108e81ac686660a50a885ae4993108062",
    "atomic-analysis-review-statistics.json": "b32311f4496354053da2c636ccbf23e47c726ef6fceb509f290f6587f0a9be11",
    "atomic-analysis-review-visualization.json": "d391b84b6401772363a1a58458dac857500dd07e7f76bacb714973aec5ba9025",
}
MODULES = {"preprocessing": "PREP", "statistics": "STAT", "visualization": "VIZ"}


def require(condition: bool, message: str) -> None:
    if not condition:
        raise ValueError(message)


def sha(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def encoded(value: object) -> bytes:
    return (json.dumps(value, ensure_ascii=False, indent=2) + "\n").encode()


def bound_file(name: str, expected: str) -> bytes:
    path = HERE / name
    require(path.is_file() and not path.is_symlink(), f"not a regular artifact: {name}")
    value = path.read_bytes()
    require(sha(value) == expected, f"accepted artifact changed: {name}")
    return value


def set_digest(files: dict[str, bytes]) -> str:
    return sha(b"".join(name.encode() + b"\0" + hashlib.sha256(data).digest() + b"\n" for name, data in sorted(files.items())))


def assemble(write: bool) -> None:
    bindings = {}
    for key, (name, expected) in BINDING_ARTIFACTS.items():
        bindings[key] = sha(bound_file(name, expected))
    with (HERE / "analysis-family-catalog-v12.tsv").open(newline="", encoding="utf-8") as handle:
        catalog = list(csv.DictReader(handle, delimiter="\t"))
    by_name = {row["canonical_family"]: row for row in catalog if row["action"] == "create_new"}
    require(len(by_name) == len(catalog) == 66, "catalog must contain exactly66 unique create_new families")
    paths = sorted(p for p in MANIFESTS.glob("*.json") if p.name != "review-roster.json")
    require({p.stem for p in paths} == set(by_name), "manifest family set differs")

    outputs: dict[Path, bytes] = {}
    prebinding = {}
    final_files = {}
    rows = []
    steps = Counter()
    questions = Counter()
    scopes = Counter()
    blocked = 0
    for path in paths:
        require(path.is_file() and not path.is_symlink(), f"invalid manifest path: {path.name}")
        raw = path.read_bytes()
        manifest = json.loads(raw)
        require(manifest["name"] == path.stem, f"name mismatch: {path.name}")
        require(manifest["bindings"] in (PARENT_BINDINGS, bindings), f"unaccepted bindings: {path.name}")
        require(raw == encoded(manifest), f"manifest serialization changed: {path.name}")
        semantic = {k: v for k, v in manifest.items() if k != "bindings"}
        semantic_hash = sha(json.dumps(semantic, sort_keys=True, ensure_ascii=False, separators=(",", ":")).encode())
        manifest["bindings"] = PARENT_BINDINGS
        prebinding[path.name] = encoded(manifest)
        manifest["bindings"] = bindings
        final_files[path.name] = encoded(manifest)
        outputs[path] = final_files[path.name]
        row = {"family_id": path.stem, "module_scope": by_name[path.stem]["module_scope"], "manifest_sha256": sha(outputs[path]), "semantic_sha256": semantic_hash, "source_operation_count": len(manifest["operation_step_coverage"])}
        scopes[row["module_scope"]] += 1
        for module, prefix in MODULES.items():
            spec = manifest["modules"][module]
            count = len(spec["steps"])
            steps[prefix] += count
            questions[prefix] += len(spec["author_input_needed"])
            row[f"{prefix.lower()}_steps"] = count
        row["author_inputs"] = sum(len(spec["author_input_needed"]) for spec in manifest["modules"].values())
        stat = manifest["modules"]["statistics"]
        row["stat_readiness"] = stat.get("execution_readiness", {}).get("status", "out_of_scope")
        if stat["applicability"] == "applicable":
            require(row["stat_readiness"] == "blocked", f"unblocked statistics: {path.name}")
            blocked += 1
        rows.append(row)
    require(set_digest(prebinding) == PREBINDING_DIGEST, "manifest content differs from O079 acceptance after reversing only binding metadata")
    require(dict(steps) == {"PREP": 163, "STAT": 100, "VIZ": 119}, "step totals changed")
    require(dict(questions) == {"PREP": 309, "STAT": 220, "VIZ": 239} and blocked == 22, "author decision or blocked totals changed")

    roster_rows = []
    for name, expected in ROSTERS.items():
        roster_rows.extend(json.loads(bound_file(name, expected))["families"])
    require(len(roster_rows) == 66 and {r["family"] for r in roster_rows} == set(by_name), "review shards have missing/duplicated families")
    roster = {"schema_version": "1.0", "families": sorted(roster_rows, key=lambda r: r["family"])}
    outputs[MANIFESTS / "review-roster.json"] = encoded(roster)
    batch = {"schema_version": "1.0", "bindings": bindings, "create_new_families": sorted(by_name), "manifests": [{"family_id": name, "manifest": f"atomic-analysis-manifests/{name}.json"} for name in sorted(by_name)]}
    outputs[HERE / "atomic-analysis-skill-batch.json"] = encoded(batch)
    stream = io.StringIO(newline="")
    writer = csv.DictWriter(stream, fieldnames=list(rows[0]), delimiter="\t", lineterminator="\n")
    writer.writeheader()
    writer.writerows(rows)
    outputs[HERE / "atomic-analysis-manifest-inventory.tsv"] = stream.getvalue().encode()
    report = [
        "# Accepted atomic manifest assembly (O030)", "",
        "All66 reviewed manifests were mechanically rebound to v12 catalog/provenance and O079 verification. No nonbinding field changed: reversing only bindings reproduces O079's exact prebinding content digest.", "",
        f"- O079 prebinding digest: `{PREBINDING_DIGEST}`",
        f"- Final66-manifest digest: `{set_digest(final_files)}`",
        "- Set digest recipe: filename + NUL + raw SHA256(file) + LF in filename order, followed by SHA-256.",
        "- Inventory semantic hash recipe: omit top-level bindings, JSON encode with sorted keys, UTF-8, ensure_ascii=false and compact comma/colon separators, then SHA-256.",
        f"- Final roster SHA-256: `{sha(outputs[MANIFESTS / 'review-roster.json'])}`",
        f"- Batch SHA-256: `{sha(outputs[HERE / 'atomic-analysis-skill-batch.json'])}`",
        f"- Inventory SHA-256: `{sha(outputs[HERE / 'atomic-analysis-manifest-inventory.tsv'])}`",
        "- Families: PREP-only31, STAT-only20, VIZ-only13, PREP/STAT2; source operations94.",
        "- Canonical steps382: PREP163, STAT100, VIZ119.",
        "- Unresolved author decisions768: PREP309, STAT220, VIZ239. All22 STAT-applicable families are blocked.",
        "- Roster is an exact union of the three independently reviewed shards; no review status was promoted by this assembly.", "",
        "## Verification boundary", "",
        "Source semantics are accepted by O073/O076/O079. This script proves identity and binding closure only. The separate O030 check report records schema/render/semantic executions; O031 independently verifies the final gate. No scientific analysis, model fitting or drawing is executed.", "",
        "## Reproduce assembly", "", "```bash",
        "python3 -B .collective/artifacts/accepted/assemble-atomic-analysis-batch.py --check",
        "```", "",
        "Use --write only to regenerate this exact accepted assembly. It refuses changed source artifacts or changed nonbinding manifest content.", "",
    ]
    outputs[HERE / "atomic-analysis-manifest-summary.md"] = "\n".join(report).encode()
    for path, data in outputs.items():
        require(not path.is_symlink() and (not path.exists() or path.is_file()), f"unsafe output: {path.name}")
        if not write:
            require(path.is_file() and path.read_bytes() == data, f"assembled output differs: {path.name}")
    if write:
        for path, data in outputs.items():
            path.write_bytes(data)
    print(f"PASS families=66 steps=382 author_inputs=768 blocked_STAT=22 manifest_digest={set_digest(final_files)} mode={'write' if write else 'check'}")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    mode = parser.add_mutually_exclusive_group(required=True)
    mode.add_argument("--write", action="store_true")
    mode.add_argument("--check", action="store_true")
    arguments = parser.parse_args()
    assemble(arguments.write)
