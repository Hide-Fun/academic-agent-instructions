#!/usr/bin/env python3
"""Sync the two Book indexes, linking to canonical repository files."""
import argparse
from pathlib import Path
import re
from urllib.parse import quote, urlsplit

ROOT = Path(__file__).resolve().parents[1]
BASE = "https://github.com/Hide-Fun/academic-agent-instructions/blob/main/"


def rendered(source: Path) -> str:
    def canonical(match):
        target = match.group(1)
        if target.startswith("#") or urlsplit(target).scheme:
            return match.group(0)
        path, separator, anchor = target.partition("#")
        resolved = (ROOT / path).resolve()
        if not resolved.is_relative_to(ROOT) or not resolved.exists():
            raise ValueError(f"missing or external local reference in {source.name}: {target}")
        return "](" + BASE + quote(path, safe="/.") + (separator + anchor if separator else "") + ")"

    return re.sub(r"\]\(([^)]+)\)", canonical, source.read_text(encoding="utf-8"))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true")
    args = parser.parse_args()
    outputs = {ROOT / "_book" / name: rendered(ROOT / name)
               for name in ("SKILLS.md", "ATOMIC_ANALYSIS_SKILLS.md")}
    stale = []
    for destination, text in outputs.items():
        if args.check:
            if not destination.exists() or destination.read_text(encoding="utf-8") != text:
                stale.append(destination.name)
        else:
            destination.write_text(text, encoding="utf-8")
    if stale:
        parser.exit(1, "stale Book indexes: " + ", ".join(stale) + "\n")
    print("Book Skill indexes: canonical content and local reference targets verified")


if __name__ == "__main__":
    main()
