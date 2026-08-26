from __future__ import annotations

from dataclasses import asdict, dataclass, field
from pathlib import Path
from typing import Any

VALID_STATUSES = {
    "PASS",
    "FAIL",
    "AUTHOR CONFIRMATION",
    "EDITORIAL OFFICE CONFIRMATION",
    "UNVERIFIED",
    "NOT APPLICABLE",
}

VALID_RULE_STRENGTHS = {"MUST", "SHOULD", "ADVISORY", "EDITORIAL_RISK"}
VALID_VERIFICATION_STATES = {"VERIFIED", "PARTIALLY_VERIFIED", "BLOCKED"}
VALID_CONFIRMATION_OWNERS = {"AUTHOR", "EDITORIAL_OFFICE", "NONE"}
VALID_DELIVERY_ROLES = {"SUBMIT", "PROVENANCE_ONLY", "INTERMEDIATE", "ARCHIVE"}


@dataclass(slots=True)
class Heading:
    text: str
    level: int
    index: int


@dataclass(slots=True)
class Paragraph:
    text: str
    index: int
    style: str | None = None
    heading_level: int | None = None
    is_bullet: bool = False
    italic_ranges: list[tuple[int, int]] = field(default_factory=list)


@dataclass(slots=True)
class ManuscriptDocument:
    path: Path
    format: str
    text: str
    paragraphs: list[Paragraph]
    headings: list[Heading]
    sections: dict[str, str]
    metadata: dict[str, Any]
    features: dict[str, Any]
    tables_count: int = 0
    footnotes_count: int = 0


@dataclass(slots=True)
class Finding:
    id: str
    category: str
    status: str
    rule_strength: str
    verification_state: str
    confirmation_owner: str
    requirement: str
    location: str
    observed: str
    required_action: str
    source_url: str
    evidence: str = ""
    notes: str = ""

    def __post_init__(self) -> None:
        if self.status not in VALID_STATUSES:
            raise ValueError(f"Invalid status: {self.status}")
        if self.rule_strength not in VALID_RULE_STRENGTHS:
            raise ValueError(f"Invalid rule strength: {self.rule_strength}")
        if self.verification_state not in VALID_VERIFICATION_STATES:
            raise ValueError(f"Invalid verification state: {self.verification_state}")
        if self.confirmation_owner not in VALID_CONFIRMATION_OWNERS:
            raise ValueError(f"Invalid confirmation owner: {self.confirmation_owner}")

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)


@dataclass(slots=True)
class InventoryRow:
    filename: str
    content: str
    manuscript_label: str
    format: str
    delivery_role: str
    exists: bool
    size_bytes: int | None
    kind: str = "other"
    stages: list[str] = field(default_factory=list)
    notes: str = ""

    def __post_init__(self) -> None:
        if self.delivery_role not in VALID_DELIVERY_ROLES:
            raise ValueError(f"Invalid delivery role: {self.delivery_role}")

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)


@dataclass(slots=True)
class CrossFileIssue:
    issue_type: str
    severity: str
    status: str
    manuscript_reference: str
    filename: str
    detail: str
    location: str = ""

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)


@dataclass(slots=True)
class SupplementMapRow:
    journal_label: str
    filename: str
    format: str
    item_label: str
    sheet_name: str
    source_csv: str
    caption: str
    first_reference: str
    delivery_role: str

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)
