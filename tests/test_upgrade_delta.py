"""Synthetic, offline OLD snapshot delta classification tests."""

import hashlib
import json
import tempfile
from pathlib import Path
from datetime import datetime, timezone

import pytest

from agents.ecosystem.privacy_deletion_ledger import resource_digest
from scripts.upgrade.backup import create_backup
from scripts.upgrade.delta import DeltaError, build_delta
from scripts.upgrade.maintenance_evidence import build_evidence
from tests.test_upgrade_backup import make_snapshot


DATASET_PATHS = {
    "partner_applications": "partner_data/partner_applications.jsonl",
    "api_profiles": "partner_data/api_profiles.jsonl",
    "partner_profiles": "partner_data/partner_profiles.jsonl",
    "applications": "partner_data/applications.jsonl",
    "consents": "consents/consents.jsonl",
    "work_items": "results/work_items.jsonl",
    "deletion_ledger": "deletion_ledger.jsonl",
}


def _update_export(root: Path, dataset: str, rows: list[dict]):
    relative = DATASET_PATHS[dataset]
    raw = b"".join((json.dumps(row, sort_keys=True, separators=(",", ":")) + "\n").encode() for row in rows)
    (root / relative).write_bytes(raw)
    snapshot_path = root / "snapshot.json"
    snapshot = json.loads(snapshot_path.read_text(encoding="utf-8"))
    snapshot["datasets"][dataset].update(record_count=len(rows), sha256=hashlib.sha256(raw).hexdigest())
    snapshot_path.write_text(json.dumps(snapshot), encoding="utf-8")


def _make_archive(base: Path, name: str, created_at: str, changes=None) -> Path:
    root = base / name
    root.mkdir()
    make_snapshot(root)
    if changes:
        for dataset, rows in changes.items():
            _update_export(root, dataset, rows)
    archive = base / f"{name}.zip"
    create_backup(root, archive, created_at=created_at)
    return archive


def _maintenance_evidence(path: Path):
    function = {
        "function_name": "synthetic-function",
        "environment": {"Variables": {
            "RIS_UPGRADE_MAINTENANCE_MODE": "true",
            "RIS_UPGRADE_WORKERS_PAUSED": "true",
        }},
        "last_modified": "2026-12-07T08:00:00+00:00",
        "timeout": 900,
    }
    evidence = build_evidence(
        upgrade_id="ris-dev-old-to-ris-dev2",
        approval_id="SYNTHETIC-OLD-MAINTENANCE-APPROVAL",
        api_functions=[function], worker_functions=[function],
        mays_orders_writer_functions=[{
            "function_name": "mays-orders-writer",
            "reserved_concurrent_executions": 0,
            "fence_applied_at": "2026-12-07T08:00:00+00:00",
            "timeout": 900,
        }],
        mays_orders_worker_functions=[{
            "function_name": "mays-orders-worker",
            "reserved_concurrent_executions": 0,
            "fence_applied_at": "2026-12-07T08:00:00+00:00",
            "timeout": 900,
        }],
        mappings=[{"state": "Disabled", "enabled": False}],
        queues=[{"visible": 0, "in_flight": 0}], active_work_items=0,
        mays_orders_mappings=[{"state": "Disabled", "enabled": False}],
        mays_orders_queues=[{"visible": 0, "in_flight": 0}],
        inventory_sha256="b" * 64,
        observed_at=datetime(2026, 12, 7, 8, 30, tzinfo=timezone.utc),
    )
    path.write_text(json.dumps(evidence), encoding="utf-8")
    return path


def test_classifies_new_changed_and_ledger_backed_deleted_without_data_values():
    with tempfile.TemporaryDirectory() as temporary:
        base = Path(temporary)
        old = _make_archive(base, "old", "2026-12-07T08:00:00Z")
        tombstone = {
            "schemaVersion": 1,
            "ledgerId": "ledger-new",
            "operationId": "operation-synthetic",
            "userId": "owner-synthetic", "tenantId": "tenant-synthetic",
            "partnerApplicationId": "partner-synthetic", "issuer": "issuer-synthetic",
            "scope": "USER", "expectedState": "PRESENT_BEFORE_ERASURE",
            "version": 2,
            "resourceType": "APPLICATION",
            "resourceRefDigest": resource_digest("synthetic-partner"),
            "state": "ABSENT_AFTER_ERASURE",
        }
        current = _make_archive(base, "current", "2026-12-07T09:00:00Z", {
            "partner_applications": [
                {"applicationId": "partner-new", "tenantId": "tenant-synthetic", "ownerUserId": "owner-synthetic", "status": "ACTIVE"},
            ],
            "consents": [{"scopeKey": "synthetic-scope", "entityKey": "CONSENT#1", "tenantId": "tenant-synthetic", "userId": "owner-synthetic", "status": "REVOKED"}],
            "deletion_ledger": [tombstone],
        })
        evidence = _maintenance_evidence(base / "maintenance.json")
        plan = build_delta(old, current, evidence)
        assert plan["status"] == "DELTA_CLASSIFIED_NO_WRITES"
        assert plan["counts"] == {
            "new": 2, "changed": 1, "deleted": 1,
            "deletion_ledger_backed": 1, "unresolved_deletions": 0,
        }
        summary = plan["dataset_summary"]["partner_applications"]
        assert summary["new_count"] == 1
        assert summary["deleted_count"] == 1
        assert summary["deletion_ledger_backed_count"] == 1
        assert plan["dataset_summary"]["consents"]["changed_count"] == 1
        assert "synthetic-partner" not in json.dumps(plan)
        assert plan["writes_performed"] is False
        assert plan["old_write_fence"] == "TECHNICALLY_VERIFIED_FROM_MAINTENANCE_EVIDENCE"
        assert plan["route_switch"] == "MANUAL_PARTNER_RIS_API_BASE_URL"
        assert plan["post_v2_write_rollback"] == "NOT_PROVEN"
        assert plan["post_v2_write_rollback"] == "NOT_PROVEN"
        assert plan["old_maintenance_evidence_sha256"]


def test_unledgered_deletion_blocks_delta_approval():
    with tempfile.TemporaryDirectory() as temporary:
        base = Path(temporary)
        old = _make_archive(base, "old", "2026-12-07T08:00:00Z")
        current = _make_archive(base, "current", "2026-12-07T09:00:00Z", {
            "partner_applications": [],
        })
        evidence = _maintenance_evidence(base / "maintenance.json")
        plan = build_delta(old, current, evidence)
        assert plan["status"] == "BLOCKED_UNRESOLVED_DELETIONS"
        assert plan["counts"]["deleted"] == 1
        assert plan["counts"]["unresolved_deletions"] == 1


@pytest.mark.parametrize("state,version,error", [
    ("PRESENT_BEFORE_ERASURE", 1, "incomplete erasure"),
    ("ABSENT_AFTER_ERASURE", 1, "stale or unknown"),
])
def test_delta_stops_on_incomplete_or_stale_ledger_evidence(state, version, error):
    with tempfile.TemporaryDirectory() as temporary:
        base = Path(temporary)
        evidence = _maintenance_evidence(base / "maintenance.json")
        ledger_entry = {
            "schemaVersion": 1, "ledgerId": "ledger-stale",
            "operationId": "operation-synthetic", "userId": "owner-synthetic",
            "tenantId": "tenant-synthetic", "partnerApplicationId": "partner-synthetic",
            "issuer": "issuer-synthetic", "scope": "USER",
            "expectedState": "PRESENT_BEFORE_ERASURE", "version": version,
            "resourceType": "PROFILE_RESOURCE",
            "resourceRefDigest": resource_digest("profile-stale"), "state": state,
        }
        old = _make_archive(base, "old", "2026-12-07T08:00:00Z", {
            "deletion_ledger": [ledger_entry],
        })
        current = _make_archive(base, "current", "2026-12-07T09:00:00Z", {
            "deletion_ledger": [ledger_entry],
        })
        with pytest.raises(DeltaError, match=error):
            build_delta(old, current, evidence)


def test_rejects_nonchronological_or_different_source_archives():
    with tempfile.TemporaryDirectory() as temporary:
        base = Path(temporary)
        old = _make_archive(base, "old", "2026-12-07T09:00:00Z")
        current = _make_archive(base, "current", "2026-12-07T08:00:00Z")
        evidence = _maintenance_evidence(base / "maintenance.json")
        with pytest.raises(DeltaError, match="strictly newer"):
            build_delta(old, current, evidence)


def test_rejects_duplicate_archive_record_keys():
    with tempfile.TemporaryDirectory() as temporary:
        base = Path(temporary)
        old = _make_archive(base, "old", "2026-12-07T08:00:00Z")
        current = _make_archive(base, "current", "2026-12-07T09:00:00Z", {
            "partner_applications": [
                {"applicationId": "duplicate", "tenantId": "tenant-synthetic", "ownerUserId": "owner-synthetic", "status": "A"},
                {"applicationId": "duplicate", "tenantId": "tenant-synthetic", "ownerUserId": "owner-synthetic", "status": "B"},
            ],
        })
        evidence = _maintenance_evidence(base / "maintenance.json")
        with pytest.raises(DeltaError, match="conflicting duplicate keys"):
            build_delta(old, current, evidence)


def test_maintenance_evidence_must_be_verified_and_precede_final_snapshot():
    with tempfile.TemporaryDirectory() as temporary:
        base = Path(temporary)
        old = _make_archive(base, "old", "2026-12-07T08:00:00Z")
        current = _make_archive(base, "current", "2026-12-07T09:00:00Z")
        evidence = json.loads(_maintenance_evidence(base / "maintenance.json").read_text())
        evidence["queues_drained_verified"] = False
        (base / "maintenance.json").write_text(json.dumps(evidence), encoding="utf-8")
        with pytest.raises(DeltaError, match="checksum mismatch"):
            build_delta(old, current, base / "maintenance.json")


def test_maintenance_evidence_requires_separately_paused_mays_orders_writer_and_worker():
    with tempfile.TemporaryDirectory() as temporary:
        base = Path(temporary)
        function = {
            "function_name": "ris-function",
            "environment": {"Variables": {
                "RIS_UPGRADE_MAINTENANCE_MODE": "true",
                "RIS_UPGRADE_WORKERS_PAUSED": "true",
            }},
            "last_modified": "2026-12-07T08:00:00+00:00",
            "timeout": 900,
        }
        mays = {"function_name": "mays-function", "reserved_concurrent_executions": 5,
                "fence_applied_at": "2026-12-07T08:00:00+00:00", "timeout": 900}
        with pytest.raises(ValueError, match="reserved concurrency 0"):
            build_evidence(
                upgrade_id="ris-dev-old-to-ris-dev2", approval_id="MAYS-OWNER-APPROVAL",
                api_functions=[function], worker_functions=[function],
                mays_orders_writer_functions=[mays], mays_orders_worker_functions=[mays],
                mappings=[{"state": "Disabled", "enabled": False}],
                queues=[{"visible": 0, "in_flight": 0}], active_work_items=0,
                mays_orders_mappings=[{"state": "Disabled", "enabled": False}],
                mays_orders_queues=[{"visible": 0, "in_flight": 0}],
                inventory_sha256="b" * 64,
                observed_at=datetime(2026, 12, 7, 9, 0, tzinfo=timezone.utc),
            )


def test_snapshot_cannot_reimport_a_record_covered_by_a_deletion_tombstone():
    with tempfile.TemporaryDirectory() as temporary:
        base = Path(temporary)
        old = _make_archive(base, "old", "2026-12-07T08:00:00Z")
        current = _make_archive(base, "current", "2026-12-07T09:00:00Z", {
            "partner_applications": [{
                "applicationId": "partner-new", "tenantId": "tenant-synthetic",
                "ownerUserId": "owner-synthetic", "status": "ACTIVE",
            }],
            "deletion_ledger": [{
                "schemaVersion": 1, "ledgerId": "ledger-active-row",
                "operationId": "operation-synthetic", "userId": "owner-synthetic",
                "tenantId": "tenant-synthetic", "partnerApplicationId": "partner-synthetic",
                "issuer": "issuer-synthetic", "scope": "USER",
                "expectedState": "PRESENT_BEFORE_ERASURE", "version": 2,
                "resourceType": "APPLICATION",
                "resourceRefDigest": resource_digest("partner-new"),
                "state": "ABSENT_AFTER_ERASURE",
            }],
        })
        evidence = _maintenance_evidence(base / "maintenance.json")
        with pytest.raises(DeltaError, match="still contains data covered"):
            build_delta(old, current, evidence)
