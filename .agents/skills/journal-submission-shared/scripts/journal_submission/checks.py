from __future__ import annotations

import re
from dataclasses import dataclass
from pathlib import Path
from typing import Any, Callable

from .models import Finding, ManuscriptDocument, Paragraph
from .util import (
    boolish,
    first_nonempty,
    natural_key,
    normalize_heading,
    normalize_space,
    resolve_path,
    word_count,
)


@dataclass(slots=True)
class AuditContext:
    manifest: dict[str, Any]
    project_root: Path
    document: ManuscriptDocument
    rules: dict[str, Any]
    snapshot: dict[str, Any] | None


@dataclass(slots=True)
class SourceState:
    verified: bool
    conflict: bool
    source_url: str
    notes: str


def _snapshot_rule_map(snapshot: dict[str, Any] | None) -> dict[str, dict[str, Any]]:
    if not snapshot:
        return {}
    result: dict[str, dict[str, Any]] = {}
    for item in snapshot.get("rules", []):
        if isinstance(item, dict) and item.get("id"):
            result[str(item["id"])] = item
    return result


def _merge_rule(
    baseline: dict[str, Any], snapshot_entry: dict[str, Any] | None
) -> tuple[dict[str, Any], SourceState]:
    merged = dict(baseline)
    source_url = str(baseline.get("source_url", ""))
    verified = not bool(baseline.get("snapshot_required", True))
    conflict = False
    notes = (
        "Internal deterministic rule; no journal-source snapshot required."
        if verified
        else "No runtime guideline snapshot was supplied."
    )

    if snapshot_entry:
        verified = bool(snapshot_entry.get("verified", False))
        conflict = bool(snapshot_entry.get("conflict", False))
        source_url = str(snapshot_entry.get("source_url") or source_url)
        notes = str(snapshot_entry.get("notes") or "")
        override = snapshot_entry.get("override")
        if isinstance(override, dict):
            merged.update(override)
        if snapshot_entry.get("rule_strength"):
            merged["rule_strength"] = snapshot_entry["rule_strength"]
    if not bool(baseline.get("snapshot_required", True)):
        verified = True
        conflict = False
    merged["source_url"] = source_url
    return merged, SourceState(verified, conflict, source_url, notes)


def _finding(
    rule: dict[str, Any],
    *,
    status: str,
    verification_state: str,
    confirmation_owner: str,
    observed: str,
    required_action: str,
    location: str | None = None,
    evidence: str = "",
    notes: str = "",
) -> Finding:
    return Finding(
        id=str(rule["id"]),
        category=str(rule.get("category", "format")),
        status=status,
        rule_strength=str(rule.get("rule_strength", "MUST")),
        verification_state=verification_state,
        confirmation_owner=confirmation_owner,
        requirement=str(rule.get("requirement", rule.get("id", ""))),
        location=str(location or rule.get("location", "manuscript")),
        observed=observed,
        required_action=required_action,
        source_url=str(rule.get("source_url", "")),
        evidence=evidence,
        notes=notes,
    )


def _pass(rule: dict[str, Any], observed: str, evidence: str = "") -> Finding:
    return _finding(
        rule,
        status="PASS",
        verification_state="VERIFIED",
        confirmation_owner="NONE",
        observed=observed,
        required_action="None.",
        evidence=evidence,
    )


def _noncompliant(
    rule: dict[str, Any], observed: str, required_action: str, evidence: str = ""
) -> Finding:
    strength = str(rule.get("rule_strength", "MUST"))
    if strength == "MUST":
        status = "FAIL"
        owner = "NONE"
    else:
        status = "AUTHOR CONFIRMATION"
        owner = "AUTHOR"
    return _finding(
        rule,
        status=status,
        verification_state="VERIFIED",
        confirmation_owner=owner,
        observed=observed,
        required_action=required_action,
        evidence=evidence,
    )


def _unverified(
    rule: dict[str, Any], observed: str, required_action: str, notes: str = ""
) -> Finding:
    return _finding(
        rule,
        status="UNVERIFIED",
        verification_state="BLOCKED",
        confirmation_owner="NONE",
        observed=observed,
        required_action=required_action,
        notes=notes,
    )


def _author_confirmation(
    rule: dict[str, Any], observed: str, required_action: str, evidence: str = ""
) -> Finding:
    return _finding(
        rule,
        status="AUTHOR CONFIRMATION",
        verification_state="PARTIALLY_VERIFIED",
        confirmation_owner="AUTHOR",
        observed=observed,
        required_action=required_action,
        evidence=evidence,
    )


def _not_applicable(rule: dict[str, Any], observed: str) -> Finding:
    return _finding(
        rule,
        status="NOT APPLICABLE",
        verification_state="VERIFIED",
        confirmation_owner="NONE",
        observed=observed,
        required_action="None.",
    )


def _section_key(document: ManuscriptDocument, requested: str) -> str | None:
    normalized = normalize_heading(requested)
    if normalized in document.sections:
        return normalized
    for key in document.sections:
        if normalize_heading(key) == normalized:
            return key
    return None


def _section_text(document: ManuscriptDocument, requested: str) -> str | None:
    key = _section_key(document, requested)
    return document.sections.get(key) if key else None


def _section_paragraphs(
    document: ManuscriptDocument, requested: str
) -> list[Paragraph] | None:
    normalized = normalize_heading(requested)
    matches = [
        (index, heading)
        for index, heading in enumerate(document.headings)
        if normalize_heading(heading.text) == normalized
    ]
    if not matches:
        return None
    position, heading = min(
        matches,
        key=lambda item: (item[1].level, -item[1].index),
    )
    next_index = len(document.paragraphs)
    for following in document.headings[position + 1 :]:
        if following.level <= heading.level:
            next_index = following.index
            break
    return document.paragraphs[heading.index + 1 : next_index]


def _is_meaningful(value: Any) -> bool:
    """Return True only when a manifest value carries non-placeholder content."""
    if value is None:
        return False
    if isinstance(value, str):
        normalized = normalize_space(value).casefold()
        return normalized not in {
            "",
            "unknown",
            "tbd",
            "to be confirmed",
            "placeholder",
            "[insert]",
        }
    if isinstance(value, dict):
        return bool(value) and any(_is_meaningful(item) for item in value.values())
    if isinstance(value, (list, tuple, set)):
        return bool(value) and any(_is_meaningful(item) for item in value)
    return True


def _present_manifest_value(manifest: dict[str, Any], dotted: str) -> tuple[bool, Any]:
    current: Any = manifest
    for part in dotted.split("."):
        if not isinstance(current, dict) or part not in current:
            return False, None
        current = current[part]
    return _is_meaningful(current), current


def _check_section_order(rule: dict[str, Any], context: AuditContext) -> Finding:
    required = [normalize_heading(item) for item in rule.get("sections", [])]
    observed = [normalize_heading(heading.text) for heading in context.document.headings]
    positions: list[int] = []
    missing: list[str] = []
    for section in required:
        try:
            positions.append(observed.index(section))
        except ValueError:
            missing.append(section)
    if missing:
        return _noncompliant(
            rule,
            f"Missing sections: {', '.join(missing)}. Observed headings: {observed}",
            "Add the missing required headings without inventing content.",
        )
    if positions != sorted(positions):
        return _noncompliant(
            rule,
            f"Required sections occur out of order at positions {positions}.",
            "Reorder the sections to match the journal sequence.",
        )
    return _pass(rule, f"Required section order found at positions {positions}.")


def _check_required_sections(rule: dict[str, Any], context: AuditContext) -> Finding:
    required = [str(item) for item in rule.get("sections", [])]
    missing = [item for item in required if _section_text(context.document, item) is None]
    if missing:
        return _noncompliant(
            rule,
            f"Missing headings: {', '.join(missing)}.",
            "Add all required headings. Do not infer declaration text.",
        )
    return _pass(rule, f"Found all required headings: {', '.join(required)}.")


def _check_section_word_count(rule: dict[str, Any], context: AuditContext) -> Finding:
    section = str(rule["section"])
    text = _section_text(context.document, section)
    if text is None:
        return _unverified(rule, f"Section '{section}' was not found.", "Add or identify the section.")
    count = word_count(text)
    minimum = rule.get("min")
    maximum = rule.get("max")
    if minimum is not None and count < int(minimum):
        return _noncompliant(
            rule,
            f"{section}: {count} words; minimum {minimum}.",
            f"Revise {section} to at least {minimum} words, if the runtime rule remains current.",
        )
    if maximum is not None and count > int(maximum):
        return _noncompliant(
            rule,
            f"{section}: {count} words; maximum {maximum}.",
            f"Reduce {section} to {maximum} words or fewer without changing meaning.",
        )
    return _pass(rule, f"{section}: {count} words.")


def _check_section_bullet_count(rule: dict[str, Any], context: AuditContext) -> Finding:
    section = str(rule["section"])
    paragraphs = _section_paragraphs(context.document, section)
    if paragraphs is None:
        return _unverified(rule, f"Section '{section}' was not found.", "Add or identify the section.")
    bullet_count = sum(1 for paragraph in paragraphs if paragraph.is_bullet)
    expected = int(rule["count"])
    if bullet_count != expected:
        return _noncompliant(
            rule,
            f"{section}: {bullet_count} detected bullet paragraphs; expected {expected}.",
            f"Format {section} as exactly {expected} bullet points.",
        )
    return _pass(rule, f"{section}: {bullet_count} bullet points.")


def _contains_citation(text: str) -> bool:
    patterns = [
        r"\[@[A-Za-z0-9_:.\-]+",
        r"\\cite[a-zA-Z]*\s*\{",
        r"\([A-Z][A-Za-z'’\-]+(?:\s+et\s+al\.)?,?\s+(?:19|20)\d{2}[a-z]?\)",
        r"\[[0-9]+(?:\s*[-,]\s*[0-9]+)*\]",
    ]
    return any(re.search(pattern, text) for pattern in patterns)


def _check_section_no_citations(rule: dict[str, Any], context: AuditContext) -> Finding:
    section = str(rule["section"])
    text = _section_text(context.document, section)
    if text is None:
        return _unverified(rule, f"Section '{section}' was not found.", "Add or identify the section.")
    if _contains_citation(text):
        return _noncompliant(
            rule,
            f"A citation-like pattern was detected in {section}.",
            f"Remove citations from {section}, then verify manually for false positives.",
        )
    return _pass(rule, f"No citation-like pattern was detected in {section}.")


def _check_structured_labels(rule: dict[str, Any], context: AuditContext) -> Finding:
    section = str(rule["section"])
    text = _section_text(context.document, section)
    if text is None:
        return _unverified(rule, f"Section '{section}' was not found.", "Add or identify the section.")
    labels = [str(item) for item in rule.get("labels", [])]
    missing = []
    for label in labels:
        if not re.search(rf"(?:^|\n|\b){re.escape(label)}\s*:?", text, re.I):
            missing.append(label)
    if missing:
        return _noncompliant(
            rule,
            f"Missing structured labels in {section}: {', '.join(missing)}.",
            f"Add the required labels to {section}.",
        )
    return _pass(rule, f"All structured labels were detected in {section}: {', '.join(labels)}.")


def _check_title_chars(rule: dict[str, Any], context: AuditContext) -> Finding:
    title = first_nonempty(
        context.manifest.get("manuscript", {}).get("title"),
        context.document.metadata.get("title"),
        context.document.metadata.get("inferred_title"),
    )
    if not title:
        return _unverified(rule, "No title was available in the manifest or source metadata.", "Provide the manuscript title in the manifest.")
    count = len(str(title))
    maximum = rule.get("max")
    target = rule.get("target")
    if maximum is not None and count > int(maximum):
        return _noncompliant(
            rule,
            f"Title length: {count} characters; maximum {maximum}.",
            f"Shorten the title to {maximum} characters or fewer.",
        )
    if target is not None and count > int(target):
        return _author_confirmation(
            rule,
            f"Title length: {count} characters; journal target is approximately {target}.",
            "Confirm whether to shorten the title or retain it with justification.",
        )
    return _pass(rule, f"Title length: {count} characters.")



def _check_running_title_chars(rule: dict[str, Any], context: AuditContext) -> Finding:
    running_title = context.manifest.get("manuscript", {}).get("running_title")
    if not running_title:
        return _noncompliant(
            rule,
            "No running title is recorded in manuscript.running_title.",
            "Provide the author-approved running title; do not infer it from the full title.",
        )
    count = len(str(running_title))
    maximum = int(rule["max"])
    if count > maximum:
        return _noncompliant(
            rule,
            f"Running-title length: {count} characters; maximum {maximum}.",
            f"Shorten the running title to {maximum} characters or fewer.",
        )
    return _pass(rule, f"Running-title length: {count} characters.")

def _keywords(context: AuditContext) -> list[str]:
    manifest_keywords = context.manifest.get("manuscript", {}).get("keywords")
    if isinstance(manifest_keywords, list) and manifest_keywords:
        return [normalize_space(str(item)) for item in manifest_keywords if normalize_space(str(item))]
    metadata_keywords = first_nonempty(
        context.document.metadata.get("keywords"),
        context.document.metadata.get("inferred_keywords"),
        [],
    )
    if isinstance(metadata_keywords, list):
        return [normalize_space(str(item)) for item in metadata_keywords if normalize_space(str(item))]
    if isinstance(metadata_keywords, str):
        return [normalize_space(item) for item in re.split(r"[,;]", metadata_keywords) if normalize_space(item)]
    return []


def _check_keywords_count(rule: dict[str, Any], context: AuditContext) -> Finding:
    keywords = _keywords(context)
    if not keywords:
        return _unverified(rule, "No keywords were available.", "Provide keywords in the manifest or manuscript metadata.")
    count = len(keywords)
    minimum = int(rule.get("min", 0))
    maximum = int(rule.get("max", 10**9))
    if not minimum <= count <= maximum:
        return _noncompliant(
            rule,
            f"Detected {count} keywords: {keywords}; required range {minimum}-{maximum}.",
            f"Use {minimum}-{maximum} keywords.",
        )
    return _pass(rule, f"Detected {count} keywords: {keywords}.")


def _check_keywords_alphabetical(rule: dict[str, Any], context: AuditContext) -> Finding:
    keywords = _keywords(context)
    if not keywords:
        return _unverified(rule, "No keywords were available.", "Provide keywords in the manifest or manuscript metadata.")
    sorted_keywords = sorted(keywords, key=natural_key)
    if keywords != sorted_keywords:
        return _noncompliant(
            rule,
            f"Observed order: {keywords}; alphabetical order: {sorted_keywords}.",
            "Reorder keywords alphabetically without changing the terms.",
        )
    return _pass(rule, f"Keywords are alphabetical: {keywords}.")



def _check_keywords_include_scientific_name(
    rule: dict[str, Any], context: AuditContext
) -> Finding:
    keywords = _keywords(context)
    names_field = str(rule.get("names_field", "scientific_names"))
    names = context.manifest.get(names_field, [])
    if not names:
        return _author_confirmation(
            rule,
            f"No authoritative full scientific names are listed in manifest field '{names_field}'.",
            "Provide the focal plant's full scientific name and confirm its inclusion among the keywords.",
        )
    normalized_keywords = {normalize_space(item).casefold() for item in keywords}
    accepted = [
        str(name)
        for name in names
        if normalize_space(str(name)).casefold() in normalized_keywords
    ]
    if not accepted:
        return _noncompliant(
            rule,
            f"Keywords {keywords} do not include any supplied full scientific name: {names}.",
            "Add the appropriate full scientific name to the keywords.",
        )
    return _pass(rule, f"Full scientific name found among keywords: {accepted}.")

def _main_text_word_count(context: AuditContext, sections: list[str]) -> tuple[int, dict[str, int]]:
    counts: dict[str, int] = {}
    for section in sections:
        text = _section_text(context.document, section)
        if text is not None:
            counts[section] = word_count(text)
    return sum(counts.values()), counts


def _check_main_text_words(rule: dict[str, Any], context: AuditContext) -> Finding:
    sections = [str(item) for item in rule.get("sections", [])]
    total, counts = _main_text_word_count(context, sections)
    if len(counts) != len(sections):
        missing = [section for section in sections if section not in counts]
        return _unverified(
            rule,
            f"Could not compute the full main-text count; missing sections: {missing}. Partial counts: {counts}.",
            "Identify all counted sections before applying the word budget.",
        )
    minimum = int(rule.get("min", 0))
    maximum = int(rule.get("max", 10**9))
    if not minimum <= total <= maximum:
        return _noncompliant(
            rule,
            f"Main-text word count: {total}; section counts: {counts}; target range {minimum}-{maximum}.",
            "Confirm whether the manuscript should be shortened/expanded or justified in the cover letter.",
        )
    return _pass(rule, f"Main-text word count: {total}; section counts: {counts}.")


def _check_display_items(rule: dict[str, Any], context: AuditContext) -> Finding:
    figures = context.manifest.get("figures", [])
    tables = context.manifest.get("main_tables", [])
    count = len(figures) + len(tables)
    minimum = int(rule.get("min", 0))
    maximum = int(rule.get("max", 10**9))
    if not minimum <= count <= maximum:
        return _noncompliant(
            rule,
            f"Display items: {count} ({len(figures)} figures + {len(tables)} tables); target {minimum}-{maximum}.",
            "Confirm the display-item budget and whether a cover-letter explanation is needed.",
        )
    return _pass(rule, f"Display items: {count} ({len(figures)} figures + {len(tables)} tables).")


def _check_section_ratio(rule: dict[str, Any], context: AuditContext) -> Finding:
    numerator_section = str(rule["numerator_section"])
    denominator_sections = [str(item) for item in rule.get("denominator_sections", [])]
    numerator_text = _section_text(context.document, numerator_section)
    total, counts = _main_text_word_count(context, denominator_sections)
    if numerator_text is None or total == 0 or len(counts) != len(denominator_sections):
        return _unverified(
            rule,
            f"Could not compute ratio. Numerator present: {numerator_text is not None}; denominator counts: {counts}.",
            "Identify all required sections.",
        )
    numerator = word_count(numerator_text)
    ratio = numerator / total
    maximum = float(rule["max"])
    if ratio > maximum:
        return _noncompliant(
            rule,
            f"{numerator_section}: {numerator}/{total} words ({ratio:.1%}); target at most {maximum:.1%}.",
            f"Consider shortening {numerator_section}; do not treat this advisory budget as automatic rejection.",
        )
    return _pass(rule, f"{numerator_section}: {numerator}/{total} words ({ratio:.1%}).")


def _check_manifest_fields(rule: dict[str, Any], context: AuditContext) -> Finding:
    fields = [str(item) for item in rule.get("fields", [])]
    missing: list[str] = []
    observed: dict[str, Any] = {}
    for field in fields:
        present, value = _present_manifest_value(context.manifest, field)
        observed[field] = value
        if not present:
            missing.append(field)
    if missing:
        return _noncompliant(
            rule,
            f"Missing or unknown manifest fields: {missing}. Present values: {observed}.",
            "Supply the missing information from the authors or submission record; do not invent it.",
        )
    return _pass(rule, f"All required manifest fields are present: {fields}.")



def _check_section_nonempty(rule: dict[str, Any], context: AuditContext) -> Finding:
    sections = [str(item) for item in rule.get("sections", [])]
    missing: list[str] = []
    empty: list[str] = []
    placeholders: list[str] = []
    for section in sections:
        content = _section_text(context.document, section)
        if content is None:
            missing.append(section)
            continue
        normalized = normalize_space(content).casefold()
        if not normalized:
            empty.append(section)
        elif normalized in {"tbd", "to be confirmed", "placeholder", "[insert]"}:
            placeholders.append(section)
    if missing or empty or placeholders:
        return _noncompliant(
            rule,
            f"Missing={missing}; empty={empty}; placeholder={placeholders}.",
            "Add author-approved substantive text under every required heading; do not invent declarations.",
        )
    return _pass(rule, f"All required sections contain non-placeholder text: {sections}.")


def _check_declarations_completeness(
    rule: dict[str, Any], context: AuditContext
) -> Finding:
    declarations = rule.get("declarations", [])
    missing: list[str] = []
    empty: list[str] = []
    unconfirmed_na: list[str] = []
    placeholders: list[str] = []
    author_confirmations = context.manifest.get("author_confirmations", {})
    for item in declarations:
        if isinstance(item, str):
            name = item
            confirmation_key = None
        else:
            name = str(item.get("name", ""))
            confirmation_key = item.get("not_applicable_confirmation_key")
        content = _section_text(context.document, name)
        if content is None:
            missing.append(name)
            continue
        normalized = normalize_space(content).casefold()
        if not normalized:
            empty.append(name)
            continue
        if normalized in {"tbd", "to be confirmed", "placeholder", "[insert]"}:
            placeholders.append(name)
        if normalized in {"not applicable", "n/a", "not applicable."} and confirmation_key:
            if boolish(author_confirmations.get(str(confirmation_key))) is not True:
                unconfirmed_na.append(name)
    if missing or empty or placeholders:
        return _noncompliant(
            rule,
            f"Missing={missing}; empty={empty}; placeholder={placeholders}.",
            "Add every required declaration heading and author-approved statement. Use 'Not applicable' only after author confirmation.",
        )
    if unconfirmed_na:
        return _author_confirmation(
            rule,
            f"'Not applicable' appears without recorded author confirmation in: {unconfirmed_na}.",
            "Obtain and record author confirmation for each non-applicable declaration.",
        )
    return _pass(rule, f"Declaration headings and non-empty statements found: {[item if isinstance(item, str) else item.get('name') for item in declarations]}.")


def _check_collection_fields(rule: dict[str, Any], context: AuditContext) -> Finding:
    collection = str(rule["collection"])
    entries = context.manifest.get(collection, [])
    if not entries:
        if bool(rule.get("allow_empty", True)):
            return _not_applicable(rule, f"No entries are listed in '{collection}'.")
        return _noncompliant(
            rule,
            f"No entries are listed in required collection '{collection}'.",
            f"Populate '{collection}' from the actual submission files.",
        )
    required_fields = [str(item) for item in rule.get("fields", [])]
    problems: list[str] = []
    for index, entry in enumerate(entries, start=1):
        for field in required_fields:
            current: Any = entry
            for part in field.split("."):
                if not isinstance(current, dict) or part not in current:
                    current = None
                    break
                current = current[part]
            if not _is_meaningful(current):
                problems.append(f"{collection}[{index}].{field}")
    if problems:
        return _noncompliant(
            rule,
            f"Missing fields: {problems}.",
            "Complete file metadata from the actual artifacts or authors; do not infer missing values.",
        )
    return _pass(rule, f"Required fields are present for {len(entries)} entries in '{collection}'.")


def _check_page_count_risk(rule: dict[str, Any], context: AuditContext) -> Finding:
    page_count = context.manifest.get("manuscript", {}).get("rendered_page_count")
    if page_count in (None, "", "unknown"):
        rendered = resolve_path(
            context.project_root,
            context.manifest.get("manuscript", {}).get("rendered_pdf"),
        )
        if rendered and rendered.exists():
            try:
                from pypdf import PdfReader

                page_count = len(PdfReader(rendered).pages)
            except Exception:
                page_count = None
    if page_count in (None, "", "unknown"):
        return _unverified(
            rule,
            "Rendered page count is unavailable.",
            "Render the manuscript and record manuscript.rendered_page_count; typeset-page equivalence still requires editorial judgment.",
        )
    observed = int(page_count)
    maximum = int(rule["max"])
    if observed > maximum:
        return _noncompliant(
            rule,
            f"Rendered manuscript has {observed} pages; ordinary target is {maximum} typeset pages.",
            "Treat this as a page-budget risk, not an automatic rejection; assess typeset equivalence and possible shortening.",
        )
    return _pass(rule, f"Rendered manuscript page count: {observed}; target {maximum}.")


def _check_font_size(rule: dict[str, Any], context: AuditContext) -> Finding:
    target = float(rule["target_pt"])
    tolerance = float(rule.get("tolerance_pt", 0.1))
    default = context.document.features.get("default_font_size_pt")
    sizes = context.document.features.get("font_sizes_pt") or []
    if default is None and not sizes:
        return _unverified(
            rule,
            "Font size could not be established from the editable source.",
            "Inspect the editable source and rendered manuscript.",
        )
    observed = float(default) if default is not None else None
    if observed is not None and abs(observed - target) <= tolerance:
        return _pass(rule, f"Default font size: {observed} pt.")
    if observed is None and any(abs(float(value) - target) <= tolerance for value in sizes):
        return _author_confirmation(
            rule,
            f"{target} pt appears among detected sizes {sizes}, but the default could not be confirmed.",
            "Verify the body-text font size in the rendered manuscript.",
        )
    return _noncompliant(
        rule,
        f"Default font size={observed}; detected sizes={sizes}; target={target} pt.",
        f"Set body text to {target:g} pt if the runtime guideline confirms this recommendation.",
    )

def _check_heading_level(rule: dict[str, Any], context: AuditContext) -> Finding:
    maximum = int(rule["max"])
    observed_max = max((heading.level for heading in context.document.headings), default=0)
    if observed_max > maximum:
        return _noncompliant(
            rule,
            f"Maximum detected heading level: {observed_max}; allowed maximum {maximum}.",
            f"Reduce displayed heading depth to {maximum} levels.",
        )
    return _pass(rule, f"Maximum detected heading level: {observed_max}.")


def _feature_value(features: dict[str, Any], dotted: str) -> Any:
    current: Any = features
    for part in dotted.split("."):
        if not isinstance(current, dict) or part not in current:
            return None
        current = current[part]
    return current


def _check_doc_feature(rule: dict[str, Any], context: AuditContext) -> Finding:
    feature = str(rule["feature"])
    value = _feature_value(context.document.features, feature)
    expected = rule.get("expected")
    accepted = rule.get("accepted")
    if value is None or value == []:
        return _unverified(
            rule,
            f"Feature '{feature}' could not be verified from {context.document.format} source.",
            "Inspect the editable source object or rendered document.",
        )
    if accepted is not None and value not in accepted:
        return _noncompliant(
            rule,
            f"Feature '{feature}' observed as {value}; accepted values are {accepted}.",
            f"Set '{feature}' to an accepted value and verify the rendered document.",
        )
    if expected is not None and value != expected:
        return _noncompliant(
            rule,
            f"Feature '{feature}' observed as {value}; expected {expected}.",
            f"Set '{feature}' to the required value.",
        )
    return _pass(rule, f"Feature '{feature}' observed as {value}.")


def _check_margins(rule: dict[str, Any], context: AuditContext) -> Finding:
    margins = context.document.features.get("margins_mm") or []
    if not margins:
        return _unverified(rule, "Margins could not be read from the editable source.", "Inspect a DOCX source or rendered document.")
    minimum = float(rule["minimum_mm"])
    tolerance = float(rule.get("tolerance_mm", 0.5))
    violations: list[str] = []
    for index, record in enumerate(margins, start=1):
        for side in ("top", "right", "bottom", "left"):
            value = record.get(side)
            if value is not None and value + tolerance < minimum:
                violations.append(f"section {index} {side}={value} mm")
    if violations:
        return _noncompliant(
            rule,
            f"Margins below {minimum} mm: {violations}.",
            f"Set all margins to at least {minimum} mm.",
        )
    return _pass(rule, f"Detected margins: {margins}.")


def _check_line_spacing(rule: dict[str, Any], context: AuditContext) -> Finding:
    records = context.document.features.get("line_spacing_records") or []
    default = context.document.features.get("default_line_spacing")
    minimum = float(rule.get("minimum", 1.5))
    allowed = [float(value) for value in rule.get("allowed", [1.5, 2.0])]

    observed_values: list[float] = []
    if isinstance(default, (int, float)):
        observed_values.append(float(default))
    for record in records:
        line = record.get("line") if isinstance(record, dict) else None
        rule_name = record.get("rule") if isinstance(record, dict) else None
        if line is None:
            continue
        try:
            numeric = int(str(line))
        except ValueError:
            continue
        if rule_name in {None, "auto", ""}:
            observed_values.append(round(numeric / 240, 3))
        elif rule_name == "exact":
            observed_values.append(round(numeric / 240, 3))

    if not observed_values:
        return _unverified(
            rule,
            "No reliable line-spacing value was found; spacing may be inherited or layout-dependent.",
            "Inspect the rendered manuscript or Word styles.",
        )
    compatible = any(
        value + 0.02 >= minimum or any(abs(value - target) <= 0.02 for target in allowed)
        for value in observed_values
    )
    if not compatible:
        return _noncompliant(
            rule,
            f"Detected line-spacing values: {observed_values}; minimum {minimum}.",
            "Use the required line spacing and verify the rendered document.",
        )
    return _pass(rule, f"Detected compatible line-spacing values: {observed_values}.")


def _check_no_footnotes(rule: dict[str, Any], context: AuditContext) -> Finding:
    count = context.document.footnotes_count
    if count > 0:
        return _noncompliant(
            rule,
            f"Detected {count} manuscript footnotes.",
            "Incorporate footnote content into the main text unless the current journal rule permits it.",
        )
    if context.document.format != "docx":
        return _unverified(rule, "No footnotes were detected in extracted text, but source-level verification is incomplete.", "Inspect the editable source.")
    return _pass(rule, "No DOCX footnotes were detected.")


def _check_no_page_breaks(rule: dict[str, Any], context: AuditContext) -> Finding:
    count = context.document.features.get("page_break_count")
    if count is None:
        return _unverified(rule, "Page breaks could not be verified.", "Inspect the editable source.")
    if int(count) > 0:
        return _noncompliant(rule, f"Detected {count} explicit page breaks.", "Remove unnecessary explicit page breaks.")
    return _pass(rule, "No explicit page breaks were detected.")


def _check_supplement_naming(rule: dict[str, Any], context: AuditContext) -> Finding:
    files = context.manifest.get("supplementary_files", [])
    if not files:
        return _not_applicable(rule, "No supplementary files are listed in the manifest.")
    label_pattern = re.compile(str(rule.get("label_pattern", r".+")), re.I)
    filename_pattern = re.compile(str(rule.get("filename_pattern", r".+")), re.I)
    required_fields = [str(item) for item in rule.get("required_fields", [])]
    accepted_extensions = {str(item).casefold().lstrip(".") for item in rule.get("accepted_extensions", [])}
    problems: list[str] = []
    for index, item in enumerate(files, start=1):
        label = str(item.get("journal_label") or "")
        filename = str(item.get("filename") or "")
        if not label_pattern.fullmatch(label):
            problems.append(f"item {index}: invalid label '{label}'")
        if not filename_pattern.fullmatch(Path(filename).name):
            problems.append(f"item {index}: invalid filename '{filename}'")
        if accepted_extensions and Path(filename).suffix.casefold().lstrip(".") not in accepted_extensions:
            problems.append(f"item {index}: unsupported extension '{Path(filename).suffix}'")
        for field in required_fields:
            if item.get(field) in (None, "", [], {}):
                problems.append(f"item {index}: missing '{field}'")
    if problems:
        return _noncompliant(
            rule,
            "; ".join(problems),
            "Correct labels, filenames, formats, and required metadata using the current journal convention.",
        )
    return _pass(rule, f"Validated naming and metadata for {len(files)} supplementary files.")


def _check_supplement_file_metadata(rule: dict[str, Any], context: AuditContext) -> Finding:
    files = context.manifest.get("supplementary_files", [])
    if not files:
        return _not_applicable(rule, "No supplementary files are listed in the manifest.")
    required = [str(item) for item in rule.get("fields", [])]
    problems: list[str] = []
    for index, item in enumerate(files, start=1):
        metadata = item.get("file_metadata", {})
        for field in required:
            value = metadata.get(field) if isinstance(metadata, dict) else None
            if value in (None, "", [], {}):
                problems.append(f"item {index}: missing file_metadata.{field}")
    if problems:
        return _noncompliant(
            rule,
            "; ".join(problems),
            "Add the required article-level metadata inside each supplementary file without inventing author details.",
        )
    return _pass(rule, f"Required in-file metadata is declared for {len(files)} supplementary files.")


def _check_main_tables(rule: dict[str, Any], context: AuditContext) -> Finding:
    tables = context.manifest.get("main_tables", [])
    if not tables:
        return _not_applicable(rule, "No main tables are listed in the manifest.")
    problems: list[str] = []
    for index, table in enumerate(tables, start=1):
        if boolish(table.get("editable")) is not True:
            problems.append(f"Table {index}: editability is not confirmed")
        if not table.get("caption"):
            problems.append(f"Table {index}: caption missing")
        if not table.get("label"):
            problems.append(f"Table {index}: manuscript label missing")
    if problems:
        return _noncompliant(
            rule,
            "; ".join(problems),
            "Provide editable table objects, labels, and captions; do not embed tables as images.",
        )
    return _pass(rule, f"All {len(tables)} main tables are declared editable and captioned.")


def _check_figure_alt_text(rule: dict[str, Any], context: AuditContext) -> Finding:
    figures = context.manifest.get("figures", [])
    if not figures:
        return _not_applicable(rule, "No figures are listed in the manifest.")
    missing = [str(item.get("label") or index + 1) for index, item in enumerate(figures) if not item.get("alt_text")]
    if missing:
        return _noncompliant(
            rule,
            f"Missing alt text for: {missing}.",
            "Add concise alt text beneath each corresponding figure legend.",
        )
    return _pass(rule, f"Alt text is present in the manifest for {len(figures)} figures.")


def _check_file_size(rule: dict[str, Any], context: AuditContext) -> Finding:
    collection = str(rule["collection"])
    entries = context.manifest.get(collection, [])
    if not entries:
        return _not_applicable(rule, f"No entries are listed in '{collection}'.")
    maximum = int(rule["max_bytes"])
    problems: list[str] = []
    unknown: list[str] = []
    for item in entries:
        filename = item.get("filename")
        path = resolve_path(context.project_root, filename)
        if not path or not path.exists():
            unknown.append(str(filename))
            continue
        if path.stat().st_size > maximum:
            problems.append(f"{filename}={path.stat().st_size} bytes")
    if problems:
        return _noncompliant(
            rule,
            f"Files above {maximum} bytes: {problems}.",
            "Reduce file size or split the content according to the current journal rule.",
        )
    if unknown:
        return _unverified(
            rule,
            f"Could not inspect file size for: {unknown}.",
            "Provide the missing files or correct their paths.",
        )
    return _pass(rule, f"All files in '{collection}' are within {maximum} bytes.")


def _check_cover_letter(rule: dict[str, Any], context: AuditContext) -> Finding:
    cover = context.manifest.get("cover_letter", {})
    present = boolish(cover.get("present"))
    filename = cover.get("filename")
    if present is not True and not filename:
        return _noncompliant(rule, "No cover letter is declared.", "Prepare and include the required cover letter.")
    if filename:
        path = resolve_path(context.project_root, str(filename))
        if not path or not path.exists():
            return _noncompliant(rule, f"Cover-letter file not found: {filename}.", "Provide the declared cover-letter file.")
    return _pass(rule, f"Cover letter declared: {filename or 'submission portal text'}.")


def _check_reviewer_count(rule: dict[str, Any], context: AuditContext) -> Finding:
    reviewers = context.manifest.get("reviewers", [])
    required = int(rule["count"])
    if len(reviewers) < required:
        return _noncompliant(
            rule,
            f"Reviewer suggestions listed: {len(reviewers)}; required {required}.",
            f"Provide {required} eligible external reviewer suggestions with contact information.",
        )
    return _pass(rule, f"Reviewer suggestions listed: {len(reviewers)}.")


def _check_data_availability(rule: dict[str, Any], context: AuditContext) -> Finding:
    heading = str(rule.get("section", "Availability of data and materials"))
    text = _section_text(context.document, heading)
    if text is None:
        alternative = _section_text(context.document, "Data availability")
        text = alternative
    if text is None:
        return _noncompliant(rule, "No data-availability section was detected.", "Add the required data-availability heading and author-approved statement.")

    repository_expected = bool(rule.get("repository_expected", False))
    expected_field = rule.get("repository_expected_field")
    if expected_field:
        present, value = _present_manifest_value(context.manifest, str(expected_field))
        if not present or value == "unknown":
            return _author_confirmation(
                rule,
                f"Data-availability text is present, but '{expected_field}' is unknown.",
                "Confirm whether the study generates data that require a community repository.",
            )
        repository_expected = boolish(value) is True

    repositories = context.manifest.get("repositories", [])
    if repository_expected and not repositories:
        return _author_confirmation(
            rule,
            "A data-availability section exists, but no repository/accession record is listed in the manifest.",
            "Provide or confirm the repository, accession, persistent identifier, or justified access condition.",
        )
    incomplete = [
        index + 1
        for index, item in enumerate(repositories)
        if not (item.get("accession") or item.get("persistent_identifier") or item.get("doi") or item.get("url"))
    ]
    if incomplete:
        return _author_confirmation(
            rule,
            f"Repository records lack an accession, persistent identifier, DOI, or URL: entries {incomplete}.",
            "Complete the repository records using issued identifiers; do not invent accessions.",
        )
    return _pass(rule, f"Data-availability section detected; repository records: {len(repositories)}.")


def _canonical_ai_term(value: Any) -> str:
    normalized = normalize_space(str(value)).casefold().replace("-", " ").replace("_", " ")
    aliases = {
        "covering letter": "cover letter",
        "materials and methods": "methods",
        "method": "methods",
        "ai assistance acknowledgement": "ai assistance",
        "ai assistance acknowledgment": "ai assistance",
        "acknowledgments": "acknowledgements",
        "acknowledgment": "acknowledgements",
        "acknowledgement": "acknowledgements",
        "language edit": "language editing",
        "copy edit": "copy editing",
        "copyediting": "copy editing",
        "manuscript drafting": "drafting",
        "data analyses": "data analysis",
        "figure creation": "figure generation",
        "scientific tools": "scientific tool",
    }
    return aliases.get(normalized, normalized)


def _check_ai_location_requirements(
    *,
    locations: set[str],
    all_of: list[Any] | set[Any] | tuple[Any, ...] | None = None,
    any_of: list[Any] | set[Any] | tuple[Any, ...] | None = None,
) -> list[str]:
    problems: list[str] = []
    required_all = {_canonical_ai_term(item) for item in (all_of or [])}
    required_any = {_canonical_ai_term(item) for item in (any_of or [])}
    missing = sorted(required_all - locations)
    if missing:
        problems.append(f"missing all-of locations {missing}")
    if required_any and locations.isdisjoint(required_any):
        problems.append(f"none of the any-of locations are present: {sorted(required_any)}")
    return problems


def _check_ai_disclosure(rule: dict[str, Any], context: AuditContext) -> Finding:
    ai_use = context.manifest.get("ai_use", {})
    declared = ai_use.get("declared_by_author", "unknown")
    if isinstance(declared, str) and normalize_space(declared).casefold() == "unknown":
        return _author_confirmation(
            rule,
            "Author attestation of AI/LLM use is unknown.",
            "Ask the authors to confirm AI/LLM use and purposes; do not infer use from writing style.",
        )
    parsed_declared = boolish(declared)
    if parsed_declared is False:
        return _not_applicable(rule, "Authors attest that no declarable AI/LLM use occurred.")
    if parsed_declared is not True:
        return _author_confirmation(
            rule,
            f"AI/LLM declaration value is not interpretable: {declared!r}.",
            "Obtain an explicit author attestation of declarable AI/LLM use.",
        )

    purposes = {_canonical_ai_term(item) for item in ai_use.get("purposes", []) if _is_meaningful(item)}
    exempt_only = {_canonical_ai_term(item) for item in rule.get("exempt_when_only_purposes", [])}
    if purposes and exempt_only and purposes.issubset(exempt_only):
        return _not_applicable(
            rule,
            f"Authors report only currently exempt purpose(s): {sorted(purposes)}.",
        )

    locations = {
        _canonical_ai_term(item)
        for item in ai_use.get("disclosure_locations", [])
        if _is_meaningful(item)
    }
    problems = _check_ai_location_requirements(
        locations=locations,
        all_of=rule.get("required_locations", []),
        any_of=rule.get("any_of_locations", []),
    )

    purpose_requirements = rule.get("purpose_requirements", {})
    if purpose_requirements:
        if not purposes:
            return _author_confirmation(
                rule,
                f"AI/LLM use is declared at {sorted(locations)}, but its purpose is not recorded.",
                "Record author-confirmed AI/LLM purposes so the correct disclosure location can be checked.",
            )
        for purpose in sorted(purposes):
            requirement = purpose_requirements.get(purpose)
            if requirement is None:
                requirement = purpose_requirements.get("*")
            if requirement is None:
                return _author_confirmation(
                    rule,
                    f"No disclosure-location rule is mapped for author-reported purpose {purpose!r}.",
                    "Review the current journal policy and classify the purpose without guessing.",
                )
            if not isinstance(requirement, dict):
                return _unverified(
                    rule,
                    f"Invalid purpose requirement for {purpose!r}: {requirement!r}.",
                    "Correct the rule-pack configuration.",
                )
            purpose_problems = _check_ai_location_requirements(
                locations=locations,
                all_of=requirement.get("all_of", []),
                any_of=requirement.get("any_of", []),
            )
            problems.extend(f"{purpose}: {problem}" for problem in purpose_problems)

    if problems:
        return _noncompliant(
            rule,
            f"AI/LLM use is declared. Locations={sorted(locations)}; purposes={sorted(purposes)}; problems={problems}.",
            "Add author-approved disclosures in the required locations for each reported purpose.",
        )
    return _pass(
        rule,
        f"AI/LLM disclosure locations satisfy the configured requirements. Locations={sorted(locations)}; purposes={sorted(purposes)}.",
    )

def _check_transcriptome_risk(rule: dict[str, Any], context: AuditContext) -> Finding:
    features = context.manifest.get("study_features", {})
    primary = features.get("transcriptome_primary", "unknown")
    if boolish(primary) is False:
        return _not_applicable(rule, "Transcriptome data are not declared as a primary evidentiary basis.")
    if primary == "unknown":
        return _author_confirmation(
            rule,
            "Whether transcriptome data are a primary evidentiary basis is unknown.",
            "Confirm the study design before evaluating this editorial risk.",
        )
    functional = boolish(features.get("functional_analysis"))
    validation = boolish(features.get("biological_validation"))
    if functional is True or validation is True:
        return _pass(rule, f"Functional analysis={functional}; biological validation={validation}.")
    return _author_confirmation(
        rule,
        f"Transcriptome-primary study with functional analysis={functional} and biological validation={validation}.",
        "Assess whether detailed functional analysis and biological interpretation are sufficient for the journal.",
    )


def _check_central_claim_supplement(rule: dict[str, Any], context: AuditContext) -> Finding:
    value = context.manifest.get("study_features", {}).get("central_claim_only_in_supplement", "unknown")
    parsed = boolish(value)
    if parsed is False:
        return _pass(rule, "Authors confirm that no central claim relies solely on supplementary material.")
    if parsed is True:
        return _noncompliant(
            rule,
            "A central claim is declared to rely solely on supplementary material.",
            "Move sufficient evidence into the main article or revise the claim structure.",
        )
    return _author_confirmation(
        rule,
        "Whether any central claim relies solely on supplementary material is unknown.",
        "Review the claim-evidence map with the authors.",
    )


def _check_reference_style_author_year(rule: dict[str, Any], context: AuditContext) -> Finding:
    text = context.document.text
    numbered = len(re.findall(r"\[[0-9]+(?:\s*[-,]\s*[0-9]+)*\]", text))
    author_year = len(
        re.findall(
            r"\([A-Z][A-Za-z'’\-]+(?:\s+et\s+al\.)?,?\s+(?:19|20)\d{2}[a-z]?",
            text,
        )
    )
    if numbered > author_year and numbered >= 3:
        return _noncompliant(
            rule,
            f"Detected {numbered} numbered citation patterns and {author_year} author-year patterns.",
            "Convert in-text citations to the journal's author-year style and verify the reference manager output.",
        )
    if numbered == 0 and author_year == 0:
        return _unverified(rule, "No reliable citation-style pattern was detected.", "Inspect citations manually.")
    return _pass(rule, f"Detected {author_year} author-year patterns and {numbered} numbered patterns.")


def _check_scientific_names_italic(rule: dict[str, Any], context: AuditContext) -> Finding:
    names = context.manifest.get("scientific_names", [])
    if not names:
        return _author_confirmation(
            rule,
            "No authoritative list of scientific names was supplied in the manifest.",
            "Provide the expected genus/species names and verify italics in the editable source.",
        )
    if context.document.format not in {"docx", "qmd", "md", "markdown", "tex"}:
        return _unverified(rule, "Source format does not preserve usable emphasis evidence.", "Inspect the editable source.")

    missing_occurrences: list[str] = []
    if context.document.format in {"qmd", "md", "markdown"}:
        raw = context.document.path.read_text(encoding="utf-8")
        for name in names:
            plain = str(name)
            total = len(re.findall(re.escape(plain), raw))
            italic = len(re.findall(rf"(?:\*|_)\s*{re.escape(plain)}\s*(?:\*|_)", raw))
            if total and italic < total:
                missing_occurrences.append(f"{plain} ({total - italic}/{total} occurrence(s) not confirmed)")
    elif context.document.format == "tex":
        raw = context.document.path.read_text(encoding="utf-8")
        for name in names:
            plain = str(name)
            total = len(re.findall(re.escape(plain), raw))
            italic = len(re.findall(rf"\\(?:textit|emph)\{{\s*{re.escape(plain)}\s*\}}", raw))
            if total and italic < total:
                missing_occurrences.append(f"{plain} ({total - italic}/{total} occurrence(s) not confirmed)")
    else:
        for name in names:
            plain = str(name)
            total = 0
            uncovered = 0
            for paragraph in context.document.paragraphs:
                for match in re.finditer(re.escape(plain), paragraph.text):
                    total += 1
                    start_index, end_index = match.span()
                    if not any(
                        range_start <= start_index and range_end >= end_index
                        for range_start, range_end in paragraph.italic_ranges
                    ):
                        uncovered += 1
            if total and uncovered:
                missing_occurrences.append(f"{plain} ({uncovered}/{total} occurrence(s) not italic)")

    if missing_occurrences:
        return _author_confirmation(
            rule,
            f"Could not confirm italics for: {sorted(set(missing_occurrences))}.",
            "Inspect and italicize genus/species names where required; verify parser false positives manually.",
        )
    return _pass(rule, f"Italic formatting was detected for all occurrences of supplied scientific names: {names}.")


def _check_table_metadata_limits(rule: dict[str, Any], context: AuditContext) -> Finding:
    tables = context.manifest.get("main_tables", [])
    if not tables:
        return _not_applicable(rule, "No main tables are listed in the manifest.")
    title_max = int(rule.get("title_max_words", 10**9))
    legend_max = int(rule.get("legend_max_words", 10**9))
    problems: list[str] = []
    for index, table in enumerate(tables, start=1):
        title = str(table.get("title") or table.get("caption") or "")
        legend = str(table.get("legend") or "")
        if title and word_count(title) > title_max:
            problems.append(f"Table {index} title={word_count(title)} words (max {title_max})")
        if legend and word_count(legend) > legend_max:
            problems.append(f"Table {index} legend={word_count(legend)} words (max {legend_max})")
    if problems:
        return _noncompliant(rule, "; ".join(problems), "Shorten table titles or legends without removing necessary definitions.")
    return _pass(rule, f"Table title/legend limits were met for {len(tables)} table(s).")



def _check_supplement_format_by_content_type(rule: dict[str, Any], context: AuditContext) -> Finding:
    files = context.manifest.get("supplementary_files", [])
    if not files:
        return _not_applicable(rule, "No supplementary files are listed in the manifest.")
    content_type = str(rule.get("content_type") or "tabular").casefold()
    accepted = {str(item).casefold().lstrip(".") for item in rule.get("accepted_extensions", [])}
    selected = [item for item in files if str(item.get("content_type") or "").casefold() == content_type]
    if not selected:
        return _not_applicable(rule, f"No supplementary files are marked content_type={content_type!r}.")
    problems: list[str] = []
    for item in selected:
        filename = str(item.get("filename") or "")
        file_extension = Path(filename).suffix.casefold().lstrip(".")
        if file_extension not in accepted:
            problems.append(f"{filename or item.get('journal_label')}: .{file_extension or '[none]'}")
    if problems:
        return _noncompliant(
            rule,
            f"Unsupported {content_type} supplementary formats: {problems}; accepted={sorted(accepted)}.",
            "Convert only the file container, without changing data values, after verifying the current journal rule.",
        )
    return _pass(rule, f"All {len(selected)} {content_type} supplementary files use accepted extensions {sorted(accepted)}.")

def _check_manual_confirmation(rule: dict[str, Any], context: AuditContext) -> Finding:
    condition_field = rule.get("condition_field")
    if condition_field:
        present, value = _present_manifest_value(context.manifest, str(condition_field))
        if present and boolish(value) is False:
            return _not_applicable(rule, f"Condition '{condition_field}' is false.")

    confirmation_field = rule.get("confirmation_field")
    if confirmation_field:
        present, value = _present_manifest_value(context.manifest, str(confirmation_field))
        if present:
            expected = rule.get("expected", True)
            if isinstance(expected, bool):
                parsed = boolish(value)
                if parsed is expected:
                    return _pass(
                        rule,
                        f"Author-confirmed field '{confirmation_field}'={value!r}.",
                    )
                if parsed is not None:
                    return _noncompliant(
                        rule,
                        f"Author-confirmed field '{confirmation_field}'={value!r}; expected {expected!r}.",
                        str(
                            rule.get(
                                "failure_action",
                                "Resolve the author-confirmed noncompliance without inventing information.",
                            )
                        ),
                    )
            elif value == expected:
                return _pass(
                    rule,
                    f"Author-confirmed field '{confirmation_field}'={value!r}.",
                )
            else:
                return _noncompliant(
                    rule,
                    f"Author-confirmed field '{confirmation_field}'={value!r}; expected {expected!r}.",
                    str(
                        rule.get(
                            "failure_action",
                            "Resolve the author-confirmed noncompliance without inventing information.",
                        )
                    ),
                )

    return _author_confirmation(
        rule,
        str(rule.get("observed", "This item cannot be established deterministically from the supplied files.")),
        str(rule.get("required_action", "Confirm this item with the authors.")),
    )


CHECKERS: dict[str, Callable[[dict[str, Any], AuditContext], Finding]] = {
    "section_order": _check_section_order,
    "required_sections": _check_required_sections,
    "section_word_count": _check_section_word_count,
    "section_bullet_count": _check_section_bullet_count,
    "section_no_citations": _check_section_no_citations,
    "structured_labels": _check_structured_labels,
    "title_chars": _check_title_chars,
    "running_title_chars": _check_running_title_chars,
    "keywords_count": _check_keywords_count,
    "keywords_alphabetical": _check_keywords_alphabetical,
    "keywords_include_scientific_name": _check_keywords_include_scientific_name,
    "main_text_words": _check_main_text_words,
    "display_items": _check_display_items,
    "section_ratio": _check_section_ratio,
    "manifest_fields": _check_manifest_fields,
    "section_nonempty": _check_section_nonempty,
    "declarations_completeness": _check_declarations_completeness,
    "collection_fields": _check_collection_fields,
    "page_count_risk": _check_page_count_risk,
    "font_size": _check_font_size,
    "heading_level": _check_heading_level,
    "doc_feature": _check_doc_feature,
    "margins": _check_margins,
    "line_spacing": _check_line_spacing,
    "no_footnotes": _check_no_footnotes,
    "no_page_breaks": _check_no_page_breaks,
    "supplement_naming": _check_supplement_naming,
    "supplement_file_metadata": _check_supplement_file_metadata,
    "main_tables": _check_main_tables,
    "figure_alt_text": _check_figure_alt_text,
    "file_size": _check_file_size,
    "cover_letter": _check_cover_letter,
    "reviewer_count": _check_reviewer_count,
    "data_availability": _check_data_availability,
    "ai_disclosure": _check_ai_disclosure,
    "transcriptome_risk": _check_transcriptome_risk,
    "central_claim_supplement": _check_central_claim_supplement,
    "reference_style_author_year": _check_reference_style_author_year,
    "scientific_names_italic": _check_scientific_names_italic,
    "table_metadata_limits": _check_table_metadata_limits,
    "supplement_format_by_content_type": _check_supplement_format_by_content_type,
    "manual_confirmation": _check_manual_confirmation,
}


def evaluate_rules(context: AuditContext) -> list[Finding]:
    snapshot_map = _snapshot_rule_map(context.snapshot)
    findings: list[Finding] = []
    for baseline in context.rules.get("checks", []):
        if not isinstance(baseline, dict) or not baseline.get("id"):
            continue
        article_types = baseline.get("article_types")
        article_type = str(context.manifest.get("article_type") or "")
        if article_types and article_type not in {str(item) for item in article_types}:
            findings.append(_not_applicable(baseline, f"Rule does not apply to article type {article_type!r}."))
            continue
        stages = baseline.get("submission_stages")
        stage = str(context.manifest.get("submission_stage") or "initial")
        if stages and stage not in {str(item) for item in stages}:
            findings.append(_not_applicable(baseline, f"Rule does not apply to submission stage {stage!r}."))
            continue
        collection_name = baseline.get("requires_manifest_collection")
        if collection_name and not context.manifest.get(str(collection_name), []):
            findings.append(_not_applicable(baseline, f"No entries are listed in manifest collection {collection_name!r}."))
            continue
        rule, source_state = _merge_rule(baseline, snapshot_map.get(str(baseline["id"])))
        if source_state.conflict:
            findings.append(
                _finding(
                    rule,
                    status="EDITORIAL OFFICE CONFIRMATION",
                    verification_state="BLOCKED",
                    confirmation_owner="EDITORIAL_OFFICE",
                    observed="Official sources conflict for this rule.",
                    required_action="Confirm the rule with the journal editorial office or submission portal.",
                    notes=source_state.notes,
                )
            )
            continue
        checker = CHECKERS.get(str(rule.get("type")))
        if checker is None:
            findings.append(
                _unverified(
                    rule,
                    f"Unsupported check type: {rule.get('type')}",
                    "Add a deterministic checker or perform a documented manual inspection.",
                )
            )
            continue
        try:
            finding = checker(rule, context)
        except Exception as exc:
            finding = _unverified(
                rule,
                f"Checker error: {type(exc).__name__}: {exc}",
                "Inspect this item manually and repair the checker before relying on it.",
            )
        if not source_state.verified and finding.status != "NOT APPLICABLE":
            original_status = finding.status
            original_observed = finding.observed
            finding.status = "UNVERIFIED"
            finding.verification_state = "BLOCKED"
            finding.confirmation_owner = "NONE"
            finding.observed = f"Preliminary baseline outcome was {original_status}: {original_observed}"
            finding.required_action = "Verify this rule against the current official guideline and update the guideline snapshot before applying the baseline result."
            finding.notes = source_state.notes
        findings.append(finding)
    return findings
