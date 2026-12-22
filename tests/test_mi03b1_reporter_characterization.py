"""Target-side characterizations for recovered PR #25 reporter contracts."""

import json

from provenance_test_support import (
    npm_applicability_record,
    write_report_with_synthetic_context as write_report,
)


def _write_minimal_complete_artifacts(artifacts, monkeypatch):
    artifacts.mkdir()
    (artifacts / "bandit.json").write_text(
        '{"errors":[],"metrics":{},"results":[]}', encoding="utf-8")
    (artifacts / "pip-audit.json").write_text(
        '{"dependencies":[]}', encoding="utf-8")
    (artifacts / "trivy.json").write_text(
        '{"SchemaVersion":2,"Results":[]}', encoding="utf-8")
    (artifacts / "codeql.sarif").write_text(json.dumps({
        "runs": [{
            "tool": {"driver": {"name": "CodeQL", "rules": []}},
            "results": [],
        }],
    }), encoding="utf-8")
    (artifacts / "scanner-status.json").write_text(
        '{"bandit_exit":0,"pip_audit_exit":0}', encoding="utf-8")
    (artifacts / "npm-applicability.json").write_text(
        json.dumps(npm_applicability_record()), encoding="utf-8")
    (artifacts / "git-mode-audit.json").write_text(
        '{"passed":true}', encoding="utf-8")
    for key in ("CODEQL_RESULT", "PYTHON_RESULT", "GITLEAKS_RESULT",
                "TERRAFORM_RESULT"):
        monkeypatch.setenv(key, "success")


def test_t07_not_applicable_without_reason_is_blocking(tmp_path, monkeypatch):
    artifacts = tmp_path / "artifacts"
    _write_minimal_complete_artifacts(artifacts, monkeypatch)
    applicability_path = artifacts / "npm-applicability.json"
    applicability_record = json.loads(applicability_path.read_text(
        encoding="utf-8"))
    applicability_record.pop("applicability")
    applicability_path.write_text(json.dumps(applicability_record),
                                  encoding="utf-8")

    result = write_report(artifacts, tmp_path / "out", "synthetic-candidate")

    assert result["npm_applicability"] == "BLOCKED_APPLICABILITY"
    assert result["reports_complete"] is False
    assert "applicability_contract_missing" in (
        result["npm_applicability_evaluation"]["errors"])
    assert "gate" not in result


def test_t12_secret_in_malformed_gitleaks_report_is_not_copied(
        tmp_path, monkeypatch):
    artifacts = tmp_path / "artifacts"
    _write_minimal_complete_artifacts(artifacts, monkeypatch)
    secret = "SYNTHETIC-SECRET-MUST-NOT-LEAK"
    (artifacts / "gitleaks.json").write_text(
        '{"Secret":"' + secret + '", malformed}', encoding="utf-8")

    result = write_report(
        artifacts, tmp_path / "out", "synthetic-candidate")
    summary_json = (tmp_path / "out" / "summary.json").read_text(
        encoding="utf-8")
    summary_md = (tmp_path / "out" / "summary.md").read_text(encoding="utf-8")

    assert result["scanner_outcomes"]["gitleaks"] == "EVIDENCE_ERROR"
    assert secret not in summary_json
    assert secret not in summary_md


def test_t05_malformed_gitleaks_report_fail_closes_even_if_job_succeeded(
        tmp_path, monkeypatch):
    artifacts = tmp_path / "artifacts"
    _write_minimal_complete_artifacts(artifacts, monkeypatch)
    (artifacts / "gitleaks.json").write_text(
        '{"Secret":"SYNTHETIC-SECRET", malformed}', encoding="utf-8")
    baseline = tmp_path / "synthetic-baseline.json"
    baseline.write_text(json.dumps({
        "schema_version": 1,
        "baseline_version": "synthetic-test-only",
        "findings": [],
    }), encoding="utf-8")

    result = write_report(
        artifacts, tmp_path / "out", "synthetic-candidate", baseline)

    assert result["gate"]["status"] == "FAIL"
    assert result["reports_complete"] is False
    assert "mandatory_scanner_evidence_incomplete" in result["gate"]["blockers"]
    assert result["scanner_outcomes"]["gitleaks"] == "EVIDENCE_ERROR"


def test_t05_malformed_gitleaks_report_with_failed_job_fails_closed(
        tmp_path, monkeypatch):
    artifacts = tmp_path / "artifacts"
    _write_minimal_complete_artifacts(artifacts, monkeypatch)
    (artifacts / "gitleaks.json").write_text(
        '{"Secret":"SYNTHETIC-SECRET", malformed}', encoding="utf-8")
    monkeypatch.setenv("GITLEAKS_RESULT", "failure")
    baseline = tmp_path / "synthetic-baseline.json"
    baseline.write_text(json.dumps({
        "schema_version": 1,
        "baseline_version": "synthetic-test-only",
        "findings": [],
    }), encoding="utf-8")

    result = write_report(
        artifacts, tmp_path / "out", "synthetic-candidate", baseline)

    assert result["reports_complete"] is False
    assert result["gate"]["status"] == "FAIL"
    assert result["scanner_outcomes"]["gitleaks"] == "EVIDENCE_ERROR"


def test_t05_missing_gitleaks_report_with_success_remains_allowed(
        tmp_path, monkeypatch):
    artifacts = tmp_path / "artifacts"
    _write_minimal_complete_artifacts(artifacts, monkeypatch)

    result = write_report(artifacts, tmp_path / "out", "synthetic-candidate")

    assert result["reports_complete"] is True
    assert result["scan_coverage"]["gitleaks"] == (
        "success:CLEAN_NO_SARIF_EMITTED")
    assert result["scanner_outcomes"]["gitleaks"] == "CLEAN_NO_REPORT"


def test_t05_missing_gitleaks_report_with_failed_or_unknown_job_blocks(
        tmp_path, monkeypatch):
    artifacts = tmp_path / "artifacts"
    _write_minimal_complete_artifacts(artifacts, monkeypatch)
    baseline = tmp_path / "synthetic-baseline.json"
    baseline.write_text(json.dumps({
        "schema_version": 1,
        "baseline_version": "synthetic-test-only",
        "findings": [],
    }), encoding="utf-8")

    for job_result in ("failure", "unknown"):
        monkeypatch.setenv("GITLEAKS_RESULT", job_result)
        result = write_report(
            artifacts, tmp_path / f"out-{job_result}",
            "synthetic-candidate", baseline)
        assert result["reports_complete"] is False
        assert result["gate"]["status"] == "FAIL"
        assert result["scanner_outcomes"]["gitleaks"] == "EXECUTION_ERROR"


def test_t05_valid_empty_gitleaks_report_keeps_existing_result(
        tmp_path, monkeypatch):
    artifacts = tmp_path / "artifacts"
    _write_minimal_complete_artifacts(artifacts, monkeypatch)
    (artifacts / "gitleaks.json").write_text("[]", encoding="utf-8")

    result = write_report(artifacts, tmp_path / "out", "synthetic-candidate")

    assert result["reports_complete"] is True
    assert result["scan_coverage"]["gitleaks"] == "success:REPORT_FOUND"
    assert result["scanner_outcomes"]["gitleaks"] == "CLEAN"


def test_t15_reporter_keeps_codeql_sarif_and_job_result_distinct(
        tmp_path, monkeypatch):
    artifacts = tmp_path / "artifacts"
    artifacts.mkdir()
    (artifacts / "codeql.sarif").write_text(json.dumps({
        "runs": [{
            "tool": {"driver": {"name": "CodeQL", "rules": [{"id": "test"}]}},
            "results": [{
                "ruleId": "test",
                "level": "warning",
                "message": {"text": "synthetic CodeQL finding"},
            }],
        }],
    }), encoding="utf-8")
    monkeypatch.setenv("CODEQL_RESULT", "failure")
    monkeypatch.setenv("PYTHON_RESULT", "success")
    monkeypatch.setenv("GITLEAKS_RESULT", "success")
    monkeypatch.setenv("TERRAFORM_RESULT", "success")

    result = write_report(artifacts, tmp_path / "out", "synthetic-candidate")

    assert result["finding_count"] == 1
    assert result["scan_coverage"]["codeql"] == "failure:REPORT_FOUND"
    assert result["scanner_outcomes"]["codeql"] == "EXECUTION_ERROR"
    # The reporter has no separate GitHub CodeQL check-run input.
    assert "CODEQL_CHECK_RESULT" not in result["scan_coverage"]
