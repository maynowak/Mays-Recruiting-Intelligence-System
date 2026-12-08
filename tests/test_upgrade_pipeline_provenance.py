import json
from pathlib import Path
from tempfile import TemporaryDirectory

import pytest

from scripts.upgrade.pipeline_provenance import (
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


def test_candidate_artifact_lock_accepts_exact_evidence_and_rejects_drift():
    lock = ROOT / "docs/reports/evidence/RIS-UPGRADE-LINUX-FINAL-ACCEPTANCE-01/module-hashes.json"
    with TemporaryDirectory() as temp:
        actual = Path(temp) / "actual.json"
        actual.write_bytes(lock.read_bytes())
        verified = verify_candidate_artifact(actual, lock)
        assert verified["source_commit"] == EXPECTED_MAYS
        data = json.loads(actual.read_text(encoding="utf-8"))
        data["module_tree_sha256"] = "0" * 64
        actual.write_text(json.dumps(data), encoding="utf-8")
        with pytest.raises(ValueError, match="module_tree_sha256"):
            verify_candidate_artifact(actual, lock)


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
        artifact_path.write_bytes(lock.read_bytes())
        artifact = verify_candidate_artifact(artifact_path, lock)
        profile = verify_candidate_profiles(report_path, EXPECTED_RIS)
        write_candidate_evidence(evidence_path, config_path=config, source_revision=EXPECTED_RIS,
                                 artifact=artifact, profile=profile)
        verified = verify_candidate_evidence(evidence_path, expected_source=EXPECTED_RIS,
                                             expected_config_sha256=config_sha)
        assert verified["runtime_pin_promoted"] is False
        with pytest.raises(ValueError, match="RIS source SHA mismatch"):
            verify_candidate_evidence(evidence_path, expected_source="a" * 40,
                                     expected_config_sha256=config_sha)
        with pytest.raises(ValueError, match="configuration SHA"):
            verify_candidate_evidence(evidence_path, expected_source=EXPECTED_RIS,
                                     expected_config_sha256="0" * 64)
