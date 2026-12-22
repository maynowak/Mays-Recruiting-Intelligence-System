"""Synthetic contract tests for the existing reporter provenance call path."""

import json

from scripts.security_qa_report import write_report
from provenance_test_support import (
    build_synthetic_provenance, current_checkout_sha,
    npm_applicability_record,
)


def _complete_artifacts(tmp_path, monkeypatch, *, gitleaks_payload=None):
    artifacts = tmp_path / "artifacts"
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
    if gitleaks_payload is not None:
        (artifacts / "gitleaks.json").write_text(
            gitleaks_payload, encoding="utf-8")
    for key in ("CODEQL_RESULT", "PYTHON_RESULT", "GITLEAKS_RESULT",
                "TERRAFORM_RESULT"):
        monkeypatch.setenv(key, "success")
    return artifacts


def _baseline(path):
    path.write_text(json.dumps({
        "schema_version": 1,
        "baseline_version": "synthetic-provenance-test-only",
        "findings": [],
    }), encoding="utf-8")
    return path


def _report(tmp_path, artifacts, context):
    return write_report(
        artifacts, tmp_path / "out", current_checkout_sha(),
        _baseline(tmp_path / "baseline.json"),
        trusted_context=context,
    )


def test_p01_exact_candidate_with_valid_synthetic_provenance(tmp_path, monkeypatch):
    artifacts = _complete_artifacts(tmp_path, monkeypatch)
    context = build_synthetic_provenance(artifacts)

    result = _report(tmp_path, artifacts, context)

    assert result["provenance_validation"]["valid"] is True
    assert result["provenance_validation"]["status"] == "VALIDATED_SYNTHETIC_CONTEXT"
    assert result["provenance_validation"]["independently_authenticated"] is False
    assert result["reports_complete"] is True
    assert result["gate"]["status"] == "PASS"


def test_p02_candidate_sha_mismatch_blocks_gate(tmp_path, monkeypatch):
    artifacts = _complete_artifacts(tmp_path, monkeypatch)
    context = build_synthetic_provenance(artifacts)
    result = write_report(
        artifacts, tmp_path / "out", "0" * 40,
        _baseline(tmp_path / "baseline.json"), trusted_context=context,
    )
    assert result["reports_complete"] is False
    assert result["gate"]["status"] == "FAIL"
    assert "candidate_or_checkout_sha_mismatch" in result["provenance_validation"]["errors"]


def test_p03_checkout_sha_mismatch_blocks_gate(tmp_path, monkeypatch):
    artifacts = _complete_artifacts(tmp_path, monkeypatch)
    context = build_synthetic_provenance(artifacts)
    context["checkout_sha"] = "0" * 40

    result = _report(tmp_path, artifacts, context)

    assert result["gate"]["status"] == "FAIL"
    assert "checkout_sha_mismatch" in result["provenance_validation"]["errors"]


def test_p04_foreign_workflow_run_is_rejected(tmp_path, monkeypatch):
    artifacts = _complete_artifacts(tmp_path, monkeypatch)
    context = build_synthetic_provenance(artifacts)
    context["workflow_run_id"] = "foreign-run"

    result = _report(tmp_path, artifacts, context)

    assert result["gate"]["status"] == "FAIL"
    assert "manifest_context_mismatch:workflow_run_id" in result["provenance_validation"]["errors"]


def test_p05_wrong_run_attempt_is_rejected(tmp_path, monkeypatch):
    artifacts = _complete_artifacts(tmp_path, monkeypatch)
    context = build_synthetic_provenance(artifacts)
    context["run_attempt"] = 2

    result = _report(tmp_path, artifacts, context)

    assert result["gate"]["status"] == "FAIL"
    assert "manifest_context_mismatch:run_attempt" in result["provenance_validation"]["errors"]


def test_p06_wrong_producer_job_identity_is_rejected(tmp_path, monkeypatch):
    artifacts = _complete_artifacts(tmp_path, monkeypatch)
    context = build_synthetic_provenance(artifacts)
    context["producer_jobs"]["codeql"]["job_id"] = "other-codeql-job"

    result = _report(tmp_path, artifacts, context)

    assert result["gate"]["status"] == "FAIL"
    assert "artifact_producer_job_mismatch" in result["provenance_validation"]["errors"]


def test_p07_report_file_digest_mismatch_is_rejected(tmp_path, monkeypatch):
    artifacts = _complete_artifacts(tmp_path, monkeypatch)
    context = build_synthetic_provenance(artifacts)
    (artifacts / "bandit.json").write_text(
        '{"errors":[],"metrics":{},"results":[{"changed":true}]}',
        encoding="utf-8")

    result = _report(tmp_path, artifacts, context)

    assert result["gate"]["status"] == "FAIL"
    assert "artifact_digest_mismatch" in result["provenance_validation"]["errors"]


def test_p08_missing_provenance_is_blocking(tmp_path, monkeypatch):
    artifacts = _complete_artifacts(tmp_path, monkeypatch)
    build_synthetic_provenance(artifacts)

    result = write_report(
        artifacts, tmp_path / "out", current_checkout_sha(),
        _baseline(tmp_path / "baseline.json"),
    )

    assert result["reports_complete"] is False
    assert result["gate"]["status"] == "FAIL"
    assert "mandatory_provenance_invalid" in result["gate"]["blockers"]


def test_p09_missing_mandatory_artifact_is_blocking(tmp_path, monkeypatch):
    artifacts = _complete_artifacts(tmp_path, monkeypatch)
    context = build_synthetic_provenance(artifacts)
    (artifacts / "bandit.json").unlink()

    result = _report(tmp_path, artifacts, context)

    assert result["reports_complete"] is False
    assert result["gate"]["status"] == "FAIL"
    assert "mandatory_artifact_missing" in result["provenance_validation"]["errors"]


def test_p10_duplicate_artifact_identity_is_rejected(tmp_path, monkeypatch):
    artifacts = _complete_artifacts(tmp_path, monkeypatch)

    def duplicate(manifest):
        manifest["artifacts"].append(dict(manifest["artifacts"][0]))

    context = build_synthetic_provenance(artifacts, manifest_mutator=duplicate)
    result = _report(tmp_path, artifacts, context)

    assert result["gate"]["status"] == "FAIL"
    assert "manifest_duplicate_artifact_identity" in result["provenance_validation"]["errors"]


def test_p11_malformed_provenance_metadata_is_blocking(tmp_path, monkeypatch):
    artifacts = _complete_artifacts(tmp_path, monkeypatch)
    context = build_synthetic_provenance(artifacts)
    (artifacts / "provenance.json").write_text("{ malformed", encoding="utf-8")

    result = _report(tmp_path, artifacts, context)

    assert result["gate"]["status"] == "FAIL"
    assert "provenance_manifest_missing_or_invalid" in result["provenance_validation"]["errors"]


def test_p12_codeql_sarif_and_job_result_must_share_context(tmp_path, monkeypatch):
    artifacts = _complete_artifacts(tmp_path, monkeypatch)
    context = build_synthetic_provenance(artifacts)
    monkeypatch.setenv("CODEQL_RESULT", "failure")

    result = _report(tmp_path, artifacts, context)

    assert result["gate"]["status"] == "FAIL"
    assert "producer_result_mismatch:codeql" in result["provenance_validation"]["errors"]


def test_p13_separate_codeql_check_is_not_a_scanner_producer(tmp_path, monkeypatch):
    artifacts = _complete_artifacts(tmp_path, monkeypatch)
    context = build_synthetic_provenance(artifacts)
    context["producer_jobs"]["github-codeql-check"] = {
        "job_id": "separate-check", "result": "success",
    }

    result = _report(tmp_path, artifacts, context)

    assert result["gate"]["status"] == "FAIL"
    assert "producer_job_set_invalid" in result["provenance_validation"]["errors"]


def test_p14_clean_gitleaks_no_sarif_requires_exact_producer_context(
        tmp_path, monkeypatch):
    artifacts = _complete_artifacts(tmp_path, monkeypatch)
    context = build_synthetic_provenance(artifacts)

    result = _report(tmp_path, artifacts, context)

    assert result["provenance_validation"]["valid"] is True
    assert result["scan_coverage"]["gitleaks"] == "success:CLEAN_NO_SARIF_EMITTED"
    assert result["reports_complete"] is True
    assert result["gate"]["status"] == "PASS"


def test_p15_malformed_gitleaks_evidence_stays_blocking(tmp_path, monkeypatch):
    artifacts = _complete_artifacts(
        tmp_path, monkeypatch, gitleaks_payload='{"Secret":"SYNTHETIC-SECRET", broken}')
    context = build_synthetic_provenance(artifacts)

    result = _report(tmp_path, artifacts, context)

    assert result["provenance_validation"]["valid"] is True
    assert result["scanner_outcomes"]["gitleaks"] == "EVIDENCE_ERROR"
    assert result["reports_complete"] is False
    assert result["gate"]["status"] == "FAIL"


def test_p16_gitleaks_from_another_run_is_rejected(tmp_path, monkeypatch):
    artifacts = _complete_artifacts(tmp_path, monkeypatch)
    context = build_synthetic_provenance(artifacts)
    sentinel = next(row for row in context["artifacts"] if row["path"] is None)
    sentinel["workflow_run_id"] = "different-run"
    manifest_path = artifacts / "provenance.json"
    manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
    manifest_sentinel = next(row for row in manifest["artifacts"] if row["path"] is None)
    manifest_sentinel["workflow_run_id"] = "different-run"
    manifest_path.write_text(json.dumps(manifest), encoding="utf-8")

    result = _report(tmp_path, artifacts, context)

    assert result["gate"]["status"] == "FAIL"
    assert "artifact_run_binding_mismatch:workflow_run_id" in result["provenance_validation"]["errors"]


def test_p17_provenance_errors_do_not_echo_secret_metadata(tmp_path, monkeypatch):
    artifacts = _complete_artifacts(tmp_path, monkeypatch)
    context = build_synthetic_provenance(artifacts)
    secret = "SYNTHETIC-PROVENANCE-SECRET"
    manifest_path = artifacts / "provenance.json"
    manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
    manifest["workflow_identity"] = secret
    manifest_path.write_text(json.dumps(manifest), encoding="utf-8")

    result = _report(tmp_path, artifacts, context)

    summary = json.dumps(result)
    assert secret not in summary
    assert result["gate"]["status"] == "FAIL"


def test_p18_legacy_artifacts_are_not_verified_candidate_evidence(
        tmp_path, monkeypatch):
    artifacts = _complete_artifacts(tmp_path, monkeypatch)
    # Legacy report files without a separately supplied expected context are
    # retained for parsing but never promoted to verified provenance.
    build_synthetic_provenance(artifacts)

    result = write_report(
        artifacts, tmp_path / "out", current_checkout_sha(),
        _baseline(tmp_path / "baseline.json"),
    )

    assert result["provenance_validation"]["valid"] is False
    assert result["provenance_validation"]["status"] == "BLOCKED"
    assert result["reports_complete"] is False
    assert result["gate"]["status"] == "FAIL"
