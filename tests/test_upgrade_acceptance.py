from __future__ import annotations

import hashlib
import json
import subprocess
from pathlib import Path

import pytest

from scripts.upgrade import acceptance_suite


def _candidate():
    return {
        "status": "PASS_INTEGRATED_PIN_ONLY_NOT_DEPLOY_AUTHORIZATION",
        "mays_orders_commit": "a" * 40,
        "profiles": {name: {"status": "PASS"} for name in acceptance_suite.REQUIRED_CANDIDATE_PROFILES},
    }


def _fixture(tmp_path):
    archive = tmp_path / "current.zip"
    archive.write_bytes(b"synthetic sealed snapshot")
    digest = hashlib.sha256(archive.read_bytes()).hexdigest()
    summary = {
        name: {
            "new_count": 0,
            "changed_count": 0,
            "deleted_count": 0,
            "deletion_ledger_backed_count": 0,
            "unresolved_deletion_count": 0,
            "new_keys_sha256": "0" * 64,
            "changed_keys_sha256": "0" * 64,
            "deleted_keys_sha256": "0" * 64,
        }
        for name in acceptance_suite.REQUIRED_DATASETS
    }
    delta = {
        "status": "DELTA_CLASSIFIED_NO_WRITES",
        "current_archive_sha256": digest,
        "writes_performed": False,
        "counts": {"unresolved_deletions": 0},
        "missing_prior_deletion_ledger_entries": 0,
        "dataset_summary": summary,
    }
    receipt = {
        "status": "RECONCILED_STAGING_NO_WRITES",
        "current_archive_sha256": digest,
        "dataset_summary": summary,
        "counts": delta["counts"],
        "identity_mutation": "NONE",
        "target_writes_paused": True,
        "v2_writes_released": False,
        "apply_counts": {"IDENTICAL": 1},
        "expected_target_readback": {
            "item_count": 1, "document_count": 1, "tombstone_absence_count": 0,
        },
        "target_readback": {
            "status": "VERIFIED",
            "consistency": "DYNAMODB_CONSISTENT_READ_AND_S3_GET_OR_HEAD",
            "item_count": 1, "document_count": 1, "tombstone_absence_count": 0,
            "items_sha256": "1" * 64,
            "documents_sha256": "2" * 64,
            "tombstone_absence_sha256": "3" * 64,
        },
    }
    candidate = tmp_path / "candidate.json"
    delta_file = tmp_path / "delta.json"
    receipt_file = tmp_path / "receipt.json"
    sidecar = tmp_path / "current.zip.manifest.json"
    candidate.write_text(json.dumps(_candidate()), encoding="utf-8")
    delta_file.write_text(json.dumps(delta), encoding="utf-8")
    receipt_file.write_text(json.dumps(receipt), encoding="utf-8")
    sidecar.write_text("{}", encoding="utf-8")
    return candidate, delta_file, receipt_file, archive, sidecar, delta, receipt


def test_candidate_gate_requires_all_existing_mays_and_xrepo_profiles():
    verified = acceptance_suite.validate_candidate_evidence(_candidate())
    assert verified["status"] == "PASS"
    missing = _candidate()
    missing["profiles"]["xrepo-e2e"]["status"] = "BLOCKED"
    with pytest.raises(acceptance_suite.AcceptanceBlocked, match="not all PASS"):
        acceptance_suite.validate_candidate_evidence(missing)


def test_data_integrity_binds_partner_cv_documents_orders_and_deletion_decisions(tmp_path, monkeypatch):
    _, _, _, archive, sidecar, delta, receipt = _fixture(tmp_path)
    monkeypatch.setattr(acceptance_suite, "verify_backup", lambda *args: {
        "status": "VERIFIED", "archive_sha256": delta["current_archive_sha256"],
        "files_verified": 23,
    })
    monkeypatch.setenv("MO_ORDERS_SRC", "must-not-cross-process-boundaries")
    result = acceptance_suite.validate_data_integrity(
        delta_plan=delta, reconcile_receipt=receipt, archive=archive, sidecar=sidecar)
    assert result["status"] == "PASS"
    assert result["archive_files_verified"] == 23
    assert result["documents_and_cvs"] == delta["dataset_summary"]["documents"]
    assert result["completed_orders"] == delta["dataset_summary"]["completed_results"]


def test_data_integrity_blocks_unledgered_deletions_and_receipt_drift(tmp_path, monkeypatch):
    _, _, _, archive, sidecar, delta, receipt = _fixture(tmp_path)
    monkeypatch.setattr(acceptance_suite, "verify_backup", lambda *args: {"status": "VERIFIED", "files_verified": 1})
    delta["dataset_summary"]["completed_results"]["deleted_count"] = 1
    delta["dataset_summary"]["completed_results"]["deletion_ledger_backed_count"] = 0
    receipt["dataset_summary"] = delta["dataset_summary"]
    with pytest.raises(acceptance_suite.AcceptanceBlocked, match="unledgered deletion"):
        acceptance_suite.validate_data_integrity(
            delta_plan=delta, reconcile_receipt=receipt, archive=archive, sidecar=sidecar)
    _, _, _, archive, sidecar, delta, receipt = _fixture(tmp_path)
    receipt["identity_mutation"] = "CHANGED"
    with pytest.raises(acceptance_suite.AcceptanceBlocked, match="receipt"):
        acceptance_suite.validate_data_integrity(
            delta_plan=delta, reconcile_receipt=receipt, archive=archive, sidecar=sidecar)


def test_local_acceptance_runs_isolated_groups_and_emits_compact_pass(tmp_path, monkeypatch):
    candidate, delta, receipt, archive, sidecar, _, _ = _fixture(tmp_path)
    candidate.write_text(json.dumps(_candidate()), encoding="utf-8")
    monkeypatch.setattr(acceptance_suite, "verify_backup", lambda *args: {
        "status": "VERIFIED", "archive_sha256": acceptance_suite.sha256_file(archive),
        "files_verified": 23,
    })
    calls = []

    def fake_runner(command, **kwargs):
        calls.append((command, kwargs))
        return subprocess.CompletedProcess(command, 0, stdout="5 passed in 0.20s\n", stderr="")

    output = tmp_path / "local-acceptance.json"
    report = acceptance_suite.run_acceptance(
        candidate_file=candidate, delta_file=delta, reconcile_file=receipt,
        archive=archive, sidecar=sidecar, output=output, runner=fake_runner)
    assert report["status"] == "PASS"
    assert len(calls) == 4
    assert all(call[1]["env"].get("AWS_ACCESS_KEY_ID") is None for call in calls)
    assert all(call[1]["env"].get("MO_ORDERS_SRC") is None for call in calls)
    assert all("scripts.unified_test_process" in call[0] for call in calls)
    persisted = json.loads(output.read_text(encoding="utf-8"))
    assert persisted["evidence_sha256"] == report["evidence_sha256"]


def test_missing_candidate_provenance_emits_blocked_not_pass(tmp_path):
    candidate, delta, receipt, archive, sidecar, _, _ = _fixture(tmp_path)
    candidate.write_text("{}", encoding="utf-8")
    output = tmp_path / "out" / "acceptance.json"
    report = acceptance_suite.run_acceptance(
        candidate_file=candidate, delta_file=delta, reconcile_file=receipt,
        archive=archive, sidecar=sidecar, output=output,
        runner=lambda *args, **kwargs: pytest.fail("must block before running tests"))
    assert report["status"] == "BLOCKED"
    assert "CandidateTests" in report["blocker"]
    assert output.is_file()
