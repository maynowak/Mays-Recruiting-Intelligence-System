import importlib.util
from pathlib import Path


MODULE = Path(__file__).parents[1] / "scripts" / "validate_audit_reports.py"
SPEC = importlib.util.spec_from_file_location("validate_audit_reports", MODULE)
validator = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(validator)


def test_canonical_templates_exist():
    assert not [e for e in validator.validate() if e.startswith("missing canonical template")]


def test_validator_detects_missing_referenced_report(tmp_path, monkeypatch):
    audit = tmp_path / "audit.md"
    audit.write_text("Evidence: docs/reports/not-present.md", encoding="utf-8")
    monkeypatch.setattr(validator, "AUDIT", audit)
    monkeypatch.setattr(validator, "ROOT", tmp_path)
    errors = validator.validate()
    assert any("docs/reports/not-present.md" in e for e in errors)


def test_historical_report_is_not_retroactively_required_to_match_template(
    tmp_path, monkeypatch
):
    reports = tmp_path / "docs" / "reports"
    templates = tmp_path / "docs" / "templates"
    reports.mkdir(parents=True)
    templates.mkdir(parents=True)
    (templates / "AI_AUDITLOG_TEMPLATE.md").write_text("template", encoding="utf-8")
    (templates / "EXECUTION_REPORT_TEMPLATE.md").write_text("template", encoding="utf-8")
    report = reports / "historical-EXECUTION_REPORT.md"
    report.write_text("Historical record; fields were not captured.", encoding="utf-8")
    (reports / "REPORT_INDEX.md").write_text(
        "# Reports\n\n| Repository path | Evidence status |\n|---|---|\n"
        "| `docs/reports/historical-EXECUTION_REPORT.md` | `HISTORICAL_REPORT` |\n",
        encoding="utf-8",
    )
    audit = tmp_path / "docs" / "AI_AUDITLOG.md"
    audit.write_text(
        "Historical report: docs/reports/historical-EXECUTION_REPORT.md\n",
        encoding="utf-8",
    )
    monkeypatch.setattr(validator, "ROOT", tmp_path)
    monkeypatch.setattr(validator, "AUDIT", audit)
    assert not [
        error for error in validator.validate()
        if "historical-EXECUTION_REPORT.md missing required field" in error
    ]
