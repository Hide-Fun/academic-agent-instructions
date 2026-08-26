from __future__ import annotations

import argparse
import json
import platform
import shutil
import sys
from pathlib import Path
from typing import Any, Sequence

from .checks import AuditContext, CHECKERS, evaluate_rules
from .inventory import (
    build_inventory,
    build_supplement_map,
    cross_file_consistency,
)
from .parser import load_manuscript
from .reports import write_all_reports
from .snapshot import build_snapshot_template, validate_snapshot
from .workbook import _load_artifact_tool, build_and_verify_workbook, verify_workbook
from .util import load_json, resolve_path, utc_now_iso, write_json

PACKAGE_ROOT = Path(__file__).resolve().parents[2]
ASSETS_DIR = PACKAGE_ROOT / "assets"


class CliError(RuntimeError):
    pass


def _project_root(
    manifest: dict[str, Any], manifest_path: Path, override: str | None
) -> Path:
    root_value = override or manifest.get("project_root") or "."
    path = resolve_path(manifest_path.parent, str(root_value))
    if path is None:
        raise CliError("Could not resolve project root.")
    return path


def _load_snapshot(path: str | None) -> dict[str, Any] | None:
    if not path:
        return None
    snapshot_path = Path(path).expanduser().resolve()
    if not snapshot_path.exists():
        return None
    return load_json(snapshot_path)


def _validate_audit_inputs(
    manifest: dict[str, Any], rules: dict[str, Any], project_root: Path
) -> Path:
    journal = str(manifest.get("journal") or "")
    rule_journal = str(rules.get("journal") or "")
    if journal and rule_journal and journal.casefold() != rule_journal.casefold():
        raise CliError(
            f"Manifest journal '{journal}' does not match rules journal '{rule_journal}'."
        )
    manuscript_value = manifest.get("manuscript", {}).get("source")
    manuscript_path = resolve_path(project_root, manuscript_value)
    if not manuscript_path:
        raise CliError("manifest.manuscript.source is required.")
    if not manuscript_path.exists():
        raise CliError(f"Manuscript source does not exist: {manuscript_path}")
    return manuscript_path


def command_audit(args: argparse.Namespace) -> int:
    manifest_path = Path(args.manifest).expanduser().resolve()
    rules_path = Path(args.rules).expanduser().resolve()
    manifest = load_json(manifest_path)
    rules = load_json(rules_path)
    project_root = _project_root(manifest, manifest_path, args.project_root)
    manuscript_path = _validate_audit_inputs(manifest, rules, project_root)
    snapshot = _load_snapshot(args.guideline_snapshot)

    document = load_manuscript(manuscript_path)
    context = AuditContext(
        manifest=manifest,
        project_root=project_root,
        document=document,
        rules=rules,
        snapshot=snapshot,
    )
    findings = [validate_snapshot(snapshot, rules, manifest), *evaluate_rules(context)]
    inventory = build_inventory(manifest, project_root)
    issues, references = cross_file_consistency(manifest, document, project_root)
    supplement_map = build_supplement_map(manifest, document)
    output_dir = Path(args.output_dir).expanduser().resolve()
    summary = write_all_reports(
        output_dir,
        findings,
        inventory,
        issues,
        references,
        supplement_map,
        manifest,
        rules,
        snapshot,
        project_root,
    )
    print(json.dumps(summary, ensure_ascii=False, indent=2))
    if args.no_fail:
        return 0
    return 0 if summary["formal_format_audit_complete"] else 1


def _snapshot_template(rules: dict[str, Any]) -> dict[str, Any]:
    return build_snapshot_template(rules)

def command_init(args: argparse.Namespace) -> int:
    rules_path = Path(args.rules).expanduser().resolve()
    rules = load_json(rules_path)
    output_dir = Path(args.output_dir).expanduser().resolve()
    output_dir.mkdir(parents=True, exist_ok=True)

    journal_skill_root = rules_path.parent.parent
    journal_manifest_template = journal_skill_root / "assets" / "manifest-template.json"
    manifest_template = (
        journal_manifest_template
        if journal_manifest_template.exists()
        else ASSETS_DIR / "manifest-template.json"
    )
    manifest = load_json(manifest_template)
    manifest["journal"] = rules.get("journal") or manifest.get("journal") or ""
    manifest["article_type"] = "unknown"
    manifest["article_type_candidates"] = rules.get("article_type_candidates", [])
    manifest["project_root"] = args.project_root or "."
    write_json(output_dir / "manifest.json", manifest)
    write_json(output_dir / "guideline-snapshot.json", _snapshot_template(rules))
    journal_supplement_template = journal_skill_root / "assets" / "supplement-schema-template.json"
    supplement_template = (
        journal_supplement_template
        if journal_supplement_template.exists()
        else ASSETS_DIR / "supplement-schema-template.json"
    )
    shutil.copy2(supplement_template, output_dir / "supplement-schema.json")
    print(f"Initialized submission audit workspace: {output_dir}")
    return 0


def command_snapshot_template(args: argparse.Namespace) -> int:
    rules = load_json(Path(args.rules).expanduser().resolve())
    output = Path(args.output).expanduser().resolve()
    write_json(output, _snapshot_template(rules))
    print(output)
    return 0


def _schema_project_root(schema_path: Path, override: str | None) -> Path:
    if override:
        return Path(override).expanduser().resolve()
    return schema_path.parent.resolve()


def command_build_supplement(args: argparse.Namespace) -> int:
    schema_path = Path(args.schema).expanduser().resolve()
    schema = load_json(schema_path)
    project_root = _schema_project_root(schema_path, args.project_root)
    output_value = args.output or schema.get("workbook", {}).get("output")
    output = resolve_path(project_root, str(output_value)) if output_value else None
    if output is None:
        raise CliError("Workbook output path is required in --output or schema.workbook.output.")
    verification = (
        Path(args.verification_report).expanduser().resolve()
        if args.verification_report
        else output.with_suffix(output.suffix + ".verification.json")
    )
    report = build_and_verify_workbook(
        schema,
        project_root=project_root,
        output_path=output,
        verification_path=verification,
    )
    print(json.dumps(report, ensure_ascii=False, indent=2))
    return 0 if report.get("passed") else 1


def command_validate_supplement(args: argparse.Namespace) -> int:
    schema_path = Path(args.schema).expanduser().resolve()
    schema = load_json(schema_path)
    project_root = _schema_project_root(schema_path, args.project_root)
    workbook_path = Path(args.workbook).expanduser().resolve()
    report = verify_workbook(
        schema,
        project_root=project_root,
        workbook_path=workbook_path,
    )
    if args.report:
        write_json(Path(args.report).expanduser().resolve(), report)
    print(json.dumps(report, ensure_ascii=False, indent=2))
    return 0 if report.get("passed") else 1


def _validate_rules_pack(path: Path) -> list[dict[str, Any]]:
    checks: list[dict[str, Any]] = []
    try:
        rules = load_json(path)
    except Exception as exc:
        return [{"component": "rules", "status": "FAIL", "detail": str(exc)}]
    required = ["schema_version", "journal", "official_sources", "article_type_candidates", "checks"]
    missing = [field for field in required if rules.get(field) in (None, "", [], {})]
    if missing:
        checks.append(
            {
                "component": "rules.required_fields",
                "status": "FAIL",
                "detail": f"Missing or empty fields: {missing}",
            }
        )
    else:
        checks.append(
            {
                "component": "rules.required_fields",
                "status": "PASS",
                "detail": f"{rules.get('journal')}: required top-level fields are present.",
            }
        )
    ids: list[str] = []
    unsupported: list[str] = []
    malformed: list[str] = []
    for index, rule in enumerate(rules.get("checks", []), start=1):
        if not isinstance(rule, dict) or not rule.get("id") or not rule.get("type"):
            malformed.append(str(index))
            continue
        ids.append(str(rule["id"]))
        if str(rule["type"]) not in CHECKERS:
            unsupported.append(f"{rule['id']}:{rule['type']}")
    duplicates = sorted({item for item in ids if ids.count(item) > 1})
    checks.append(
        {
            "component": "rules.checks",
            "status": "PASS" if not malformed and not unsupported and not duplicates else "FAIL",
            "detail": (
                f"checks={len(ids)}; malformed={malformed}; unsupported={unsupported}; duplicates={duplicates}"
            ),
        }
    )
    source_urls = [
        str(item.get("url") or "")
        for item in rules.get("official_sources", [])
        if isinstance(item, dict)
    ]
    checks.append(
        {
            "component": "rules.official_sources",
            "status": "PASS" if source_urls and all(url.startswith("https://") for url in source_urls) else "FAIL",
            "detail": f"Official source URLs: {source_urls}",
        }
    )
    return checks

def command_doctor(args: argparse.Namespace) -> int:
    checks: list[dict[str, Any]] = [
        {
            "component": "python",
            "status": "PASS" if sys.version_info >= (3, 11) else "FAIL",
            "detail": platform.python_version(),
        }
    ]
    if args.rules:
        checks.extend(_validate_rules_pack(Path(args.rules).expanduser().resolve()))
    try:
        artifact_tool = _load_artifact_tool()

        checks.append(
            {
                "component": "artifact_tool",
                "status": "PASS",
                "detail": f"Import succeeded as {artifact_tool.__name__}.",
            }
        )
    except RuntimeError as exc:
        checks.append(
            {
                "component": "artifact_tool",
                "status": "FAIL",
                "detail": str(exc),
            }
        )
    try:
        import pypdf  # noqa: F401

        checks.append(
            {
                "component": "pypdf",
                "status": "PASS",
                "detail": "Optional PDF page/text support is available.",
            }
        )
    except ImportError:
        checks.append(
            {
                "component": "pypdf",
                "status": "OPTIONAL",
                "detail": "Not installed; editable-source auditing still works.",
            }
        )
    output = {
        "generated_at": utc_now_iso(),
        "checks": checks,
        "overall_pass": all(item["status"] != "FAIL" for item in checks),
    }
    print(json.dumps(output, ensure_ascii=False, indent=2))
    return 0 if output["overall_pass"] else 1


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="journal_submission_check",
        description=(
            "Deterministic support for journal-specific manuscript audits and "
            "CSV-derived supplementary workbooks."
        ),
    )
    subparsers = parser.add_subparsers(dest="command", required=True)

    audit = subparsers.add_parser("audit", help="Run manuscript and cross-file checks.")
    audit.add_argument("--manifest", required=True)
    audit.add_argument("--rules", required=True)
    audit.add_argument("--guideline-snapshot")
    audit.add_argument("--output-dir", required=True)
    audit.add_argument("--project-root")
    audit.add_argument(
        "--no-fail",
        action="store_true",
        help="Always return exit code 0 while preserving INCOMPLETE in the report.",
    )
    audit.set_defaults(func=command_audit)

    init = subparsers.add_parser("init", help="Create manifest and guideline-snapshot templates.")
    init.add_argument("--rules", required=True)
    init.add_argument("--output-dir", required=True)
    init.add_argument("--project-root", default=".")
    init.set_defaults(func=command_init)

    snapshot = subparsers.add_parser(
        "snapshot-template", help="Create an unverified guideline snapshot template."
    )
    snapshot.add_argument("--rules", required=True)
    snapshot.add_argument("--output", required=True)
    snapshot.set_defaults(func=command_snapshot_template)

    build = subparsers.add_parser(
        "build-supplement",
        help="Build a supplementary workbook only from saved CSV files.",
    )
    build.add_argument("--schema", required=True)
    build.add_argument("--project-root")
    build.add_argument("--output")
    build.add_argument("--verification-report")
    build.set_defaults(func=command_build_supplement)

    validate = subparsers.add_parser(
        "validate-supplement", help="Reopen and verify an existing supplementary workbook."
    )
    validate.add_argument("--schema", required=True)
    validate.add_argument("--workbook", required=True)
    validate.add_argument("--project-root")
    validate.add_argument("--report")
    validate.set_defaults(func=command_validate_supplement)

    doctor = subparsers.add_parser("doctor", help="Check runtime dependencies and an optional rule pack.")
    doctor.add_argument("--rules")
    doctor.set_defaults(func=command_doctor)
    return parser


def main(argv: Sequence[str] | None = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)
    try:
        return int(args.func(args))
    except (CliError, ValueError, RuntimeError, OSError) as exc:
        print(f"ERROR: {exc}", file=sys.stderr)
        return 2


if __name__ == "__main__":
    raise SystemExit(main())
