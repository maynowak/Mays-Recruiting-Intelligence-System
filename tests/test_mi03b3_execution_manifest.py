"""M01–M24 contracts for the reporter's shared execution manifest."""

import hashlib
import json
from pathlib import Path

from scripts.security_qa_report import main, write_report
from provenance_test_support import (
    build_synthetic_provenance,
    current_checkout_sha,
    npm_applicability_record,
)


def _artifacts(tmp_path, monkeypatch):
    root = tmp_path / "artifacts"
    root.mkdir()
    (root / "bandit.json").write_text(
        '{"errors":[],"metrics":{},"results":[]}', encoding="utf-8")
    (root / "pip-audit.json").write_text(
        '{"dependencies":[]}', encoding="utf-8")
    (root / "trivy.json").write_text(
        '{"SchemaVersion":2,"Results":[]}', encoding="utf-8")
    (root / "codeql.sarif").write_text(json.dumps({
        "runs": [{
            "tool": {"driver": {"name": "CodeQL", "rules": []}},
            "results": [],
        }],
    }), encoding="utf-8")
    (root / "scanner-status.json").write_text(
        '{"bandit_exit":0,"pip_audit_exit":0}', encoding="utf-8")
    (root / "git-mode-audit.json").write_text(
        '{"passed":true}', encoding="utf-8")
    (root / "npm-applicability.json").write_text(
        json.dumps(npm_applicability_record()), encoding="utf-8")
    for key in ("CODEQL_RESULT", "PYTHON_RESULT", "GITLEAKS_RESULT",
                "TERRAFORM_RESULT"):
        monkeypatch.setenv(key, "success")
    return root


def _baseline(path, findings=None):
    path.write_text(json.dumps({
        "schema_version": 1,
        "baseline_version": "synthetic-b3-contract",
        "findings": findings or [],
    }), encoding="utf-8")
    return path


def _run(tmp_path, artifacts, context=None, *, baseline=False):
    return write_report(
        artifacts,
        tmp_path / "out",
        current_checkout_sha(),
        _baseline(tmp_path / "baseline.json") if baseline else None,
        trusted_context=context,
    )


def _valid_run(tmp_path, artifacts, *, baseline=False):
    context = build_synthetic_provenance(artifacts)
    return _run(tmp_path, artifacts, context, baseline=baseline)


def _manifest(tmp_path):
    return json.loads(
        (tmp_path / "out" / "execution-manifest.json").read_text(
            encoding="utf-8"))


def test_m01_manifest_schema_version_and_required_structure(tmp_path, monkeypatch):
    artifacts = _artifacts(tmp_path, monkeypatch)
    _valid_run(tmp_path, artifacts)

    manifest = _manifest(tmp_path)
    schema = json.loads(
        (Path(__file__).parents[1]
         / "docs/security/mi-03b3/execution-manifest.schema.json")
        .read_text(encoding="utf-8"))

    assert manifest["schema_version"] == 1
    assert manifest["manifest_type"] == "ris.security.execution"
    assert schema["properties"]["schema_version"]["const"] == 1
    assert {
        "execution_identity", "scanner_inventory", "applicability_evaluation",
        "artifact_evidence", "provenance_evidence", "security_evaluation",
        "diagnostics",
    } <= set(manifest) & set(schema["required"])


def test_m02_candidate_identity_matches_reported_candidate(tmp_path, monkeypatch):
    artifacts = _artifacts(tmp_path, monkeypatch)
    result = _valid_run(tmp_path, artifacts)

    manifest = _manifest(tmp_path)

    assert manifest["execution_identity"]["candidate_sha"] == result["candidate_sha"]
    assert manifest["execution_identity"]["checkout_sha"] == result[
        "provenance_validation"]["checkout_sha"]


def test_m03_expected_scanner_inventory_is_complete(tmp_path, monkeypatch):
    artifacts = _artifacts(tmp_path, monkeypatch)
    _valid_run(tmp_path, artifacts)

    manifest = _manifest(tmp_path)

    assert {row["scanner_id"] for row in manifest["scanner_inventory"]} == {
        "codeql", "bandit", "pip-audit", "gitleaks", "trivy",
    }
    assert all(row["required"] for row in manifest["scanner_inventory"])


def test_m04_execution_evidence_and_findings_are_separate(tmp_path, monkeypatch):
    artifacts = _artifacts(tmp_path, monkeypatch)
    (artifacts / "bandit.json").write_text(json.dumps({
        "errors": [], "metrics": {},
        "results": [{
            "issue_severity": "LOW", "test_id": "B101",
            "filename": "sample.py", "line_number": 2,
            "issue_text": "synthetic finding",
        }],
    }), encoding="utf-8")
    (artifacts / "scanner-status.json").write_text(
        '{"bandit_exit":1,"pip_audit_exit":0}', encoding="utf-8")
    result = _valid_run(tmp_path, artifacts)

    bandit = next(
        row for row in _manifest(tmp_path)["scanner_inventory"]
        if row["scanner_id"] == "bandit")

    assert bandit["job_outcome"] == "success"
    assert bandit["scanner_outcome"] == "FINDINGS"
    assert bandit["evidence_status"] == "REPORT_FOUND"
    assert bandit["command_exit_code"] == 1
    assert bandit["finding_count"] == 1
    assert result["reports_complete"] is True


def test_m05_missing_evidence_has_unknown_count_not_clean_zero(
        tmp_path, monkeypatch):
    artifacts = _artifacts(tmp_path, monkeypatch)
    (artifacts / "bandit.json").unlink()
    _valid_run(tmp_path, artifacts)

    bandit = next(
        row for row in _manifest(tmp_path)["scanner_inventory"]
        if row["scanner_id"] == "bandit")

    assert bandit["evidence_status"] == "BLOCKED_MISSING_REPORT"
    assert bandit["finding_count"] is None
    assert bandit["finding_count_basis"] == "UNKNOWN_NOT_ZERO"
    assert _manifest(tmp_path)["security_evaluation"]["reports_complete"] is False


def test_m06_malformed_report_remains_blocking(tmp_path, monkeypatch):
    artifacts = _artifacts(tmp_path, monkeypatch)
    (artifacts / "gitleaks.json").write_text(
        '{"synthetic":"malformed",', encoding="utf-8")
    result = _valid_run(tmp_path, artifacts, baseline=True)

    manifest = _manifest(tmp_path)
    gitleaks = next(
        row for row in manifest["scanner_inventory"]
        if row["scanner_id"] == "gitleaks")

    assert gitleaks["evidence_status"] == "REPORT_INVALID"
    assert result["reports_complete"] is False
    assert result["gate"]["status"] == "FAIL"


def test_m07_missing_provenance_is_blocking(tmp_path, monkeypatch):
    artifacts = _artifacts(tmp_path, monkeypatch)
    result = _run(tmp_path, artifacts)

    manifest = _manifest(tmp_path)

    assert result["reports_complete"] is False
    assert manifest["execution_identity"]["trust_status"] == "UNVERIFIED"
    assert "MANDATORY_PROVENANCE_INVALID" in {
        row["reason_code"] for row in manifest["diagnostics"]
    }


def test_m08_authorized_not_applicable_rule_has_support_and_provenance(
        tmp_path, monkeypatch):
    artifacts = _artifacts(tmp_path, monkeypatch)
    result = _valid_run(tmp_path, artifacts)

    applicability = _manifest(tmp_path)["applicability_evaluation"]

    assert applicability["valid"] is True
    assert applicability["status"] == "NOT_APPLICABLE"
    assert applicability["rule_id"] == "npm-manifest-inventory-empty-v1"
    assert applicability["reason_code"] == "NO_SUPPORTED_NPM_MANIFESTS"
    assert applicability["manifest_count"] == 0
    assert result["reports_complete"] is True


def test_m08b_applicable_inventory_without_npm_audit_blocks_completeness(
        tmp_path, monkeypatch):
    artifacts = _artifacts(tmp_path, monkeypatch)
    record_path = artifacts / "npm-applicability.json"
    record_path.write_text(
        json.dumps(npm_applicability_record(["package.json"])),
        encoding="utf-8")
    result = _valid_run(tmp_path, artifacts, baseline=True)

    applicability = _manifest(tmp_path)["applicability_evaluation"]

    assert applicability["valid"] is True
    assert applicability["status"] == "APPLICABLE"
    assert applicability["scanner_execution"] == "NOT_RUN"
    assert applicability["completeness_satisfied"] is False
    assert applicability["completeness_blockers"] == [
        "npm_audit_not_run_for_applicable_inventory",
    ]
    assert result["reports_complete"] is False
    assert result["gate"]["status"] == "FAIL"


def test_m09_not_applicable_without_rationale_blocks(tmp_path, monkeypatch):
    artifacts = _artifacts(tmp_path, monkeypatch)
    record_path = artifacts / "npm-applicability.json"
    record = json.loads(record_path.read_text(encoding="utf-8"))
    record["applicability"].pop("rationale")
    record_path.write_text(json.dumps(record), encoding="utf-8")
    result = _valid_run(tmp_path, artifacts)

    assert result["reports_complete"] is False
    assert "applicability_rationale_invalid" in (
        result["npm_applicability_evaluation"]["errors"])


def test_m10_empty_or_malformed_rationale_blocks(tmp_path, monkeypatch):
    artifacts = _artifacts(tmp_path, monkeypatch)
    record_path = artifacts / "npm-applicability.json"
    record = json.loads(record_path.read_text(encoding="utf-8"))
    record["applicability"]["rationale"] = " "
    record_path.write_text(json.dumps(record), encoding="utf-8")
    result = _valid_run(tmp_path, artifacts)

    assert result["reports_complete"] is False
    assert "applicability_rationale_invalid" in (
        result["npm_applicability_evaluation"]["errors"])


def test_m11_unknown_applicability_rule_blocks(tmp_path, monkeypatch):
    artifacts = _artifacts(tmp_path, monkeypatch)
    record_path = artifacts / "npm-applicability.json"
    record = json.loads(record_path.read_text(encoding="utf-8"))
    record["applicability"]["rule_id"] = "invented-exception"
    record_path.write_text(json.dumps(record), encoding="utf-8")
    result = _valid_run(tmp_path, artifacts)

    assert result["reports_complete"] is False
    assert "applicability_rule_unknown" in (
        result["npm_applicability_evaluation"]["errors"])


def test_m12_applicability_rule_cannot_contradict_inventory(
        tmp_path, monkeypatch):
    artifacts = _artifacts(tmp_path, monkeypatch)
    record_path = artifacts / "npm-applicability.json"
    record = npm_applicability_record(["package.json"])
    record["applicability"] = {
        "status": "NOT_APPLICABLE",
        "rule_id": "npm-manifest-inventory-empty-v1",
        "reason_code": "NO_SUPPORTED_NPM_MANIFESTS",
        "rationale": "No supported npm manifest files were inventoried.",
        "evidence": {
            "manifest_count": 1, "manifest_paths": ["package.json"],
        },
    }
    record_path.write_text(json.dumps(record), encoding="utf-8")
    result = _valid_run(tmp_path, artifacts)

    errors = result["npm_applicability_evaluation"]["errors"]
    assert result["reports_complete"] is False
    assert "not_applicable_conflicts_with_manifest_inventory" in errors


def test_m13_failed_python_job_cannot_be_neutralized_by_not_applicable(
        tmp_path, monkeypatch):
    artifacts = _artifacts(tmp_path, monkeypatch)
    monkeypatch.setenv("PYTHON_RESULT", "failure")
    result = _valid_run(tmp_path, artifacts, baseline=True)

    assert result["npm_applicability_evaluation"]["valid"] is False
    assert "applicability_producer_job_not_successful" in (
        result["npm_applicability_evaluation"]["errors"])
    assert result["reports_complete"] is False
    assert result["gate"]["status"] == "FAIL"


def test_m14_codeql_job_evidence_is_not_a_separate_check_run(
        tmp_path, monkeypatch):
    artifacts = _artifacts(tmp_path, monkeypatch)
    (artifacts / "codeql.sarif").write_text(json.dumps({
        "runs": [{
            "tool": {"driver": {"name": "CodeQL", "rules": []}},
            "results": [],
        }],
    }), encoding="utf-8")
    monkeypatch.setenv("CODEQL_RESULT", "failure")
    result = _valid_run(tmp_path, artifacts, baseline=True)

    manifest = _manifest(tmp_path)
    codeql = next(
        row for row in manifest["scanner_inventory"]
        if row["scanner_id"] == "codeql")

    assert codeql["job_outcome"] == "failure"
    assert codeql["evidence_status"] == "REPORT_FOUND"
    assert codeql["scanner_outcome"] == "EXECUTION_ERROR"
    assert "CODEQL_CHECK_RESULT" not in json.dumps(manifest)
    assert result["gate"]["status"] == "FAIL"


def test_m15_gitleaks_success_no_sarif_exception_stays_bounded(
        tmp_path, monkeypatch):
    artifacts = _artifacts(tmp_path, monkeypatch)
    context = build_synthetic_provenance(artifacts)
    result = _run(tmp_path, artifacts, context)

    gitleaks = next(
        row for row in _manifest(tmp_path)["scanner_inventory"]
        if row["scanner_id"] == "gitleaks")

    assert gitleaks["scanner_outcome"] == "CLEAN_NO_REPORT"
    assert gitleaks["finding_count"] == 0
    assert gitleaks["finding_count_basis"] == "R03_SUCCESS_NO_REPORT_EXCEPTION"
    assert result["reports_complete"] is True


def test_m16_json_and_markdown_are_rendered_from_same_evaluation(
        tmp_path, monkeypatch):
    artifacts = _artifacts(tmp_path, monkeypatch)
    _valid_run(tmp_path, artifacts, baseline=True)

    summary = json.loads((tmp_path / "out" / "summary.json").read_text(
        encoding="utf-8"))
    manifest = json.loads((tmp_path / "out" / "execution-manifest.json").read_text(
        encoding="utf-8"))
    markdown = (tmp_path / "out" / "summary.md").read_text(encoding="utf-8")

    assert summary["execution_manifest"] == manifest
    assert manifest["security_evaluation"]["aggregate_gate_state"] == (
        summary["gate"]["status"])
    assert f"Aggregate gate: **{summary['gate']['status']}**" in markdown
    assert manifest["applicability_evaluation"]["reason_code"] in markdown


def test_m17_manifest_serialization_is_deterministic(tmp_path, monkeypatch):
    artifacts = _artifacts(tmp_path, monkeypatch)
    context = build_synthetic_provenance(artifacts)
    first = write_report(
        artifacts, tmp_path / "out-one", current_checkout_sha(),
        trusted_context=context)
    first_bytes = (tmp_path / "out-one" / "execution-manifest.json").read_bytes()
    second = write_report(
        artifacts, tmp_path / "out-two", current_checkout_sha(),
        trusted_context=context)
    second_bytes = (tmp_path / "out-two" / "execution-manifest.json").read_bytes()

    assert first["execution_manifest"] == second["execution_manifest"]
    assert first_bytes == second_bytes


def test_m18_manifest_and_summary_do_not_echo_secret_rationale(
        tmp_path, monkeypatch):
    artifacts = _artifacts(tmp_path, monkeypatch)
    secret = "SYNTHETIC-MANIFEST-SECRET"
    token = "ghp_1234567890abcdefghijklmnopqrstuv"
    record_path = artifacts / "npm-applicability.json"
    record = json.loads(record_path.read_text(encoding="utf-8"))
    record["applicability"]["rationale"] = secret
    record_path.write_text(json.dumps(record), encoding="utf-8")
    (artifacts / "bandit.json").write_text(json.dumps({
        "errors": [], "metrics": {},
        "results": [{
            "issue_severity": "HIGH", "test_id": "B999",
            "filename": "sample.py", "line_number": 4,
            "issue_text": "credential " + token,
        }],
    }), encoding="utf-8")
    (artifacts / "scanner-status.json").write_text(
        '{"bandit_exit":1,"pip_audit_exit":0}', encoding="utf-8")
    context = build_synthetic_provenance(artifacts)
    bandit_record = next(
        row for row in context["artifacts"] if row["path"] == "bandit.json")
    bandit_record["tool_ref"] = token
    sidecar_path = artifacts / "provenance.json"
    sidecar = json.loads(sidecar_path.read_text(encoding="utf-8"))
    sidecar_bandit = next(
        row for row in sidecar["artifacts"] if row["path"] == "bandit.json")
    sidecar_bandit["tool_ref"] = token
    sidecar_path.write_text(json.dumps(sidecar), encoding="utf-8")
    _run(tmp_path, artifacts, context)

    manifest_bytes = (tmp_path / "out" / "execution-manifest.json").read_text(
        encoding="utf-8")
    summary_bytes = (tmp_path / "out" / "summary.json").read_text(
        encoding="utf-8")
    markdown = (tmp_path / "out" / "summary.md").read_text(encoding="utf-8")

    assert secret not in manifest_bytes
    assert secret not in summary_bytes
    assert secret not in markdown
    assert token not in manifest_bytes
    assert token not in summary_bytes
    assert token not in markdown
    assert hashlib.sha256(record_path.read_bytes()).hexdigest() in manifest_bytes


def test_m19_unavailable_values_remain_explicitly_unknown(
        tmp_path, monkeypatch):
    artifacts = _artifacts(tmp_path, monkeypatch)
    _run(tmp_path, artifacts)

    manifest = _manifest(tmp_path)
    identity = manifest["execution_identity"]
    assert identity["workflow_identity"] is None
    assert identity["workflow_run_id"] is None
    assert identity["run_attempt"] is None
    assert identity["trust_status"] == "UNVERIFIED"
    assert manifest["provenance_evidence"]["authenticated"] is False


def test_m20_synthetic_evidence_never_claims_hosted_authentication(
        tmp_path, monkeypatch):
    import sys

    artifacts = _artifacts(tmp_path, monkeypatch)
    context = build_synthetic_provenance(artifacts)
    context_path = tmp_path / "synthetic-context.json"
    context_path.write_text(json.dumps(context), encoding="utf-8")
    monkeypatch.setattr(sys, "argv", [
        "security_qa_report",
        "--artifacts", str(artifacts),
        "--output", str(tmp_path / "cli-out"),
        "--trusted-provenance-context", str(context_path),
    ])

    assert main() == 1
    cli_summary = json.loads(
        (tmp_path / "cli-out" / "summary.json").read_text(encoding="utf-8"))
    identity = cli_summary["execution_manifest"]["execution_identity"]

    assert identity["trust_status"] == "UNVERIFIED"
    assert identity["provenance_validation_status"] == "BLOCKED"


def test_m21_manifest_cannot_turn_existing_evidence_fail_into_pass(
        tmp_path, monkeypatch):
    artifacts = _artifacts(tmp_path, monkeypatch)
    (artifacts / "bandit.json").unlink()
    result = _valid_run(tmp_path, artifacts, baseline=True)

    assert result["existing_reports_complete"] is False
    assert result["reports_complete"] is False
    assert result["gate"]["status"] == "FAIL"
    assert _manifest(tmp_path)["security_evaluation"][
        "existing_reports_complete"] is False


def test_m22_baseline_and_disposition_semantics_remain_unchanged(
        tmp_path, monkeypatch):
    artifacts = _artifacts(tmp_path, monkeypatch)
    (artifacts / "bandit.json").write_text(json.dumps({
        "errors": [], "metrics": {},
        "results": [{
            "issue_severity": "LOW", "test_id": "B101",
            "filename": "sample.py", "line_number": 1,
            "issue_text": "synthetic finding",
        }],
    }), encoding="utf-8")
    (artifacts / "scanner-status.json").write_text(
        '{"bandit_exit":1,"pip_audit_exit":0}', encoding="utf-8")
    context = build_synthetic_provenance(artifacts)
    result = write_report(
        artifacts, tmp_path / "out", current_checkout_sha(),
        _baseline(tmp_path / "baseline.json"), trusted_context=context)

    assert result["gate"]["status"] == "FAIL"
    assert "unapproved_findings" in result["gate"]["blockers"]
    assert _manifest(tmp_path)["security_evaluation"][
        "baseline_disposition_state"] == result["baseline_comparison"]["status"]


def test_m23_legacy_summary_fields_and_failure_diagnostics_remain(
        tmp_path, monkeypatch):
    artifacts = _artifacts(tmp_path, monkeypatch)
    (artifacts / "trivy.json").write_text("{ malformed", encoding="utf-8")
    result = _valid_run(tmp_path, artifacts, baseline=True)

    assert {
        "candidate_sha", "scan_coverage", "scanner_outcomes",
        "finding_count", "reports_complete", "gate",
    } <= set(result)
    assert (tmp_path / "out" / "summary.md").is_file()
    assert (tmp_path / "out" / "execution-manifest.json").is_file()
    assert result["gate"]["status"] == "FAIL"
    assert "mandatory_scanner_evidence_incomplete" in result["gate"]["blockers"]


def test_m24_missing_applicability_information_blocks_and_is_reported(
        tmp_path, monkeypatch):
    artifacts = _artifacts(tmp_path, monkeypatch)
    (artifacts / "npm-applicability.json").unlink()
    context = build_synthetic_provenance(artifacts)
    result = _run(tmp_path, artifacts, context)

    manifest = _manifest(tmp_path)

    assert result["reports_complete"] is False
    assert result["npm_applicability"] == "BLOCKED_MISSING_REPORT"
    assert manifest["applicability_evaluation"]["status"] == "UNKNOWN"
    assert manifest["applicability_evaluation"]["manifest_count"] is None
    assert any(
        row["reason_code"] == "APPLICABILITY_RECORD_MISSING"
        for row in manifest["diagnostics"]
    )
