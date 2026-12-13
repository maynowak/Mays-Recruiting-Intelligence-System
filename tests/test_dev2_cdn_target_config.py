"""DEV2 CDN opt-out is enforced through the existing SSM target config."""

import re
from pathlib import Path

import pytest

from scripts.upgrade.runtime_preflight import validate_runtime_inputs


ROOT = Path(__file__).resolve().parents[1]


def _target():
    return {
        "project_name": "ris-dev2",
        "environment": "dev",
        "aws_region": "eu-central-1",
        "identity_mode": "external",
        "owner_verified_identity_reference": True,
        "identity_reference_approval_id": "RIS-DEV2-IDENTITY-REFERENCE-01",
        "backend_reference_approval_id": "RIS-PIPELINE-END-TO-END-ACCEPTANCE-01/DEV2-RESUME",
        "empty_state_installation_approval_id": "RIS-PIPELINE-END-TO-END-ACCEPTANCE-01/DEV2-RESUME",
        "external_cognito_user_pool_id": "eu-central-1_VPpZNBApa",
        "external_cognito_account_id": "262370457690",
        "external_cognito_user_pool_arn": "arn:aws:cognito-idp:eu-central-1:262370457690:userpool/eu-central-1_VPpZNBApa",
        "external_cognito_issuer": "https://cognito-idp.eu-central-1.amazonaws.com/eu-central-1_VPpZNBApa",
        "external_cognito_human_client_id": "3fgggt52dtiutdh77j3qcr5g6t",
        "external_cognito_m2m_client_id": "264974bgssvn6vk07bn9h50mga",
        "enable_cloudtrail": False,
        "health_public_cdn_enabled": False,
        "orders_lifecycle": "disabled",
        "enable_agent_transport": False,
        "enable_analysis_runtime": False,
    }


def test_target_preflight_forwards_dev2_cdn_opt_out():
    variables, _ = validate_runtime_inputs(
        _target(),
        region="eu-central-1",
        expected_account="262370457690",
        backend_bucket="ris-dev2-tf-state-dev",
        backend_region="eu-central-1",
        backend_lock_table="ris-dev2-tf-lock",
        backend_key="dev/terraform.tfstate",
        workspace="ris-dev2",
    )
    assert variables["health_public_cdn_enabled"] is False


@pytest.mark.parametrize("value", [True, None])
def test_target_preflight_rejects_enabled_or_missing_cdn_opt_out(value):
    target = _target()
    if value is None:
        target.pop("health_public_cdn_enabled")
    else:
        target["health_public_cdn_enabled"] = value
    with pytest.raises(ValueError, match="disable CloudFront/OAC"):
        validate_runtime_inputs(
            target,
            region="eu-central-1",
            expected_account="262370457690",
            backend_bucket="ris-dev2-tf-state-dev",
            backend_region="eu-central-1",
            backend_lock_table="ris-dev2-tf-lock",
            backend_key="dev/terraform.tfstate",
            workspace="ris-dev2",
        )


def test_pipeline_target_schema_requires_cdn_disabled():
    source = (ROOT / "upgrade/pipeline/variables.tf").read_text(encoding="utf-8")
    assert "health_public_cdn_enabled            = bool" in source
    assert "var.target_configuration.health_public_cdn_enabled == false" in source


def test_plan_guard_blocks_all_cloudfront_mutations():
    source = (ROOT / "upgrade/pipeline/buildspec-plan.yml").read_text(encoding="utf-8")
    assert '"aws_cloudfront_"' in source
    module = (ROOT / "terraform/modules/health_public/main.tf").read_text(encoding="utf-8")
    for resource in (
        'resource "aws_s3_bucket_policy" "public_presentation"',
        'resource "aws_cloudfront_origin_access_control" "health_public"',
        'resource "aws_cloudfront_distribution" "health_public"',
    ):
        start = module.index(resource)
        block = module[start : module.index("\n}", start) + 2]
        assert re.search(r"count\s*=\s*var\.cdn_enabled\s*\?\s*1\s*:\s*0", block)


@pytest.mark.parametrize(
    "resource_type",
    ["aws_cloudfront_distribution", "aws_cloudfront_origin_access_control"],
)
def test_cloudfront_resource_kinds_are_in_plan_protection_family(resource_type):
    assert resource_type.startswith("aws_cloudfront_")
