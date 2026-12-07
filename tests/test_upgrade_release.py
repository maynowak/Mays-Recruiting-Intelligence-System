import json

import pytest

from scripts.upgrade.release import (
    ReleasePlanError,
    build_manifest,
    validate_release_plan,
    verify_approved_plan,
)
from scripts.upgrade.release_marker import (
    ReleaseMarkerError,
    write_marker,
)
from scripts.upgrade.target_runtime_evidence import (
    TargetRuntimeEvidenceError,
    build_release_evidence,
)


def _plan(extra=None):
    changes = [
        {"address": "module.lambda.aws_lambda_function.agent", "type": "aws_lambda_function",
         "change": {"actions": ["update"],
                    "before": {"environment": [{"variables": {
                        "RIS_UPGRADE_MAINTENANCE_MODE": "true",
                        "RIS_UPGRADE_WORKERS_PAUSED": "true"}}]},
                    "after": {"environment": [{"variables": {
                        "RIS_UPGRADE_MAINTENANCE_MODE": "false",
                        "RIS_UPGRADE_WORKERS_PAUSED": "false"}}]}}},
        {"address": "module.lambda.aws_lambda_event_source_mapping.sqs_mapping", "type": "aws_lambda_event_source_mapping",
         "change": {"actions": ["update"], "before": {"enabled": False}, "after": {"enabled": True}}},
    ]
    if extra:
        changes.append(extra)
    return {"resource_changes": changes}


def test_write_release_plan_allows_only_required_flag_flips():
    assert validate_release_plan(_plan()) == {
        "maintenance_flag": 1, "worker_pause_flag": 1, "mapping_enable": 1,
    }


def test_write_release_plan_rejects_unexpected_drift_or_direction():
    with pytest.raises(ReleasePlanError, match="unexpected attribute"):
        validate_release_plan(_plan({
            "address": "module.lambda.aws_lambda_function.agent", "type": "aws_lambda_function",
            "change": {"actions": ["update"], "before": {"timeout": 30}, "after": {"timeout": 45}},
        }))
    invalid = _plan()
    invalid["resource_changes"][0]["change"]["before"]["environment"][0]["variables"]["RIS_UPGRADE_MAINTENANCE_MODE"] = "false"
    invalid["resource_changes"][0]["change"]["after"]["environment"][0]["variables"]["RIS_UPGRADE_MAINTENANCE_MODE"] = "true"
    with pytest.raises(ReleasePlanError, match="true to false"):
        validate_release_plan(invalid)


def test_saved_release_plan_manifest_binds_plan_target_and_state(tmp_path):
    plan_file = tmp_path / "release.tfplan"
    plan_file.write_bytes(b"synthetic-plan")
    plan_json = tmp_path / "plan.json"
    plan_json.write_text(json.dumps(_plan()), encoding="utf-8")
    state = {"lineage": "lineage-1", "serial": 9}
    manifest = build_manifest(
        plan_file=plan_file, plan_json_file=plan_json, state=state,
        expected_account="123456789012", region="eu-central-1", workspace="ris-dev2")
    verify_approved_plan(
        manifest=manifest, plan_file=plan_file, state=state,
        expected_account="123456789012", region="eu-central-1", workspace="ris-dev2")
    with pytest.raises(ReleasePlanError, match="state changed"):
        verify_approved_plan(
            manifest=manifest, plan_file=plan_file,
            state={"lineage": "lineage-1", "serial": 10},
            expected_account="123456789012", region="eu-central-1", workspace="ris-dev2")


def test_write_release_runtime_evidence_requires_controls_open():
    api = [{"FunctionName": "api", "Environment": {"Variables": {
        "RIS_UPGRADE_MAINTENANCE_MODE": "false"}}}]
    worker = [{"FunctionName": "worker", "Environment": {"Variables": {
        "RIS_UPGRADE_MAINTENANCE_MODE": "false", "RIS_UPGRADE_WORKERS_PAUSED": "false"}}}]
    proof = build_release_evidence(
        inventory_sha256="d" * 64, api_functions=api, worker_functions=worker,
        mappings=[{"State": "Enabled", "Enabled": True}],
        write_release_marker_present=True)
    assert proof["status"] == "V2_WRITES_RELEASED"
    worker[0]["Environment"]["Variables"]["RIS_UPGRADE_WORKERS_PAUSED"] = "true"
    with pytest.raises(TargetRuntimeEvidenceError, match="still paused"):
        build_release_evidence(
            inventory_sha256="d" * 64, api_functions=api, worker_functions=worker,
            mappings=[{"State": "Enabled", "Enabled": True}],
            write_release_marker_present=True)


def test_release_marker_is_conditionally_write_once_and_binds_approved_plan():
    class Table:
        def __init__(self):
            self.kwargs = None

        def put_item(self, **kwargs):
            self.kwargs = kwargs

    table = Table()
    item = write_marker(table, plan_sha256="e" * 64, pipeline_build_id="b05-release:build-17")
    assert item["state"] == "RELEASE_STARTED"
    assert item["releasePlanSha256"] == "e" * 64
    assert table.kwargs["ConditionExpression"] == "attribute_not_exists(workId)"
    with pytest.raises(ReleaseMarkerError, match="SHA-256"):
        write_marker(table, plan_sha256="bad", pipeline_build_id="b05-release:build-17")
