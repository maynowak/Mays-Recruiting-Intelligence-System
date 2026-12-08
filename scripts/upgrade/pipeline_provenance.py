"""Fail-closed provenance checks for the deployment pipeline's QA artifacts."""
from __future__ import annotations

import hashlib
import json
import os
import re
from pathlib import Path
from typing import Any

SHA1 = re.compile(r"^[0-9a-f]{40}$")
SHA256 = re.compile(r"^[0-9a-f]{64}$")


def _file_sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as stream:
        for chunk in iter(lambda: stream.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def require_source_revision(actual: str, expected: str) -> None:
    if not SHA1.fullmatch(expected) or actual != expected:
        raise ValueError(f"RIS source SHA mismatch: expected {expected}, got {actual or '<missing>'}")


def require_s3_source(manifest_path: Path, *, resolved_version_id: str,
                      expected_version_id: str, expected_ris_commit: str,
                      expected_runtime_mays_commit: str,
                      expected_candidate_mays_commit: str,
                      expected_artifact_sha256: str,
                      downloaded_object: Path | None = None,
                      source_directory: Path | None = None) -> dict[str, Any]:
    """Verify the S3 revision and the immutable source/package provenance."""
    manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
    if not expected_version_id or resolved_version_id != expected_version_id:
        raise ValueError(
            f"S3 source VersionId mismatch: expected {expected_version_id or '<missing>'}, "
            f"got {resolved_version_id or '<missing>'}"
        )
    expected = {
        "ris_source_commit": expected_ris_commit,
        "runtime_mays_orders_commit": expected_runtime_mays_commit,
        "candidate_mays_orders_commit": expected_candidate_mays_commit,
    }
    for field, value in expected.items():
        if not SHA1.fullmatch(value) or manifest.get(field) != value:
            raise ValueError(f"S3 source provenance mismatch at {field}")
    if manifest.get("runtime_pin_promoted") is not False:
        raise ValueError("S3 source must preserve the integrated runtime Mays pin")
    if manifest.get("candidate_status") != "QA_CANDIDATE_ONLY_NOT_DEPLOY_AUTHORIZATION":
        raise ValueError("S3 source candidate must remain QA-only")
    for field, filename in (
        ("runtime_mays_bundle_sha256", "mays-runtime.bundle"),
        ("candidate_mays_bundle_sha256", "mays-candidate.bundle"),
    ):
        expected_hash = str(manifest.get(field, ""))
        if not SHA256.fullmatch(expected_hash):
            raise ValueError(f"invalid S3 source bundle SHA-256: {field}")
        if source_directory is not None:
            candidate = source_directory / filename
            if not candidate.is_file() or _file_sha256(candidate) != expected_hash:
                raise ValueError(f"S3 source bundle hash mismatch: {filename}")
    if downloaded_object is not None:
        actual_hash = _file_sha256(downloaded_object)
        if not SHA256.fullmatch(expected_artifact_sha256) or actual_hash != expected_artifact_sha256:
            raise ValueError("S3 source object SHA-256 does not match approved artifact hash")
    return manifest


def verify_candidate_artifact(actual_path: Path, lock_path: Path) -> dict[str, Any]:
    actual = json.loads(actual_path.read_text(encoding="utf-8"))
    expected = json.loads(lock_path.read_text(encoding="utf-8"))
    for field in ("source_commit", "lambda_zip_sha256", "module_manifest_sha256",
                  "module_tree_sha256", "file_count", "files_sha256"):
        if actual.get(field) != expected.get(field):
            raise ValueError(f"candidate artifact lock mismatch at {field}")
    if actual.get("source_commit") != "6a52bb3c263c5bc5626be1ce9f7b7cf0e9f509c4":
        raise ValueError("candidate source is not the approved QA-only Mays commit")
    for field in ("lambda_zip_sha256", "module_manifest_sha256", "module_tree_sha256"):
        if not SHA256.fullmatch(str(actual.get(field, ""))):
            raise ValueError(f"invalid candidate artifact SHA-256: {field}")
    return actual


def verify_candidate_profiles(report_path: Path, source_revision: str) -> dict[str, Any]:
    report = json.loads(report_path.read_text(encoding="utf-8"))
    if report.get("profile") != "UPGRADE_GATE" or report.get("profile_status") != "PASS":
        raise ValueError("exact Mays candidate UPGRADE_GATE did not PASS")
    mays = report.get("mays_orders", {})
    if mays.get("expected_commit") != "6a52bb3c263c5bc5626be1ce9f7b7cf0e9f509c4":
        raise ValueError("candidate test report source commit mismatch")
    if mays.get("provenance_status") != "VERIFIED":
        raise ValueError("candidate test report provenance is not verified")
    if report.get("upgrade_candidate_status") != "CANDIDATE_TESTS_ONLY_NOT_UPGRADE_AUTHORIZATION":
        raise ValueError("candidate test report does not preserve the QA-only/non-promotion boundary")
    return {
        "profile": "UPGRADE_GATE",
        "status": "PASS",
        "source_commit": mays["expected_commit"],
        "ris_source_revision": source_revision,
        "upgrade_candidate_status": report.get("upgrade_candidate_status"),
        "groups": report.get("groups", []),
    }


def write_candidate_evidence(output: Path, *, config_path: Path, source_revision: str,
                             artifact: dict[str, Any], profile: dict[str, Any]) -> None:
    evidence = {
        "schema_version": 1,
        "status": "PASS_QA_CANDIDATE_ONLY_NOT_DEPLOY_AUTHORIZATION",
        "ris_source_revision": source_revision,
        "config_sha256": hashlib.sha256(config_path.read_bytes()).hexdigest(),
        "candidate_version_key": "upgrade_candidate_remediated_v5",
        "mays_orders_commit": artifact["source_commit"],
        "artifact": {key: artifact[key] for key in (
            "lambda_zip_sha256", "module_manifest_sha256", "module_tree_sha256", "file_count"
        )},
        "profile": profile,
        "runtime_pin_promoted": False,
    }
    output.write_text(json.dumps(evidence, indent=2, sort_keys=True) + "\n", encoding="utf-8")


def verify_candidate_evidence(evidence_path: Path, *, expected_source: str,
                              expected_config_sha256: str) -> dict[str, Any]:
    evidence = json.loads(evidence_path.read_text(encoding="utf-8"))
    require_source_revision(str(evidence.get("ris_source_revision", "")), expected_source)
    if evidence.get("status") != "PASS_QA_CANDIDATE_ONLY_NOT_DEPLOY_AUTHORIZATION":
        raise ValueError("candidate evidence did not pass its QA-only gate")
    if evidence.get("mays_orders_commit") != "6a52bb3c263c5bc5626be1ce9f7b7cf0e9f509c4":
        raise ValueError("candidate evidence Mays SHA mismatch")
    if evidence.get("candidate_version_key") != "upgrade_candidate_remediated_v5":
        raise ValueError("candidate evidence version key mismatch")
    if evidence.get("config_sha256") != expected_config_sha256:
        raise ValueError("candidate evidence configuration SHA mismatch")
    profile = evidence.get("profile", {})
    if profile.get("profile") != "UPGRADE_GATE" or profile.get("status") != "PASS":
        raise ValueError("candidate evidence lacks a passing UPGRADE_GATE")
    if evidence.get("runtime_pin_promoted") is not False:
        raise ValueError("QA candidate must not promote the active runtime pin")
    return evidence


def source_revision_from_environment() -> str:
    return os.environ.get("CODEBUILD_RESOLVED_SOURCE_VERSION", "")
