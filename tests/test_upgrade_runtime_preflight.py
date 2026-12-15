"""Local-only tests for required B03 runtime reference gates."""

from __future__ import annotations

import json

import pytest

from scripts.upgrade.runtime_preflight import (
    DEV2_BACKEND_APPROVAL_ID,
    DEV2_EMPTY_STATE_APPROVAL_ID,
    DEV2_EMPTY_STATE_LINEAGE,
    DEV2_EMPTY_STATE_SERIAL,
    DEV2_IDENTITY_APPROVAL_ID,
    validate_plan_state,
    validate_runtime_inputs,
)


def _target() -> dict:
    return {
        "project_name": "ris-dev2",
        "environment": "dev",
        "aws_region": "eu-central-1",
        "identity_mode": "external",
        "owner_verified_identity_reference": True,
        "identity_reference_approval_id": DEV2_IDENTITY_APPROVAL_ID,
        "backend_reference_approval_id": DEV2_BACKEND_APPROVAL_ID,
        "empty_state_installation_approval_id": DEV2_EMPTY_STATE_APPROVAL_ID,
        "enable_cloudtrail": False,
        "health_public_cdn_enabled": False,
        "external_cognito_user_pool_id": "eu-central-1_AbC123",
        "external_cognito_account_id": "123456789012",
        "external_cognito_user_pool_arn": "arn:aws:cognito-idp:eu-central-1:123456789012:userpool/eu-central-1_AbC123",
        "external_cognito_issuer": "https://cognito-idp.eu-central-1.amazonaws.com/eu-central-1_AbC123",
        "external_cognito_human_client_id": "humanClient123",
        "external_cognito_m2m_client_id": "machineClient456",
        "orders_lifecycle": "disabled",
        "enable_agent_transport": False,
        "enable_analysis_runtime": False,
    }


def _validate(target: dict | None = None, **overrides):
    args = {
        "region": "eu-central-1",
        "expected_account": "123456789012",
        "backend_bucket": "ris-dev2-state-bucket",
        "backend_region": "eu-central-1",
        "backend_lock_table": "ris-dev2-tf-lock",
        "backend_key": "dev/terraform.tfstate",
        "workspace": "ris-dev2",
    }
    args.update(overrides)
    return validate_runtime_inputs(target or _target(), **args)


def test_valid_owner_verified_identity_and_backend_inputs_are_separated():
    terraform_vars, evidence = _validate()
    assert terraform_vars["identity_mode"] == "external"
    assert "owner_verified_identity_reference" not in terraform_vars
    assert "identity_reference_approval_id" not in terraform_vars
    assert "empty_state_installation_approval_id" not in terraform_vars
    assert terraform_vars["enable_cloudtrail"] is False
    assert terraform_vars["sqs_managed_sse_enabled"] is True
    assert terraform_vars["enable_analysis_jobs_storage"] is True
    assert evidence["identity_reference_status"] == "OWNER_VERIFIED_EXTERNAL_REFERENCE_PRESENT"
    assert evidence["workspace_state_key"] == "env:/ris-dev2/dev/terraform.tfstate"
    assert evidence["backend_status"] == "EXPLICIT_REFERENCES_PRESENT_AWS_CHECKS_PENDING"
    assert evidence["deployment_mode"] == "install"
    assert evidence["approved_in_place_update_addresses"] == []


def test_upgrade_runtime_inventory_is_metadata_not_a_terraform_variable():
    target = _target()
    target["upgrade_runtime_inventory"] = {
        "api_functions": ["ris-dev2-api"],
        "worker_functions": ["ris-dev2-worker"],
        "event_source_mapping_uuids": ["mapping-id"],
        "queue_urls": ["https://sqs.eu-central-1.amazonaws.com/123456789012/work"],
        "work_items_table": "ris-dev2-dev-work-items",
    }
    target["final_delta_approval_id"] = "APPROVAL-1"
    terraform_vars, _ = _validate(target)
    assert "upgrade_runtime_inventory" not in terraform_vars
    assert "final_delta_approval_id" not in terraform_vars


@pytest.mark.parametrize("field", [
    "external_cognito_user_pool_arn",
    "external_cognito_issuer",
    "external_cognito_human_client_id",
    "external_cognito_m2m_client_id",
    "identity_reference_approval_id",
    "backend_reference_approval_id",
])
def test_missing_identity_or_backend_reference_fails_closed(field):
    target = _target()
    target.pop(field)
    with pytest.raises(ValueError, match="missing"):
        _validate(target)


def test_mismatched_cognito_pool_arn_is_rejected():
    target = _target()
    target["external_cognito_user_pool_arn"] = "arn:aws:cognito-idp:eu-central-1:999999999999:userpool/eu-central-1_AbC123"
    with pytest.raises(ValueError, match="malformed or inconsistent"):
        _validate(target)


def test_managed_identity_mode_is_rejected():
    target = _target()
    target["identity_mode"] = "managed"
    with pytest.raises(ValueError, match="must be external"):
        _validate(target)


def test_existing_dev2_jobs_storage_is_preserved_by_default_but_can_be_explicitly_disabled():
    target = _target()
    terraform_vars, _ = _validate(target)
    assert terraform_vars["enable_analysis_jobs_storage"] is True

    target["enable_analysis_jobs_storage"] = False
    terraform_vars, _ = _validate(target)
    assert terraform_vars["enable_analysis_jobs_storage"] is False


def test_non_owner_approved_identity_reference_id_is_rejected():
    target = _target()
    target["identity_reference_approval_id"] = "OTHER-APPROVAL"
    with pytest.raises(ValueError, match="identity approval ID"):
        _validate(target)


def test_cloudtrail_must_be_explicitly_disabled_for_dev2():
    target = _target()
    target["enable_cloudtrail"] = True
    with pytest.raises(ValueError, match="disable the new account-wide CloudTrail"):
        _validate(target)


@pytest.mark.parametrize("field,value", [
    ("orders_lifecycle", "managed"),
    ("enable_agent_transport", True),
    ("enable_analysis_runtime", True),
])
def test_shared_and_optional_boundaries_must_remain_disabled(field, value):
    target = _target()
    target[field] = value
    with pytest.raises(ValueError):
        _validate(target)


def test_dev2_rejects_non_sse_sqs_mode():
    target = _target()
    target["sqs_managed_sse_enabled"] = False
    with pytest.raises(ValueError, match="must use SQS-managed SSE-SQS"):
        _validate(target)


def test_upgrade_policy_metadata_is_not_passed_to_terraform_variables():
    target = _target()
    target["deployment_mode"] = "upgrade"
    target["approved_in_place_update_addresses"] = [
        "module.health_plane.aws_lambda_function.health_publisher"
    ]
    target["in_place_update_approval_id"] = "RIS-UPGRADE-INTENT-01"
    terraform_vars, evidence = _validate(target)
    assert "deployment_mode" not in terraform_vars
    assert "approved_in_place_update_addresses" not in terraform_vars
    assert evidence["deployment_mode"] == "upgrade"
    assert evidence["approved_in_place_update_addresses"] == target[
        "approved_in_place_update_addresses"
    ]
    assert evidence["in_place_update_approval_id"] == "RIS-UPGRADE-INTENT-01"


def test_upgrade_update_allowlist_requires_approval_reference():
    target = _target()
    target["deployment_mode"] = "upgrade"
    target["approved_in_place_update_addresses"] = [
        "module.health_plane.aws_lambda_function.health_publisher"
    ]
    with pytest.raises(ValueError, match="explicit in_place_update_approval_id"):
        _validate(target)


def test_install_mode_rejects_upgrade_allowlist():
    target = _target()
    target["approved_in_place_update_addresses"] = [
        "module.health_plane.aws_lambda_function.health_publisher"
    ]
    with pytest.raises(ValueError, match="install mode cannot carry"):
        _validate(target)


def test_only_the_owner_approved_empty_dev2_state_is_permitted():
    state = {
        "lineage": DEV2_EMPTY_STATE_LINEAGE,
        "serial": DEV2_EMPTY_STATE_SERIAL,
        "resources": [],
        "outputs": {},
    }
    _, evidence = _validate()
    assert validate_plan_state(state, evidence) == "OWNER_APPROVED_DEV2_EMPTY_INSTALLATION_STATE"


@pytest.mark.parametrize("override", [
    {"serial": DEV2_EMPTY_STATE_SERIAL + 1},
    {"lineage": "00000000-0000-0000-0000-000000000000"},
    {"outputs": {"unexpected": {"value": "x"}}},
])
def test_empty_state_with_unapproved_baseline_fails(override):
    _, evidence = _validate()
    state = {
        "lineage": DEV2_EMPTY_STATE_LINEAGE,
        "serial": DEV2_EMPTY_STATE_SERIAL,
        "resources": [],
        "outputs": {},
        **override,
    }
    with pytest.raises(ValueError, match="approved DEV2 lineage/serial/output baseline"):
        validate_plan_state(state, evidence)


def test_empty_state_without_owner_evidence_fails():
    with pytest.raises(ValueError, match="lacks the explicit DEV2 owner disposition"):
        validate_plan_state(
            {"lineage": DEV2_EMPTY_STATE_LINEAGE, "serial": DEV2_EMPTY_STATE_SERIAL, "resources": [], "outputs": {}},
            {},
        )


def test_non_empty_state_keeps_existing_upgrade_path():
    assert validate_plan_state(
        {"lineage": "existing-lineage", "serial": 12, "resources": [{"mode": "managed"}], "outputs": {}},
        {},
    ) == "EXISTING_NON_EMPTY_STATE"


@pytest.mark.parametrize("field,value", [
    ("backend_bucket", ""),
    ("backend_region", "not-a-region"),
    ("backend_lock_table", ""),
    ("backend_key", "../other.tfstate"),
    ("workspace", "ris-dev-old"),
])
def test_invalid_backend_or_workspace_reference_is_rejected(field, value):
    with pytest.raises(ValueError):
        _validate(**{field: value})
