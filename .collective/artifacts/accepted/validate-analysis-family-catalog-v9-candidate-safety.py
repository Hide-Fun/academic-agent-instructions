#!/usr/bin/env python3
"""Independently reject unsafe or incomplete O049 create-new source bounds."""

from __future__ import annotations

import argparse
import csv
import json
import re
import sys
from pathlib import Path


def read(path: Path) -> list[dict[str, str]]:
    with path.open("r", encoding="utf-8", newline="") as handle:
        return list(csv.DictReader(handle, delimiter="\t"))


def strip_code(text: str) -> str:
    out: list[str] = []
    quote: str | None = None
    escape = False
    i = 0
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
        elif ch in "'\"":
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


def forbidden(path: Path, text: str) -> list[str]:
    suffix = path.suffix.lower()
    if suffix in {".sh", ".bash", ".zsh"} or path.name.lower() in {"snakefile", "makefile"}:
        code = "\n".join(re.sub(r"(^|\s)#.*$", r"\1", line) for line in text.splitlines())
        patterns = {
            "shell-redirection": r"(^|[^<])(?:>>?|&>|2>|<)",
            "shell-pipeline": r"(^|[^|])\|(?![|>])",
            "shell-mutation": r"(^|[;&\n]\s*)(?:mkdir|rm|cp|mv|install)\b",
            "shell-wrapper": r"\b(?:Rscript|python3?|bash|sh|quarto|snakemake)\b",
            "shell-output-option": r"(?:^|\s)(?:-o|--out(?:put|dir)?|--prefix|--output-dir|--output_dir)(?:=|\s)",
            "shell-discovery": r"\b(?:find|ls)\b|[*?][A-Za-z0-9_.-]*",
        }
        return sorted(name for name, pattern in patterns.items() if re.search(pattern, code, re.M))
    code = strip_code(text)
    patterns = {
        "read": r"(?<![A-Za-z0-9_.])(?:read(?:_[A-Za-z0-9_.]+|\.[A-Za-z0-9_.]+)?|readRDS|load|st_read|vroom|dir_ls|list\.files|rast|brick|stack)\s*\(",
        "write": r"(?<![A-Za-z0-9_.])(?:write(?:_[A-Za-z0-9_.]+|\.[A-Za-z0-9_.]+)?|writeRDS|saveRDS|save|st_write)\s*\(|\.(?:to_csv|to_excel|to_parquet|to_json|write_text|write_bytes|savefig)\s*\(",
        "device": r"(?<![A-Za-z0-9_.])(?:cairo_pdf|pdf|png|jpeg|tiff|svg|bmp|quartz|dev\.off|ggsave)\s*\(",
        "wrapper": r"(?<![A-Za-z0-9_.])(?:source|sys\.source|system|system2|render|knit)\s*\(|\b(?:subprocess|runpy|os\.system|execfile)\b",
        "serialization": r"(?<![A-Za-z0-9_.])(?:serialize|unserialize|dput|dump|sink)\s*\(|\b(?:pickle|joblib)\.(?:load|dump)\s*\(",
        "mutation": r"(?<![A-Za-z0-9_.])(?:dir\.create|file\.create|file\.copy|file\.remove|unlink|setwd)\s*\(|\.(?:mkdir|unlink|rmdir)\s*\(",
        "discovery": r"(?<![A-Za-z0-9_.])(?:list\.dirs|file_exists|file\.exists|Sys\.glob|glob|iglob)\s*\(|\.(?:glob|rglob)\s*\(",
        "py-open": r"(?<![A-Za-z0-9_.])open\s*\(",
    }
    return sorted(name for name, pattern in patterns.items() if re.search(pattern, code, re.I))


def delimiter_delta(text: str) -> dict[str, int]:
    code = strip_code(text)
    return {"paren": code.count("(") - code.count(")"), "bracket": code.count("[") - code.count("]"), "brace": code.count("{") - code.count("}")}


def incomplete(text: str) -> list[str]:
    code = strip_code(text).strip()
    problems: list[str] = []
    if any(delimiter_delta(text).values()):
        problems.append("unbalanced-delimiter")
    if re.search(r"^(?:%>%|\|>|\+)", code):
        problems.append("leading-continuation")
    if re.search(r"(?:%>%|\|>|\+|<-|=)\s*$", code):
        problems.append("trailing-continuation")
    return problems


def validate(args: argparse.Namespace) -> int:
    rows = read(args.candidate_root.resolve() / "analysis-operation-provenance-v9-candidate.tsv")
    create = [row for row in rows if row["action"] == "create_new"]
    if len(create) != 84:
        raise ValueError("create_new count is not 84")
    for row in create:
        path = args.source_root.resolve() / row["repo_root"] / row["relative_path"]
        lines = path.read_text(encoding="utf-8").splitlines()
        start, end = int(row["line_start"]), int(row["line_end"])
        block = "\n".join(lines[start - 1:end])
        bad = forbidden(path, block) + incomplete(block)
        if bad:
            raise ValueError(f"{row['operation_id']}: unsafe or incomplete source block {sorted(set(bad))}")

    by_id = {row["operation_id"]: row for row in rows}
    expected = {
        "op-364367be5e1b02da": ("create_new", "483", "489"),
        "op-40eaa6a3b940505b": ("blocked_unresolved", "", ""),
        "op-52655ad8078864bb": ("blocked_unresolved", "", ""),
        "op-69db58e1eb6eef4c": ("blocked_unresolved", "", ""),
        "op-95bd2f3bf51f24b9": ("blocked_unresolved", "", ""),
        "op-da96db75a6699573": ("blocked_unresolved", "", ""),
        "op-5643eb332d0a049d": ("blocked_unresolved", "", ""),
        "op-4a66843b28f690e0": ("blocked_unresolved", "", ""),
        "op-7b0f778e3f304578": ("blocked_unresolved", "", ""),
        "op-7e2614ec9d1267b6": ("blocked_unresolved", "", ""),
    }
    for oid, (action, start, end) in expected.items():
        row = by_id[oid]
        actual = (row["action"], row["line_start"] if action == "create_new" else "", row["line_end"] if action == "create_new" else "")
        if actual != (action, start, end):
            raise ValueError(f"{oid}: adversarial assertion differs")

    fixtures = [
        (Path("fixture.R"), 'cairo_pdf("x.pdf")\np <- ggplot(x)\ndev.off()'),
        (Path("fixture.sh"), "tool input.fastq > output.tsv"),
        (Path("fixture.sh"), "Rscript scripts/analysis.R"),
        (Path("fixture.R"), "x <- data %>%"),
        (Path("fixture.R"), "p <- ggplot(data) +"),
        (Path("fixture.R"), "scores <- result |>"),
    ]
    for path, text in fixtures:
        if not (forbidden(path, text) or incomplete(text)):
            raise ValueError(f"negative fixture escaped: {path}")
    return len(fixtures)


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--candidate-root", type=Path, required=True)
    parser.add_argument("--source-root", type=Path, required=True)
    try:
        fixtures = validate(parser.parse_args())
        print(f"PASS create_new=84 safe_bounds=84 adversarial_assertions=10 negative_fixtures={fixtures}")
        return 0
    except (OSError, ValueError, json.JSONDecodeError) as exc:
        print(f"FAIL {exc}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
