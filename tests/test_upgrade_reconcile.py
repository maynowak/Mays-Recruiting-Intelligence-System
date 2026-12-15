import json
import tempfile
from pathlib import Path

import pytest

from agents.ecosystem.privacy_deletion_ledger import resource_digest
from scripts.upgrade.reconcile import (
    ReconcileError,
    _assert_consent_history_monotonic,
    execute_reconciliation,
    prepare_reconciliation,
)
from scripts.upgrade.restore import MemoryRestoreTarget, execute_import, prepare_import
from tests.test_upgrade_delta import _make_archive, _maintenance_evidence
from tests.test_upgrade_backup import make_snapshot
from scripts.upgrade.backup import create_backup


def _target_config():
    return {
        "project_name": "ris-dev2",
        "environment": "dev",
        "identity_mode": "external",
        "owner_verified_identity_reference": True,
        "restore_owner_approval_id": "SYNTHETIC-RESTORE-APPROVAL",
        "old_operating_window_approval_id": "SYNTHETIC-OLD-WINDOW",
        "old_operating_window_status": "APPROVED",
        "old_operating_window_expires_at": "2099-12-31T23:59:59Z",
        "upgrade_maintenance_mode": True,
        "upgrade_workers_paused": True,
        "final_delta_approval_id": "SYNTHETIC-FINAL-DELTA-APPROVAL",
        "upgrade_runtime_inventory": {
            "api_functions": ["ris-dev2-api"],
            "worker_functions": ["ris-dev2-worker"],
            "event_source_mapping_uuids": ["synthetic-mapping"],
            "queue_urls": ["https://sqs.eu-central-1.amazonaws.com/123456789012/ris-dev2-work"],
            "work_items_table": "ris-dev2-dev-work-items",
        },
        "restore_tables": {
            name: f"ris-dev2-dev-{name.replace('_', '-')}"
            for name in ("partner_applications", "api_profiles", "partner_profiles",
                         "applications", "consents", "completed_results", "deletion_ledger")
        },
        "restore_documents_bucket": "ris-dev2-dev-documents",
    }


def _current_archive(base: Path):
    root = base / "current"
    root.mkdir()
    make_snapshot(root)
    tombstone = {
        "schemaVersion": 1,
        "ledgerId": "ledger-synthetic",
        "operationId": "operation-synthetic",
        "userId": "owner-synthetic",
        "tenantId": "tenant-synthetic",
        "partnerApplicationId": "partner-synthetic",
        "issuer": "issuer-synthetic",
        "scope": "USER",
        "resourceType": "APPLICATION",
        "resourceRefDigest": resource_digest("synthetic-partner"),
        "expectedState": "PRESENT_BEFORE_ERASURE",
        "state": "ABSENT_AFTER_ERASURE",
        "version": 2,
    }
    for dataset, relative, rows in (
        ("partner_applications", "partner_data/partner_applications.jsonl", []),
        ("consents", "consents/consents.jsonl", [{
            "scopeKey": "synthetic-scope", "entityKey": "CONSENT#1",
            "tenantId": "tenant-synthetic", "userId": "owner-synthetic", "status": "REVOKED",
        }]),
        ("deletion_ledger", "deletion_ledger.jsonl", [tombstone]),
    ):
        raw = b"".join((json.dumps(row, sort_keys=True, separators=(",", ":")) + "\n").encode() for row in rows)
        (root / relative).write_bytes(raw)
        snapshot_path = root / "snapshot.json"
        snapshot = json.loads(snapshot_path.read_text(encoding="utf-8"))
        snapshot["datasets"][dataset].update(record_count=len(rows), sha256=__import__("hashlib").sha256(raw).hexdigest())
        snapshot_path.write_text(json.dumps(snapshot), encoding="utf-8")
    archive = base / "current.zip"
    create_backup(root, archive, created_at="2026-12-07T09:00:00Z")
    return archive


def test_final_reconcile_updates_changed_rows_and_applies_ledger_delete():
    with tempfile.TemporaryDirectory() as temporary:
        base = Path(temporary)
        baseline = _make_archive(base, "baseline", "2026-12-07T08:00:00Z")
        current = _current_archive(base)
        evidence = _maintenance_evidence(base / "maintenance.json")
        config = _target_config()
        target = MemoryRestoreTarget(allow_staging_updates=True)
        baseline_sha = __import__("hashlib").sha256(baseline.read_bytes()).hexdigest()
        baseline_plan, baseline_rows, baseline_docs = prepare_import(
            baseline, None, baseline_sha, config)
        execute_import(target, baseline_plan, baseline_rows, baseline_docs)

        current_sha = __import__("hashlib").sha256(current.read_bytes()).hexdigest()
        plan, ledger, rows, details = prepare_reconciliation(
            baseline, current, evidence, current_sha, config)
        assert plan["counts"]["changed"] == 1
        assert plan["counts"]["deletion_ledger_backed"] == 1
        assert plan["tombstoned_target_delete_count"] == 1
        result = execute_reconciliation(target, plan, ledger, rows, details)
        assert result["status"] == "RECONCILED_STAGING_NO_WRITES"
        assert result["identity_mutation"] == "NONE"
        assert result["target_writes_paused"] is True
        assert result["target_readback"]["status"] == "VERIFIED"
        assert result["target_readback"]["item_count"] == plan["expected_target_readback"]["item_count"]
        assert result["target_readback"]["document_count"] == plan["expected_target_readback"]["document_count"]
        assert result["target_readback"]["tombstone_absence_count"] == 1
        assert len(target.items) == 3  # consent + completed result + deletion evidence
        consent = next(item for item in target.items.values() if item.get("scopeKey") == "synthetic-scope")
        assert consent["status"] == "REVOKED"
        assert any(item.get("ledgerId") == "ledger-synthetic" for item in target.items.values())


def test_final_reconcile_fails_without_maintenance_or_on_unledgered_delete():
    with tempfile.TemporaryDirectory() as temporary:
        base = Path(temporary)
        baseline = _make_archive(base, "baseline", "2026-12-07T08:00:00Z")
        evidence = _maintenance_evidence(base / "maintenance.json")
        current = _make_archive(base, "current", "2026-12-07T09:00:00Z")
        config = _target_config()
        config["upgrade_workers_paused"] = False
        with pytest.raises(ReconcileError, match="maintenance"):
            prepare_reconciliation(baseline, current, evidence,
                                   __import__("hashlib").sha256(current.read_bytes()).hexdigest(), config)
        config["upgrade_workers_paused"] = True
        current = _make_archive(base, "deleted", "2026-12-07T09:30:00Z", {
            "partner_applications": [],
        })
        with pytest.raises(ReconcileError, match="unresolved deletions"):
            prepare_reconciliation(baseline, current, evidence,
                                   __import__("hashlib").sha256(current.read_bytes()).hexdigest(), config)


def test_final_reconcile_blocks_when_consistent_target_readback_differs():
    with tempfile.TemporaryDirectory() as temporary:
        base = Path(temporary)
        baseline = _make_archive(base, "baseline", "2026-12-07T08:00:00Z")
        current = _current_archive(base)
        evidence = _maintenance_evidence(base / "maintenance.json")
        config = _target_config()
        current_sha = __import__("hashlib").sha256(current.read_bytes()).hexdigest()
        plan, ledger, rows, details = prepare_reconciliation(
            baseline, current, evidence, current_sha, config)

        class CorruptReadback(MemoryRestoreTarget):
            def verify_item(self, table_name, keys, expected):
                return False

        with pytest.raises(ReconcileError, match="read-back differs"):
            execute_reconciliation(CorruptReadback(allow_staging_updates=True), plan,
                                   ledger, rows, details)


def test_withdrawn_consent_cannot_be_replayed_as_granted():
    key = "consent-key"
    before = {key: ("old", {"status": "WITHDRAWN"})}
    after = {key: ("new", {"status": "GRANTED"})}
    with pytest.raises(ReconcileError, match="reactivate withdrawn consent"):
        _assert_consent_history_monotonic({"consents": before}, {"consents": after})


def test_interrupted_final_reconcile_is_idempotently_resumable():
    with tempfile.TemporaryDirectory() as temporary:
        base = Path(temporary)
        baseline = _make_archive(base, "baseline", "2026-12-07T08:00:00Z")
        current = _current_archive(base)
        evidence = _maintenance_evidence(base / "maintenance.json")
        config = _target_config()
        current_sha = __import__("hashlib").sha256(current.read_bytes()).hexdigest()
        plan, ledger, rows, details = prepare_reconciliation(
            baseline, current, evidence, current_sha, config)

        class InterruptAfterDelete(MemoryRestoreTarget):
            interrupted = False

            def delete_if_owned(self, *args, **kwargs):
                result = super().delete_if_owned(*args, **kwargs)
                if not self.interrupted:
                    self.interrupted = True
                    raise RuntimeError("synthetic interruption")
                return result

        target = InterruptAfterDelete(allow_staging_updates=True)
        with pytest.raises(RuntimeError, match="synthetic interruption"):
            execute_reconciliation(target, plan, ledger, rows, details)
        result = execute_reconciliation(target, plan, ledger, rows, details)
        assert result["status"] == "RECONCILED_STAGING_NO_WRITES"
        assert result["target_readback"]["status"] == "VERIFIED"
