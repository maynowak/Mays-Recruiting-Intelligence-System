import json
import hashlib
import tempfile
import unittest
import zipfile
from pathlib import Path

from scripts.upgrade.backup import BackupError, create_backup, unpack_snapshot, verify_backup
from scripts.upgrade.preflight import ROOT


SOURCE_VERSION = "28376f7febc9d8f681234c059f23b49ee0330032"


def make_snapshot(root: Path):
    (root / "partner_data").mkdir(parents=True)
    (root / "consents").mkdir()
    (root / "results").mkdir()
    (root / "documents").mkdir()
    snapshot = {
        "schema_version": 1,
        "source_installation": "ris-dev-old",
        "source_versions": {
            "ris_git_commit": SOURCE_VERSION,
            "mays_orders_commit": "5cf50a0a8e4221348c264c59432ff4c8dc580c8b",
            "jobsearch_commit": "29d8b730bb0660d48d1ba774c773e88d9aa7142e",
        },
        "datasets": {},
    }
    for path in (
        "partner_data/partner_applications.jsonl",
        "partner_data/api_profiles.jsonl",
        "partner_data/partner_profiles.jsonl",
        "partner_data/applications.jsonl",
        "consents/consents.jsonl",
        "deletion_ledger.jsonl",
    ):
        target = root / path
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_text("", encoding="utf-8")
    (root / "partner_data/partner_applications.jsonl").write_text(
        json.dumps({"applicationId": "synthetic-partner", "tenantId": "tenant-synthetic", "ownerUserId": "owner-synthetic", "status": "INACTIVE"}) + "\n", encoding="utf-8")
    (root / "consents/consents.jsonl").write_text(
        json.dumps({"scopeKey": "synthetic-scope", "entityKey": "CONSENT#1", "tenantId": "tenant-synthetic", "userId": "owner-synthetic", "status": "GRANTED"}) + "\n", encoding="utf-8")
    (root / "deletion_ledger.jsonl").write_text("", encoding="utf-8")
    (root / "results/work_items.jsonl").write_text("\n".join([
        json.dumps({"workId": "done-1", "tenantId": "tenant-synthetic", "userId": "owner-synthetic", "status": "COMPLETED", "result": {"score": 42}}),
        json.dumps({"workId": "running-1", "status": "RUNNING", "payload": "exclude"}),
        json.dumps({"workId": "queued-1", "status": "QUEUED", "payload": "exclude"}),
    ]) + "\n", encoding="utf-8")
    (root / "documents/synthetic-document.pdf").write_bytes(b"synthetic document bytes")
    # This file represents queued SQS content; the backup routine must not read it.
    (root / "queue_payloads.jsonl").write_text('{"message":"must-not-appear"}\n', encoding="utf-8")
    dataset_paths = {
        "partner_applications": "partner_data/partner_applications.jsonl",
        "api_profiles": "partner_data/api_profiles.jsonl",
        "partner_profiles": "partner_data/partner_profiles.jsonl",
        "applications": "partner_data/applications.jsonl",
        "consents": "consents/consents.jsonl",
        "work_items": "results/work_items.jsonl",
        "deletion_ledger": "deletion_ledger.jsonl",
    }
    for name, relative in dataset_paths.items():
        data_path = root / relative
        raw = data_path.read_bytes()
        records = [line for line in raw.splitlines() if line.strip()]
        snapshot["datasets"][name] = {
            "complete": True,
            "path": relative,
            "record_count": len(records),
            "sha256": hashlib.sha256(raw).hexdigest(),
        }
    document = root / "documents/synthetic-document.pdf"
    doc_bytes = document.read_bytes()
    snapshot["datasets"]["documents"] = {
        "complete": True,
        "files": [{
            "path": "synthetic-document.pdf",
            "tenantId": "tenant-synthetic",
            "userId": "owner-synthetic",
            "source_key": "tenant/tenant-synthetic/users/owner-synthetic/documents/doc-synthetic",
            "target_key": "tenant/tenant-synthetic/users/owner-synthetic/documents/doc-synthetic",
            "size_bytes": len(doc_bytes),
            "sha256": hashlib.sha256(doc_bytes).hexdigest(),
        }],
    }
    (root / "snapshot.json").write_text(json.dumps(snapshot), encoding="utf-8")


class UpgradeBackupTests(unittest.TestCase):
    def test_backup_manifest_checksums_and_exact_scope(self):
        with tempfile.TemporaryDirectory() as temp:
            base = Path(temp)
            source = base / "snapshot"
            source.mkdir()
            make_snapshot(source)
            archive = base / "backup.zip"
            sidecar = create_backup(
                source, archive, config_path=ROOT / "upgrade/config.json",
                created_at="2026-12-07T08:00:00Z",
            )
            self.assertEqual(sidecar["source_version"], SOURCE_VERSION)
            verification = verify_backup(archive)
            self.assertEqual(verification["status"], "VERIFIED")
            with zipfile.ZipFile(archive) as zipped:
                names = set(zipped.namelist())
                self.assertIn("manifest.json", names)
                self.assertIn("documents/synthetic-document.pdf", names)
                self.assertNotIn("queue_payloads.jsonl", names)
                manifest = json.loads(zipped.read("manifest.json"))
                completed = zipped.read("results/completed_results.jsonl").decode()
                self.assertIn("done-1", completed)
                self.assertNotIn("running-1", completed)
                self.assertNotIn("queued-1", completed)
                self.assertEqual(manifest["data_scope"]["excluded_noncompleted_work_items"], 2)
                self.assertIn("deletion_ledger", manifest["data_scope"]["included"])

    def test_refuses_unpinned_snapshot_and_secret_fields(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp) / "snapshot"
            root.mkdir()
            make_snapshot(root)
            snapshot = json.loads((root / "snapshot.json").read_text())
            snapshot["source_versions"]["ris_git_commit"] = "0" * 40
            (root / "snapshot.json").write_text(json.dumps(snapshot), encoding="utf-8")
            with self.assertRaisesRegex(BackupError, "source version"):
                create_backup(root, Path(temp) / "bad.zip")
            snapshot["source_versions"]["ris_git_commit"] = SOURCE_VERSION
            (root / "snapshot.json").write_text(json.dumps(snapshot), encoding="utf-8")
            (root / "partner_data/api_profiles.jsonl").write_text(
                json.dumps({"apiProfileId": "synthetic", "clientSecret": "not-allowed"}) + "\n", encoding="utf-8")
            with self.assertRaisesRegex(BackupError, "secret-like"):
                create_backup(root, Path(temp) / "bad.zip")

    def test_refuses_incomplete_dataset_and_document_checksums(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp) / "snapshot"
            root.mkdir()
            make_snapshot(root)
            snapshot_path = root / "snapshot.json"
            snapshot = json.loads(snapshot_path.read_text(encoding="utf-8"))
            snapshot["datasets"]["applications"]["complete"] = False
            snapshot_path.write_text(json.dumps(snapshot), encoding="utf-8")
            with self.assertRaisesRegex(BackupError, "not marked complete"):
                create_backup(root, Path(temp) / "incomplete.zip")
            snapshot["datasets"]["applications"]["complete"] = True
            snapshot_path.write_text(json.dumps(snapshot), encoding="utf-8")
            (root / "documents/synthetic-document.pdf").write_bytes(b"changed after export")
            with self.assertRaisesRegex(BackupError, "document export checksum"):
                create_backup(root, Path(temp) / "changed.zip")

    def test_archive_tampering_is_detected(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp) / "snapshot"
            root.mkdir()
            make_snapshot(root)
            archive = Path(temp) / "backup.zip"
            create_backup(root, archive)
            archive.write_bytes(archive.read_bytes() + b"tampered")
            with self.assertRaises(BackupError):
                verify_backup(archive)

    def test_refuses_to_overwrite_an_existing_backup(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp) / "snapshot"
            root.mkdir()
            make_snapshot(root)
            archive = Path(temp) / "backup.zip"
            create_backup(root, archive)
            with self.assertRaisesRegex(BackupError, "overwrite"):
                create_backup(root, archive)

    def test_snapshot_zip_unpack_rejects_traversal(self):
        with tempfile.TemporaryDirectory() as temp:
            base = Path(temp)
            archive = base / "snapshot.zip"
            with zipfile.ZipFile(archive, "w") as zipped:
                zipped.writestr("../escape.txt", "bad")
            with self.assertRaises(BackupError):
                unpack_snapshot(archive, base / "output")
            self.assertFalse((base / "escape.txt").exists())

    def test_snapshot_zip_requires_the_pinned_digest(self):
        with tempfile.TemporaryDirectory() as temp:
            base = Path(temp)
            archive = base / "snapshot.zip"
            with zipfile.ZipFile(archive, "w") as zipped:
                zipped.writestr("snapshot.json", "{}")
            digest = hashlib.sha256(archive.read_bytes()).hexdigest()
            unpack_snapshot(archive, base / "good", expected_sha256=digest)
            with self.assertRaisesRegex(BackupError, "approved input digest"):
                unpack_snapshot(archive, base / "bad", expected_sha256="0" * 64)


if __name__ == "__main__":
    unittest.main()
