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
