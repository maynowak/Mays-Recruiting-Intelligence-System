"""Build a no-write OLD snapshot delta plan; never applies data or routing changes."""
from __future__ import annotations

import argparse
import hashlib
import json
import re
import sys
import zipfile
from datetime import datetime
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parents[2]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from agents.ecosystem.privacy_deletion_ledger import EXPECTED_ABSENT, resource_digest
from scripts.upgrade.backup import BackupError, verify_backup

DATASETS: dict[str, tuple[str, ...]] = {
    "partner_applications": ("partner_data/partner_applications.jsonl", "applicationId"),
    "api_profiles": ("partner_data/api_profiles.jsonl", "apiProfileId"),
    "partner_profiles": ("partner_data/partner_profiles.jsonl", "resourceId"),
    "applications": ("partner_data/applications.jsonl", "applicationId", "entityKey"),
    "consents": ("consents/consents.jsonl", "scopeKey", "entityKey"),
    "completed_results": ("results/completed_results.jsonl", "workId"),
    "deletion_ledger": ("deletion_ledger.jsonl", "ledgerId"),
}
RESOURCE_TYPES = {
    "partner_applications": "APPLICATION",
    "api_profiles": "API_PROFILE",
    "partner_profiles": "CV_DOCUMENT",
    "applications": "APPLICATION",
    "consents": "APPLICATION",
    "completed_results": "WORK_ITEM",
}
TOMBSTONE_FIELDS = {
    "USER_PROFILE": ("userId",),
    "API_PROFILE": ("apiProfileId",),
    "WORK_ITEM": ("workId",),
    "CV_DOCUMENT": ("cvId", "documentId", "resourceId"),
    "APPLICATION": ("applicationId",),
    "PROFILE_RESOURCE": ("resourceId",),
}


class DeltaError(ValueError):
    """Invalid snapshot pair or ambiguous delta; no plan may be approved."""


def _read_archive(path: Path) -> tuple[dict[str, Any], dict[str, dict[str, tuple[str, dict[str, Any]]]], dict[str, set[str]]]:
    verified = verify_backup(path)
    if verified.get("status") != "VERIFIED":
        raise DeltaError("snapshot checksum validation failed")
    with zipfile.ZipFile(path) as archive:
        manifest = json.loads(archive.read("manifest.json"))
        file_entries = {entry["path"]: entry for entry in manifest.get("files", [])}
        if manifest.get("manifest_type") != "RIS_UPGRADE_BACKUP" or manifest.get("schema_version") != 1:
            raise DeltaError("unsupported snapshot archive schema")
        datasets: dict[str, dict[str, tuple[str, dict[str, Any]]]] = {}
        for dataset, (relative, *key_fields) in DATASETS.items():
            if relative not in file_entries:
                raise DeltaError(f"required snapshot dataset is missing: {dataset}")
            payload = archive.read(relative)
            rows: dict[str, tuple[str, dict[str, Any]]] = {}
            for line_number, line in enumerate(payload.splitlines(), 1):
                if not line.strip():
                    continue
                try:
                    record = json.loads(line)
                except json.JSONDecodeError as exc:
                    raise DeltaError(f"invalid JSON in {dataset} record {line_number}") from exc
                if not isinstance(record, dict):
                    raise DeltaError(f"invalid record type in {dataset}")
                values = [record.get(field) for field in key_fields]
                if any(not isinstance(value, str) or not value for value in values):
                    raise DeltaError(f"{dataset} has no supported stable key; manual reconciliation required")
                canonical_key = json.dumps(values, separators=(",", ":"), ensure_ascii=False)
                key_hash = hashlib.sha256(canonical_key.encode("utf-8")).hexdigest()
                content_hash = hashlib.sha256(json.dumps(record, sort_keys=True, separators=(",", ":"), ensure_ascii=False).encode("utf-8")).hexdigest()
                if key_hash in rows and rows[key_hash][0] != content_hash:
                    raise DeltaError(f"conflicting duplicate keys in {dataset}")
                rows[key_hash] = (content_hash, record)
            datasets[dataset] = rows

        # Document identity is the tenant-scoped target key; raw keys and content
        # never leave this process or enter the generated plan.
        document_meta: dict[str, tuple[str, dict[str, Any]]] = {}
        for name in sorted(item for item in archive.namelist() if item.startswith("documents/")):
            relative = name.removeprefix("documents/")
            metadata_name = f"document-metadata/{relative}.json"
            try:
                metadata = json.loads(archive.read(metadata_name))
            except (KeyError, json.JSONDecodeError) as exc:
                raise DeltaError("document owner mapping is missing") from exc
            target_key = metadata.get("target_key")
            if not isinstance(target_key, str) or not target_key.startswith(f"tenant/{metadata.get('tenantId')}/users/{metadata.get('userId')}/documents/"):
                raise DeltaError("document target key is not tenant/owner scoped")
            document_hash = hashlib.sha256(archive.read(name)).hexdigest()
            key_hash = hashlib.sha256(target_key.encode("utf-8")).hexdigest()
            mapping_hash = hashlib.sha256(json.dumps(metadata, sort_keys=True, separators=(",", ":"), ensure_ascii=False).encode("utf-8")).hexdigest()
            document_hash = hashlib.sha256(f"{document_hash}:{mapping_hash}".encode()).hexdigest()
            if key_hash in document_meta and document_meta[key_hash][0] != document_hash:
                raise DeltaError("conflicting document target mappings")
            document_meta[key_hash] = (document_hash, metadata)
        datasets["documents"] = document_meta

        ledger_entries = datasets["deletion_ledger"]
        tombstones: dict[str, set[str]] = {}
        for _, record in ledger_entries.values():
            resource_type = record.get("resourceType")
            digest = record.get("resourceRefDigest")
            state = record.get("state")
            if (record.get("schemaVersion") != 1
                    or record.get("expectedState") != "PRESENT_BEFORE_ERASURE"
                    or not isinstance(record.get("version"), int)
                    or record["version"] < 1
                    or any(not isinstance(record.get(field), str) or not record[field]
                           for field in ("ledgerId", "operationId", "userId", "tenantId",
                                         "partnerApplicationId", "issuer", "scope"))):
                raise DeltaError("deletion ledger scope/version evidence is incomplete")
            if (resource_type not in TOMBSTONE_FIELDS
                    and resource_type != "S3_OBJECT"):
                raise DeltaError("deletion ledger contains an unknown resource type")
            if not isinstance(digest, str) or not re.fullmatch(r"[0-9a-f]{64}", digest):
                raise DeltaError("deletion ledger contains invalid tombstone evidence")
            if state == "PRESENT_BEFORE_ERASURE":
                raise DeltaError("deletion ledger contains incomplete erasure evidence")
            if state != EXPECTED_ABSENT or record["version"] < 2:
                raise DeltaError("deletion ledger contains stale or unknown erasure evidence")
            tombstones.setdefault(resource_type, set()).add(digest)
        return manifest, datasets, tombstones


def _created_at(value: Any) -> datetime:
    if not isinstance(value, str):
        raise DeltaError("snapshot created_at timestamp is missing")
    try:
        parsed = datetime.fromisoformat(value.replace("Z", "+00:00"))
    except ValueError as exc:
        raise DeltaError("snapshot created_at timestamp is invalid") from exc
    if parsed.tzinfo is None:
        raise DeltaError("snapshot created_at must include a timezone")
    return parsed


def _validate_maintenance_evidence(path: Path, current_created_at: Any) -> dict[str, Any]:
    try:
        evidence = json.loads(path.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as exc:
        raise DeltaError("OLD maintenance/drain evidence is missing or invalid") from exc
    digest = evidence.pop("evidence_sha256", None)
    canonical = json.dumps(evidence, sort_keys=True, separators=(",", ":")).encode()
    if not isinstance(digest, str) or hashlib.sha256(canonical).hexdigest() != digest:
        raise DeltaError("OLD maintenance/drain evidence checksum mismatch")
    if (evidence.get("schema_version") != 1
            or evidence.get("evidence_type") != "RIS_OLD_MAINTENANCE_AND_DRAIN"
            or evidence.get("upgrade_id") != "ris-dev-old-to-ris-dev2"
            or evidence.get("status") != "FENCED_AND_DRAINED"
            or evidence.get("api_write_fence_verified") is not True
            or evidence.get("workers_paused_verified") is not True
            or evidence.get("event_sources_disabled_verified") is not True
            or evidence.get("queues_drained_verified") is not True
            or evidence.get("active_work_items") != 0
            or not re.fullmatch(r"[0-9a-f]{64}", evidence.get("approved_inventory_sha256", ""))
            or not evidence.get("functions")
            or not evidence.get("mays_orders_functions")
            or not any(row.get("role") == "MAYS_ORDERS_WRITER"
                       and row.get("reserved_concurrent_executions") == 0
                       for row in evidence["mays_orders_functions"])
            or not any(row.get("role") == "MAYS_ORDERS_WORKER"
                       and row.get("reserved_concurrent_executions") == 0
                       for row in evidence["mays_orders_functions"])
            or evidence.get("event_source_mapping_count", 0) < 1
            or evidence.get("queue_count", 0) < 1
            or evidence.get("mays_orders_event_source_mapping_count", 0) < 1
            or evidence.get("mays_orders_queue_count", 0) < 1):
        raise DeltaError("OLD maintenance/drain evidence does not prove a complete write stop and drain")
    observed = _created_at(evidence.get("observed_at"))
    if _created_at(current_created_at) < observed:
        raise DeltaError("final OLD snapshot predates technical maintenance/drain evidence")
    return {**evidence, "evidence_sha256": digest}


def _assert_no_tombstoned_data_present(datasets: dict[str, dict[str, tuple[str, dict[str, Any]]]],
                                       tombstones: dict[str, set[str]]) -> None:
    for dataset, rows in datasets.items():
        if dataset == "deletion_ledger":
            continue
        for _, record in rows.values():
            candidates = []
            if dataset == "documents":
                candidates = [record.get("source_key"), record.get("target_key")]
                resource_type = "S3_OBJECT"
                fields = ()
            else:
                resource_type = RESOURCE_TYPES.get(dataset)
                fields = TOMBSTONE_FIELDS.get(resource_type, ())
                candidates = [(resource_type, record.get(field)) for field in fields]
                if dataset == "partner_profiles":
                    candidates.append(("PROFILE_RESOURCE", record.get("resourceId")))
            refs = ([("S3_OBJECT", ref) for ref in candidates] if resource_type == "S3_OBJECT"
                    else candidates)
            if any(kind and isinstance(ref, str)
                   and resource_digest(ref) in tombstones.get(kind, set())
                   for kind, ref in refs):
                raise DeltaError(f"current snapshot still contains data covered by a deletion-ledger tombstone: {dataset}")


def build_delta(baseline: Path, current: Path, maintenance_evidence: Path) -> dict[str, Any]:
    baseline_manifest, old_sets, _ = _read_archive(baseline)
    current_manifest, new_sets, new_tombstones = _read_archive(current)
    _assert_no_tombstoned_data_present(new_sets, new_tombstones)
    identity_fields = ("upgrade_id", "source")
    if any(baseline_manifest.get(field) != current_manifest.get(field) for field in identity_fields):
        raise DeltaError("snapshot pair has different upgrade/source identity or pinned versions")
    if _created_at(current_manifest.get("created_at")) <= _created_at(baseline_manifest.get("created_at")):
        raise DeltaError("current snapshot must be strictly newer than baseline")
    fence_evidence = _validate_maintenance_evidence(
        maintenance_evidence, current_manifest.get("created_at"))

    result: dict[str, Any] = {}
    totals = {"new": 0, "changed": 0, "deleted": 0, "deletion_ledger_backed": 0, "unresolved_deletions": 0}
    for dataset in DATASETS.keys() | {"documents"}:
        before, after = old_sets[dataset], new_sets[dataset]
        new_keys = after.keys() - before.keys()
        removed_keys = before.keys() - after.keys()
        common = before.keys() & after.keys()
        changed_keys = {key for key in common if before[key][0] != after[key][0]}
        backed = unresolved = 0
        for key in removed_keys:
            old_record = before[key][1]
            if dataset == "documents":
                references = [("S3_OBJECT", old_record.get("source_key")), ("S3_OBJECT", old_record.get("target_key"))]
            else:
                resource_type = RESOURCE_TYPES.get(dataset)
                references = [(resource_type, old_record.get(field)) for field in ("applicationId", "apiProfileId", "resourceId", "workId") if resource_type and isinstance(old_record.get(field), str)]
                if dataset == "partner_profiles" and isinstance(old_record.get("resourceId"), str):
                    references.append(("PROFILE_RESOURCE", old_record["resourceId"]))
            if any(resource_digest(reference) in new_tombstones.get(resource_type, set())
                   for resource_type, reference in references if reference):
                backed += 1
            else:
                unresolved += 1
        result[dataset] = {
            "new_count": len(new_keys),
            "changed_count": len(changed_keys),
            "deleted_count": len(removed_keys),
            "deletion_ledger_backed_count": backed,
            "unresolved_deletion_count": unresolved,
            "new_keys_sha256": hashlib.sha256("".join(sorted(new_keys)).encode()).hexdigest(),
            "changed_keys_sha256": hashlib.sha256("".join(sorted(changed_keys)).encode()).hexdigest(),
            "deleted_keys_sha256": hashlib.sha256("".join(sorted(removed_keys)).encode()).hexdigest(),
        }
        totals["new"] += len(new_keys)
        totals["changed"] += len(changed_keys)
        totals["deleted"] += len(removed_keys)
        totals["deletion_ledger_backed"] += backed
        totals["unresolved_deletions"] += unresolved

    # A newly recorded deletion must survive delta application. If a ledger row
    # disappeared from the latest complete export, the pair is not reconcilable.
    old_ledger, new_ledger = old_sets["deletion_ledger"], new_sets["deletion_ledger"]
    missing_ledger_entries = len(old_ledger.keys() - new_ledger.keys())
    blocked = totals["unresolved_deletions"] > 0 or missing_ledger_entries > 0
    return {
        "schema_version": 1,
        "plan_type": "RIS_UPGRADE_DELTA_NO_WRITE",
        "baseline_archive_sha256": hashlib.sha256(baseline.read_bytes()).hexdigest(),
        "current_archive_sha256": hashlib.sha256(current.read_bytes()).hexdigest(),
        "baseline_created_at": baseline_manifest["created_at"],
        "current_created_at": current_manifest["created_at"],
        "old_maintenance_evidence_sha256": fence_evidence["evidence_sha256"],
        "old_maintenance_observed_at": fence_evidence["observed_at"],
        "counts": totals,
        "missing_prior_deletion_ledger_entries": missing_ledger_entries,
        "dataset_summary": result,
        "status": "BLOCKED_UNRESOLVED_DELETIONS" if blocked else "DELTA_CLASSIFIED_NO_WRITES",
        "writes_performed": False,
        "old_write_fence": "TECHNICALLY_VERIFIED_FROM_MAINTENANCE_EVIDENCE",
        "route_switch": "MANUAL_PARTNER_RIS_API_BASE_URL",
        "post_v2_write_rollback": "NOT_PROVEN",
        "approval_authorizes_switch": False,
    }


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--baseline", required=True, type=Path)
    parser.add_argument("--current", required=True, type=Path)
    parser.add_argument("--maintenance-evidence", required=True, type=Path)
    parser.add_argument("--output", required=True, type=Path)
    args = parser.parse_args()
    try:
        plan = build_delta(args.baseline, args.current, args.maintenance_evidence)
        args.output.write_text(json.dumps(plan, indent=2, sort_keys=True) + "\n", encoding="utf-8")
        print(json.dumps({"status": plan["status"], "counts": plan["counts"], "writes_performed": False}, sort_keys=True))
        return 0
    except (OSError, ValueError, KeyError, zipfile.BadZipFile, BackupError) as exc:
        print(f"DELTA STOP: {exc}", file=sys.stderr)
        return 2


if __name__ == "__main__":
    raise SystemExit(main())
