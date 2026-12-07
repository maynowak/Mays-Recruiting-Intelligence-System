from __future__ import annotations

import hashlib
import json
from datetime import datetime, timezone

import pytest

from scripts.upgrade.cleanup import (
    CleanupError,
    build_cleanup_manifest,
    build_cleanup_report,
    validate_cleanup_config,
    verify_approved_cleanup_plan,
)


def _b06():
    result = {
        "acceptance_type": "PARTNER_V2_PRE_WRITE_ACCEPTANCE",
        "status": "V2_HEALTHY_AWAITING_PARTNER_ACCEPTANCE_AND_WRITE_RELEASE_APPROVAL",
        "b06_acceptance_status": "PASS",
        "b06_acceptance_groups": {
            "ris_mays_integration": "PASS",
            "gdpr_consent_erasure": "PASS",
            "security_identity_tenant": "PASS",
            "upgrade_data_integrity": "PASS",
        },
        "data_integrity_status": "PASS",
        "candidate_integration_status": "PASS",
        "v2_writes_released": False,
        "rollback_allowed": True,
    }
    result["evidence_sha256"] = hashlib.sha256(
        json.dumps(result, sort_keys=True, separators=(",", ":")).encode()).hexdigest()
    return result


def _release(acceptance):
    result = {
        "status": "V2_WRITE_RELEASE_COMPLETE",
        "acceptance_evidence_sha256": acceptance["evidence_sha256"],
        "rollback": "SIMPLE_OLD_SWITCH_PROHIBITED_AFTER_THIS_BOUNDARY",
        "write_release_evidence": {
            "evidence_type": "RIS_V2_WRITE_RELEASE",
            "status": "V2_WRITES_RELEASED",
            "write_release_marker_present": True,
            "api_write_release_verified": True,
            "workers_release_verified": True,
            "event_sources_enabled_verified": True,
        },
    }
    result["evidence_sha256"] = hashlib.sha256(
        json.dumps(result, sort_keys=True, separators=(",", ":")).encode()).hexdigest()
    return result


def _config():
    variables = {"project_name": "ris-dev-old", "environment": "dev", "aws_region": "eu-central-1"}
    return {
        "schema_version": 1,
        "cleanup_id": "ris-dev-old-to-ris-dev2",
        "old_project_name": "ris-dev-old",
        "environment": "dev",
        "old_account_id": "123456789012",
        "old_region": "eu-central-1",
        "backend_bucket": "ris-old-state-bucket",
        "backend_region": "eu-central-1",
        "backend_lock_table": "ris-old-state-lock",
        "backend_key": "terraform/ris-dev-old.tfstate",
        "terraform_source_bucket": "ris-old-owner-configs",
        "terraform_source_key": "old-config/terraform-source-2026-12.zip",
        "terraform_source_sha256": "c" * 64,
        "rollback_window_status": "CLOSED",
        "rollback_window_close_ref": "CHANGE-ROLLBACK-CLOSED-901",
        "rollback_window_closed_at": "2026-12-01T12:00:00Z",
        "cleanup_owner_approval_ref": "CHANGE-OLD-CLEANUP-902",
        "old_cleanup_role_scope_evidence_ref": "IAM-OLD-CLEANUP-SCOPE-903",
        "retention_evidence": {
            "backup_status": "RETAINED_OUTSIDE_CLEANUP_SCOPE",
            "backup_reference": "BACKUP-RETENTION-903",
            "backup_archive_sha256": "d" * 64,
            "gdpr_status": "CLEAR_FOR_CLEANUP",
            "gdpr_clearance_ref": "GDPR-CLEARANCE-904",
        },
        "terraform_vars": variables,
        "terraform_vars_sha256": hashlib.sha256(
            json.dumps(variables, sort_keys=True, separators=(",", ":")).encode()).hexdigest(),
        "cleanup_inventory": [
            {
                "address": "module.old.aws_ssm_parameter.retired",
                "resource_type": "aws_ssm_parameter",
                "decision": "REMOVE",
                "old_only_no_v2_dependency": True,
                "v2_dependency_evidence_ref": "V2-DEPENDENCY-CLEAR-904",
                "data_disposition": "NO_PERSISTENT_DATA",
                "data_disposition_ref": "DATA-REVIEW-905",
                "monthly_cost_estimate_usd": 1.25,
                "cost_evidence_ref": "COST-ESTIMATE-906",
            },
            {
                "address": "aws_cognito_user_pool.site",
                "resource_type": "aws_cognito_user_pool",
                "decision": "KEEP",
                "ownership_status": "EXTERNALLY_MANAGED",
                "ownership_evidence_ref": "IDENTITY-OWNER-907",
                "resource_id": "eu-central-1_example",
                "monthly_cost_estimate_usd": 0.0,
                "cost_evidence_ref": "COST-ESTIMATE-908",
            },
        ],
    }


def _state():
    return {
        "lineage": "lineage-old-123",
        "serial": 17,
        "resources": [{
            "mode": "managed",
            "module": "module.old",
            "type": "aws_ssm_parameter",
            "name": "retired",
            "instances": [{"attributes": {"name": "/ris-dev-old/retired"}}],
        }],
    }


def _plan():
    return {
        "format_version": "1.2",
        "resource_changes": [{
            "address": "module.old.aws_ssm_parameter.retired",
            "type": "aws_ssm_parameter",
            "change": {"actions": ["delete"], "before": {"name": "/ris-dev-old/retired"}, "after": None},
        }],
    }


def test_cleanup_configuration_fails_closed_without_release_or_rollback_closure():
    acceptance = _b06()
    release = _release(acceptance)
    with pytest.raises(CleanupError, match="rollback window"):
        validate_cleanup_config({**_config(), "rollback_window_status": "OPEN"},
                                acceptance=acceptance, release=release)
    with pytest.raises(CleanupError, match="successful V2 write-release"):
        validate_cleanup_config(_config(), acceptance=acceptance,
                                release={**release, "status": "BLOCKED"})


def test_protected_identity_must_be_keep_and_transferred_from_old_state():
    acceptance = _b06()
    release = _release(acceptance)
    config = _config()
    config["cleanup_inventory"][1]["decision"] = "REMOVE"
    config["cleanup_inventory"][1]["old_only_no_v2_dependency"] = True
    config["cleanup_inventory"][1]["data_disposition"] = "NO_PERSISTENT_DATA"
    config["cleanup_inventory"][1]["data_disposition_ref"] = "DATA-REVIEW-909"
    with pytest.raises(CleanupError, match="protected Identity"):
        validate_cleanup_config(config, acceptance=acceptance, release=release)

    config = _config()
    state = _state()
    state["resources"].append({
        "mode": "managed", "type": "aws_cognito_user_pool", "name": "site",
        "instances": [{"attributes": {"id": "eu-central-1_example"}}],
    })
    with pytest.raises(CleanupError, match="KEEP resources remain under OLD Terraform state"):
        build_cleanup_manifest(plan_file=_write_plan_bytes(), plan_json=_plan(), state=state,
                               config=config, acceptance=acceptance, release=release)


def _write_plan_bytes():
    from pathlib import Path
    import tempfile
    path = Path(tempfile.gettempdir()) / "b07-cleanup-test-plan.tfplan"
    path.write_bytes(b"synthetic-plan-bytes")
    return path


def test_scoped_cleanup_manifest_requires_exact_saved_destroy_plan_and_cost_inputs(tmp_path):
    acceptance = _b06()
    release = _release(acceptance)
    plan_file = tmp_path / "old.tfplan"
    plan_file.write_bytes(b"synthetic exact destroy plan")
    manifest = build_cleanup_manifest(plan_file=plan_file, plan_json=_plan(), state=_state(),
                                      config=_config(), acceptance=acceptance, release=release)
    assert manifest["status"] == "OLD_CLEANUP_PLAN_VALIDATED_NO_WRITES"
    assert manifest["writes_performed"] is False
    assert manifest["remove_resources"][0]["address"] == "module.old.aws_ssm_parameter.retired"
    assert manifest["keep_resources"][0]["resource_id"] == "eu-central-1_example"
    assert manifest["cost_estimates_usd"] == {
        "remaining_keep_monthly": 0.0,
        "remove_scope_monthly": 1.25,
        "currency": "USD",
        "source": "OWNER_PROVIDED_PER_RESOURCE_ESTIMATES",
    }
    verify_approved_cleanup_plan(manifest=manifest, plan_file=plan_file, plan_json=_plan(),
                                 state=_state(), config=_config(), acceptance=acceptance,
                                 release=release)
    with pytest.raises(CleanupError, match="REMOVE inventory differ"):
        verify_approved_cleanup_plan(manifest=manifest, plan_file=plan_file,
                                     plan_json={"resource_changes": []}, state=_state(),
                                     config=_config(), acceptance=acceptance, release=release)


def test_cleanup_plan_rejects_unclassified_or_protected_destructive_actions(tmp_path):
    acceptance = _b06()
    release = _release(acceptance)
    plan_file = tmp_path / "old.tfplan"
    plan_file.write_bytes(b"plan")
    unclassified = {"resource_changes": _plan()["resource_changes"] + [{
        "address": "aws_ssm_parameter.not_approved", "type": "aws_ssm_parameter",
        "change": {"actions": ["delete"], "before": {}, "after": None},
    }]}
    with pytest.raises(CleanupError, match="not explicitly classified REMOVE"):
        build_cleanup_manifest(plan_file=plan_file, plan_json=unclassified, state=_state(),
                               config=_config(), acceptance=acceptance, release=release)
    identity_plan = {"resource_changes": [{
        "address": "aws_cognito_user_pool.site", "type": "aws_cognito_user_pool",
        "change": {"actions": ["delete"], "before": {}, "after": None},
    }]}
    with pytest.raises(CleanupError, match="Protected resource action"):
        build_cleanup_manifest(plan_file=plan_file, plan_json=identity_plan, state=_state(),
                               config=_config(), acceptance=acceptance, release=release)


def test_cleanup_report_requires_empty_state_and_reports_retained_resources_and_cost(tmp_path):
    acceptance = _b06()
    release = _release(acceptance)
    plan_file = tmp_path / "old.tfplan"
    plan_file.write_bytes(b"plan")
    manifest = build_cleanup_manifest(plan_file=plan_file, plan_json=_plan(), state=_state(),
                                      config=_config(), acceptance=acceptance, release=release)
    applied = {
        "status": "OLD_CLEANUP_APPLY_COMPLETE",
        "plan_sha256": manifest["plan_sha256"],
        "acceptance_evidence_sha256": manifest["acceptance_evidence_sha256"],
        "write_release_evidence_sha256": manifest["write_release_evidence_sha256"],
        "cleanup_config_sha256": manifest["cleanup_config_sha256"],
        "rollback_window_close_ref": manifest["rollback_window_close_ref"],
    }
    applied["evidence_sha256"] = hashlib.sha256(
        json.dumps(applied, sort_keys=True, separators=(",", ":")).encode()).hexdigest()
    report = build_cleanup_report(manifest=manifest, apply_result=applied,
                                  final_state={"resources": []}, empty_plan={"resource_changes": []})
    assert report["status"] == "PASS_OLD_TERRAFORM_CLEANUP_VERIFIED"
    assert report["old_terraform_state_resource_count"] == 0
    assert report["remaining_keep_resources"][0]["resource_id"] == "eu-central-1_example"
    assert report["cost_estimates_usd"]["remaining_keep_monthly"] == 0.0
    with pytest.raises(CleanupError, match="still manages resources"):
        build_cleanup_report(manifest=manifest, apply_result=applied,
                             final_state=_state(), empty_plan={"resource_changes": []})
