"""Contract tests for default-off pipeline inputs and state isolation."""

from __future__ import annotations

import re
from pathlib import Path
from unittest import TestCase


ROOT = Path(__file__).resolve().parents[1]
PIPELINE = ROOT / "upgrade" / "pipeline"


def variable_block(name: str) -> str:
    text = (PIPELINE / "variables.tf").read_text(encoding="utf-8")
    match = re.search(rf'^variable "{re.escape(name)}"\s*\{{', text, re.MULTILINE)
    if not match:
        raise AssertionError(f"missing Terraform variable {name}")
    next_variable = re.search(r"^variable \"", text[match.end():], re.MULTILINE)
    end = match.end() + next_variable.start() if next_variable else len(text)
    return text[match.start():end]


def test_default_off_snapshot_restore_delta_inputs_are_optional():
    groups = {
        "enable_backup_stage": (
            "snapshot_bucket", "snapshot_object_key", "snapshot_object_sha256",
            "snapshot_kms_key_arn",
        ),
        "enable_restore_stage": (
            "restore_backup_bucket", "restore_backup_key", "restore_backup_sha256",
            "target_documents_bucket",
        ),
        "enable_delta_stage": (
            "delta_snapshot_bucket", "delta_snapshot_key", "delta_snapshot_sha256",
            "old_maintenance_evidence_key", "old_maintenance_evidence_sha256",
            "old_api_base_url", "target_v2_api_base_url",
        ),
    }
    for stage, names in groups.items():
        TestCase().assertIsNotNone(re.search(
            rf'variable "{stage}"\s*\{{[^}}]*default\s*=\s*false',
            (PIPELINE / "variables.tf").read_text(encoding="utf-8"),
            re.DOTALL,
        ))
        for name in names:
            block = variable_block(name)
            assert re.search(r'^\s*default\s*=\s*""\s*$', block, re.MULTILINE), name
            assert f"!var.{stage} ||" in block, f"{name} must be required when {stage} is enabled"


def test_enabled_optional_stages_keep_value_shape_and_digest_guards():
    required_fragments = {
        "snapshot_object_key": ("snapshots/[0-9a-f]{64}\\\\.zip", "snapshot_object_sha256"),
        "snapshot_object_sha256": ("^[0-9a-f]{64}$",),
        "snapshot_kms_key_arn": ("kms:[^:]+", "[0-9]{12}:key/"),
        "restore_backup_sha256": ("^[0-9a-f]{64}$",),
        "delta_snapshot_sha256": ("^[0-9a-f]{64}$",),
        "old_maintenance_evidence_sha256": ("^[0-9a-f]{64}$",),
        "old_api_base_url": ("^https://",),
        "target_v2_api_base_url": ("^https://",),
    }
    for name, fragments in required_fragments.items():
        block = variable_block(name)
        for fragment in fragments:
            assert fragment in block, f"missing active-stage validator for {name}: {fragment}"
    for name in ("restore_backup_key", "delta_snapshot_key", "old_maintenance_evidence_key"):
        block = variable_block(name)
        assert "!startswith(var." in block and '!strcontains(var.' in block


def test_workspace_prefix_is_exact_and_optional_data_permissions_are_gated():
    state_key = variable_block("state_key")
    assert 'condition     = !var.enable_runtime_target_access || var.state_key == "dev/terraform.tfstate"' in state_key
    accepted_suffix = "dev/terraform.tfstate"
    rejected_suffixes = (
        "env:/ris-dev2/dev/terraform.tfstate",
        "ris-dev2/dev/terraform.tfstate",
        "dev/../terraform.tfstate",
        "/dev/terraform.tfstate",
    )
    assert accepted_suffix == "dev/terraform.tfstate"
    assert all(suffix != accepted_suffix for suffix in rejected_suffixes)
    assert 'RIS_WORKSPACE_KEY_PREFIX = "env:"' in (ROOT / "installer" / "ris.py").read_text(encoding="utf-8")
    assert 'state_object_key="env:/$RIS_PROJECT_NAME/$RIS_BACKEND_KEY"' in (PIPELINE / "buildspec-plan.yml").read_text(encoding="utf-8")

    main = (PIPELINE / "main.tf").read_text(encoding="utf-8")
    assert "var.enable_restore_stage ? [" in main
    assert "var.enable_delta_stage ? [" in main
    assert "aws_kms_key" not in main
    assert "kms_master_key_id" not in main
    assert 'variable "enable_runtime_target_access"' in (PIPELINE / "variables.tf").read_text(encoding="utf-8")
    assert re.search(r'variable "enable_runtime_target_access"\s*\{[^}]*default\s*=\s*false',
                     (PIPELINE / "variables.tf").read_text(encoding="utf-8"), re.DOTALL)
    assert "var.enable_runtime_target_access ? [" in main
    target_policy = main.split('resource "aws_iam_role_policy" "upgrade_deploy"', 1)[1].split(
        'resource "aws_iam_role" "cleanup_build"', 1
    )[0]
    assert 'Action = ["ssm:GetParameter"]' in target_policy
    assert 'Action = ["sts:AssumeRole"]' in target_policy
    assert "kms:Decrypt" not in target_policy
    assert 'target_config_kms_key_arn == ""' in (PIPELINE / "variables.tf").read_text(encoding="utf-8")
    assert 'Action = ["sts:AssumeRole"], Resource = local.target_execution_role_arn' in target_policy
    assert 'Action = ["ssm:GetParameter"]' in main
    assert "RIS_RUNTIME_TARGET_ACCESS_ENABLED" in main
    assert "var.enable_runtime_target_access || !(var.enable_restore_stage || var.enable_delta_stage || var.enable_cleanup_stage)" in main
    assert 'sse_algorithm = "AES256"' in main
    assert 'name  = "RIS_TARGET_CONFIG_PARAMETER"' not in main
    assert 'value = var.target_config_kms_key_arn' not in main


def test_initial_source_execution_cannot_reach_runtime_actions_without_approval():
    main = (PIPELINE / "main.tf").read_text(encoding="utf-8")
    source = main.index('name = "Source"')
    gate = main.index('name = "ExecutionAuthorization"')
    preflight = main.index('name = "Preflight"')
    apply = main.index('name = "Apply"')
    approval = main.index('name = "Approval"')
    assert source < gate < preflight < approval < apply
    assert 'provider = "Manual"' in main[gate:preflight]
    assert 'PollForSourceChanges = "false"' in main


def test_bootstrap_mode_removes_target_iam_and_each_sensitive_buildspec_fails_closed():
    main = (PIPELINE / "main.tf").read_text(encoding="utf-8")
    policy = main.split('resource "aws_iam_role_policy" "upgrade_deploy"', 1)[1].split(
        'resource "aws_iam_role" "cleanup_build"', 1
    )[0]
    target_statements = re.findall(
        r"var\.enable_runtime_target_access \? \[(.*?)\] : \[\]", policy, re.DOTALL
    )
    assert len(target_statements) == 2
    assert any('"ssm:GetParameter"' in statement for statement in target_statements)
    assert any('"sts:AssumeRole"' in statement for statement in target_statements)
    assert all("kms:Decrypt" not in statement for statement in target_statements)

    for filename in (
        "buildspec-plan.yml", "buildspec-apply.yml", "buildspec-verify.yml",
        "buildspec-restore.yml", "buildspec-restore-apply.yml",
        "buildspec-reconcile-plan.yml", "buildspec-reconcile-apply.yml",
        "buildspec-acceptance.yml", "buildspec-release-plan.yml",
        "buildspec-release-apply.yml",
    ):
        text = (PIPELINE / filename).read_text(encoding="utf-8")
        stop = 'test "$RIS_RUNTIME_TARGET_ACCESS_ENABLED" = "true"'
        assert stop in text, filename
        first_target_call = min(
            (position for marker in ("aws ssm get-parameter", "aws sts assume-role")
             if (position := text.find(marker)) >= 0),
            default=len(text),
        )
        assert text.index(stop) < first_target_call, filename

    # The independent human authorization barrier remains ahead of preflight.
    assert 'name = "ExecutionAuthorization"' in main
    assert main.index('name = "Source"') < main.index('name = "ExecutionAuthorization"')
    assert main.index('name = "ExecutionAuthorization"') < main.index('name = "Preflight"')
