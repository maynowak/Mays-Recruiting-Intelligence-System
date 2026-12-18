"""Verify and idempotently import an approved B02 archive into RIS-DEV2.

The local mode uses an in-memory adapter. AWS access is only constructed by
the explicit --apply command in the gated CodeBuild RestoreIdentity stage.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import re
import sys
import zipfile
from pathlib import Path, PurePosixPath
from decimal import Decimal
from datetime import datetime, timezone
from typing import Any, Protocol

REPO_ROOT = Path(__file__).resolve().parents[2]
if str(REPO_ROOT) not in sys.path:
    sys.path.insert(0, str(REPO_ROOT))

from agents.ecosystem.privacy_deletion_ledger import EXPECTED_ABSENT, resource_digest
from scripts.upgrade.backup import BackupError, verify_backup
from scripts.upgrade.preflight import ROOT, load_config

DATASETS = {
    "partner_applications": ("partner_data/partner_applications.jsonl", "applicationId"),
    "api_profiles": ("partner_data/api_profiles.jsonl", "apiProfileId"),
    "partner_profiles": ("partner_data/partner_profiles.jsonl", "resourceId"),
    "applications": ("partner_data/applications.jsonl", "applicationId", "entityKey"),
    "consents": ("consents/consents.jsonl", "scopeKey", "entityKey"),
    "completed_results": ("results/completed_results.jsonl", "workId"),
    "deletion_ledger": ("deletion_ledger.jsonl", "ledgerId"),
}
TOMBSTONE_FIELDS = {
    "USER_PROFILE": ("userId",),
    "API_PROFILE": ("apiProfileId",),
    "WORK_ITEM": ("workId",),
    "CV_DOCUMENT": ("cvId", "documentId", "resourceId"),
    "S3_OBJECT": ("target_key",),
    "APPLICATION": ("applicationId",),
    "PROFILE_RESOURCE": ("resourceId",),
}


class RestoreError(ValueError):
    """Invalid or unsafe restore input; no import should proceed."""


class RestoreTarget(Protocol):
    def put_if_identical_or_absent(self, table_name: str, keys: dict[str, str], item: dict[str, Any]) -> str: pass
    def put_document_if_identical_or_absent(self, bucket: str, key: str, data: bytes, sha256: str) -> str: pass


def _read_records(archive: zipfile.ZipFile, path: str) -> list[dict[str, Any]]:
    try:
        raw = archive.read(path)
    except KeyError as exc:
        raise RestoreError(f"backup is missing required dataset: {path}") from exc
    rows = []
    for line in raw.splitlines():
        if not line.strip():
            continue
        try:
            row = json.loads(line, parse_float=Decimal)
        except json.JSONDecodeError as exc:
            raise RestoreError(f"backup dataset is invalid JSONL: {path}") from exc
        if not isinstance(row, dict):
            raise RestoreError(f"backup dataset row is not an object: {path}")
        rows.append(row)
    return rows


def _load_verified(archive_path: Path, sidecar_path: Path | None, expected_sha256: str) -> tuple[dict[str, Any], dict[str, list[dict[str, Any]]], list[dict[str, Any]], list[tuple[str, bytes, dict[str, Any]]]]:
    if not re.fullmatch(r"[0-9a-f]{64}", expected_sha256):
        raise RestoreError("an owner-approved full archive SHA-256 is required")
    archive_hash = hashlib.sha256(archive_path.read_bytes()).hexdigest()
    if archive_hash != expected_sha256:
        raise RestoreError("backup archive does not match the owner-approved SHA-256")
    verification = verify_backup(archive_path, sidecar_path)
    with zipfile.ZipFile(archive_path) as zipped:
        manifest = json.loads(zipped.read("manifest.json"))
        if manifest.get("manifest_type") != "RIS_UPGRADE_BACKUP" or manifest.get("schema_version") != 1:
            raise RestoreError("unsupported backup manifest schema/type")
        config = load_config(ROOT / "upgrade/config.json")
        expected_source = config["source"]
        if manifest.get("upgrade_id") != config["upgrade_id"] or manifest.get("source") != {
            "installation": expected_source["installation"],
            "project_name": expected_source["project_name"],
            "ris_git_commit": expected_source["ris_git_commit"],
            "mays_orders_commit": expected_source["mays_orders_commit"],
            "jobsearch_commit": expected_source["jobsearch_commit"],
            "identity_policy": "PRESERVE_EXISTING_BY_REFERENCE; NO_IDENTITY_EXPORT",
        }:
            raise RestoreError("backup source identity/version pins do not match the upgrade contract")
        if manifest.get("data_scope", {}).get("completed_status") != "COMPLETED":
            raise RestoreError("backup result-status boundary is not exactly COMPLETED")
        if manifest.get("data_scope", {}).get("excluded") is None:
            raise RestoreError("backup data-scope declaration is missing")
        expected_scope = config["backup"]
        if (set(manifest.get("data_scope", {}).get("included", [])) != set(expected_scope["categories"])
                or set(manifest.get("data_scope", {}).get("excluded", [])) != set(expected_scope["excluded"])):
            raise RestoreError("backup data-scope differs from the approved privacy/security contract")
        declared_files = {entry.get("path") for entry in manifest.get("files", [])}
        if len(declared_files) != len(manifest.get("files", [])):
            raise RestoreError("backup manifest contains duplicate file entries")
        records = {name: _read_records(zipped, path) for name, (path, *_) in DATASETS.items()}
        file_manifest = {entry["path"]: entry for entry in manifest["files"]}
        for dataset, (path, *_) in DATASETS.items():
            descriptor = file_manifest.get(path)
            if (not descriptor or descriptor.get("record_count") != len(records[dataset])
                    or manifest.get("counts", {}).get(path) != len(records[dataset])):
                raise RestoreError(f"backup schema/count check failed for dataset: {dataset}")
        declared_documents = manifest.get("counts", {}).get("documents")
        actual_documents = sum(name.startswith("documents/") for name in zipped.namelist())
        if declared_documents != actual_documents:
            raise RestoreError("backup document count does not match the manifest")
        ledger = records["deletion_ledger"]
        documents = []
        for path in sorted(name for name in zipped.namelist() if name.startswith("documents/")):
            relative = path.removeprefix("documents/")
            if not relative or PurePosixPath(relative).is_absolute() or ".." in PurePosixPath(relative).parts:
                raise RestoreError("unsafe document archive path")
            metadata_path = f"document-metadata/{relative}.json"
            try:
                metadata = json.loads(zipped.read(metadata_path))
            except (KeyError, json.JSONDecodeError) as exc:
                raise RestoreError("document tenant/owner mapping is missing or invalid") from exc
            data = zipped.read(path)
            digest = hashlib.sha256(data).hexdigest()
            file_record = next((entry for entry in manifest["files"] if entry.get("path") == path), None)
            if not file_record or file_record.get("sha256") != digest:
                raise RestoreError("document checksum does not match the manifest")
            tenant, user, target_key = metadata.get("tenantId"), metadata.get("userId"), metadata.get("target_key")
            expected_prefix = f"tenant/{tenant}/users/{user}/documents/" if tenant and user else ""
            source_key = metadata.get("source_key")
            if (not expected_prefix or not isinstance(target_key, str) or not target_key.startswith(expected_prefix)
                    or not isinstance(source_key, str) or not source_key.startswith(expected_prefix)
                    or ".." in PurePosixPath(target_key).parts or ".." in PurePosixPath(source_key).parts):
                raise RestoreError("document tenant/owner target mapping is invalid")
            documents.append((path, data, {**metadata, "sha256": digest}))
        if set(name for name in zipped.namelist() if not name.endswith("/")) != declared_files | {"manifest.json"}:
            raise RestoreError("archive entries do not match the verified manifest")
    if verification.get("status") != "VERIFIED":
        raise RestoreError("backup checksum verification did not pass")
    return manifest, records, ledger, documents


def _validate_target_config(config: dict[str, Any]) -> tuple[dict[str, str], str]:
    if not isinstance(config, dict) or config.get("identity_mode") != "external":
        raise RestoreError("target must use external Identity mode")
    if config.get("project_name") != "ris-dev2" or config.get("environment") != "dev":
        raise RestoreError("restore target must be exactly ris-dev2/dev")
    if config.get("owner_verified_identity_reference") is not True:
        raise RestoreError("existing Cognito Identity reference lacks owner verification")
    if config.get("create_users", False) or config.get("manage_cognito", False):
        raise RestoreError("restore may not create users or manage Cognito resources")
    if not isinstance(config.get("restore_owner_approval_id"), str) or not config["restore_owner_approval_id"].strip():
        raise RestoreError("owner approval for data restore is missing")
    if not isinstance(config.get("old_operating_window_approval_id"), str) or not config["old_operating_window_approval_id"].strip():
        raise RestoreError("approved OLD operating-window reference is missing")
    if config.get("old_operating_window_status") != "APPROVED":
        raise RestoreError("OLD operating-window status must be explicitly APPROVED")
    try:
        expires = datetime.fromisoformat(str(config.get("old_operating_window_expires_at", "")).replace("Z", "+00:00"))
    except ValueError as exc:
        raise RestoreError("OLD operating-window expiry must be an ISO-8601 timestamp") from exc
    if expires.tzinfo is None or expires <= datetime.now(timezone.utc):
        raise RestoreError("approved OLD operating window is expired or has no timezone")
    tables = config.get("restore_tables")
    required = set(DATASETS)
    if (not isinstance(tables, dict) or set(tables) != required
            or any(not isinstance(v, str) or not v.startswith("ris-dev2-dev-") for v in tables.values())):
        raise RestoreError("restore_tables must explicitly map every approved dataset to a target table")
    bucket = config.get("restore_documents_bucket")
    if bucket != "ris-dev2-dev-documents":
        raise RestoreError("target documents bucket must be the existing ris-dev2/dev documents bucket")
    return tables, bucket


def _ledger_tombstones(ledger: list[dict[str, Any]]) -> dict[str, set[str]]:
    result: dict[str, set[str]] = {}
    seen: dict[str, dict[str, Any]] = {}
    for entry in ledger:
        scoped_fields = ("ledgerId", "operationId", "userId", "tenantId", "partnerApplicationId", "issuer", "scope", "expectedState", "version")
        if any(field not in entry for field in scoped_fields):
            raise RestoreError("deletion ledger entry lacks its tenant/owner scope or version metadata")
        if (entry.get("expectedState") != "PRESENT_BEFORE_ERASURE"
                or not isinstance(entry.get("version"), int) or entry["version"] < 1
                or any(not isinstance(entry.get(field), str) or not entry[field]
                       for field in ("ledgerId", "operationId", "userId", "tenantId", "partnerApplicationId", "issuer", "scope"))):
            raise RestoreError("deletion ledger entry has invalid scope/version contract")
        if entry.get("schemaVersion") != 1:
            raise RestoreError("deletion ledger contains an unsupported schema version")
        prior = seen.get(entry["ledgerId"])
        if prior is not None:
            if prior != entry:
                raise RestoreError("deletion ledger contains conflicting evidence for one ledger id")
            raise RestoreError("deletion ledger contains duplicate evidence")
        seen[entry["ledgerId"]] = entry
        state = entry.get("state")
        resource_type = entry.get("resourceType")
        digest = entry.get("resourceRefDigest")
        if (resource_type not in TOMBSTONE_FIELDS
                or not isinstance(digest, str)
                or not re.fullmatch(r"[0-9a-f]{64}", digest)):
            raise RestoreError("deletion ledger entry is incomplete or has an unknown resource type")
        if state == EXPECTED_ABSENT:
            if entry["version"] < 2:
                raise RestoreError("deletion ledger contains stale ABSENT evidence")
            result.setdefault(resource_type, set()).add(digest)
        elif state == "PRESENT_BEFORE_ERASURE":
            raise RestoreError("deletion ledger contains incomplete erasure evidence")
        else:
            raise RestoreError("deletion ledger contains an unknown state")
    return result


def prepare_import(archive_path: Path, sidecar_path: Path | None, expected_sha256: str, target_config: dict[str, Any]) -> tuple[dict[str, Any], list[tuple[str, dict[str, str], dict[str, Any]]], list[tuple[str, bytes, dict[str, Any]]]]:
    tables, bucket = _validate_target_config(target_config)
    manifest, records_by_dataset, ledger, documents = _load_verified(archive_path, sidecar_path, expected_sha256)
    tombstones = _ledger_tombstones(ledger)
    prepared: list[tuple[str, dict[str, str], dict[str, Any]]] = []
    unique_records: dict[tuple[str, tuple[tuple[str, str], ...]], dict[str, Any]] = {}
    skipped_deleted = 0
    counts: dict[str, int] = {}
    for dataset, (path, *key_fields) in DATASETS.items():
        rows = records_by_dataset[dataset]
        count = 0
        for row in rows:
            if not isinstance(row.get("tenantId"), str) or not row["tenantId"]:
                raise RestoreError(f"{dataset} item lacks tenantId; refusing to lose tenant mapping")
            owner = row.get("userId") or row.get("ownerUserId") or row.get("ownerId")
            if not isinstance(owner, str) or not owner:
                raise RestoreError(f"{dataset} item lacks owner identity mapping")
            keys = {field: row.get(field) for field in key_fields}
            if any(not isinstance(value, str) or not value for value in keys.values()):
                raise RestoreError(f"{dataset} item lacks its declared DynamoDB key fields")
            if dataset == "completed_results" and row.get("status") != "COMPLETED":
                raise RestoreError("non-COMPLETED work item found in completed result dataset")
            candidates = []
            for resource_type, id_fields in TOMBSTONE_FIELDS.items():
                if resource_type == "S3_OBJECT":
                    continue
                candidates.extend((resource_type, row[field]) for field in id_fields if isinstance(row.get(field), str))
            if any(resource_digest(ref) in tombstones.get(resource_type, set()) for resource_type, ref in candidates):
                skipped_deleted += 1
                continue
            address = (tables[dataset], tuple(sorted(keys.items())))
            prior = unique_records.get(address)
            if prior is not None and prior != row:
                raise RestoreError(f"backup contains conflicting duplicate keys in {dataset}")
            unique_records[address] = row
            count += 1
        counts[dataset] = count
    imported_documents = []
    document_hashes: dict[tuple[str, str], str] = {}
    for path, data, metadata in documents:
        key = metadata["target_key"]
        if (resource_digest(metadata["source_key"]) in tombstones.get("S3_OBJECT", set())
                or resource_digest(key) in tombstones.get("S3_OBJECT", set())):
            skipped_deleted += 1
            continue
        address = (bucket, key)
        prior_hash = document_hashes.get(address)
        if prior_hash is not None and prior_hash != metadata["sha256"]:
            raise RestoreError("backup contains conflicting document mappings for the same target key")
        if prior_hash is not None:
            continue
        document_hashes[address] = metadata["sha256"]
        imported_documents.append((bucket, data, metadata))
    prepared = [(table, dict(keys), row) for (table, keys), row in unique_records.items()]
    plan = {
        "schema_version": 1,
        "status": "RESTORE_INPUT_VERIFIED_AND_RECONCILED_NOT_PROMOTED",
        "archive_sha256": expected_sha256,
        "manifest_schema_version": manifest["schema_version"],
        "source": manifest["source"],
        "target": "ris-dev2",
        "identity_mode": "external",
        "identity_mutation": "NONE",
        "dataset_counts": counts,
        "document_count": len(imported_documents),
        "skipped_deleted_count": skipped_deleted,
        "restore_owner_approval_id": target_config["restore_owner_approval_id"],
        "old_operating_window_approval_id": target_config["old_operating_window_approval_id"],
        "old_operating_window_expires_at": target_config["old_operating_window_expires_at"],
        "state": "STAGING_ONLY_NO_SWITCH",
    }
    return plan, prepared, imported_documents


class MemoryRestoreTarget:
    """Deterministic local adapter used by synthetic idempotency tests."""
    def __init__(self, *, allow_staging_updates: bool = False) -> None:
        self.items: dict[tuple[str, tuple[tuple[str, str], ...]], dict[str, Any]] = {}
        self.documents: dict[tuple[str, str], tuple[str, bytes]] = {}
        self.allow_staging_updates = allow_staging_updates

    def put_if_identical_or_absent(self, table_name: str, keys: dict[str, str], item: dict[str, Any]) -> str:
        address = (table_name, tuple(sorted(keys.items())))
        prior = self.items.get(address)
        if prior is not None:
            if prior != item:
                if self.allow_staging_updates:
                    self.items[address] = dict(item)
                    return "UPDATED_DURING_MAINTENANCE"
                raise RestoreError("target item conflicts with existing data; refusing overwrite")
            return "NOOP_IDENTICAL"
        self.items[address] = dict(item)
        return "IMPORTED"

    def put_document_if_identical_or_absent(self, bucket: str, key: str, data: bytes, sha256: str) -> str:
        address = (bucket, key)
        prior = self.documents.get(address)
        if prior is not None:
            if prior[0] != sha256:
                if self.allow_staging_updates:
                    self.documents[address] = (sha256, data)
                    return "UPDATED_DURING_MAINTENANCE"
                raise RestoreError("target document conflicts with existing object; refusing overwrite")
            return "NOOP_IDENTICAL"
        self.documents[address] = (sha256, data)
        return "IMPORTED"

    def delete_if_owned(self, table_name: str, keys: dict[str, str],
                        *, tenant_id: str, owner_field: str, owner_id: str) -> str:
        address = (table_name, tuple(sorted(keys.items())))
        prior = self.items.get(address)
        if prior is None:
            return "NOOP_ABSENT"
        if prior.get("tenantId") != tenant_id or prior.get(owner_field) != owner_id:
            raise RestoreError("tombstoned target item owner mismatch; refusing delete")
        del self.items[address]
        return "DELETED"

    def delete_document(self, bucket: str, key: str) -> str:
        self.documents.pop((bucket, key), None)
        return "DELETED"

    def verify_item(self, table_name: str, keys: dict[str, str], expected: dict[str, Any]) -> bool:
        address = (table_name, tuple(sorted(keys.items())))
        return self.items.get(address) == expected

    def verify_item_absent(self, table_name: str, keys: dict[str, str]) -> bool:
        address = (table_name, tuple(sorted(keys.items())))
        return address not in self.items

    def verify_document(self, bucket: str, key: str, expected_sha256: str) -> bool:
        stored = self.documents.get((bucket, key))
        return stored is not None and stored[0] == expected_sha256 and hashlib.sha256(stored[1]).hexdigest() == expected_sha256

    def verify_document_absent(self, bucket: str, key: str) -> bool:
        return (bucket, key) not in self.documents


class AwsRestoreTarget:
    """AWS adapter; writes are conditional and never overwrite target rows."""
    def __init__(self, *, allow_staging_updates: bool = False) -> None:
        import boto3
        from boto3.dynamodb.conditions import Attr
        self.resource = boto3.resource("dynamodb")
        self.s3 = boto3.client("s3")
        self._attr = Attr
        self.allow_staging_updates = allow_staging_updates

    def put_if_identical_or_absent(self, table_name: str, keys: dict[str, str], item: dict[str, Any]) -> str:
        table = self.resource.Table(table_name)
        primary_key = next(iter(keys))
        try:
            table.put_item(Item=item, ConditionExpression=self._attr(primary_key).not_exists())
            return "IMPORTED"
        except table.meta.client.exceptions.ConditionalCheckFailedException:
            existing = table.get_item(Key=keys, ConsistentRead=True).get("Item")
            if existing == item:
                return "NOOP_IDENTICAL"
            if self.allow_staging_updates:
                table.put_item(Item=item, ConditionExpression=self._attr(primary_key).exists())
                return "UPDATED_DURING_MAINTENANCE"
            raise RestoreError("target DynamoDB item conflicts with backup; refusing overwrite")

    def put_document_if_identical_or_absent(self, bucket: str, key: str, data: bytes, sha256: str) -> str:
        try:
            self.s3.put_object(Bucket=bucket, Key=key, Body=data, Metadata={"sha256": sha256}, IfNoneMatch="*")
            return "IMPORTED"
        except self.s3.exceptions.ClientError as exc:
            if exc.response.get("ResponseMetadata", {}).get("HTTPStatusCode") not in (409, 412):
                raise
            response = self.s3.head_object(Bucket=bucket, Key=key)
            if response.get("Metadata", {}).get("sha256") == sha256:
                return "NOOP_IDENTICAL"
            if self.allow_staging_updates:
                self.s3.put_object(Bucket=bucket, Key=key, Body=data, Metadata={"sha256": sha256})
                return "UPDATED_DURING_MAINTENANCE"
            raise RestoreError("target S3 object conflicts with backup; refusing overwrite")

    def delete_if_owned(self, table_name: str, keys: dict[str, str],
                        *, tenant_id: str, owner_field: str, owner_id: str) -> str:
        from boto3.dynamodb.conditions import Attr
        table = self.resource.Table(table_name)
        try:
            response = table.delete_item(
                Key=keys,
                ConditionExpression=(Attr("tenantId").eq(tenant_id)
                                     & Attr(owner_field).eq(owner_id)),
                ReturnValues="ALL_OLD",
            )
        except table.meta.client.exceptions.ConditionalCheckFailedException:
            existing = table.get_item(Key=keys, ConsistentRead=True).get("Item")
            if existing is None:
                return "NOOP_ABSENT"
            raise RestoreError("tombstoned target item owner mismatch; refusing delete")
        return "DELETED" if response.get("Attributes") else "NOOP_ABSENT"

    def delete_document(self, bucket: str, key: str) -> str:
        response = self.s3.delete_object(Bucket=bucket, Key=key)
        return "DELETE_MARKER_WRITTEN" if response.get("DeleteMarker") or response.get("VersionId") else "DELETE_REQUESTED"

    def verify_item(self, table_name: str, keys: dict[str, str], expected: dict[str, Any]) -> bool:
        actual = self.resource.Table(table_name).get_item(Key=keys, ConsistentRead=True).get("Item")
        return actual == expected

    def verify_item_absent(self, table_name: str, keys: dict[str, str]) -> bool:
        actual = self.resource.Table(table_name).get_item(Key=keys, ConsistentRead=True).get("Item")
        return actual is None

    def verify_document(self, bucket: str, key: str, expected_sha256: str) -> bool:
        response = self.s3.get_object(Bucket=bucket, Key=key)
        data = response["Body"].read()
        metadata_digest = response.get("Metadata", {}).get("sha256")
        return metadata_digest == expected_sha256 and hashlib.sha256(data).hexdigest() == expected_sha256

    def verify_document_absent(self, bucket: str, key: str) -> bool:
        from botocore.exceptions import ClientError
        try:
            self.s3.head_object(Bucket=bucket, Key=key)
            return False
        except ClientError as exc:
            code = str(exc.response.get("Error", {}).get("Code", ""))
            status = exc.response.get("ResponseMetadata", {}).get("HTTPStatusCode")
            if code in ("404", "NoSuchKey", "NotFound") or status == 404:
                return True
            raise


def execute_import(target: RestoreTarget, plan: dict[str, Any], prepared: list[tuple[str, dict[str, str], dict[str, Any]]], documents: list[tuple[str, bytes, dict[str, Any]]]) -> dict[str, Any]:
    counts = {"IMPORTED": 0, "NOOP_IDENTICAL": 0}
    for table_name, keys, item in prepared:
        result = target.put_if_identical_or_absent(table_name, keys, item)
        counts[result] = counts.get(result, 0) + 1
    for bucket, data, metadata in documents:
        result = target.put_document_if_identical_or_absent(bucket, metadata["target_key"], data, metadata["sha256"])
        counts[result] = counts.get(result, 0) + 1
    return {**plan, "status": "RESTORE_STAGING_IMPORT_COMPLETE", "import_counts": counts,
            "state": "STAGING_ONLY_NO_SWITCH", "identity_mode": "external", "identity_mutation": "NONE"}


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--archive", required=True, type=Path)
    parser.add_argument("--sidecar", type=Path)
    parser.add_argument("--expected-sha256", required=True)
    parser.add_argument("--target-config", required=True, type=Path)
    parser.add_argument("--output", type=Path, default=Path("restore-handoff.json"))
    parser.add_argument("--apply", action="store_true", help="execute gated AWS imports; never use for local validation")
    parser.add_argument("--allow-staging-updates", action="store_true", help="replace conflicts only after final delta approval while target writes/workers are paused")
    parser.add_argument("--approval-ref", help="CodePipeline Restore Manual Approval reference")
    args = parser.parse_args()
    try:
        target_config = json.loads(args.target_config.read_text(encoding="utf-8"))
        plan, prepared, documents = prepare_import(args.archive, args.sidecar, args.expected_sha256, target_config)
        if args.apply:
            if not args.approval_ref or not re.fullmatch(r"CODEPIPELINE_RESTORE_APPROVAL:[A-Za-z0-9:/_-]+", args.approval_ref):
                raise RestoreError("AWS restore requires an exact CodePipeline Restore Manual Approval reference")
            if plan["restore_owner_approval_id"] != target_config.get("restore_owner_approval_id"):
                raise RestoreError("restore owner approval reference mismatch")
            if args.allow_staging_updates and (
                    target_config.get("upgrade_maintenance_mode") is not True
                    or target_config.get("upgrade_workers_paused") is not True
                    or not target_config.get("final_delta_approval_id")):
                raise RestoreError("final delta updates require target API maintenance, paused workers, and owner delta approval")
            result = execute_import(
                AwsRestoreTarget(allow_staging_updates=args.allow_staging_updates),
                plan, prepared, documents)
        else:
            result = {**plan, "item_count": len(prepared), "document_count": len(documents), "status": "RESTORE_PLAN_VALIDATED_NO_WRITES"}
        args.output.write_text(json.dumps(result, indent=2, sort_keys=True) + "\n", encoding="utf-8")
        print(json.dumps({key: value for key, value in result.items() if key not in ("source",)}, sort_keys=True))
        return 0
    except (OSError, ValueError, KeyError, zipfile.BadZipFile, BackupError) as exc:
        print(f"RESTORE STOP: {exc}", file=sys.stderr)
        return 2


if __name__ == "__main__":
    raise SystemExit(main())
