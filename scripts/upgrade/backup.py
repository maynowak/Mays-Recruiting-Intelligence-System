"""Create/verify a local, checksummed RIS upgrade backup from an exported snapshot.

This utility has no AWS SDK or network integration. It never writes source data
or credentials to stdout. Its output is sensitive and belongs on an encrypted,
access-controlled local volume.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import os
import re
import sys
import tempfile
import zipfile
import stat
from datetime import datetime, timezone
from pathlib import Path, PurePosixPath
from typing import Any, Iterable

from scripts.upgrade.preflight import ROOT, load_config

SCHEMA_VERSION = 1
PARTNER_FILES = (
    "partner_data/partner_applications.jsonl",
    "partner_data/api_profiles.jsonl",
    "partner_data/partner_profiles.jsonl",
    "partner_data/applications.jsonl",
)
CONSENT_FILE = "consents/consents.jsonl"
WORK_ITEMS_FILE = "results/work_items.jsonl"
LEDGER_FILE = "deletion_ledger.jsonl"
DOCS_DIR = "documents"
DATASET_PATHS = {
    "partner_applications": "partner_data/partner_applications.jsonl",
    "api_profiles": "partner_data/api_profiles.jsonl",
    "partner_profiles": "partner_data/partner_profiles.jsonl",
    "applications": "partner_data/applications.jsonl",
    "consents": CONSENT_FILE,
    "work_items": WORK_ITEMS_FILE,
    "deletion_ledger": LEDGER_FILE,
}
SECRET_FIELD = re.compile(r"secret|password|token|credential|authorization|private.?key|access.?key|refresh", re.I)


class BackupError(ValueError):
    """Invalid or incomplete source snapshot; no backup was produced."""


def _sha256(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def _sha256_file(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for chunk in iter(lambda: handle.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def _canonical_line(value: Any) -> bytes:
    return (json.dumps(value, sort_keys=True, separators=(",", ":"), ensure_ascii=False) + "\n").encode("utf-8")


def _reject_secret_fields(value: Any, path: str = "record") -> None:
    if isinstance(value, dict):
        for key, child in value.items():
            if SECRET_FIELD.search(str(key)):
                raise BackupError("snapshot contains a credential/secret-like field; export stopped")
            _reject_secret_fields(child, path)
    elif isinstance(value, list):
        for child in value:
            _reject_secret_fields(child, path)


def _read_jsonl(path: Path, *, required: bool = True) -> list[dict[str, Any]]:
    if path.is_symlink():
        raise BackupError("snapshot dataset must not be a symlink")
    if not path.is_file():
        if required:
            raise BackupError(f"required snapshot dataset is missing: {path.name}")
        return []
    records: list[dict[str, Any]] = []
    try:
        for line_number, line in enumerate(path.read_text(encoding="utf-8").splitlines(), 1):
            if not line.strip():
                continue
            item = json.loads(line)
            if not isinstance(item, dict):
                raise BackupError(f"dataset row {line_number} is not a JSON object")
            _reject_secret_fields(item)
            records.append(item)
    except (UnicodeDecodeError, json.JSONDecodeError) as exc:
        raise BackupError("snapshot JSONL is invalid") from exc
    return records


def _archive_path(path: str) -> str:
    pure = PurePosixPath(path.replace("\\", "/"))
    if pure.is_absolute() or any(part in ("", ".", "..") for part in pure.parts):
        raise BackupError("snapshot contains an unsafe path")
    return pure.as_posix()


def _jsonl_payload(records: Iterable[dict[str, Any]]) -> bytes:
    lines = sorted(_canonical_line(record) for record in records)
    return b"".join(lines)


def create_backup(
    input_dir: Path,
    output_zip: Path,
    *,
    config_path: Path = ROOT / "upgrade/config.json",
    created_at: str | None = None,
    source_bundle_sha256: str | None = None,
) -> dict[str, Any]:
    config = load_config(config_path)
    source = config["source"]
    input_dir = input_dir.resolve()
    output_zip = output_zip.resolve()
    if not input_dir.is_dir():
        raise BackupError("local exported snapshot directory does not exist")
    if input_dir == output_zip or input_dir in output_zip.parents:
        raise BackupError("backup output must be outside the snapshot input directory")
    sidecar_path = output_zip.with_suffix(output_zip.suffix + ".manifest.json")
    if output_zip.exists() or sidecar_path.exists():
        raise BackupError("refusing to overwrite an existing backup artifact")

    snapshot_path = input_dir / "snapshot.json"
    if snapshot_path.is_symlink():
        raise BackupError("snapshot manifest must not be a symlink")
    try:
        snapshot = json.loads(snapshot_path.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as exc:
        raise BackupError("snapshot.json is missing or invalid") from exc
    if snapshot.get("schema_version") != 1 or snapshot.get("source_installation") != source["installation"]:
        raise BackupError("snapshot schema/source installation mismatch")
    if set(snapshot) != {"schema_version", "source_installation", "source_versions", "datasets"}:
        raise BackupError("snapshot manifest contains undeclared fields")
    expected_source_versions = {
        "ris_git_commit": source["ris_git_commit"],
        "mays_orders_commit": source["mays_orders_commit"],
        "jobsearch_commit": source["jobsearch_commit"],
    }
    if snapshot.get("source_versions") != expected_source_versions:
        raise BackupError("snapshot source versions do not match all pinned OLD components")
    if source_bundle_sha256 is not None and not re.fullmatch(r"[0-9a-f]{64}", source_bundle_sha256):
        raise BackupError("source bundle digest must be a full lowercase SHA-256")
    datasets = snapshot.get("datasets")
    if not isinstance(datasets, dict) or set(datasets) != set(DATASET_PATHS) | {"documents"}:
        raise BackupError("snapshot must enumerate exactly the required data categories")

    def verify_dataset(name: str, expected_path: str, records: list[dict[str, Any]]) -> None:
        descriptor = datasets.get(name)
        path = input_dir / expected_path
        if not isinstance(descriptor, dict) or descriptor.get("complete") is not True:
            raise BackupError("source export is not marked complete")
        if descriptor.get("path") != expected_path:
            raise BackupError("source export path does not match the declared contract")
        raw = path.read_bytes()
        if descriptor.get("record_count") != len(records) or descriptor.get("sha256") != _sha256(raw):
            raise BackupError("source export count/checksum verification failed")

    source_record_sets = {
        name: _read_jsonl(input_dir / relative)
        for name, relative in DATASET_PATHS.items()
    }
    for name, relative in DATASET_PATHS.items():
        verify_dataset(name, relative, source_record_sets[name])

    payloads: dict[str, bytes] = {}
    counts: dict[str, int] = {}
    for relative in PARTNER_FILES:
        dataset_name = Path(relative).stem
        records = source_record_sets[dataset_name]
        payloads[relative] = _jsonl_payload(records)
        counts[relative] = len(records)
    consents = source_record_sets["consents"]
    payloads[CONSENT_FILE] = _jsonl_payload(consents)
    counts[CONSENT_FILE] = len(consents)

    work_items = source_record_sets["work_items"]
    completed = [item for item in work_items if item.get("status") == "COMPLETED"]
    payloads["results/completed_results.jsonl"] = _jsonl_payload(completed)
    counts["results/completed_results.jsonl"] = len(completed)
    # Running, queued, failed, cancelled and unknown statuses are intentionally
    # excluded; queue data is never read by this routine.
    excluded_work_count = len(work_items) - len(completed)

    ledger = source_record_sets["deletion_ledger"]
    payloads[LEDGER_FILE] = _jsonl_payload(ledger)
    counts[LEDGER_FILE] = len(ledger)

    docs_root = input_dir / DOCS_DIR
    if docs_root.is_symlink() or not docs_root.is_dir():
        raise BackupError("required documents directory is missing (an empty directory is valid)")
    doc_files = sorted(docs_root.rglob("*"))
    actual_document_files: set[str] = set()
    for file_path in doc_files:
        if file_path.is_symlink():
            raise BackupError("snapshot documents must not contain symlinks")
        if not file_path.is_file():
            continue
        relative = file_path.relative_to(docs_root).as_posix()
        archive_name = _archive_path(f"documents/{relative}")
        actual_document_files.add(relative)
        try:
            payloads[archive_name] = file_path.read_bytes()
        except OSError as exc:
            raise BackupError("a document could not be read") from exc
    doc_descriptor = datasets["documents"]
    declared_docs = doc_descriptor.get("files") if isinstance(doc_descriptor, dict) else None
    if not isinstance(doc_descriptor, dict) or doc_descriptor.get("complete") is not True or not isinstance(declared_docs, list):
        raise BackupError("document export is not marked complete")
    expected_document_files: set[str] = set()
    for document in declared_docs:
        if not isinstance(document, dict) or not isinstance(document.get("path"), str):
            raise BackupError("document export manifest is invalid")
        relative = _archive_path(document["path"])
        target = docs_root / Path(*PurePosixPath(relative).parts)
        if not target.is_file() or target.is_symlink():
            raise BackupError("a declared document is unavailable")
        data = target.read_bytes()
        if document.get("size_bytes") != len(data) or document.get("sha256") != _sha256(data):
            raise BackupError("document export checksum verification failed")
        tenant_id = document.get("tenantId")
        user_id = document.get("userId")
        source_key = document.get("source_key")
        target_key = document.get("target_key")
        if (not isinstance(tenant_id, str) or not tenant_id
                or not isinstance(user_id, str) or not user_id
                or not isinstance(source_key, str)
                or not source_key.startswith(f"tenant/{tenant_id}/users/{user_id}/documents/")
                or not isinstance(target_key, str)
                or not target_key.startswith(f"tenant/{tenant_id}/users/{user_id}/documents/")
                or target_key.endswith("/") or ".." in PurePosixPath(target_key).parts):
            raise BackupError("document export requires an explicit tenant/owner mapping and tenant-scoped target key")
        expected_document_files.add(relative)
        document_mapping = {"tenantId": tenant_id, "userId": user_id, "source_key": source_key, "target_key": target_key}
        payloads[f"document-metadata/{relative}.json"] = _canonical_line(document_mapping)
    if len(expected_document_files) != len(declared_docs) or expected_document_files != actual_document_files:
        raise BackupError("document export is incomplete or contains undeclared files")
    counts["documents"] = sum(1 for path in payloads if path.startswith("documents/") and not path.startswith("document-metadata/"))

    stamp = created_at or datetime.now(timezone.utc).isoformat(timespec="seconds").replace("+00:00", "Z")
    try:
        parsed = datetime.fromisoformat(stamp.replace("Z", "+00:00"))
    except ValueError as exc:
        raise BackupError("created_at must be an ISO-8601 timestamp") from exc
    if parsed.tzinfo is None:
        raise BackupError("created_at must include a timezone")

    file_entries = [
        {"path": name, "sha256": _sha256(data), "size_bytes": len(data), "record_count": counts.get(name)}
        for name, data in sorted(payloads.items())
    ]
    manifest = {
        "schema_version": SCHEMA_VERSION,
        "manifest_type": "RIS_UPGRADE_BACKUP",
        "upgrade_id": config["upgrade_id"],
        "created_at": stamp,
        "source_snapshot_sha256": _sha256(snapshot_path.read_bytes()),
        "source_bundle_sha256": source_bundle_sha256,
        "source": {
            "installation": source["installation"],
            "project_name": source["project_name"],
            "ris_git_commit": source["ris_git_commit"],
            "mays_orders_commit": source["mays_orders_commit"],
            "jobsearch_commit": source["jobsearch_commit"],
            "identity_policy": "PRESERVE_EXISTING_BY_REFERENCE; NO_IDENTITY_EXPORT",
        },
        "data_scope": {
            "included": ["partner_data", "documents", "consents", "completed_results", "deletion_ledger"],
            "excluded": ["identity", "credentials", "secrets", "privacy_receipt_journal", "running_work_items", "queue_contents", "orders_service_data"],
            "excluded_noncompleted_work_items": excluded_work_count,
            "completed_status": "COMPLETED",
        },
        "counts": counts,
        "files": file_entries,
    }
    manifest_bytes = (json.dumps(manifest, indent=2, sort_keys=True, ensure_ascii=False) + "\n").encode("utf-8")

    output_zip.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.NamedTemporaryFile(prefix=".ris-upgrade-backup-", suffix=".zip", dir=output_zip.parent, delete=False) as temp:
        temp_path = Path(temp.name)
    try:
        with zipfile.ZipFile(temp_path, "w", compression=zipfile.ZIP_DEFLATED, compresslevel=6) as archive:
            for name, data in sorted(payloads.items()):
                info = zipfile.ZipInfo(name, date_time=(1980, 1, 1, 0, 0, 0))
                info.compress_type = zipfile.ZIP_DEFLATED
                info.external_attr = 0o600 << 16
                archive.writestr(info, data)
            info = zipfile.ZipInfo("manifest.json", date_time=(1980, 1, 1, 0, 0, 0))
            info.compress_type = zipfile.ZIP_DEFLATED
            info.external_attr = 0o600 << 16
            archive.writestr(info, manifest_bytes)
        os.replace(temp_path, output_zip)
    finally:
        if temp_path.exists():
            temp_path.unlink()

    archive_hash = _sha256_file(output_zip)
    sidecar = {
        "schema_version": SCHEMA_VERSION,
        "manifest_type": "RIS_UPGRADE_BACKUP_CHECKSUM",
        "archive_sha256": archive_hash,
        "manifest_sha256": _sha256(manifest_bytes),
        "source_version": source["ris_git_commit"],
    }
    sidecar_bytes = (json.dumps(sidecar, indent=2, sort_keys=True) + "\n").encode("utf-8")
    sidecar_path.write_bytes(sidecar_bytes)
    if os.name != "nt":
        output_zip.chmod(0o600)
        sidecar_path.chmod(0o600)
    return sidecar


def verify_backup(archive_path: Path, sidecar_path: Path | None = None) -> dict[str, Any]:
    sidecar_path = sidecar_path or archive_path.with_suffix(archive_path.suffix + ".manifest.json")
    try:
        sidecar = json.loads(sidecar_path.read_text(encoding="utf-8"))
        with zipfile.ZipFile(archive_path) as archive:
            manifest_bytes = archive.read("manifest.json")
            manifest = json.loads(manifest_bytes)
            names = archive.namelist()
            expected_names = {"manifest.json", *(entry["path"] for entry in manifest["files"])}
            if len(names) != len(set(names)) or set(names) != expected_names:
                raise BackupError("backup archive contains missing, duplicate, or undeclared entries")
            for entry in manifest["files"]:
                data = archive.read(entry["path"])
                if len(data) != entry["size_bytes"] or _sha256(data) != entry["sha256"]:
                    raise BackupError("backup payload checksum mismatch")
    except (OSError, KeyError, zipfile.BadZipFile, json.JSONDecodeError) as exc:
        raise BackupError("backup archive or checksum manifest is invalid") from exc
    if sidecar.get("schema_version") != SCHEMA_VERSION:
        raise BackupError("unsupported backup checksum manifest")
    if sidecar.get("manifest_type") != "RIS_UPGRADE_BACKUP_CHECKSUM" or manifest.get("manifest_type") != "RIS_UPGRADE_BACKUP":
        raise BackupError("backup manifest type mismatch")
    if _sha256_file(archive_path) != sidecar.get("archive_sha256"):
        raise BackupError("archive SHA-256 mismatch")
    if _sha256(manifest_bytes) != sidecar.get("manifest_sha256"):
        raise BackupError("embedded manifest SHA-256 mismatch")
    if manifest.get("schema_version") != SCHEMA_VERSION or manifest.get("source", {}).get("ris_git_commit") != sidecar.get("source_version"):
        raise BackupError("backup manifest source/schema mismatch")
    return {"status": "VERIFIED", "archive_sha256": sidecar["archive_sha256"], "files_verified": len(manifest["files"])}


def unpack_snapshot(archive_path: Path, output_dir: Path, expected_sha256: str | None = None) -> None:
    """Safely unpack the one S3-input ZIP artifact; reject links/path traversal."""
    output_dir = output_dir.resolve()
    if expected_sha256 is not None:
        if not re.fullmatch(r"[0-9a-f]{64}", expected_sha256) or _sha256_file(archive_path) != expected_sha256:
            raise BackupError("snapshot ZIP checksum does not match the approved input digest")
    if output_dir.exists() and any(output_dir.iterdir()):
        raise BackupError("snapshot extraction directory must be empty")
    output_dir.mkdir(parents=True, exist_ok=True)
    seen: set[str] = set()
    try:
        with zipfile.ZipFile(archive_path) as archive:
            for info in archive.infolist():
                if info.is_dir():
                    continue
                name = _archive_path(info.filename)
                mode = (info.external_attr >> 16) & 0xFFFF
                if re.match(r"^[A-Za-z]:", name) or (mode and stat.S_ISLNK(mode)):
                    raise BackupError("snapshot archive must not contain symlinks")
                if name in seen:
                    raise BackupError("snapshot archive contains duplicate paths")
                seen.add(name)
                destination = (output_dir / Path(*PurePosixPath(name).parts)).resolve()
                if output_dir not in destination.parents:
                    raise BackupError("snapshot archive contains an unsafe path")
                destination.parent.mkdir(parents=True, exist_ok=True)
                with archive.open(info) as source, destination.open("wb") as target:
                    while chunk := source.read(1024 * 1024):
                        target.write(chunk)
    except (OSError, RuntimeError, NotImplementedError, zipfile.BadZipFile) as exc:
        raise BackupError("snapshot input ZIP is invalid") from exc


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    subparsers = parser.add_subparsers(dest="command", required=True)
    create = subparsers.add_parser("create", help="create a local backup from a pre-exported snapshot")
    create.add_argument("--input-dir", required=True, type=Path)
    create.add_argument("--output", required=True, type=Path)
    create.add_argument("--config", type=Path, default=ROOT / "upgrade/config.json")
    create.add_argument("--source-bundle-sha256")
    create.add_argument("--ack-sensitive-output", action="store_true", help="confirm output is on an approved encrypted local volume")
    verify = subparsers.add_parser("verify", help="verify archive and all recorded checksums")
    verify.add_argument("--archive", required=True, type=Path)
    verify.add_argument("--manifest", type=Path)
    unpack = subparsers.add_parser("unpack", help="safely unpack an exported snapshot ZIP")
    unpack.add_argument("--archive", required=True, type=Path)
    unpack.add_argument("--output-dir", required=True, type=Path)
    unpack.add_argument("--expected-sha256")
    args = parser.parse_args()
    try:
        if args.command == "create":
            if not args.ack_sensitive_output:
                raise BackupError("refusing sensitive output without --ack-sensitive-output")
            result = create_backup(
                args.input_dir, args.output, config_path=args.config,
                source_bundle_sha256=args.source_bundle_sha256,
            )
        elif args.command == "verify":
            result = verify_backup(args.archive, args.manifest)
        else:
            unpack_snapshot(args.archive, args.output_dir, args.expected_sha256)
            result = {"status": "SNAPSHOT_UNPACKED"}
        print(json.dumps(result, sort_keys=True))
        return 0
    except (OSError, BackupError, ValueError) as exc:
        print(f"BACKUP STOP: {exc}", file=sys.stderr)
        return 2


if __name__ == "__main__":
    raise SystemExit(main())
