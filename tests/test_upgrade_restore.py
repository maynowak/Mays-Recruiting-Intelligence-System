"""Synthetic-only checks for B04 backup reconciliation and retry safety."""

from __future__ import annotations

import hashlib
import json
import tempfile
from pathlib import Path

import pytest

from agents.ecosystem.privacy_deletion_ledger import resource_digest
from scripts.upgrade.backup import create_backup
from scripts.upgrade.restore import (
    DATASETS,
    MemoryRestoreTarget,
    RestoreError,
    execute_import,
    _ledger_tombstones,
    prepare_import,
)
from tests.test_upgrade_backup import make_snapshot


def _target_config() -> dict:
    return {
        "project_name": "ris-dev2",
        "environment": "dev",
        "identity_mode": "external",
        "owner_verified_identity_reference": True,
        "external_cognito_user_pool_id": "eu-central-1_SYNTHETIC",
        "restore_owner_approval_id": "SYNTHETIC-RESTORE-APPROVAL",
        "old_operating_window_approval_id": "SYNTHETIC-OLD-WINDOW-APPROVAL",
        "old_operating_window_status": "APPROVED",
        "old_operating_window_expires_at": "2099-12-31T23:59:59Z",
        "restore_tables": {name: f"ris-dev2-dev-{name.replace('_', '-')}" for name in DATASETS},
        "restore_documents_bucket": "ris-dev2-dev-documents",
    }


def _archive(base: Path, *, tombstone: bool = False, tombstone_type: str = "APPLICATION") -> tuple[Path, str]:
    source = base / "snapshot"
    source.mkdir()
    make_snapshot(source)
    if tombstone_type == "PROFILE_RESOURCE":
        profile_path = source / "partner_data/partner_profiles.jsonl"
        profile_path.write_text(json.dumps({
            "resourceId": "synthetic-profile", "resourceType": "CVSearchProfile",
            "tenantId": "tenant-synthetic", "ownerUserId": "owner-synthetic",
        }) + "\n", encoding="utf-8")
        snapshot_path = source / "snapshot.json"
        snapshot = json.loads(snapshot_path.read_text(encoding="utf-8"))
        raw = profile_path.read_bytes()
        snapshot["datasets"]["partner_profiles"].update(
            record_count=1, sha256=hashlib.sha256(raw).hexdigest())
        snapshot_path.write_text(json.dumps(snapshot), encoding="utf-8")
    if tombstone:
        resource_ref = (
            "tenant/tenant-synthetic/users/owner-synthetic/documents/doc-synthetic"
            if tombstone_type == "S3_OBJECT" else
            "synthetic-profile" if tombstone_type == "PROFILE_RESOURCE" else
            "synthetic-partner"
        )
        ledger = {
            "schemaVersion": 1,
            "ledgerId": "ledger-synthetic",
            "operationId": "operation-synthetic",
            "userId": "owner-synthetic",
            "tenantId": "tenant-synthetic",
            "partnerApplicationId": "partner-synthetic",
            "issuer": "issuer-synthetic",
            "scope": "USER",
            "resourceType": tombstone_type,
            "resourceRefDigest": resource_digest(resource_ref),
            "expectedState": "PRESENT_BEFORE_ERASURE",
            "state": "ABSENT_AFTER_ERASURE",
            "version": 2,
        }
        (source / "deletion_ledger.jsonl").write_text(json.dumps(ledger) + "\n", encoding="utf-8")
        snapshot_path = source / "snapshot.json"
        snapshot = json.loads(snapshot_path.read_text(encoding="utf-8"))
        raw = (source / "deletion_ledger.jsonl").read_bytes()
        snapshot["datasets"]["deletion_ledger"]["record_count"] = 1
        snapshot["datasets"]["deletion_ledger"]["sha256"] = hashlib.sha256(raw).hexdigest()
        snapshot_path.write_text(json.dumps(snapshot), encoding="utf-8")
    archive = base / "backup.zip"
    create_backup(source, archive, created_at="2026-12-07T08:00:00Z")
    return archive, hashlib.sha256(archive.read_bytes()).hexdigest()


def test_restore_import_is_idempotent_and_preserves_external_identity():
    with tempfile.TemporaryDirectory() as temporary:
        archive, digest = _archive(Path(temporary))
        plan, records, documents = prepare_import(archive, None, digest, _target_config())
        target = MemoryRestoreTarget()
        first = execute_import(target, plan, records, documents)
        second = execute_import(target, plan, records, documents)
        assert first["status"] == "RESTORE_STAGING_IMPORT_COMPLETE"
        assert first["import_counts"]["IMPORTED"] == 4
        assert second["import_counts"]["NOOP_IDENTICAL"] == 4
        assert second["identity_mode"] == "external"
        assert second["identity_mutation"] == "NONE"
        assert second["state"] == "STAGING_ONLY_NO_SWITCH"


def test_deletion_ledger_tombstone_prevents_import_of_erased_item():
    with tempfile.TemporaryDirectory() as temporary:
        archive, digest = _archive(Path(temporary), tombstone=True)
        plan, records, documents = prepare_import(archive, None, digest, _target_config())
        assert plan["skipped_deleted_count"] == 1
        assert len(records) == 3
        assert len(documents) == 1


def test_s3_deletion_tombstone_prevents_document_restore():
    with tempfile.TemporaryDirectory() as temporary:
        archive, digest = _archive(Path(temporary), tombstone=True, tombstone_type="S3_OBJECT")
        plan, records, documents = prepare_import(archive, None, digest, _target_config())
        assert plan["skipped_deleted_count"] == 1
        assert len(documents) == 0
        assert records


def test_profile_resource_tombstone_prevents_descendant_restore():
    with tempfile.TemporaryDirectory() as temporary:
        archive, digest = _archive(
            Path(temporary), tombstone=True, tombstone_type="PROFILE_RESOURCE")
        plan, records, _ = prepare_import(
            archive, None, digest, _target_config())
        assert plan["skipped_deleted_count"] == 1
        assert all(row.get("resourceId") != "synthetic-profile"
                   for _, _, row in records)


def test_archive_digest_owner_mapping_and_target_identity_fail_closed():
    with tempfile.TemporaryDirectory() as temporary:
        archive, digest = _archive(Path(temporary))
        with pytest.raises(RestoreError, match="approved SHA-256"):
            prepare_import(archive, None, "0" * 64, _target_config())
        config = _target_config()
        config["identity_mode"] = "managed"
        with pytest.raises(RestoreError, match="external Identity"):
            prepare_import(archive, None, digest, config)
        config = _target_config()
        config.pop("restore_owner_approval_id")
        with pytest.raises(RestoreError, match="owner approval"):
            prepare_import(archive, None, digest, config)


def test_import_refuses_to_overwrite_a_different_existing_item():
    with tempfile.TemporaryDirectory() as temporary:
        archive, digest = _archive(Path(temporary))
        plan, records, documents = prepare_import(archive, None, digest, _target_config())
        target = MemoryRestoreTarget()
        table, keys, row = records[0]
        conflicting = {**row, "status": "ACTIVE"}
        target.items[(table, tuple(sorted(keys.items())))] = conflicting
        with pytest.raises(RestoreError, match="refusing overwrite"):
            execute_import(target, plan, records, documents)


def test_manifest_document_mapping_is_required():
    with tempfile.TemporaryDirectory() as temporary:
        source = Path(temporary) / "snapshot"
        source.mkdir()
        make_snapshot(source)
        snapshot = json.loads((source / "snapshot.json").read_text(encoding="utf-8"))
        snapshot["datasets"]["documents"]["files"][0].pop("target_key")
        (source / "snapshot.json").write_text(json.dumps(snapshot), encoding="utf-8")
        with pytest.raises(ValueError, match="tenant/owner mapping"):
            create_backup(source, Path(temporary) / "invalid.zip")


def test_restore_ledger_rejects_duplicate_and_conflicting_evidence():
    entry = {
        "schemaVersion": 1, "ledgerId": "ledger-1", "operationId": "op-1",
        "userId": "user-1", "tenantId": "tenant-1",
        "partnerApplicationId": "partner-1", "issuer": "issuer-1",
        "scope": "USER", "expectedState": "PRESENT_BEFORE_ERASURE",
        "state": "ABSENT_AFTER_ERASURE", "version": 2,
        "resourceType": "APPLICATION", "resourceRefDigest": "a" * 64,
    }
    with pytest.raises(RestoreError, match="duplicate evidence"):
        _ledger_tombstones([entry, dict(entry)])
    contradictory = {**entry, "state": "PRESENT_BEFORE_ERASURE"}
    with pytest.raises(RestoreError, match="conflicting evidence"):
        _ledger_tombstones([entry, contradictory])
    stale = {**entry, "version": 1}
    with pytest.raises(RestoreError, match="stale ABSENT"):
        _ledger_tombstones([stale])
    pending = {**entry, "state": "PRESENT_BEFORE_ERASURE", "version": 1}
    with pytest.raises(RestoreError, match="incomplete erasure"):
        _ledger_tombstones([pending])
