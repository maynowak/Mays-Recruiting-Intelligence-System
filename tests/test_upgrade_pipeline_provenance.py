import json
from pathlib import Path
from tempfile import TemporaryDirectory

import pytest

from scripts.upgrade.pipeline_provenance import (
    CANDIDATE_HASH_POLICY,
    candidate_artifact_hashes,
    require_s3_source,
    require_source_revision,
    verify_candidate_artifact,
    verify_candidate_evidence,
    verify_candidate_profiles,
    write_candidate_evidence,
)


ROOT = Path(__file__).resolve().parents[1]
EXPECTED_RIS = "82cfee9987293fe33aa596ddc31cae26f2b6d095"
EXPECTED_MAYS = "6a52bb3c263c5bc5626be1ce9f7b7cf0e9f509c4"


def test_source_sha_guard_fails_closed():
    require_source_revision(EXPECTED_RIS, EXPECTED_RIS)
    with pytest.raises(ValueError, match="RIS source SHA mismatch"):
        require_source_revision("b" * 40, EXPECTED_RIS)
    with pytest.raises(ValueError, match="RIS source SHA mismatch"):
        require_source_revision(EXPECTED_RIS, "short")


def test_s3_source_requires_exact_version_commits_and_all_artifact_hashes():
    with TemporaryDirectory() as temp:
        root = Path(temp)
        raw_object = root / "source.zip"
        raw_object.write_bytes(b"versioned-source-archive")
        runtime = root / "mays-runtime.bundle"
        candidate = root / "mays-candidate.bundle"
        runtime.write_bytes(b"runtime-bundle")
        candidate.write_bytes(b"candidate-bundle")
        import hashlib
        manifest = {
            "schema_version": 1,
            "ris_source_commit": EXPECTED_RIS,
            "runtime_mays_orders_commit": "db4f9e79980443de1cd3d5b688a33c0cf0eb771f",
            "candidate_mays_orders_commit": EXPECTED_MAYS,
            "runtime_mays_bundle_sha256": hashlib.sha256(runtime.read_bytes()).hexdigest(),
            "candidate_mays_bundle_sha256": hashlib.sha256(candidate.read_bytes()).hexdigest(),
            "runtime_pin_promoted": False,
            "candidate_status": "QA_CANDIDATE_ONLY_NOT_DEPLOY_AUTHORIZATION",
        }
        manifest_path = root / "ris-source-manifest.json"
        manifest_path.write_text(json.dumps(manifest), encoding="utf-8")
        kwargs = dict(
            manifest_path=manifest_path,
            resolved_version_id="approved-version-id",
            expected_version_id="approved-version-id",
            expected_ris_commit=EXPECTED_RIS,
            expected_runtime_mays_commit=manifest["runtime_mays_orders_commit"],
            expected_candidate_mays_commit=EXPECTED_MAYS,
            expected_artifact_sha256=hashlib.sha256(raw_object.read_bytes()).hexdigest(),
            downloaded_object=raw_object,
            source_directory=root,
        )
        assert require_s3_source(**kwargs)["ris_source_commit"] == EXPECTED_RIS
        with pytest.raises(ValueError, match="VersionId mismatch"):
            require_s3_source(**{**kwargs, "resolved_version_id": "other-version"})
        with pytest.raises(ValueError, match="source object SHA-256"):
            require_s3_source(**{**kwargs, "expected_artifact_sha256": "0" * 64})
        with pytest.raises(ValueError, match="candidate_mays_orders_commit"):
            require_s3_source(**{**kwargs, "expected_candidate_mays_commit": "a" * 40})
        candidate.write_bytes(b"tampered")
        with pytest.raises(ValueError, match="bundle hash mismatch"):
            require_s3_source(**kwargs)


def test_candidate_artifact_lock_accepts_exact_evidence_and_rejects_drift():
    lock = ROOT / "docs/reports/evidence/RIS-UPGRADE-LINUX-FINAL-ACCEPTANCE-01/module-hashes.json"
    with TemporaryDirectory() as temp:
        actual = Path(temp) / "actual.json"
        actual_data = json.loads(lock.read_text(encoding="utf-8"))
        actual_data["raw_module_manifest_sha256"] = "a" * 64
        actual.write_text(json.dumps(actual_data), encoding="utf-8")
        verified = verify_candidate_artifact(actual, lock)
        assert verified["source_commit"] == EXPECTED_MAYS
        data = json.loads(actual.read_text(encoding="utf-8"))
        data["module_tree_sha256"] = "0" * 64
        actual.write_text(json.dumps(data), encoding="utf-8")
        with pytest.raises(ValueError, match="module_tree_sha256"):
            verify_candidate_artifact(actual, lock)


def test_candidate_hash_policy_normalizes_only_generated_at_and_retains_raw_hash(tmp_path):
    import hashlib

    from scripts.upgrade.pipeline_provenance import verify_candidate_artifact

    def build(root: Path, generated_at: str) -> dict:
        (root / "lambda" / "dist").mkdir(parents=True)
        zip_path = root / "lambda" / "dist" / "lambda.zip"
        zip_path.write_bytes(b"locked-linux-lambda-zip")
        manifest = {
            "manifest_version": 2,
            "builder_version": "2.0.0",
            "preset": "orders-service",
            "modules": ["api", "lambda"],
            "project_name": "ris-mays-candidate-qa",
            "generated_at": generated_at,
            "source": {"repo": "maynowak/mays-order-aws", "commit": EXPECTED_MAYS},
            "artifacts_sha256": {
                "lambda/dist/lambda.zip": hashlib.sha256(zip_path.read_bytes()).hexdigest()
            },
            "files_written": ["lambda/dist/lambda.zip"],
            "files": {"lambda/dist/lambda.zip": hashlib.sha256(zip_path.read_bytes()).hexdigest()},
            "notes": {"aws_mutations_by_builder": "none"},
        }
        (root / "module-builder.manifest.json").write_bytes(
            (json.dumps(manifest, indent=2, ensure_ascii=False) + "\n").encode("utf-8")
        )
        return candidate_artifact_hashes(root)

    first_root, second_root = tmp_path / "first", tmp_path / "second"
    first_root.mkdir()
    second_root.mkdir()
    first = build(first_root, "2026-12-09T20:20:48+00:00")
    second = build(second_root, "2026-12-10T01:02:03+00:00")
    assert first["hash_policy"] == CANDIDATE_HASH_POLICY
    assert first["raw_module_manifest_sha256"] != second["raw_module_manifest_sha256"]
    for field in (
        "module_manifest_sha256", "module_tree_sha256", "files_sha256",
        "file_count", "lambda_zip_sha256",
    ):
        assert first[field] == second[field]

    lock_path, actual_path = tmp_path / "lock.json", tmp_path / "actual.json"
    lock_path.write_text(json.dumps(first), encoding="utf-8")
    actual_path.write_text(json.dumps(second), encoding="utf-8")
    verified = verify_candidate_artifact(actual_path, lock_path)
    assert verified["raw_module_manifest_sha256"] == second["raw_module_manifest_sha256"]

    manifest_path = second_root / "module-builder.manifest.json"
    manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
    manifest["notes"]["aws_mutations_by_builder"] = "unexpected"
    manifest_path.write_bytes((json.dumps(manifest, indent=2, ensure_ascii=False) + "\n").encode("utf-8"))
    changed_manifest = candidate_artifact_hashes(second_root)
    actual_path.write_text(json.dumps(changed_manifest), encoding="utf-8")
    with pytest.raises(ValueError, match="module_manifest_sha256|files_sha256|module_tree_sha256"):
        verify_candidate_artifact(actual_path, lock_path)

    (second_root / "lambda" / "dist" / "lambda.zip").write_bytes(b"tampered-zip")
    with pytest.raises(ValueError, match="Lambda ZIP hash"):
        candidate_artifact_hashes(second_root)


def test_candidate_manifest_timestamp_must_be_timezone_aware(tmp_path):
    module = tmp_path / "module"
    module.mkdir()
    (module / "module-builder.manifest.json").write_bytes(
        (json.dumps(
            {"generated_at": "2026-12-10T01:02:03", "source": {"commit": EXPECTED_MAYS}},
            indent=2, ensure_ascii=False,
        ) + "\n").encode("utf-8")
    )
    with pytest.raises(ValueError, match="timezone"):
        candidate_artifact_hashes(module)


def test_candidate_evidence_requires_exact_candidate_source_and_config_digest():
    config = ROOT / "upgrade/config.json"
    config_sha = __import__("hashlib").sha256(config.read_bytes()).hexdigest()
    lock = ROOT / "docs/reports/evidence/RIS-UPGRADE-LINUX-FINAL-ACCEPTANCE-01/module-hashes.json"
    report = {
        "profile": "UPGRADE_GATE",
        "profile_status": "PASS",
        "mays_orders": {"expected_commit": EXPECTED_MAYS, "provenance_status": "VERIFIED"},
        "upgrade_candidate_status": "CANDIDATE_TESTS_ONLY_NOT_UPGRADE_AUTHORIZATION",
        "groups": [],
    }
    with TemporaryDirectory() as temp:
        temp = Path(temp)
        report_path, artifact_path, evidence_path = temp / "report.json", temp / "artifact.json", temp / "evidence.json"
        report_path.write_text(json.dumps(report), encoding="utf-8")
        artifact_data = json.loads(lock.read_text(encoding="utf-8"))
        artifact_data["raw_module_manifest_sha256"] = "b" * 64
        artifact_path.write_text(json.dumps(artifact_data), encoding="utf-8")
        artifact = verify_candidate_artifact(artifact_path, lock)
        profile = verify_candidate_profiles(report_path, EXPECTED_RIS)
        write_candidate_evidence(evidence_path, config_path=config, source_revision=EXPECTED_RIS,
                                 artifact=artifact, profile=profile)
        verified = verify_candidate_evidence(evidence_path, expected_source=EXPECTED_RIS,
                                             expected_config_sha256=config_sha)
        assert verified["runtime_pin_promoted"] is False
        assert verified["artifact"]["raw_module_manifest_sha256"] == artifact["raw_module_manifest_sha256"]
        with pytest.raises(ValueError, match="RIS source SHA mismatch"):
            verify_candidate_evidence(evidence_path, expected_source="a" * 40,
                                     expected_config_sha256=config_sha)
        with pytest.raises(ValueError, match="configuration SHA"):
            verify_candidate_evidence(evidence_path, expected_source=EXPECTED_RIS,
                                     expected_config_sha256="0" * 64)
