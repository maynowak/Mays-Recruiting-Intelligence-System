import json

from scripts.security_qa_report import collect, write_report


def test_report_normalizes_findings_without_secret_values(tmp_path):
    artifacts = tmp_path / "artifacts"
    artifacts.mkdir()
    (artifacts / "bandit.json").write_text(json.dumps({
        "results": [{"issue_severity": "HIGH", "test_id": "B602",
                     "filename": "agents/example.py", "line_number": 7,
                     "issue_text": "subprocess call with shell=True"}],
    }))
    (artifacts / "gitleaks.json").write_text(json.dumps([{
        "RuleID": "generic-api-key", "File": "config.py", "StartLine": 9,
        "Secret": "DO_NOT_COPY_THIS_SECRET", "Description": "API key",
    }]))

    findings, status = collect(artifacts)
    assert len(findings) == 2
    assert status["bandit"] == "REPORT_FOUND"
    assert status["gitleaks"] == "REPORT_FOUND"
    assert "DO_NOT_COPY_THIS_SECRET" not in json.dumps(findings)

    output = tmp_path / "report"
    result = write_report(artifacts, output, "abc123")
    assert result["candidate_sha"] == "abc123"
    assert result["finding_count"] == 2
    assert (output / "summary.md").is_file()


def test_missing_reports_are_not_called_clean(tmp_path):
    findings, status = collect(tmp_path)
    assert not findings
    assert set(status.values()) == {"BLOCKED_MISSING_REPORT"}
    result = write_report(tmp_path, tmp_path / "out", "candidate")
    assert result["reports_complete"] is False
    assert result["git_index_mode_audit"]["status"] == "BLOCKED_MISSING_REPORT"


def test_all_scanner_reports_and_mode_audit_are_required(tmp_path, monkeypatch):
    artifacts = tmp_path / "artifacts"
    artifacts.mkdir()
    (artifacts / "bandit.json").write_text('{"results": []}')
    (artifacts / "pip-audit.json").write_text('{"dependencies": []}')
    (artifacts / "trivy.json").write_text('{"Results": []}')
    (artifacts / "codeql.sarif").write_text(json.dumps({
        "runs": [{"tool": {"driver": {"name": "CodeQL", "rules": []}},
                  "results": []}]}))
    (artifacts / "npm-applicability.json").write_text(
        '{"status": "NOT_APPLICABLE", "manifests": []}')
    (artifacts / "git-mode-audit.json").write_text('{"passed": true}')
    for key in ("CODEQL_RESULT", "PYTHON_RESULT", "GITLEAKS_RESULT", "TERRAFORM_RESULT"):
        monkeypatch.setenv(key, "success")

    result = write_report(artifacts, tmp_path / "out", "candidate-sha")

    assert result["reports_complete"] is True
    assert result["scan_coverage"]["codeql"].endswith(":REPORT_FOUND")
    assert result["npm_applicability"] == "NOT_APPLICABLE"


def test_combined_python_job_reports_independent_scanner_results(tmp_path, monkeypatch):
    artifacts = tmp_path / "artifacts"
    artifacts.mkdir()
    (artifacts / "bandit.json").write_text('{"results": [{"test_id":"B101"}]}')
    (artifacts / "pip-audit.json").write_text('{"dependencies": []}')
    (artifacts / "scanner-status.json").write_text(
        '{"bandit_exit":1,"pip_audit_exit":0}')
    monkeypatch.setenv("PYTHON_RESULT", "failure")

    result = write_report(artifacts, tmp_path / "out", "candidate")

    assert result["scan_coverage"]["bandit"] == "failure:REPORT_FOUND"
    assert result["scan_coverage"]["pip-audit"] == "success:REPORT_FOUND"
    assert result["scanner_exit_codes"] == {"bandit": 1, "pip-audit": 0}


def test_nonempty_npm_applicability_is_not_misreported_not_applicable(tmp_path):
    artifacts = tmp_path / "artifacts"
    artifacts.mkdir()
    (artifacts / "npm-applicability.json").write_text(
        '{"status": "SCANNED", "manifests": ["package.json"]}')
    result = write_report(artifacts, tmp_path / "out", "candidate")

    assert result["npm_applicability"] == "SCANNED"
    assert result["npm_manifests"] == ["package.json"]
    assert result["reports_complete"] is False


def test_gitleaks_sarif_message_is_redacted(tmp_path):
    secret = "ghp_NEVER_COPY_THIS_TOKEN"
    (tmp_path / "gitleaks.sarif").write_text(json.dumps({
        "runs": [{
            "tool": {"driver": {"name": "Gitleaks", "rules": [{"id": "secret"}]}},
            "results": [{"ruleId": "secret", "message": {"text": secret}}],
        }],
    }))

    findings, statuses = collect(tmp_path)

    assert statuses["gitleaks"] == "REPORT_FOUND"
    assert secret not in json.dumps(findings)
    assert "redacted" in findings[0]["root_cause"]
