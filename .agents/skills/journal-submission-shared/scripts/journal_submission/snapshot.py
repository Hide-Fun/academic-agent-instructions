from __future__ import annotations

from datetime import datetime, timezone
from pathlib import Path
from typing import Any
from urllib.parse import urlparse

from .models import Finding
from .util import utc_now_iso


def _parse_time(value: str) -> datetime:
    normalized = value.strip().replace("Z", "+00:00")
    parsed = datetime.fromisoformat(normalized)
    if parsed.tzinfo is None:
        parsed = parsed.replace(tzinfo=timezone.utc)
    return parsed.astimezone(timezone.utc)


def _official_source_records(rules: dict[str, Any]) -> list[dict[str, str]]:
    records = rules.get("official_sources")
    if isinstance(records, list) and records:
        return [
            {
                "url": str(item.get("url") or ""),
                "page_title": str(item.get("page_title") or ""),
            }
            for item in records
            if isinstance(item, dict) and item.get("url")
        ]
    return [
        {"url": str(url), "page_title": ""}
        for url in rules.get("official_urls", [])
        if url
    ]


def _allowed_domains(rules: dict[str, Any]) -> set[str]:
    explicit = {str(domain).casefold() for domain in rules.get("official_domains", []) if domain}
    if explicit:
        return explicit
    return {
        (urlparse(item["url"]).hostname or "").casefold()
        for item in _official_source_records(rules)
        if urlparse(item["url"]).hostname
    }


def build_snapshot_template(rules: dict[str, Any]) -> dict[str, Any]:
    sources = [
        {
            "url": item["url"],
            "page_title": item["page_title"],
            "retrieved_at": None,
            "status": "FAILED",
            "content_hash": None,
            "notes": "Replace with a runtime inspection record from the official guideline.",
        }
        for item in _official_source_records(rules)
    ]
    entries = []
    for check in rules.get("checks", []):
        if not isinstance(check, dict) or not check.get("id"):
            continue
        entries.append(
            {
                "id": check.get("id"),
                "verified": not bool(check.get("snapshot_required", True)),
                "source_url": check.get("source_url")
                or (sources[0]["url"] if sources else ""),
                "section": None,
                "paraphrase": check.get("requirement"),
                "rule_strength": check.get("rule_strength", "MUST"),
                "override": None,
                "conflict": False,
                "notes": (
                    "Internal deterministic rule; no journal-source snapshot required."
                    if not bool(check.get("snapshot_required", True))
                    else "Verify against the current official guideline before audit completion."
                ),
            }
        )
    return {
        "journal": rules.get("journal"),
        "article_type": rules.get("default_article_type") or "unknown",
        "retrieved_at": None,
        "sources": sources,
        "rules": entries,
    }

def validate_snapshot(
    snapshot: dict[str, Any] | None,
    rules: dict[str, Any],
    manifest: dict[str, Any],
) -> Finding:
    official_sources = _official_source_records(rules)
    source_url = official_sources[0]["url"] if official_sources else ""
    base = dict(
        id="SYS-GUIDELINE-SNAPSHOT",
        category="provenance",
        rule_strength="MUST",
        requirement="Current official guideline evidence is recorded for this journal and article type.",
        location="guideline-snapshot.json",
        source_url=source_url,
    )
    if snapshot is None:
        return Finding(
            **base,
            status="UNVERIFIED",
            verification_state="BLOCKED",
            confirmation_owner="NONE",
            observed="No guideline snapshot was supplied.",
            required_action="Inspect the official guideline at runtime and create guideline-snapshot.json.",
        )

    problems: list[str] = []
    journal = str(manifest.get("journal") or rules.get("journal") or "")
    article_type = str(manifest.get("article_type") or "unknown")
    if str(snapshot.get("journal") or "").casefold() != journal.casefold():
        problems.append(f"snapshot journal={snapshot.get('journal')!r}, expected={journal!r}")
    if str(snapshot.get("article_type") or "").casefold() != article_type.casefold():
        problems.append(
            f"snapshot article_type={snapshot.get('article_type')!r}, expected={article_type!r}"
        )

    retrieved_at = snapshot.get("retrieved_at")
    if not retrieved_at:
        problems.append("retrieved_at is missing")
    else:
        try:
            age_hours = (
                datetime.now(timezone.utc) - _parse_time(str(retrieved_at))
            ).total_seconds() / 3600
            maximum = float(rules.get("snapshot_max_age_hours", 72) or 72)
            if age_hours < -1:
                problems.append(f"retrieved_at is {abs(age_hours):.1f} hours in the future")
            elif age_hours > maximum:
                problems.append(
                    f"snapshot is stale ({age_hours:.1f} hours; maximum {maximum:.1f})"
                )
        except (TypeError, ValueError):
            problems.append(f"retrieved_at is not valid ISO-8601: {retrieved_at!r}")

    sources = snapshot.get("sources")
    if not isinstance(sources, list) or not sources:
        problems.append("no source records are present")
        sources = []
    else:
        verified_count = 0
        allowed_domains = _allowed_domains(rules)
        for index, source in enumerate(sources, start=1):
            if not isinstance(source, dict):
                problems.append(f"source {index} is not an object")
                continue
            if source.get("status") == "VERIFIED":
                verified_count += 1
            url = str(source.get("url") or "")
            domain = (urlparse(url).hostname or "").casefold()
            if allowed_domains and not any(
                domain == allowed or domain.endswith("." + allowed)
                for allowed in allowed_domains
            ):
                problems.append(f"source {index} is not on an allowed official domain: {url}")
            if not source.get("page_title"):
                problems.append(f"source {index} has no page_title")
            if not source.get("retrieved_at"):
                problems.append(f"source {index} has no retrieved_at")
        if verified_count == 0:
            problems.append("no source record has status VERIFIED")

    snapshot_rules = {
        str(item.get("id")): item
        for item in snapshot.get("rules", [])
        if isinstance(item, dict) and item.get("id")
    }
    for baseline in rules.get("checks", []):
        if not isinstance(baseline, dict) or not baseline.get("id"):
            continue
        if not bool(baseline.get("snapshot_required", True)):
            continue
        rule_id = str(baseline["id"])
        entry = snapshot_rules.get(rule_id)
        if entry is None:
            problems.append(f"rule snapshot is missing for {rule_id}")
        elif not bool(entry.get("verified")) and not bool(entry.get("conflict")):
            problems.append(f"rule {rule_id} is neither verified nor recorded as a conflict")

    if problems:
        return Finding(
            **base,
            status="UNVERIFIED",
            verification_state="BLOCKED",
            confirmation_owner="NONE",
            observed="; ".join(problems),
            required_action=(
                "Refresh and correct the runtime guideline snapshot before relying on PASS findings."
            ),
        )

    return Finding(
        **base,
        status="PASS",
        verification_state="VERIFIED",
        confirmation_owner="NONE",
        observed=(
            f"Snapshot verified for {journal}, {article_type}; retrieved {retrieved_at}."
        ),
        required_action="None.",
        evidence=f"{len(sources)} official source record(s).",
    )
