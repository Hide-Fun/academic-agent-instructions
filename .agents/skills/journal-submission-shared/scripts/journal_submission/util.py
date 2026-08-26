from __future__ import annotations

import hashlib
import json
import os
import re
import unicodedata
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Iterable

WORD_RE = re.compile(r"[A-Za-z0-9]+(?:['’\-][A-Za-z0-9]+)*")


def utc_now_iso() -> str:
    return datetime.now(timezone.utc).isoformat(timespec="seconds")


def load_json(path: Path) -> dict[str, Any]:
    with path.open("r", encoding="utf-8") as handle:
        data = json.load(handle)
    if not isinstance(data, dict):
        raise ValueError(f"Expected a JSON object: {path}")
    return data


def write_json(path: Path, data: Any) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", encoding="utf-8") as handle:
        json.dump(data, handle, ensure_ascii=False, indent=2)
        handle.write("\n")


def write_text(path: Path, text: str) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", encoding="utf-8", newline="\n") as handle:
        handle.write(text)


def resolve_path(project_root: Path, value: str | None) -> Path | None:
    if not value:
        return None
    path = Path(os.path.expandvars(os.path.expanduser(value)))
    if not path.is_absolute():
        path = project_root / path
    return path.resolve()


def relative_display(path: Path | None, project_root: Path) -> str:
    if path is None:
        return ""
    try:
        return str(path.relative_to(project_root))
    except ValueError:
        return str(path)


def sha256_file(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for chunk in iter(lambda: handle.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def canonical_matrix_hash(rows: Iterable[Iterable[Any]]) -> str:
    digest = hashlib.sha256()
    for row in rows:
        encoded = json.dumps(list(row), ensure_ascii=False, separators=(",", ":"))
        digest.update(encoded.encode("utf-8"))
        digest.update(b"\n")
    return digest.hexdigest()


def normalize_space(value: str) -> str:
    return re.sub(r"\s+", " ", value).strip()


def normalize_heading(value: str) -> str:
    value = unicodedata.normalize("NFKC", value)
    value = normalize_space(value).strip(" :.-")
    value = value.casefold()
    aliases = {
        "materials & methods": "materials and methods",
        "material and methods": "materials and methods",
        "methods": "materials and methods",
        "acknowledgments": "acknowledgements",
        "author contribution": "author contributions",
        "authors' contributions": "author contributions",
        "authors’ contributions": "author contributions",
        "competing interests": "competing interests",
        "conflict of interest": "conflicts of interest",
        "conflicts of interests": "conflicts of interest",
        "literature cited": "references",
        "data availability statement": "data availability",
        "availability of data and materials": "availability of data and materials",
        "supporting information": "supplementary information",
        "supplemental information": "supplementary information",
        "supplementary data": "supplementary information",
        "supplemental data": "supplementary information",
        "declarations": "statements and declarations",
    }
    return aliases.get(value, value)


def word_count(text: str) -> int:
    return len(WORD_RE.findall(text))


def natural_key(value: str) -> list[Any]:
    parts = re.split(r"(\d+)", value.casefold())
    return [int(part) if part.isdigit() else part for part in parts]


def first_nonempty(*values: Any) -> Any:
    for value in values:
        if value not in (None, "", [], {}):
            return value
    return None


def extension(path: str) -> str:
    return Path(path).suffix.lower().lstrip(".")


def boolish(value: Any) -> bool | None:
    if isinstance(value, bool):
        return value
    if isinstance(value, str):
        lowered = value.strip().casefold()
        if lowered in {"true", "yes", "present", "pass", "1"}:
            return True
        if lowered in {"false", "no", "absent", "fail", "0"}:
            return False
    return None
