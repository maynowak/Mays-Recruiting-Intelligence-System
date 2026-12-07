"""Apply one approved final OLD snapshot while RIS-DEV2 is write-paused."""
from __future__ import annotations

import argparse
import hashlib
import json
import re
import sys
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parents[2]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from agents.ecosystem.privacy_deletion_ledger import resource_digest
from scripts.upgrade.delta import DATASETS as DELTA_DATASETS, RESOURCE_TYPES, _read_archive, build_delta
from scripts.upgrade.restore import (
    AwsRestoreTarget,
    DATASETS,
    RestoreError,
    execute_import,
    prepare_import,
)
from scripts.upgrade.target_runtime_evidence import validate_inventory


class ReconcileError(ValueError):
    """Final snapshot reconciliation is ambiguous or unsafe."""


def _assert_consent_history_monotonic(old_sets, new_sets) -> None:
    """Never let a final snapshot reactivate a previously withdrawn consent."""
    withdrawn = {"WITHDRAWN", "REVOKED", "NOT_GRANTED", "DENIED"}
    allowed = withdrawn | {"GRANTED", "ACTIVE", "PENDING"}
    before = old_sets.get("consents", {})
    after = new_sets.get("consents", {})
    for key in before.keys() & after.keys():
        prior = str(before[key][1].get("status", "")).upper()
        current = str(after[key][1].get("status", "")).upper()
        if prior not in allowed or current not in allowed:
            raise ReconcileError("consent status is missing or unknown; restore replay is blocked")
        if prior in withdrawn and current not in withdrawn:
            raise ReconcileError("final snapshot attempts to reactivate withdrawn consent")


def prepare_reconciliation(baseline: Path, current: Path, evidence: Path,
                           current_sha256: str, target_config: dict[str, Any]) -> tuple[dict[str, Any], list, list, list]:
    if hashlib.sha256(current.read_bytes()).hexdigest() != current_sha256:
        raise ReconcileError("final snapshot SHA-256 does not match approval")
    delta_plan = build_delta(baseline, current, evidence)
    if delta_plan["status"] != "DELTA_CLASSIFIED_NO_WRITES":
        raise ReconcileError("delta has unresolved deletions; final reconcile is blocked")
    if (target_config.get("upgrade_maintenance_mode") is not True
            or target_config.get("upgrade_workers_paused") is not True):
        raise ReconcileError("V2 maintenance and paused workers are required")
    validate_inventory(target_config.get("upgrade_runtime_inventory"))

    baseline_manifest, old_sets, _ = _read_archive(baseline)
    current_manifest, new_sets, tombstones = _read_archive(current)
    if baseline_manifest.get("source") != current_manifest.get("source"):
        raise ReconcileError("source pins changed between baseline and final snapshot")
    _assert_consent_history_monotonic(old_sets, new_sets)

    tables = target_config.get("restore_tables", {})
    bucket = target_config.get("restore_documents_bucket")
    deletes: list[tuple] = []
    for dataset, (path, *key_fields) in DATASETS.items():
        if dataset == "deletion_ledger":
            continue
        removed = old_sets[dataset].keys() - new_sets[dataset].keys()
        for key_hash in removed:
            _, old_item = old_sets[dataset][key_hash]
            if dataset == "documents":
                refs = [("S3_OBJECT", old_item.get("source_key")),
                        ("S3_OBJECT", old_item.get("target_key"))]
                if not any(resource_digest(ref) in tombstones.get(kind, set())
                           for kind, ref in refs if ref):
                    raise ReconcileError("deleted document has no matching deletion-ledger tombstone")
                deletes.append(("document", bucket, old_item["target_key"], old_item))
                continue
            resource_type = RESOURCE_TYPES.get(dataset)
            refs = [(resource_type, old_item.get(field))
                    for field in ("applicationId", "apiProfileId", "resourceId", "workId")
                    if resource_type and isinstance(old_item.get(field), str)]
            if not any(resource_digest(ref) in tombstones.get(kind, set())
                       for kind, ref in refs if ref):
                raise ReconcileError("deleted record has no matching deletion-ledger tombstone")
            keys = {field: old_item.get(field) for field in key_fields}
            if any(not isinstance(value, str) or not value for value in keys.values()):
                raise ReconcileError(f"cannot derive stable target keys for deleted {dataset} record")
            owner_field = next((field for field in ("userId", "ownerUserId", "ownerId")
                                if isinstance(old_item.get(field), str) and old_item[field]), None)
            if not owner_field or not old_item.get("tenantId"):
                raise ReconcileError(f"deleted {dataset} record lacks tenant/owner scope")
            deletes.append(("item", tables[dataset], keys, old_item["tenantId"],
                            owner_field, old_item[owner_field]))
    for key_hash in old_sets["documents"].keys() - new_sets["documents"].keys():
        _, metadata = old_sets["documents"][key_hash]
        refs = [("S3_OBJECT", metadata.get("source_key")),
                ("S3_OBJECT", metadata.get("target_key"))]
        if not any(resource_digest(ref) in tombstones.get(kind, set())
                   for kind, ref in refs if ref):
            raise ReconcileError("deleted document has no matching deletion-ledger tombstone")
        deletes.append(("document", bucket, metadata["target_key"], metadata))

    import_plan, prepared, documents = prepare_import(
        current, current.with_suffix(current.suffix + ".manifest.json"),
        current_sha256, target_config)
    ledger_table = tables["deletion_ledger"]
    ledger_writes = [entry for entry in prepared if entry[0] == ledger_table
                     and "ledgerId" in entry[1]]
    remaining = [entry for entry in prepared if entry not in ledger_writes]
    plan = {
        "schema_version": 1,
        "plan_type": "RIS_UPGRADE_FINAL_DELTA_RECONCILIATION",
        "status": "READY_FOR_FINAL_DELTA_APPROVAL",
        "baseline_archive_sha256": delta_plan["baseline_archive_sha256"],
        "current_archive_sha256": delta_plan["current_archive_sha256"],
        "old_maintenance_evidence_sha256": delta_plan["old_maintenance_evidence_sha256"],
        "counts": delta_plan["counts"],
        "dataset_summary": delta_plan["dataset_summary"],
        "tombstoned_target_delete_count": len(deletes),
        "target": "ris-dev2/dev",
        "identity_mode": import_plan["identity_mode"],
        "identity_mutation": "NONE",
        "target_writes_paused": True,
        "expected_target_readback": {
            "item_count": len(prepared),
            "document_count": len(documents),
            "tombstone_absence_count": len(deletes),
        },
        "status_after_apply": "RECONCILED_STAGING_NO_WRITES",
    }
    return plan, ledger_writes, remaining, (documents, deletes)


def execute_reconciliation(target, plan: dict[str, Any], ledger_writes: list,
                           remaining: list, details: tuple) -> dict[str, Any]:
    documents, deletes = details
    counts: dict[str, int] = {}
    for table, keys, row in ledger_writes:
        status = target.put_if_identical_or_absent(table, keys, row)
        counts[status] = counts.get(status, 0) + 1
    for item in deletes:
        if item[0] == "document":
            status = target.delete_document(item[1], item[2])
        else:
            status = target.delete_if_owned(
                item[1], item[2], tenant_id=item[3], owner_field=item[4], owner_id=item[5])
        counts[status] = counts.get(status, 0) + 1
    for table, keys, row in remaining:
        status = target.put_if_identical_or_absent(table, keys, row)
        counts[status] = counts.get(status, 0) + 1
    for bucket, data, metadata in documents:
        status = target.put_document_if_identical_or_absent(
            bucket, metadata["target_key"], data, metadata["sha256"])
        counts[status] = counts.get(status, 0) + 1
    verified_rows = []
    for table, keys, row in [*ledger_writes, *remaining]:
        if not target.verify_item(table, keys, row):
            raise ReconcileError("consistent target read-back differs from a final-snapshot row")
        verified_rows.append({
            "table": table,
            "keys_sha256": hashlib.sha256(json.dumps(keys, sort_keys=True, separators=(",", ":")).encode()).hexdigest(),
            "row_sha256": hashlib.sha256(json.dumps(row, sort_keys=True, separators=(",", ":")).encode()).hexdigest(),
        })
    verified_documents = []
    for bucket, _, metadata in documents:
        if not target.verify_document(bucket, metadata["target_key"], metadata["sha256"]):
            raise ReconcileError("target document read-back SHA-256 differs from the final snapshot")
        verified_documents.append({
            "bucket_sha256": hashlib.sha256(bucket.encode()).hexdigest(),
            "object_key_sha256": hashlib.sha256(metadata["target_key"].encode()).hexdigest(),
            "content_sha256": metadata["sha256"],
        })
    verified_deletes = []
    for deletion in deletes:
        if deletion[0] == "document":
            _, bucket, key, _ = deletion
            absent = target.verify_document_absent(bucket, key)
            address = {"bucket_sha256": hashlib.sha256(bucket.encode()).hexdigest(),
                       "object_key_sha256": hashlib.sha256(key.encode()).hexdigest()}
        else:
            _, table, keys, *_ = deletion
            absent = target.verify_item_absent(table, keys)
            address = {"table": table,
                       "keys_sha256": hashlib.sha256(json.dumps(keys, sort_keys=True, separators=(",", ":")).encode()).hexdigest()}
        if not absent:
            raise ReconcileError("tombstoned target item/document is still present after final reconciliation")
        verified_deletes.append(address)
    target_readback = {
        "status": "VERIFIED",
        "item_count": len(verified_rows),
        "document_count": len(verified_documents),
        "tombstone_absence_count": len(verified_deletes),
        "items_sha256": hashlib.sha256(json.dumps(sorted(verified_rows, key=lambda row: (row["table"], row["keys_sha256"])), sort_keys=True, separators=(",", ":")).encode()).hexdigest(),
        "documents_sha256": hashlib.sha256(json.dumps(sorted(verified_documents, key=lambda row: (row["bucket_sha256"], row["object_key_sha256"])), sort_keys=True, separators=(",", ":")).encode()).hexdigest(),
        "tombstone_absence_sha256": hashlib.sha256(json.dumps(sorted(verified_deletes, key=lambda row: json.dumps(row, sort_keys=True)), sort_keys=True, separators=(",", ":")).encode()).hexdigest(),
        "consistency": "DYNAMODB_CONSISTENT_READ_AND_S3_GET_OR_HEAD",
    }
    if target_readback["status"] != "VERIFIED" or any(
            target_readback[key] != value for key, value in plan["expected_target_readback"].items()):
        raise ReconcileError("target read-back counts differ from the approved final snapshot plan")
    return {**plan, "status": "RECONCILED_STAGING_NO_WRITES",
            "apply_counts": counts, "identity_mutation": "NONE",
            "target_writes_paused": True, "v2_writes_released": False,
            "target_readback": target_readback}


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--baseline", required=True, type=Path)
    parser.add_argument("--current", required=True, type=Path)
    parser.add_argument("--maintenance-evidence", required=True, type=Path)
    parser.add_argument("--expected-current-sha256", required=True)
    parser.add_argument("--target-config", required=True, type=Path)
    parser.add_argument("--output", required=True, type=Path)
    parser.add_argument("--apply", action="store_true")
    parser.add_argument("--approval-ref")
    args = parser.parse_args()
    try:
        config = json.loads(args.target_config.read_text(encoding="utf-8"))
        plan, ledger, rows, details = prepare_reconciliation(
            args.baseline, args.current, args.maintenance_evidence,
            args.expected_current_sha256, config)
        if args.apply:
            if not isinstance(args.approval_ref, str) or not re.fullmatch(
                    r"CODEPIPELINE_FINAL_DELTA_APPROVAL:[A-Za-z0-9:/_-]+", args.approval_ref):
                raise ReconcileError("final delta CodePipeline Manual Approval reference is required")
            result = execute_reconciliation(
                AwsRestoreTarget(allow_staging_updates=True), plan, ledger, rows, details)
        else:
            result = {**plan, "status": "FINAL_DELTA_PLAN_VALIDATED_NO_WRITES",
                      "ledger_write_count": len(ledger), "upsert_count": len(rows),
                      "document_write_count": len(details[0]), "writes_performed": False}
        args.output.write_text(json.dumps(result, indent=2, sort_keys=True) + "\n", encoding="utf-8")
        print(json.dumps({"status": result["status"], "counts": result["counts"],
                          "writes_performed": result.get("writes_performed", True)}, sort_keys=True))
        return 0
    except Exception as exc:
        print(f"FINAL RECONCILE STOP: {type(exc).__name__}: {exc}", file=sys.stderr)
        return 2


if __name__ == "__main__":
    raise SystemExit(main())
