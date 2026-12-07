"""Local-only tests for required B03 runtime reference gates."""

from __future__ import annotations

import json

import pytest

from scripts.upgrade.runtime_preflight import validate_runtime_inputs


def _target() -> dict:
    return {
        "project_name": "ris-dev2",
        "environment": "dev",
        "aws_region": "eu-central-1",
        "identity_mode": "external",
        "owner_verified_identity_reference": True,
        "identity_reference_approval_id": "IAM-OWNER-APR-01",
        "backend_reference_approval_id": "BACKEND-OWNER-APR-01",
        "external_cognito_user_pool_id": "eu-central-1_AbC123",
        "external_cognito_account_id": "123456789012",
        "external_cognito_user_pool_arn": "arn:aws:cognito-idp:eu-central-1:123456789012:userpool/eu-central-1_AbC123",
        "external_cognito_issuer": "https://cognito-idp.eu-central-1.amazonaws.com/eu-central-1_AbC123",
        "external_cognito_human_client_id": "humanClient123",
        "external_cognito_m2m_client_id": "machineClient456",
        "orders_lifecycle": "disabled",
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
    assert evidence["identity_reference_status"] == "OWNER_VERIFIED_EXTERNAL_REFERENCE_PRESENT"
    assert evidence["workspace_state_key"] == "env:/ris-dev2/dev/terraform.tfstate"
    assert evidence["backend_status"] == "EXPLICIT_REFERENCES_PRESENT_AWS_CHECKS_PENDING"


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
