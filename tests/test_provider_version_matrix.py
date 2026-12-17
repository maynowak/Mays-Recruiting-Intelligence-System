import json
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]


def test_provider_candidates_have_distinct_exact_registrations():
    versions = json.loads(
        (ROOT / "installer/mays-orders-test-versions.json").read_text(
            encoding="utf-8"
        )
    )["versions"]

    assert versions["integrated"]["commit"] == (
        "db4f9e79980443de1cd3d5b688a33c0cf0eb771f"
    )
    assert versions["upgrade_candidate"]["commit"] == (
        "452993aed2f9a1ad313194182de6c79f501dd79c"
    )
    assert versions["upgrade_candidate_remediated_v5"]["commit"] == (
        "6a52bb3c263c5bc5626be1ce9f7b7cf0e9f509c4"
    )
    dsgvo = versions["dsgvo_candidate"]
    assert dsgvo["commit"] == "922e7e9873550b4e2a08e847230a57d94c03f4e7"
    assert dsgvo["candidate_id"] == "mo-ris-dsgvo-integration-05"
    assert dsgvo["version"] == "0.1.0-alpha.2"
    assert dsgvo["status"] == "QA_ONLY_NOT_ACTIVE_PIN"
    assert len({versions[key]["commit"] for key in (
        "upgrade_candidate", "upgrade_candidate_remediated_v5", "dsgvo_candidate"
    )}) == 3


def test_candidate_922_workflow_uses_its_own_matrix_key():
    workflow = (
        ROOT / ".github/workflows/candidate-922-mays-module-ubuntu.yml"
    ).read_text(encoding="utf-8")
    if "if: ${{ github.ref != 'refs/heads/main' || inputs.ris_source_sha == github.sha }}" not in workflow:
        raise AssertionError("default-branch dispatch must not execute a different RIS SHA")
    assert '["dsgvo_candidate"]["commit"]' in workflow
    assert "--mays-version dsgvo_candidate" in workflow
    assert "922e7e9873550b4e2a08e847230a57d94c03f4e7" in workflow


def test_historical_dsgvo_acceptance_remains_version_scoped():
    report = (
        ROOT / "docs/reports/RIS-MO-DSGVO-CANDIDATE-INTEGRATION-12.md"
    ).read_text(encoding="utf-8")
    assert "81acac15e2fd1db59bd87477ec61615125935597" in report
    assert "140 passed / 0 failed / 0 skipped" in report
    assert "39 passed / 0 failed / 0 skipped" in report
    assert "26 outputs" in report
