import json
import sys
from unittest import TestCase

from scripts.security_qa_report import (
    _finding, _stable_ids, collect, compare_baseline, evaluate_gate,
)
from provenance_test_support import (
    npm_applicability_record,
    write_report_with_synthetic_context as write_report,
)


def _write_complete_artifacts(artifacts, monkeypatch, *, bandit=None,
                              bandit_exit=0, pip_audit=None, pip_audit_exit=0,
                              python_result="success"):
    artifacts.mkdir(exist_ok=True)
    (artifacts / "bandit.json").write_text(json.dumps(bandit or {
        "errors": [], "metrics": {}, "results": [],
    }))
    (artifacts / "pip-audit.json").write_text(json.dumps(pip_audit or {
        "dependencies": [],
    }))
    (artifacts / "trivy.json").write_text(
        '{"SchemaVersion": 2, "Results": []}')
    (artifacts / "codeql.sarif").write_text(json.dumps({
        "runs": [{"tool": {"driver": {"name": "CodeQL", "rules": []},
                           "results": []}}],
    }))
    (artifacts / "scanner-status.json").write_text(json.dumps({
        "bandit_exit": bandit_exit, "pip_audit_exit": pip_audit_exit,
    }))
    (artifacts / "npm-applicability.json").write_text(
        json.dumps(npm_applicability_record()))
    (artifacts / "git-mode-audit.json").write_text('{"passed": true}')
    for key in ("CODEQL_RESULT", "GITLEAKS_RESULT", "TERRAFORM_RESULT"):
        monkeypatch.setenv(key, "success")
    monkeypatch.setenv("PYTHON_RESULT", python_result)


def test_report_normalizes_findings_without_secret_values(tmp_path):
    artifacts = tmp_path / "artifacts"
    artifacts.mkdir()
    (artifacts / "bandit.json").write_text(json.dumps({
        "errors": [], "metrics": {},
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
    assert result["candidate_sha"] == result["provenance_validation"]["checkout_sha"]
    assert result["finding_count"] == 2
    assert (output / "summary.md").is_file()


def test_missing_reports_are_not_called_clean(tmp_path):
    findings, status = collect(tmp_path)
    assert not findings
    assert set(status.values()) == {"BLOCKED_MISSING_REPORT"}
    result = write_report(tmp_path, tmp_path / "out", "candidate")
    assert result["reports_complete"] is False
    assert result["git_index_mode_audit"]["status"] == "BLOCKED_MISSING_REPORT"


def test_missing_scanner_report_blocks_complete_evidence_and_gate(
        tmp_path, monkeypatch):
    artifacts = tmp_path / "artifacts"
    _write_complete_artifacts(artifacts, monkeypatch)
    (artifacts / "bandit.json").unlink()
    baseline = tmp_path / "baseline.json"
    baseline.write_text(json.dumps({
        "schema_version": 1, "baseline_version": "test", "findings": [],
    }))

    result = write_report(artifacts, tmp_path / "out", "candidate", baseline)

    assert result["reports_complete"] is False
    assert result["scan_coverage"]["bandit"].endswith(":REPORT_MISSING")
    assert "mandatory_scanner_evidence_incomplete" in result["gate"]["blockers"]


def test_findings_remain_visible_when_approval_is_rejected(tmp_path, monkeypatch):
    artifacts = tmp_path / "artifacts"
    _write_complete_artifacts(artifacts, monkeypatch, bandit={
        "errors": [], "metrics": {},
        "results": [{
            "test_id": "B101", "issue_severity": "LOW",
            "filename": "tests/test_example.py", "line_number": 1,
            "issue_text": "assert used",
        }],
    }, bandit_exit=1)
    baseline = tmp_path / "baseline.json"
    baseline.write_text(json.dumps({
        "schema_version": 1, "baseline_version": "test", "findings": [],
    }))

    result = write_report(artifacts, tmp_path / "out", "candidate", baseline)

    assert result["gate"]["status"] == "FAIL"
    assert result["finding_count"] == 1
    assert len(result["findings"]) == 1
    saved = json.loads((tmp_path / "out" / "summary.json").read_text())
    assert len(saved["findings"]) == 1


def test_all_scanner_reports_and_mode_audit_are_required(tmp_path, monkeypatch):
    artifacts = tmp_path / "artifacts"
    artifacts.mkdir()
    (artifacts / "bandit.json").write_text(
        '{"errors": [], "metrics": {}, "results": []}')
    (artifacts / "pip-audit.json").write_text('{"dependencies": []}')
    (artifacts / "trivy.json").write_text(
        '{"SchemaVersion": 2, "Results": []}')
    (artifacts / "codeql.sarif").write_text(json.dumps({
        "runs": [{"tool": {"driver": {"name": "CodeQL", "rules": []}},
                  "results": []}]}))
    (artifacts / "npm-applicability.json").write_text(
        json.dumps(npm_applicability_record()))
    (artifacts / "git-mode-audit.json").write_text('{"passed": true}')
    (artifacts / "scanner-status.json").write_text(
        '{"bandit_exit":0,"pip_audit_exit":0}')
    for key in ("CODEQL_RESULT", "PYTHON_RESULT", "GITLEAKS_RESULT", "TERRAFORM_RESULT"):
        monkeypatch.setenv(key, "success")

    result = write_report(artifacts, tmp_path / "out", "candidate-sha")

    assert result["reports_complete"] is True
    assert result["scan_coverage"]["codeql"].endswith(":REPORT_FOUND")
    assert result["npm_applicability"] == "NOT_APPLICABLE"


def test_combined_python_job_reports_independent_scanner_results(tmp_path, monkeypatch):
    artifacts = tmp_path / "artifacts"
    artifacts.mkdir()
    (artifacts / "bandit.json").write_text(json.dumps({
        "errors": [], "metrics": {},
        "results": [{"test_id": "B101", "issue_severity": "LOW",
                     "filename": "tests/test_example.py", "line_number": 1,
                     "issue_text": "assert used"}],
    }))
    (artifacts / "pip-audit.json").write_text('{"dependencies": []}')
    (artifacts / "scanner-status.json").write_text(
        '{"bandit_exit":1,"pip_audit_exit":0}')
    monkeypatch.setenv("PYTHON_RESULT", "success")

    result = write_report(artifacts, tmp_path / "out", "candidate")

    assert result["scan_coverage"]["bandit"] == "findings:REPORT_FOUND"
    assert result["scan_coverage"]["pip-audit"] == "success:REPORT_FOUND"
    assert result["scanner_exit_codes"] == {"bandit": 1, "pip-audit": 0}
    assert result["reports_complete"] is False


def test_failed_scanner_job_blocks_gate_even_when_reports_exist(tmp_path, monkeypatch):
    artifacts = tmp_path / "artifacts"
    artifacts.mkdir()
    (artifacts / "bandit.json").write_text(
        '{"errors": [], "metrics": {}, "results": []}')
    (artifacts / "pip-audit.json").write_text('{"dependencies": []}')
    (artifacts / "scanner-status.json").write_text(
        '{"bandit_exit":0,"pip_audit_exit":0}')
    (artifacts / "trivy.json").write_text(
        '{"SchemaVersion": 2, "Results": []}')
    (artifacts / "codeql.sarif").write_text(json.dumps({
        "runs": [{"tool": {"driver": {"name": "CodeQL", "rules": []}},
                  "results": []}]}))
    (artifacts / "npm-applicability.json").write_text(
        json.dumps(npm_applicability_record()))
    (artifacts / "git-mode-audit.json").write_text('{"passed": true}')
    for key in ("CODEQL_RESULT", "PYTHON_RESULT", "GITLEAKS_RESULT",
                "TERRAFORM_RESULT"):
        monkeypatch.setenv(key, "success")
    monkeypatch.setenv("GITLEAKS_RESULT", "failure")

    baseline = tmp_path / "baseline.json"
    baseline.write_text(json.dumps({
        "schema_version": 1, "baseline_version": "test", "findings": [],
    }))
    result = write_report(artifacts, tmp_path / "out", "candidate", baseline)

    assert result["reports_complete"] is False
    assert result["gate"]["status"] == "FAIL"
    assert "mandatory_scanner_evidence_incomplete" in result["gate"]["blockers"]
    TestCase().assertIn("scanner_execution_failed", result["gate"]["blockers"])


def test_finding_exit_does_not_make_valid_report_incomplete(tmp_path, monkeypatch):
    case = TestCase()
    artifacts = tmp_path / "artifacts"
    artifacts.mkdir()
    (artifacts / "bandit.json").write_text(json.dumps({
        "errors": [], "metrics": {},
        "results": [{"issue_severity": "LOW", "test_id": "B101",
                     "filename": "tests/test_example.py", "line_number": 1,
                     "issue_text": "assert used"}],
    }))
    (artifacts / "pip-audit.json").write_text('{"dependencies": []}')
    (artifacts / "scanner-status.json").write_text(
        '{"bandit_exit":1,"pip_audit_exit":0}')
    (artifacts / "trivy.json").write_text(
        '{"SchemaVersion": 2, "Results": []}')
    (artifacts / "codeql.sarif").write_text(json.dumps({
        "runs": [{"tool": {"driver": {"name": "CodeQL", "rules": []}},
                  "results": []}]}))
    (artifacts / "npm-applicability.json").write_text(
        json.dumps(npm_applicability_record()))
    (artifacts / "git-mode-audit.json").write_text('{"passed": true}')
    monkeypatch.setenv("CODEQL_RESULT", "success")
    monkeypatch.setenv("PYTHON_RESULT", "success")
    monkeypatch.setenv("GITLEAKS_RESULT", "success")
    monkeypatch.setenv("TERRAFORM_RESULT", "success")
    baseline = tmp_path / "baseline.json"
    baseline.write_text(json.dumps({
        "schema_version": 1, "baseline_version": "test", "findings": [],
    }))

    result = write_report(artifacts, tmp_path / "out", "candidate", baseline)

    case.assertTrue(result["reports_complete"])
    case.assertEqual(result["scan_coverage"]["bandit"], "findings:REPORT_FOUND")
    case.assertEqual(
        result["scan_coverage"]["gitleaks"],
        "success:CLEAN_NO_SARIF_EMITTED",
    )
    case.assertEqual(result["scanner_outcomes"]["bandit"], "FINDINGS")
    case.assertNotIn("python-security", result["scanner_failures"])
    case.assertEqual(result["gate"]["status"], "FAIL")
    case.assertNotIn("scanner_execution_failed", result["gate"]["blockers"])
    case.assertIn("new", result["gate"]["blockers"])


def test_clean_scanners_have_complete_evidence_and_pass_gate(tmp_path, monkeypatch):
    artifacts = tmp_path / "artifacts"
    _write_complete_artifacts(artifacts, monkeypatch)
    baseline = tmp_path / "baseline.json"
    baseline.write_text(json.dumps({
        "schema_version": 1, "baseline_version": "test", "findings": [],
    }))

    result = write_report(artifacts, tmp_path / "out", "candidate", baseline)

    assert result["reports_complete"] is True
    assert result["scanner_outcomes"]["bandit"] == "CLEAN"
    assert result["scanner_outcomes"]["pip-audit"] == "CLEAN"
    assert result["scanner_outcomes"]["gitleaks"] == "CLEAN_NO_REPORT"
    assert result["gate"] == {"status": "PASS", "blockers": []}


def test_valid_findings_exit_is_not_an_execution_failure(tmp_path, monkeypatch):
    artifacts = tmp_path / "artifacts"
    _write_complete_artifacts(
        artifacts, monkeypatch, bandit={
            "errors": [], "metrics": {},
            "results": [{
                "test_id": "B101", "issue_severity": "LOW",
                "filename": "tests/test_example.py", "line_number": 1,
                "issue_text": "assert used",
            }],
        }, bandit_exit=1,
    )
    baseline = tmp_path / "baseline.json"
    baseline.write_text(json.dumps({
        "schema_version": 1, "baseline_version": "test", "findings": [],
    }))

    result = write_report(artifacts, tmp_path / "out", "candidate", baseline)

    assert result["reports_complete"] is True
    assert result["scanner_outcomes"]["bandit"] == "FINDINGS"
    assert result["scanner_failures"] == []
    assert "scanner_execution_failed" not in result["gate"]["blockers"]
    assert result["gate"]["status"] == "FAIL"
    assert "new" in result["gate"]["blockers"]


def test_pip_audit_findings_exit_is_not_an_execution_failure(
        tmp_path, monkeypatch):
    artifacts = tmp_path / "artifacts"
    _write_complete_artifacts(
        artifacts, monkeypatch,
        pip_audit={
            "dependencies": [{
                "name": "sample-package", "vulns": [{
                    "id": "PYSEC-TEST-1", "description": "test advisory",
                }],
            }],
        },
        pip_audit_exit=1,
    )
    baseline = tmp_path / "baseline.json"
    baseline.write_text(json.dumps({
        "schema_version": 1, "baseline_version": "test", "findings": [],
    }))

    result = write_report(artifacts, tmp_path / "out", "candidate", baseline)

    assert result["scanner_outcomes"]["pip-audit"] == "FINDINGS"
    assert result["scanner_failures"] == []
    assert "scanner_execution_failed" not in result["gate"]["blockers"]
    assert "new" in result["gate"]["blockers"]


def test_scanner_abort_with_report_blocks_gate_as_execution_error(
        tmp_path, monkeypatch):
    artifacts = tmp_path / "artifacts"
    _write_complete_artifacts(
        artifacts, monkeypatch, bandit_exit=2, python_result="failure",
    )
    baseline = tmp_path / "baseline.json"
    baseline.write_text(json.dumps({
        "schema_version": 1, "baseline_version": "test", "findings": [],
    }))

    result = write_report(artifacts, tmp_path / "out", "candidate", baseline)

    assert result["reports_complete"] is False
    assert "applicability_producer_job_not_successful" in (
        result["npm_applicability_evaluation"]["errors"])
    assert result["scanner_outcomes"]["bandit"] == "EXECUTION_ERROR_EXIT_2"
    assert "scanner_execution_failed" in result["gate"]["blockers"]
    assert "python-security" in result["scanner_failures"]


def test_invalid_report_is_distinguished_from_missing_report(
        tmp_path, monkeypatch):
    artifacts = tmp_path / "artifacts"
    _write_complete_artifacts(artifacts, monkeypatch)
    (artifacts / "bandit.json").write_text('{"results": [}')
    baseline = tmp_path / "baseline.json"
    baseline.write_text(json.dumps({
        "schema_version": 1, "baseline_version": "test", "findings": [],
    }))

    result = write_report(artifacts, tmp_path / "out", "candidate", baseline)

    assert result["reports_complete"] is False
    assert result["scan_coverage"]["bandit"] == "evidence_error:REPORT_INVALID"
    assert result["scanner_outcomes"]["bandit"] == "EVIDENCE_ERROR"
    assert "mandatory_scanner_evidence_incomplete" in result["gate"]["blockers"]


def test_schema_invalid_report_fails_closed_without_parser_crash(
        tmp_path, monkeypatch):
    artifacts = tmp_path / "artifacts"
    _write_complete_artifacts(artifacts, monkeypatch)
    (artifacts / "bandit.json").write_text(json.dumps({
        "errors": [], "metrics": {}, "results": [None],
    }))

    result = write_report(artifacts, tmp_path / "out", "candidate")

    assert result["reports_complete"] is False
    assert result["scan_coverage"]["bandit"] == "evidence_error:REPORT_INCOMPLETE"
    assert result["scanner_outcomes"]["bandit"] == "EVIDENCE_ERROR"


def test_valid_duplicate_cannot_mask_malformed_scanner_report(
        tmp_path, monkeypatch):
    artifacts = tmp_path / "artifacts"
    _write_complete_artifacts(artifacts, monkeypatch)
    (artifacts / "bandit-extra.json").write_text('{"results": [}')

    result = write_report(artifacts, tmp_path / "out", "candidate")

    assert result["reports_complete"] is False
    assert result["scan_coverage"]["bandit"] == "evidence_error:REPORT_INVALID"


def test_cli_returns_nonzero_when_enforced_gate_fails(
        tmp_path, monkeypatch, capsys):
    from scripts.security_qa_report import main

    artifacts = tmp_path / "artifacts"
    _write_complete_artifacts(
        artifacts, monkeypatch, bandit={
            "errors": [], "metrics": {},
            "results": [{
                "test_id": "B101", "issue_severity": "LOW",
                "filename": "tests/test_example.py", "line_number": 1,
                "issue_text": "assert used",
            }],
        }, bandit_exit=1,
    )
    baseline = tmp_path / "baseline.json"
    baseline.write_text(json.dumps({
        "schema_version": 1, "baseline_version": "test", "findings": [],
    }))
    monkeypatch.setattr(sys, "argv", [
        "security_qa_report", "--artifacts", str(artifacts), "--output",
        str(tmp_path / "out"), "--baseline", str(baseline),
    ])

    assert main() == 1
    assert '"status": "FAIL"' in capsys.readouterr().out


def test_nonempty_npm_applicability_is_not_misreported_not_applicable(
        tmp_path, monkeypatch):
    artifacts = tmp_path / "artifacts"
    artifacts.mkdir()
    (artifacts / "npm-applicability.json").write_text(
        json.dumps(npm_applicability_record(["package.json"])))
    monkeypatch.setenv("PYTHON_RESULT", "success")
    result = write_report(artifacts, tmp_path / "out", "candidate")

    assert result["npm_applicability"] == "SCANNED"
    assert result["npm_manifests"] == ["package.json"]
    assert result["reports_complete"] is False
    assert result["npm_applicability_evaluation"]["valid"] is True
    assert result["npm_applicability_evaluation"][
        "completeness_satisfied"] is False
    assert result["npm_applicability_evaluation"]["completeness_blockers"] == [
        "npm_audit_not_run_for_applicable_inventory",
    ]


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


def test_stable_finding_id_ignores_line_shifts():
    first = [_finding("Bandit", "LOW", "B101", "tests/test_x.py", 10,
                      "assert used")]
    shifted = [_finding("Bandit", "LOW", "B101", "tests/test_x.py", 900,
                        "assert used")]
    _stable_ids(first)
    _stable_ids(shifted)
    assert first[0]["finding_id"] == shifted[0]["finding_id"]


def test_codeql_fingerprint_keeps_identity_across_line_shift():
    first = [_finding("CodeQL", "warning", "py/unused-import", "a.py", 10,
                      "unused import", '{"primaryLocationLineHash":"abc"}')]
    shifted = [_finding("CodeQL", "warning", "py/unused-import", "a.py", 99,
                        "unused import", '{"primaryLocationLineHash":"abc"}')]
    _stable_ids(first)
    _stable_ids(shifted)
    assert first[0]["finding_id"] == shifted[0]["finding_id"]


def test_codeql_security_severity_is_not_downgraded_to_sarif_warning(tmp_path):
    artifacts = tmp_path / "artifacts"
    artifacts.mkdir()
    (artifacts / "codeql.sarif").write_text(json.dumps({
        "runs": [{
            "tool": {"driver": {"name": "CodeQL", "rules": [{
                "id": "py/test-security",
                "properties": {"security-severity": "8.1"},
            }]}},
            "results": [{
                "ruleId": "py/test-security", "level": "warning",
                "message": {"text": "test alert"},
            }],
        }],
    }))

    findings, _ = collect(artifacts)

    assert findings[0]["severity"] == "HIGH"
    assert findings[0]["original_severity"] == "security-severity=8.1;level=warning"
    assert findings[0]["security_severity"] == "8.1"


def test_baseline_comparison_defaults_unknown_to_open_and_flags_new():
    current = [{"finding_id": "known", "severity": "LOW"},
               {"finding_id": "new", "severity": "LOW"}]
    baseline = {"schema_version": 1, "findings": [
        {"finding_id": "known", "severity": "LOW", "disposition": "BACKLOG"},
    ]}
    result = compare_baseline(current, baseline)
    assert result["new"] == ["new"]
    assert result["open_or_unreviewed"] == ["known", "new"]
    assert result["decisions"] == {"known": "BACKLOG"}
    assert result["status"] == "COMPARISON_ONLY_NOT_GATE_ENFORCED"


def test_baseline_comparison_rejects_duplicate_current_finding_ids():
    import pytest

    with pytest.raises(ValueError, match="duplicate finding_id in current scan"):
        compare_baseline(
            [{"finding_id": "same", "severity": "LOW"},
             {"finding_id": "same", "severity": "HIGH"}],
            {"schema_version": 1, "findings": [
                {"finding_id": "same", "disposition": "EXPECTED_TEST_BEHAVIOR",
                 "decision_evidence": ["reviewed fixture"]},
            ]},
        )


def test_high_or_unknown_backlog_remains_a_blocker():
    baseline = {"schema_version": 1, "findings": [
        {"finding_id": "high", "severity": "HIGH", "disposition": "BACKLOG"},
        {"finding_id": "unknown", "severity": "UNKNOWN", "disposition": "BACKLOG"},
        {"finding_id": "low", "severity": "LOW", "disposition": "BACKLOG"},
    ]}

    result = compare_baseline(
        [{"finding_id": "high", "severity": "HIGH"},
         {"finding_id": "unknown", "severity": "UNKNOWN"},
         {"finding_id": "low", "severity": "LOW"}],
        baseline,
    )

    assert result["open_or_unreviewed"] == ["high", "low", "unknown"]


def test_known_open_low_finding_blocks_gate():
    findings = [{"finding_id": "known-open", "severity": "LOW"}]
    baseline = {"schema_version": 1, "findings": [{
        "finding_id": "known-open", "severity": "LOW", "disposition": "OPEN",
    }]}

    gate = evaluate_gate(
        findings, baseline, compare_baseline(findings, baseline), True,
    )

    assert gate["status"] == "FAIL"
    assert "unapproved_findings" in gate["blockers"]


def test_baseline_comparison_rejects_invalid_decisions_and_duplicates():
    import pytest

    with pytest.raises(ValueError):
        compare_baseline([], {"schema_version": 1, "findings": [
            {"finding_id": "x", "disposition": "ACCEPT_EVERYTHING"},
        ]})
    with pytest.raises(ValueError):
        compare_baseline([], {"schema_version": 1, "findings": [
            {"finding_id": "x"}, {"finding_id": "x"},
        ]})


def test_baseline_expired_risk_and_severity_change_require_review():
    current = [{"finding_id": "risk", "severity": "CRITICAL"}]
    baseline = {"schema_version": 1, "findings": [{
        "finding_id": "risk", "severity": "HIGH", "disposition": "ACCEPTED_RISK",
        "owner": "security owner", "approval_reference": "APPROVAL-1",
        "decision_date": "2020-01-01", "expires_at": "2020-02-01",
        "decision_evidence": ["evidence reference"],
    }]}
    result = compare_baseline(current, baseline)
    assert result["changed"] == ["risk"]
    assert result["severity_worsened"] == ["risk"]
    assert result["expired_decisions"] == ["risk"]
    assert result["open_or_unreviewed"] == ["risk"]


def test_accepted_risk_requires_expiry_and_approval():
    import pytest

    with pytest.raises(ValueError):
        compare_baseline([], {"schema_version": 1, "findings": [{
            "finding_id": "risk", "disposition": "ACCEPTED_RISK",
        }]})


def test_accepted_risk_without_policy_defined_expiry_is_explicit_blocker():
    current = [{"finding_id": "risk", "severity": "HIGH"}]
    baseline = {"schema_version": 1, "findings": [{
        "finding_id": "risk", "severity": "HIGH", "disposition": "ACCEPTED_RISK",
        "owner": "maynowak", "approval_reference": "RIS-ORCHESTRA-TRIVY-CLOSURE-01",
        "decision_date": "2026-12-05", "decision_evidence": ["owner decision"],
    }]}
    comparison = compare_baseline(current, baseline)
    gate = evaluate_gate(current, baseline, comparison, reports_complete=True)
    assert comparison["accepted_risk_missing_expiry"] == ["risk"]
    assert comparison["open_or_unreviewed"] == ["risk"]
    assert "accepted_risk_missing_expiry" in gate["blockers"]
    assert "unresolved_high_or_critical_findings" in gate["blockers"]


def test_finding_reappearing_after_fixed_decision_is_reopened():
    result = compare_baseline(
        [{"finding_id": "fixed-again", "severity": "LOW"}],
        {"schema_version": 1, "findings": [{
            "finding_id": "fixed-again", "severity": "LOW",
            "disposition": "FIXED", "decision_evidence": ["clean scan ref"],
        }]},
    )
    assert result["reopened_fixed"] == ["fixed-again"]
    assert result["open_or_unreviewed"] == ["fixed-again"]


def test_missing_baseline_file_fails_comparison_closed(tmp_path):
    result = write_report(
        tmp_path, tmp_path / "out", "candidate",
        tmp_path / "missing-baseline.json",
    )

    assert result["gate"]["status"] == "FAIL"
    assert "invalid_security_baseline" in result["gate"]["blockers"]
    assert (tmp_path / "out" / "summary.json").is_file()


def test_gate_fails_closed_for_missing_batch_approval_and_open_high():
    findings = [
        {"finding_id": "fixture", "severity": "LOW"},
        {"finding_id": "secret", "severity": "HIGH"},
    ]
    baseline = {"schema_version": 1, "findings": [
        {"finding_id": "fixture", "severity": "LOW",
         "disposition": "EXPECTED_TEST_BEHAVIOR", "decision_evidence": ["test"]},
        {"finding_id": "secret", "severity": "HIGH", "disposition": "OPEN"},
    ]}
    comparison = compare_baseline(findings, baseline)

    result = evaluate_gate(findings, baseline, comparison, reports_complete=True)

    TestCase().assertEqual(result, {"status": "FAIL", "blockers": [
        "classified_findings_missing_valid_batch_reviewer_approval",
        "unapproved_findings",
        "unresolved_high_or_critical_findings",
    ]})


def test_gate_does_not_automatically_allow_low_backlog_after_batch_approval():
    import hashlib

    findings = [{"finding_id": "fixture", "severity": "LOW"},
                {"finding_id": "maintenance", "severity": "LOW"}]
    baseline = {"schema_version": 1, "findings": [
        {"finding_id": "fixture", "severity": "LOW",
         "disposition": "EXPECTED_TEST_BEHAVIOR", "decision_evidence": ["test"]},
        {"finding_id": "maintenance", "severity": "LOW", "disposition": "BACKLOG"},
    ]}
    ids_hash = hashlib.sha256(b"fixture").hexdigest()
    baseline["reviewer_approval"] = {
        "status": "APPROVED", "reviewer": "maynowak",
        "approval_reference": "RIS-SECURITY-GATE-ACTIVATION-03",
        "approval_commit": "e774b023f1d031d60c67c9797fbcc4171b6b40e1",
        "baseline_version": "1.0.0",
        "decision_date": "2026-12-05",
        "finding_count": 1, "finding_ids_sha256": ids_hash,
    }
    baseline["baseline_version"] = "1.0.0"
    comparison = compare_baseline(findings, baseline)

    result = evaluate_gate(findings, baseline, comparison, reports_complete=True)
    TestCase().assertEqual(result["status"], "FAIL")
    TestCase().assertIn("unapproved_findings", result["blockers"])


def test_batch_approval_is_bound_to_version_ids_reviewer_and_commit():
    import copy
    import hashlib

    findings = [{"finding_id": "fixture", "severity": "LOW"}]
    baseline = {"baseline_version": "1.0.0", "schema_version": 1, "findings": [{
        "finding_id": "fixture", "severity": "LOW",
        "disposition": "EXPECTED_TEST_BEHAVIOR", "decision_evidence": ["test"],
    }], "reviewer_approval": {
        "status": "APPROVED", "reviewer": "maynowak",
        "approval_reference": "RIS-SECURITY-GATE-ACTIVATION-03",
        "approval_commit": "e774b023f1d031d60c67c9797fbcc4171b6b40e1",
        "baseline_version": "1.0.0", "decision_date": "2026-12-05",
        "finding_count": 1,
        "finding_ids_sha256": hashlib.sha256(b"fixture").hexdigest(),
    }}
    comparison = compare_baseline(findings, baseline)
    for field, value in (("baseline_version", "2.0.0"),
                         ("finding_ids_sha256", "0" * 64),
                         ("reviewer", "unknown"),
                         ("approval_commit", "not-a-commit")):
        candidate = copy.deepcopy(baseline)
        candidate["reviewer_approval"][field] = value
        result = evaluate_gate(findings, candidate, comparison, reports_complete=True)
        TestCase().assertEqual(result["status"], "FAIL")
        TestCase().assertIn(
            "classified_findings_missing_valid_batch_reviewer_approval",
            result["blockers"],
        )


def test_checked_in_owner_batch_approval_matches_exact_baseline_set():
    import hashlib
    from pathlib import Path

    root = Path(__file__).parents[1]
    baseline_path = root / "docs/security/RIS-SECURITY-FINDINGS-BASELINE-V1.json"
    baseline = json.loads(baseline_path.read_text(encoding="utf-8"))
    approval_path = (
        root / "docs/security/proposals/"
        "RIS-PR25-B101-EXPECTED-TEST-BEHAVIOR-50063119328.json"
    )
    approval = json.loads(approval_path.read_text(encoding="utf-8"))
    approval_manifest = approval
    subset = approval["owner_approval_request"]
    separate_b101_ids = set(subset["finding_ids"])
    subset_hash = hashlib.sha256(
        ("\n".join(sorted(separate_b101_ids)) + "\n").encode()
    ).hexdigest()

    reviewed_ids = sorted(
        row["finding_id"] for row in baseline["findings"]
        if row.get("disposition") in {"EXPECTED_TEST_BEHAVIOR", "FALSE_POSITIVE"}
        and row.get("reviewer_approval_scope") != "SEPARATE_DECISION"
    )

    separate_ids = {
        row["finding_id"] for row in baseline["findings"]
        if row.get("reviewer_approval_scope") == "SEPARATE_DECISION"
    }
    TestCase().assertEqual(separate_ids, {
        "8e1acb290d32ba48d408-1", "526f86e9538cc9986b7a-1",
    } | separate_b101_ids)
    TestCase().assertEqual(subset["status"], "APPROVED_EXACT_SCOPE")
    TestCase().assertEqual(
        subset["approval_reference"], "RIS-PR25-B101-612-APPROVAL-2026-12-17",
    )
    TestCase().assertEqual(subset["canonical_sorted_id_sha256"], subset_hash)
    TestCase().assertEqual(len(separate_b101_ids), 612)
    TestCase().assertEqual(len(reviewed_ids), 2120)
    TestCase().assertEqual(
        baseline["reviewer_approval"]["finding_count"], len(reviewed_ids),
    )
    TestCase().assertEqual(
        baseline["reviewer_approval"]["finding_ids_sha256"], hashlib.sha256(
        "\n".join(reviewed_ids).encode()
        ).hexdigest(),
    )
    separate_entries = {
        row["finding_id"]: row for row in baseline["findings"]
        if row.get("reviewer_approval_scope") == "SEPARATE_DECISION"
    }
    TestCase().assertTrue(all(
        separate_entries[finding_id]["disposition"] == "EXPECTED_TEST_BEHAVIOR"
        and separate_entries[finding_id]["decision_approval_reference"]
        == subset["approval_reference"]
        for finding_id in separate_b101_ids
    ))
    TestCase().assertEqual(evaluate_gate(
        [], baseline, compare_baseline([], baseline), True,
        approval_manifest=approval_manifest,
    ), {
        "status": "PASS", "blockers": [],
    })
    approved_scan = [
        {"finding_id": finding_id, "severity": "LOW"}
        for finding_id in sorted(separate_b101_ids)
    ]
    approved_comparison = compare_baseline(approved_scan, baseline)
    TestCase().assertFalse(approved_comparison["open_or_unreviewed"])
    TestCase().assertEqual(evaluate_gate(
        approved_scan, baseline, approved_comparison, True,
        approval_manifest=approval_manifest,
    ), {"status": "PASS", "blockers": []})
    excluded_ids = set(subset["excluded_open_ids"])
    all_b101_scan = [
        {"finding_id": row["finding_id"], "severity": "LOW"}
        for row in approval["findings"]
    ]
    all_b101_comparison = compare_baseline(all_b101_scan, baseline)
    TestCase().assertEqual(len(excluded_ids), 3)
    TestCase().assertEqual(set(all_b101_comparison["new"]), excluded_ids)
    TestCase().assertEqual(
        set(all_b101_comparison["open_or_unreviewed"]), excluded_ids,
    )


def test_separate_612_approval_hash_mismatch_blocks_gate():
    import copy
    from pathlib import Path

    root = Path(__file__).parents[1]
    baseline = json.loads(
        (root / "docs/security/RIS-SECURITY-FINDINGS-BASELINE-V1.json")
        .read_text(encoding="utf-8")
    )
    packet = json.loads(
        (root / "docs/security/proposals/"
         "RIS-PR25-B101-EXPECTED-TEST-BEHAVIOR-50063119328.json")
        .read_text(encoding="utf-8")
    )
    ids = set(packet["owner_approval_request"]["finding_ids"])
    findings = [{"finding_id": finding_id, "severity": "LOW"}
                for finding_id in sorted(ids)]
    comparison = compare_baseline(findings, baseline)
    invalid_packet = copy.deepcopy(packet)
    invalid_packet["owner_approval_request"]["canonical_sorted_id_sha256"] = "0" * 64

    gate = evaluate_gate(
        findings, baseline, comparison, True, approval_manifest=invalid_packet,
    )

    TestCase().assertEqual(gate["status"], "FAIL")
    TestCase().assertIn("separate_decision_approval_invalid", gate["blockers"])


def test_separate_612_incomplete_baseline_evidence_blocks_gate(
        tmp_path, monkeypatch):
    from pathlib import Path

    root = Path(__file__).parents[1]
    baseline = json.loads(
        (root / "docs/security/RIS-SECURITY-FINDINGS-BASELINE-V1.json")
        .read_text(encoding="utf-8")
    )
    packet = json.loads(
        (root / "docs/security/proposals/"
         "RIS-PR25-B101-EXPECTED-TEST-BEHAVIOR-50063119328.json")
        .read_text(encoding="utf-8")
    )
    target_id = packet["owner_approval_request"]["finding_ids"][0]
    baseline_row = next(row for row in baseline["findings"]
                        if row["finding_id"] == target_id)
    baseline_row["decision_evidence"] = []
    baseline_path = tmp_path / "baseline.json"
    baseline_path.write_text(json.dumps(baseline))
    approval_path = tmp_path / "approval.json"
    approval_path.write_text(json.dumps(packet))
    artifacts = tmp_path / "artifacts"
    _write_complete_artifacts(artifacts, monkeypatch)

    result = write_report(
        artifacts, tmp_path / "out", "candidate", baseline_path, approval_path,
    )

    TestCase().assertEqual(result["gate"]["status"], "FAIL")
    TestCase().assertIn("invalid_security_baseline", result["gate"]["blockers"])
    TestCase().assertEqual(result["finding_count"], 0)
    TestCase().assertTrue((tmp_path / "out" / "summary.json").is_file())


def test_gate_blocks_unknown_severity_and_incomplete_evidence():
    findings = [{"finding_id": "unknown", "severity": "UNKNOWN"}]
    baseline = {"schema_version": 1, "findings": [
        {"finding_id": "unknown", "severity": "UNKNOWN", "disposition": "OPEN"},
    ]}
    result = evaluate_gate(findings, baseline,
                           compare_baseline(findings, baseline), reports_complete=False)

    TestCase().assertEqual(result["status"], "FAIL")
    TestCase().assertIn("unknown_severity", result["blockers"])
    TestCase().assertIn("mandatory_scanner_evidence_incomplete", result["blockers"])
