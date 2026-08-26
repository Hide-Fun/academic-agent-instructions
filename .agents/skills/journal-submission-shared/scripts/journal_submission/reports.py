from __future__ import annotations

import csv
import json
from collections import Counter, defaultdict
from pathlib import Path
from typing import Any, Iterable

from .models import CrossFileIssue, Finding, InventoryRow, SupplementMapRow
from .util import load_json, relative_display, resolve_path, utc_now_iso, write_json, write_text


def _md(value: Any) -> str:
    text = str(value if value is not None else "")
    return text.replace("|", "\\|").replace("\n", "<br>")


def _write_tsv(path: Path, rows: Iterable[dict[str, Any]], fieldnames: list[str]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", encoding="utf-8", newline="") as handle:
        writer = csv.DictWriter(
            handle,
            fieldnames=fieldnames,
            delimiter="\t",
            extrasaction="ignore",
        )
        writer.writeheader()
        for row in rows:
            normalized = {
                key: json.dumps(value, ensure_ascii=False) if isinstance(value, (list, dict)) else value
                for key, value in row.items()
            }
            writer.writerow(normalized)


def _finding_summary(findings: list[Finding]) -> dict[str, int]:
    counts = Counter(finding.status for finding in findings)
    return dict(sorted(counts.items()))


def write_compliance_report(
    output_dir: Path,
    findings: list[Finding],
    manifest: dict[str, Any],
    rules: dict[str, Any],
    snapshot: dict[str, Any] | None,
) -> None:
    write_json(output_dir / "compliance-report.json", [finding.to_dict() for finding in findings])
    lines = [
        "# Compliance report",
        "",
        f"- Journal: {_md(manifest.get('journal') or rules.get('journal') or '')}",
        f"- Article type: {_md(manifest.get('article_type') or '')}",
        f"- Generated: {utc_now_iso()}",
        f"- Guideline snapshot: {'present' if snapshot else 'missing'}",
        "",
        "## Status summary",
        "",
        "| Status | Count |",
        "|---|---:|",
    ]
    for status, count in _finding_summary(findings).items():
        lines.append(f"| {_md(status)} | {count} |")

    by_category: dict[str, list[Finding]] = defaultdict(list)
    for finding in findings:
        by_category[finding.category].append(finding)
    for category in sorted(by_category):
        lines.extend(
            [
                "",
                f"## {category}",
                "",
                "| ID | Status | Strength | Requirement | Location | Observed | Required action | Source |",
                "|---|---|---|---|---|---|---|---|",
            ]
        )
        for finding in by_category[category]:
            lines.append(
                "| "
                + " | ".join(
                    _md(value)
                    for value in (
                        finding.id,
                        finding.status,
                        finding.rule_strength,
                        finding.requirement,
                        finding.location,
                        finding.observed,
                        finding.required_action,
                        finding.source_url,
                    )
                )
                + " |"
            )
            if finding.notes or finding.evidence:
                lines.append(
                    f"\nEvidence/notes for `{_md(finding.id)}`: "
                    f"{_md(finding.evidence)} {_md(finding.notes)}\n"
                )
    write_text(output_dir / "compliance-report.md", "\n".join(lines) + "\n")


def write_inventory_reports(
    output_dir: Path,
    inventory: list[InventoryRow],
    rules: dict[str, Any],
) -> None:
    fields = [
        "filename",
        "content",
        "manuscript_label",
        "format",
        "delivery_role",
        "exists",
        "size_bytes",
        "kind",
        "stages",
        "notes",
    ]
    rows = [row.to_dict() for row in inventory]
    _write_tsv(output_dir / "submission-inventory.tsv", rows, fields)

    profiles = rules.get("inventory_profiles", [])
    profile_lines = [
        "# Submission package profiles",
        "",
        "The profile files are filtered views of `submission-inventory.tsv`. They do not override the current submission portal.",
        "",
    ]
    for profile in profiles:
        name = str(profile.get("name") or "profile")
        include_roles = set(profile.get("include_roles", ["SUBMIT"]))
        selected = [
            row
            for row in inventory
            if name in row.stages and row.delivery_role in include_roles
        ]
        _write_tsv(
            output_dir / f"submission-inventory-{name}.tsv",
            [row.to_dict() for row in selected],
            fields,
        )
        profile_lines.extend(
            [
                f"## {name}",
                "",
                str(profile.get("description") or ""),
                "",
                f"- Selected files/items: {len(selected)}",
                f"- Include roles: {', '.join(sorted(include_roles))}",
                f"- Output: `submission-inventory-{name}.tsv`",
                "",
            ]
        )
    write_text(output_dir / "submission-package-profiles.md", "\n".join(profile_lines))


def write_cross_file_report(
    output_dir: Path,
    issues: list[CrossFileIssue],
    references: list[dict[str, Any]],
) -> None:
    write_json(output_dir / "cross-file-consistency-report.json", [issue.to_dict() for issue in issues])
    _write_tsv(
        output_dir / "manuscript-reference-index.tsv",
        references,
        ["label", "raw", "paragraph_index", "location", "order"],
    )
    lines = [
        "# Cross-file consistency report",
        "",
        f"Detected manuscript references: {len(references)}",
        f"Open issues: {len(issues)}",
        "",
    ]
    if not issues:
        lines.append("No cross-file consistency issue was detected by the deterministic checks.")
    else:
        lines.extend(
            [
                "| Severity | Type | Manuscript reference | Filename | Location | Detail |",
                "|---|---|---|---|---|---|",
            ]
        )
        for issue in sorted(issues, key=lambda item: (item.severity, item.issue_type, item.manuscript_reference)):
            lines.append(
                "| "
                + " | ".join(
                    _md(value)
                    for value in (
                        issue.severity,
                        issue.issue_type,
                        issue.manuscript_reference,
                        issue.filename,
                        issue.location,
                        issue.detail,
                    )
                )
                + " |"
            )
    write_text(output_dir / "cross-file-consistency-report.md", "\n".join(lines) + "\n")


def write_supplementary_map(output_dir: Path, rows: list[SupplementMapRow]) -> None:
    fields = [
        "journal_label",
        "filename",
        "format",
        "item_label",
        "sheet_name",
        "source_csv",
        "caption",
        "first_reference",
        "delivery_role",
    ]
    _write_tsv(output_dir / "supplementary-map.tsv", [row.to_dict() for row in rows], fields)


def write_budget_report(output_dir: Path, rules: dict[str, Any], manifest: dict[str, Any]) -> None:
    budget = rules.get("budget", [])
    if not budget:
        return
    rows: list[dict[str, Any]] = []
    for item in budget:
        rows.append(
            {
                "item": item.get("item"),
                "rule_strength": item.get("rule_strength"),
                "target": item.get("target"),
                "notes": item.get("notes"),
                "source_url": item.get("source_url"),
                "article_type": manifest.get("article_type"),
            }
        )
    _write_tsv(
        output_dir / "word-display-budget.tsv",
        rows,
        ["item", "rule_strength", "target", "notes", "source_url", "article_type"],
    )


def write_declarations_report(output_dir: Path, findings: list[Finding]) -> None:
    rows = [finding.to_dict() for finding in findings if finding.category == "declarations"]
    if rows:
        _write_tsv(
            output_dir / "declarations-completeness.tsv",
            rows,
            [
                "id",
                "status",
                "rule_strength",
                "requirement",
                "location",
                "observed",
                "required_action",
                "source_url",
            ],
        )


def write_data_availability_map(output_dir: Path, manifest: dict[str, Any]) -> None:
    repositories = manifest.get("repositories", [])
    rows: list[dict[str, Any]] = []
    for item in repositories:
        rows.append(
            {
                "repository": item.get("repository") or item.get("name"),
                "data_type": item.get("data_type"),
                "accession": item.get("accession"),
                "persistent_identifier": item.get("persistent_identifier") or item.get("doi"),
                "url": item.get("url"),
                "status": item.get("status"),
                "supports_claims": item.get("supports_claims"),
                "related_additional_file": item.get("related_additional_file"),
                "notes": item.get("notes"),
            }
        )
    _write_tsv(
        output_dir / "data-availability-map.tsv",
        rows,
        [
            "repository",
            "data_type",
            "accession",
            "persistent_identifier",
            "url",
            "status",
            "supports_claims",
            "related_additional_file",
            "notes",
        ],
    )


def write_guideline_provenance(
    output_dir: Path,
    snapshot: dict[str, Any] | None,
    rules: dict[str, Any],
) -> None:
    lines = ["# Guideline provenance", ""]
    if not snapshot:
        lines.extend(
            [
                "No runtime guideline snapshot was supplied. Static baseline rules are not sufficient for completion.",
                "",
            ]
        )
    else:
        lines.extend(
            [
                f"- Journal: {_md(snapshot.get('journal'))}",
                f"- Article type: {_md(snapshot.get('article_type'))}",
                f"- Retrieved at: {_md(snapshot.get('retrieved_at'))}",
                "",
                "## Sources",
                "",
                "| Status | Page title | URL | Retrieved at | Content hash | Notes |",
                "|---|---|---|---|---|---|",
            ]
        )
        for source in snapshot.get("sources", []):
            lines.append(
                "| "
                + " | ".join(
                    _md(source.get(key, ""))
                    for key in ("status", "page_title", "url", "retrieved_at", "content_hash", "notes")
                )
                + " |"
            )
        lines.extend(
            [
                "",
                "## Rule verification",
                "",
                "| ID | Verified | Conflict | Strength | Source | Section | Paraphrase | Notes |",
                "|---|---|---|---|---|---|---|---|",
            ]
        )
        for rule in snapshot.get("rules", []):
            lines.append(
                "| "
                + " | ".join(
                    _md(rule.get(key, ""))
                    for key in (
                        "id",
                        "verified",
                        "conflict",
                        "rule_strength",
                        "source_url",
                        "section",
                        "paraphrase",
                        "notes",
                    )
                )
                + " |"
            )
    lines.extend(
        [
            "",
            "## Static baseline",
            "",
            f"Baseline journal: {_md(rules.get('journal'))}",
            f"Baseline version: {_md(rules.get('schema_version'))}",
            "",
        ]
    )
    write_text(output_dir / "guideline-provenance.md", "\n".join(lines))


def _supplement_verification_blockers(
    manifest: dict[str, Any], project_root: Path
) -> list[str]:
    blockers: list[str] = []
    for supplementary in manifest.get("supplementary_files", []):
        filename = str(supplementary.get("filename") or "")
        suffix = Path(filename).suffix.casefold()
        if suffix not in {".xlsx", ".xls"}:
            continue
        contained = supplementary.get("contained_items", [])
        if not any(item.get("source_csv") for item in contained):
            continue
        report_path_value = supplementary.get("verification_report")
        if not report_path_value:
            reports = {
                item.get("verification_report")
                for item in contained
                if item.get("verification_report")
            }
            if len(reports) == 1:
                report_path_value = reports.pop()
        report_path = resolve_path(project_root, report_path_value)
        if not report_path or not report_path.exists():
            blockers.append(f"Missing workbook verification report for {filename}.")
            continue
        try:
            report = load_json(report_path)
        except Exception as exc:
            blockers.append(f"Cannot read workbook verification report {report_path_value}: {exc}.")
            continue
        passed = report.get("passed")
        if passed is None:
            passed = report.get("overall_pass")
        if passed is not True:
            blockers.append(f"Workbook verification did not pass for {filename}.")
    return blockers


def completion_summary(
    findings: list[Finding],
    issues: list[CrossFileIssue],
    inventory: list[InventoryRow],
    manifest: dict[str, Any],
    rules: dict[str, Any],
    snapshot: dict[str, Any] | None,
    project_root: Path,
) -> dict[str, Any]:
    blockers: list[str] = []
    must_blockers = [
        finding
        for finding in findings
        if finding.rule_strength == "MUST"
        and finding.status not in {"PASS", "NOT APPLICABLE"}
    ]
    blockers.extend(
        f"{finding.id}: {finding.status} — {finding.observed}" for finding in must_blockers
    )

    error_issues = [issue for issue in issues if issue.severity == "ERROR" and issue.status == "OPEN"]
    blockers.extend(
        f"Cross-file {issue.issue_type}: {issue.detail}" for issue in error_issues
    )

    missing_submit = [
        row
        for row in inventory
        if row.delivery_role == "SUBMIT" and not row.exists
    ]
    blockers.extend(f"Missing submission artifact: {row.filename or row.manuscript_label}" for row in missing_submit)

    article_type = manifest.get("article_type")
    if not article_type or str(article_type).casefold() in {"unknown", "unspecified"}:
        blockers.append("Article type is not confirmed.")

    if not snapshot:
        blockers.append("Runtime guideline snapshot is missing.")
    else:
        if not snapshot.get("retrieved_at"):
            blockers.append("Guideline snapshot retrieved_at is missing.")
        if str(snapshot.get("journal", "")).casefold() != str(rules.get("journal", "")).casefold():
            blockers.append("Guideline snapshot journal does not match the selected rules.")
        if article_type and str(snapshot.get("article_type", "")).casefold() != str(article_type).casefold():
            blockers.append("Guideline snapshot article type does not match the manifest.")
        baseline_ids = {
            str(item.get("id"))
            for item in rules.get("checks", [])
            if isinstance(item, dict) and item.get("id")
        }
        snapshot_ids = {
            str(item.get("id"))
            for item in snapshot.get("rules", [])
            if isinstance(item, dict) and item.get("id")
        }
        missing_ids = sorted(baseline_ids - snapshot_ids)
        if missing_ids:
            blockers.append(f"Guideline snapshot omits rule IDs: {missing_ids}.")

    blockers.extend(_supplement_verification_blockers(manifest, project_root))

    complete = not blockers
    return {
        "schema_version": "1.0",
        "journal": manifest.get("journal") or rules.get("journal"),
        "article_type": article_type,
        "generated_at": utc_now_iso(),
        "formal_format_audit_complete": complete,
        "status": "COMPLETE" if complete else "INCOMPLETE",
        "status_counts": _finding_summary(findings),
        "must_blocker_count": len(must_blockers),
        "cross_file_error_count": len(error_issues),
        "missing_submit_file_count": len(missing_submit),
        "blockers": blockers,
        "scope_note": (
            "Completion means that the supplied files passed the verified formal checks. "
            "It does not guarantee acceptance or scientific validity."
        ),
    }


def write_all_reports(
    output_dir: Path,
    findings: list[Finding],
    inventory: list[InventoryRow],
    issues: list[CrossFileIssue],
    references: list[dict[str, Any]],
    supplement_map: list[SupplementMapRow],
    manifest: dict[str, Any],
    rules: dict[str, Any],
    snapshot: dict[str, Any] | None,
    project_root: Path,
) -> dict[str, Any]:
    output_dir.mkdir(parents=True, exist_ok=True)
    write_compliance_report(output_dir, findings, manifest, rules, snapshot)
    write_inventory_reports(output_dir, inventory, rules)
    write_cross_file_report(output_dir, issues, references)
    write_supplementary_map(output_dir, supplement_map)
    write_budget_report(output_dir, rules, manifest)
    write_declarations_report(output_dir, findings)
    write_data_availability_map(output_dir, manifest)
    write_guideline_provenance(output_dir, snapshot, rules)
    summary = completion_summary(
        findings,
        issues,
        inventory,
        manifest,
        rules,
        snapshot,
        project_root,
    )
    write_json(output_dir / "audit-summary.json", summary)
    return summary
