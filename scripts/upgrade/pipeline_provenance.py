"""Fail-closed provenance checks for the deployment pipeline's QA artifacts."""
from __future__ import annotations

from datetime import datetime
import hashlib
import json
import os
import re
from pathlib import Path
from typing import Any

SHA1 = re.compile(r"^[0-9a-f]{40}$")
SHA256 = re.compile(r"^[0-9a-f]{64}$")
CANDIDATE_HASH_POLICY = "CANONICALIZED_GENERATED_AT_V1"
_CANONICAL_GENERATED_AT = "<NORMALIZED_GENERATED_AT>"


def _file_sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as stream:
        for chunk in iter(lambda: stream.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def require_source_revision(actual: str, expected: str) -> None:
    if not SHA1.fullmatch(expected) or actual != expected:
        raise ValueError(f"RIS source SHA mismatch: expected {expected}, got {actual or '<missing>'}")


def _canonical_manifest_bytes(path: Path) -> tuple[bytes, str]:
    """Normalize only generated_at, requiring every other source byte canonical."""
    raw = path.read_bytes()

    def object_without_duplicate_keys(pairs: list[tuple[str, Any]]) -> dict[str, Any]:
        result: dict[str, Any] = {}
        for key, value in pairs:
            if key in result:
                raise ValueError(f"duplicate manifest JSON key: {key}")
            result[key] = value
        return result

    try:
        manifest = json.loads(
            raw.decode("utf-8"), object_pairs_hook=object_without_duplicate_keys,
            parse_constant=lambda value: (_ for _ in ()).throw(ValueError(f"invalid JSON constant: {value}")),
        )
    except (UnicodeDecodeError, json.JSONDecodeError) as exc:
        raise ValueError("candidate module manifest has invalid generated_at metadata") from exc
    if not isinstance(manifest, dict):
        raise ValueError("candidate module manifest must be a JSON object")
    builder_bytes = (json.dumps(manifest, indent=2, ensure_ascii=False, allow_nan=False) + "\n").encode("utf-8")
    if raw != builder_bytes:
        raise ValueError("candidate module manifest is not in canonical builder serialization")
    generated_at = manifest.get("generated_at")
    if not isinstance(generated_at, str):
        raise ValueError("candidate module manifest generated_at metadata is invalid")
    try:
        parsed = datetime.fromisoformat(generated_at)
    except ValueError as exc:
        raise ValueError("candidate module manifest generated_at metadata is invalid") from exc
    if parsed.tzinfo is None or parsed.utcoffset() is None:
        raise ValueError("candidate module manifest generated_at must include a timezone")
    if parsed.isoformat(timespec="seconds") != generated_at:
        raise ValueError("candidate module manifest generated_at must use canonical second precision")
    manifest["generated_at"] = _CANONICAL_GENERATED_AT
    canonical = (json.dumps(manifest, indent=2, ensure_ascii=False, allow_nan=False) + "\n").encode("utf-8")
    return canonical, hashlib.sha256(raw).hexdigest()


def candidate_artifact_hashes(module_root: Path) -> dict[str, Any]:
    """Hash the full generated artifact, canonicalizing only generated_at.

    The raw manifest digest remains in the evidence. All other file bytes,
    paths, file count, ZIP bytes, and source provenance remain exact.
    """
    root = Path(module_root).resolve()
    if not root.is_dir():
        raise ValueError(f"candidate module directory does not exist: {root}")
    manifest_path = root / "module-builder.manifest.json"
    if not manifest_path.is_file():
        raise ValueError("candidate module manifest is missing")
    files: dict[str, str] = {}
    tree = hashlib.sha256()
    raw_manifest_sha256 = ""
    for path in sorted(root.rglob("*")):
        if path.is_symlink():
            raise ValueError(f"unexpected symlink in generated candidate: {path}")
        if not path.is_file():
            continue
        relative = path.relative_to(root).as_posix()
        content = path.read_bytes()
        if relative == "module-builder.manifest.json":
            content, raw_manifest_sha256 = _canonical_manifest_bytes(path)
        digest = hashlib.sha256(content).hexdigest()
        files[relative] = digest
        tree.update(relative.encode("utf-8") + b"\0" + bytes.fromhex(digest))
    manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
    source_commit = manifest.get("source", {}).get("commit")
    if not isinstance(source_commit, str) or not SHA1.fullmatch(source_commit):
        raise ValueError("candidate module manifest source commit is invalid")
    declared_zip_sha = manifest.get("artifacts_sha256", {}).get("lambda/dist/lambda.zip")
    zip_path = root / "lambda" / "dist" / "lambda.zip"
    if not isinstance(declared_zip_sha, str) or not SHA256.fullmatch(declared_zip_sha):
        raise ValueError("candidate module manifest Lambda ZIP SHA-256 is invalid")
    if not zip_path.is_file() or _file_sha256(zip_path) != declared_zip_sha:
        raise ValueError("candidate module manifest Lambda ZIP hash does not match artifact bytes")
    return {
        "hash_policy": CANDIDATE_HASH_POLICY,
        "source_commit": source_commit,
        "lambda_zip_sha256": declared_zip_sha,
        "module_manifest_sha256": files["module-builder.manifest.json"],
        "raw_module_manifest_sha256": raw_manifest_sha256,
        "module_tree_sha256": tree.hexdigest(),
        "file_count": len(files),
        "files_sha256": files,
    }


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
    fields = ["source_commit", "lambda_zip_sha256", "module_manifest_sha256",
              "module_tree_sha256", "file_count", "files_sha256"]
    if expected.get("hash_policy") is not None:
        fields.append("hash_policy")
    for field in fields:
        if actual.get(field) != expected.get(field):
            raise ValueError(f"candidate artifact lock mismatch at {field}")
    if expected.get("hash_policy") not in (None, CANDIDATE_HASH_POLICY):
        raise ValueError("candidate artifact lock uses an unsupported hash policy")
    if expected.get("hash_policy") == CANDIDATE_HASH_POLICY and (
        actual.get("hash_policy") != CANDIDATE_HASH_POLICY
        or not SHA256.fullmatch(str(actual.get("raw_module_manifest_sha256", "")))
    ):
        raise ValueError("candidate raw module manifest SHA-256 is missing or invalid")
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
            "lambda_zip_sha256", "module_manifest_sha256", "raw_module_manifest_sha256",
            "module_tree_sha256", "file_count"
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
    if not SHA256.fullmatch(str(evidence.get("artifact", {}).get("raw_module_manifest_sha256", ""))):
        raise ValueError("candidate evidence lacks a valid raw module manifest digest")
    return evidence


def source_revision_from_environment() -> str:
    return os.environ.get("CODEBUILD_RESOLVED_SOURCE_VERSION", "")
