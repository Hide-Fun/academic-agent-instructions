#!/usr/bin/env python3
"""Independent validator for the strict O048 v8 survivor safety audit."""

from __future__ import annotations

import argparse
import csv
import hashlib
import json
import re
import sys
from collections import Counter
from pathlib import Path


OP_FIELDS = ["operation_id", "current_family", "current_module", "current_summary", "current_parameters_json", "current_questions_json", "current_locator", "source_sha256", "source_line_count", "locator_sha256", "detected_signatures_json", "delimiter_delta_json", "disposition", "evidence", "proposed_module", "proposed_summary", "proposed_parameters_json", "proposed_questions_json", "proposed_line_start", "proposed_line_end", "unresolved_limit"]
FAMILY_FIELDS = ["v8_row", "current_family", "current_module_scope", "current_contract", "current_questions_json", "current_readiness", "current_operation_ids_json", "survivor_operation_ids_json", "disposition", "proposed_family", "proposed_module_scope", "proposed_contract", "proposed_questions_json", "proposed_readiness", "proposed_blocked_by_json", "evidence", "unresolved_limit"]
MODULES = {"PREP", "VIZ", "STAT"}
DISPOSITIONS = {"retain", "correct", "block"}


def sha(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def read(path: Path, fields: list[str] | None = None) -> list[dict[str, str]]:
    with path.open("r", encoding="utf-8", newline="") as h:
        r = csv.DictReader(h, delimiter="\t")
        if fields is not None and r.fieldnames != fields:
            raise ValueError(f"{path}: unexpected fields")
        return list(r)


def strip_code(text: str) -> str:
    out, quote, escape, i = [], None, False, 0
    while i < len(text):
        ch = text[i]
        if quote:
            if escape:
                escape = False
            elif ch == "\\":
                escape = True
            elif ch == quote:
                quote = None
            out.append("\n" if ch == "\n" else " ")
            i += 1
            continue
        if ch in "'\"":
            quote = ch
            out.append(" ")
        elif ch == "#":
            while i < len(text) and text[i] != "\n":
                out.append(" ")
                i += 1
            continue
        else:
            out.append(ch)
        i += 1
    return "".join(out)


def forbidden_signatures(path: Path, text: str) -> list[str]:
    suffix = path.suffix.lower()
    if suffix in {".sh", ".bash", ".zsh"} or path.name.lower() in {"snakefile", "makefile"}:
        code = "\n".join(re.sub(r"(^|\s)#.*$", r"\1", x) for x in text.splitlines())
        tests = {
            "shell-redirection": r"(^|[^<])(?:>>?|&>|2>|<)",
            "shell-pipeline": r"(^|[^|])\|(?![|>])",
            "shell-mutation": r"(^|[;&\n]\s*)(?:mkdir|rm|cp|mv|install)\b",
            "shell-wrapper": r"\b(?:Rscript|python3?|bash|sh|quarto|snakemake)\b",
            "shell-output-option": r"(?:^|\s)(?:-o|--out(?:put|dir)?|--prefix|--output-dir|--output_dir)(?:=|\s)",
            "shell-discovery": r"\b(?:find|ls)\b|[*?][A-Za-z0-9_.-]*",
        }
        return sorted(k for k, p in tests.items() if re.search(p, code, re.M))
    code = strip_code(text)
    patterns = {
        "read": r"(?<![A-Za-z0-9_.])(?:read(?:_[A-Za-z0-9_.]+|\.[A-Za-z0-9_.]+)?|readRDS|load|st_read|vroom|dir_ls|list\.files)\s*\(",
        "write": r"(?<![A-Za-z0-9_.])(?:write(?:_[A-Za-z0-9_.]+|\.[A-Za-z0-9_.]+)?|writeRDS|saveRDS|save|st_write)\s*\(|\.(?:to_csv|to_excel|write_text|write_bytes|savefig)\s*\(",
        "device": r"(?<![A-Za-z0-9_.])(?:cairo_pdf|pdf|png|jpeg|tiff|svg|bmp|quartz|dev\.off|ggsave)\s*\(",
        "wrapper": r"(?<![A-Za-z0-9_.])(?:source|sys\.source|system|system2|render|knit)\s*\(|\b(?:subprocess|runpy|os\.system|execfile)\b",
        "serialization": r"(?<![A-Za-z0-9_.])(?:serialize|unserialize|dput|dump|sink)\s*\(|\b(?:pickle|joblib)\.(?:load|dump)\s*\(",
        "mutation": r"(?<![A-Za-z0-9_.])(?:dir\.create|file\.create|file\.copy|file\.remove|unlink|setwd)\s*\(|\.(?:mkdir|unlink|rmdir)\s*\(",
        "py-open": r"(?<![A-Za-z0-9_.])open\s*\(",
    }
    return sorted(k for k, p in patterns.items() if re.search(p, code, re.I))


def validate(args: argparse.Namespace) -> None:
    inp, aud, src = args.input_root.resolve(), args.audit_root.resolve(), args.source_root.resolve()
    prov = {r["operation_id"]: r for r in read(inp / "analysis-operation-provenance-v8.tsv") if r["action"] == "create_new"}
    cat_rows = read(inp / "analysis-family-catalog-v8.tsv")
    cat = {r["canonical_family"]: r for r in cat_rows}
    ops = read(aud / "survivor-operation-safety-audit-v8.tsv", OP_FIELDS)
    fams = read(aud / "survivor-family-semantic-audit-v8.tsv", FAMILY_FIELDS)
    if len(prov) != 147 or len(ops) != 147 or [r["operation_id"] for r in ops] != sorted(prov):
        raise ValueError("operation coverage/order is not exact 147")
    if len(cat) != 67 or len(fams) != 67 or [r["current_family"] for r in fams] != [r["canonical_family"] for r in cat_rows]:
        raise ValueError("family coverage/order is not exact 67")
    om = {r["operation_id"]: r for r in ops}
    for r in ops:
        oid, p = r["operation_id"], prov[r["operation_id"]]
        if r["disposition"] not in DISPOSITIONS:
            raise ValueError(f"{oid}: bad disposition")
        path = src / p["repo_root"] / p["relative_path"]
        data = path.read_bytes()
        if sha(data) != p["content_sha256"] or r["source_sha256"] != p["content_sha256"]:
            raise ValueError(f"{oid}: source hash mismatch")
        lines = data.decode("utf-8").splitlines()
        s, e = int(p["line_start"]), int(p["line_end"])
        if not (1 <= s <= e <= len(lines)):
            raise ValueError(f"{oid}: current bounds invalid")
        block = "\n".join(lines[s - 1:e])
        if r["current_locator"] != f"{p['repo_root']}/{p['relative_path']}:{s}-{e}" or r["locator_sha256"] != sha(block.encode()):
            raise ValueError(f"{oid}: locator mismatch")
        if json.loads(r["current_parameters_json"]) != json.loads(p["source_confirmed_parameters"]) or json.loads(r["current_questions_json"]) != json.loads(p["author_input_needed"]):
            raise ValueError(f"{oid}: current values differ from v8")
        if r["disposition"] == "block":
            if any((r["proposed_module"], r["proposed_summary"], r["proposed_line_start"], r["proposed_line_end"])) or not r["unresolved_limit"]:
                raise ValueError(f"{oid}: blocked row retains proposal or lacks limit")
        else:
            ps, pe = int(r["proposed_line_start"]), int(r["proposed_line_end"])
            if not (1 <= ps <= pe <= len(lines)):
                raise ValueError(f"{oid}: proposed bounds invalid")
            proposed = "\n".join(lines[ps - 1:pe])
            bad = forbidden_signatures(path, proposed)
            if bad:
                raise ValueError(f"{oid}: retained/corrected block has forbidden signatures {bad}")
            if r["proposed_module"] not in MODULES or not r["proposed_summary"]:
                raise ValueError(f"{oid}: incomplete proposal")
            if r["disposition"] == "retain" and (ps, pe) != (s, e):
                raise ValueError(f"{oid}: retain changed bounds")

    expected = {
        "op-364367be5e1b02da": ("correct", "483", "489"),
        "op-40eaa6a3b940505b": ("block", "", ""),
        "op-52655ad8078864bb": ("block", "", ""),
        "op-69db58e1eb6eef4c": ("block", "", ""),
        "op-95bd2f3bf51f24b9": ("block", "", ""),
        "op-da96db75a6699573": ("block", "", ""),
        "op-5643eb332d0a049d": ("block", "", ""),
    }
    for oid, value in expected.items():
        if (om[oid]["disposition"], om[oid]["proposed_line_start"], om[oid]["proposed_line_end"]) != value:
            raise ValueError(f"{oid}: required O047 assertion missing")

    proposed_names = []
    for line, r in enumerate(fams, 2):
        c = cat[r["current_family"]]
        if r["v8_row"] != str(line) or json.loads(r["current_operation_ids_json"]) != sorted(json.loads(c["implementation_variants"])):
            raise ValueError(f"{r['current_family']}: current family membership mismatch")
        expected_survivors = [oid for oid in json.loads(r["current_operation_ids_json"]) if om[oid]["disposition"] != "block"]
        if json.loads(r["survivor_operation_ids_json"]) != expected_survivors:
            raise ValueError(f"{r['current_family']}: survivor membership mismatch")
        if not expected_survivors:
            if r["disposition"] != "remove" or r["proposed_family"]:
                raise ValueError(f"{r['current_family']}: empty family not removed")
            continue
        if r["disposition"] not in {"retain", "correct"} or not r["proposed_family"]:
            raise ValueError(f"{r['current_family']}: surviving family lacks proposal")
        proposed_names.append(r["proposed_family"])
        mods = "/".join(m for m in ("PREP", "VIZ", "STAT") if any(om[oid]["proposed_module"] == m for oid in expected_survivors))
        if r["proposed_module_scope"] != mods:
            raise ValueError(f"{r['current_family']}: module scope mismatch")
        qs, blocked = json.loads(r["proposed_questions_json"]), json.loads(r["proposed_blocked_by_json"])
        if any("," in q or " and " in q.lower() for q in qs):
            raise ValueError(f"{r['current_family']}: non-atomic author question")
        if mods == "VIZ" and any(re.search(r"experimental unit|denominator|matrix grain|taxonomy authority|tip-label|trait coding|transition model|root treatment", q, re.I) for q in qs):
            raise ValueError(f"{r['current_family']}: unsupported VIZ question")
        if "STAT" in mods and qs and (r["proposed_readiness"] != "blocked" or blocked != qs):
            raise ValueError(f"{r['current_family']}: STAT blocked parity failure")
        if "STAT" not in mods and r["proposed_readiness"] == "blocked":
            raise ValueError(f"{r['current_family']}: non-STAT family incorrectly blocked")
        if re.search(r"(?:/Users/|~/|\.csv\b|\.pdf\b|ggsave|write_|read_)", r["proposed_contract"], re.I):
            raise ValueError(f"{r['current_family']}: file/path setting leaked into contract")
    if len(proposed_names) != len(set(proposed_names)):
        raise ValueError("proposed family-name collision")

    # Built-in negative fixtures prove the scanner rejects the earlier classes
    # of false-clean evidence and a wrapper-only source.
    fixtures = [
        (Path("fixture.R"), 'cairo_pdf("x.pdf")\np <- ggplot(x)\ndev.off()'),
        (Path("fixture.sh"), 'tool input.fastq > output.tsv'),
        (Path("fixture.sh"), 'Rscript scripts/analysis.R'),
    ]
    if any(not forbidden_signatures(path, text) for path, text in fixtures):
        raise ValueError("negative fixture was not rejected")

    summary = (aud / "survivor-safety-audit-v8-summary.md").read_text(encoding="utf-8")
    for name in ("survivor-operation-safety-audit-v8.tsv", "survivor-family-semantic-audit-v8.tsv"):
        m = re.search(rf"`{re.escape(name)}` SHA-256: `([0-9a-f]{{64}})`", summary)
        if not m or m.group(1) != sha((aud / name).read_bytes()):
            raise ValueError(f"summary hash mismatch: {name}")


def main() -> int:
    p = argparse.ArgumentParser()
    p.add_argument("--input-root", type=Path, required=True)
    p.add_argument("--audit-root", type=Path, required=True)
    p.add_argument("--source-root", type=Path, required=True)
    try:
        args = p.parse_args()
        validate(args)
        ops = read(args.audit_root / "survivor-operation-safety-audit-v8.tsv", OP_FIELDS)
        fams = read(args.audit_root / "survivor-family-semantic-audit-v8.tsv", FAMILY_FIELDS)
        print(f"PASS operations=147 operation_dispositions={dict(sorted(Counter(r['disposition'] for r in ops).items()))} families=67 family_dispositions={dict(sorted(Counter(r['disposition'] for r in fams).items()))} source_hashes=147 source_bounds=147 negative_fixtures=3")
        return 0
    except (OSError, ValueError, json.JSONDecodeError) as exc:
        print(f"FAIL {exc}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
