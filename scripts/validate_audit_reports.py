"""Validate canonical audit/report templates and report-index references."""
from pathlib import Path
import re
import sys

ROOT = Path(__file__).resolve().parents[1]
AUDIT = ROOT / "docs" / "AI_AUDITLOG.md"
REPORTS = ROOT / "docs" / "reports"
REQUIRED = {
    "docs/templates/AI_AUDITLOG_TEMPLATE.md",
    "docs/templates/EXECUTION_REPORT_TEMPLATE.md",
}


def validate():
    errors = []
    reports_dir = ROOT / "docs" / "reports"
    index = reports_dir / "REPORT_INDEX.md"
    legacy_missing = set()
    current_reports = set()
    if index.is_file():
        index_text = index.read_text(encoding="utf-8", errors="replace")
        indexed = set()
        indexed_missing = set()
        for line in index_text.splitlines():
            if not line.startswith("| `"):
                continue
            match = re.search(r"`((?:docs/reports|docs/security)/[^`]+)`", line)
            if not match:
                errors.append(f"malformed report index row: {line}")
                continue
            ref = match.group(1)
            if ref.startswith("docs/security/"):
                if not (ROOT / ref).is_file():
                    errors.append(f"report index has unclassified missing path: {ref}")
                continue
            indexed.add(ref)
            if "CURRENT_TASK_REPORT" in line:
                current_reports.add(ref)
            if "LEGACY_MISSING_EVIDENCE" in line:
                indexed_missing.add(ref)
        legacy_missing = indexed_missing
        actual = {
            p.relative_to(ROOT).as_posix()
            for p in reports_dir.rglob("*")
            if p.is_file() and p != index
        }
        for ref in sorted(actual - indexed):
            errors.append(f"report index missing repository file: {ref}")
        for ref in sorted(indexed - actual - indexed_missing):
            errors.append(f"report index has unclassified missing path: {ref}")
        for ref in sorted(indexed_missing & actual):
            errors.append(f"report index marks present file as missing: {ref}")
    else:
        errors.append("missing report index: docs/reports/REPORT_INDEX.md")
    for path in REQUIRED:
        if not (ROOT / path).is_file():
            errors.append(f"missing canonical template: {path}")
    text = AUDIT.read_text(encoding="utf-8", errors="replace")
    # Validate that current-task execution reports are auditable. Historical
    # entries are checked only for resolvable references below; legacy gaps
    # must be reported, not retroactively fabricated.
    for report in sorted(reports_dir.glob("*-EXECUTION_REPORT.md")):
        report_text = report.read_text(encoding="utf-8", errors="replace")
        relative = report.relative_to(ROOT).as_posix()
        if relative in current_reports:
            for field in (
                "Status:",
                "Baseline commit:",
                "Source commit:",
                "Commander / model provenance:",
                "Owner authorization and boundaries:",
                "Release classification:",
                "DID:",
                "DONE:",
                "OPEN:",
                "BLOCKED:",
            ):
                if field not in report_text:
                    errors.append(
                        f"{relative} missing required field: {field}"
                    )
        if report.name not in text and relative not in text:
            errors.append(f"{relative} has no AI_AUDITLOG reference")
    # Check all report references in the audit log resolve. Keep historical
    # gaps explicit rather than manufacturing evidence or index entries.
    for ref in sorted(set(re.findall(r"docs/reports/[A-Za-z0-9_./-]+\.md", text))):
        if not (ROOT / ref).is_file():
            if ref not in legacy_missing:
                errors.append(f"unresolved report reference: {ref}")
    return errors


if __name__ == "__main__":
    failures = validate()
    if failures:
        print("\n".join(failures), file=sys.stderr)
        raise SystemExit(1)
    print("Audit/report validation passed")
