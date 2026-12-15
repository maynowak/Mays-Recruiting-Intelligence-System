"""Static check that each B03 CodePipeline routine has a buildspec/artifact edge."""

from __future__ import annotations

import re
import hashlib
import json
import zipfile
from pathlib import Path

import pytest

from scripts.upgrade.package_pipeline_source import validate_source_zip


ROOT = Path(__file__).resolve().parents[1]
PIPELINE = ROOT / "upgrade" / "pipeline"


def test_each_codebuild_routine_has_a_terraform_project_and_buildspec():
    main = (PIPELINE / "main.tf").read_text(encoding="utf-8")
    routine_map = {
        "candidate": "candidate",
        "build": "build",
        "validate": "validate",
        "plan": "plan",
        "apply": "apply",
        "verify": "verify",
        "restore_plan": "restore",
        "restore_apply": "restore-apply",
        "delta": "delta",
        "acceptance": "acceptance",
        "reconcile_plan": "reconcile-plan",
        "reconcile_apply": "reconcile-apply",
        "release_plan": "release-plan",
        "release_apply": "release-apply",
        "cleanup_plan": "cleanup-plan",
        "cleanup_apply": "cleanup-apply",
        "cleanup_verify": "cleanup-verify",
    }
    for key, buildspec in routine_map.items():
        assert re.search(
            rf'^\s*{key}\s+=\s+"buildspec-{buildspec}\.yml"$',
            main, re.MULTILINE,
        )
        assert f'aws_codebuild_project.upgrade["{key}"]' in main
        assert (PIPELINE / f"buildspec-{buildspec}.yml").is_file()

    pipeline_variables = (PIPELINE / "variables.tf").read_text(encoding="utf-8")
    assert 'variable "source_bucket"' in pipeline_variables
    assert 'variable "approved_source_version_id"' in pipeline_variables
    assert 'variable "source_artifact_sha256"' in pipeline_variables
    assert 'backend "s3" {}' in (PIPELINE / "backend.tf").read_text(encoding="utf-8")


def test_candidate_and_ris_source_provenance_are_fail_closed_without_runtime_pin_promotion():
    candidate = (PIPELINE / "buildspec-candidate.yml").read_text(encoding="utf-8")
    preflight = (PIPELINE / "buildspec.yml").read_text(encoding="utf-8")
    build = (PIPELINE / "buildspec-build.yml").read_text(encoding="utf-8")
    main = (PIPELINE / "main.tf").read_text(encoding="utf-8")
    config = (ROOT / "upgrade" / "config.json").read_text(encoding="utf-8")
    assert "require_s3_source" in candidate and "pipeline_source.py" in preflight
    assert '"candidate_version_key"' in candidate and "upgrade_candidate_remediated_v5" in config
    assert "UPGRADE_GATE" in candidate and "verify_candidate_artifact" in candidate
    assert "verify_candidate_evidence" in build and "verify_candidate_artifact" in build
    assert "PASS_QA_CANDIDATE_ONLY_NOT_DEPLOY_AUTHORIZATION" in (ROOT / "scripts/upgrade/pipeline_provenance.py").read_text(encoding="utf-8")
    assert "82cfee9987293fe33aa596ddc31cae26f2b6d095" in config
    assert "6a52bb3c263c5bc5626be1ce9f7b7cf0e9f509c4" in config
    assert '"mays_orders_commit": "db4f9e79980443de1cd3d5b688a33c0cf0eb771f"' in config
    assert "aws_kms_key" not in main
    assert "kms_master_key_id" not in main
    assert 'sse_algorithm = "AES256"' in main
    assert 'encryption_key {' not in main
    assert "aws:kms" not in (PIPELINE / "buildspec-backup.yml").read_text(encoding="utf-8")


def test_all_shell_scripts_are_pinned_to_lf_line_endings():
    attributes = (ROOT / ".gitattributes").read_text(encoding="utf-8")
    assert "*.sh text eol=lf" in attributes.splitlines()


def test_source_zip_shell_script_crlf_regression_guard(tmp_path):
    archive_path = tmp_path / "source.zip"
    with zipfile.ZipFile(archive_path, "w") as archive:
        archive.writestr("clean.sh", b"#!/usr/bin/env bash" + bytes((10,)) + b"true" + bytes((10,)))
        archive.writestr("mays-runtime.bundle", b"runtime")
        archive.writestr("mays-candidate.bundle", b"candidate")
        manifest = {
            "runtime_mays_bundle_sha256": hashlib.sha256(b"runtime").hexdigest(),
            "candidate_mays_bundle_sha256": hashlib.sha256(b"candidate").hexdigest(),
        }
        archive.writestr("ris-source-manifest.json", json.dumps(manifest))
    assert validate_source_zip(archive_path) == {"shell_scripts": 1}

    with zipfile.ZipFile(archive_path, "a") as archive:
        archive.writestr("nested/bad.sh", b"#!/usr/bin/env bash" + bytes((13, 10)) + b"false" + bytes((13, 10)))
    with pytest.raises(ValueError, match=re.escape("shell script contains CRLF: nested/bad.sh")):
        validate_source_zip(archive_path)


def test_pipeline_artifacts_form_a_contiguous_build_to_restore_chain():
    main = (PIPELINE / "main.tf").read_text(encoding="utf-8")
    assert 'pipeline_type  = "V1"' in main
    assert 'execution_mode = "SUPERSEDED"' in main
    assert 'concurrent_build_limit = 1' in main
    assert 'provider         = "S3"' in main
    assert 'PollForSourceChanges = "false"' in main
    assert 'CodeStarSourceConnection' not in main
    assert 'codeconnections:UseConnection' not in main
    assert 'github_owner' not in (PIPELINE / "variables.tf").read_text(encoding="utf-8")
    assert 'github_repo' not in (PIPELINE / "variables.tf").read_text(encoding="utf-8")
    assert 'DetectChanges' not in main
    assert 'name = "ExecutionAuthorization"' in main
    assert 'GetObjectVersion' in main
    assert 'git clone --quiet --filter=blob:none https://github.com' not in (PIPELINE / "buildspec-candidate.yml").read_text(encoding="utf-8")
    assert 'mays-candidate.bundle' in (PIPELINE / "buildspec-candidate.yml").read_text(encoding="utf-8")
    assert 'mays-runtime.bundle' in (PIPELINE / "buildspec-build.yml").read_text(encoding="utf-8")
    assert main.index('name = "ExecutionAuthorization"') > main.index('name = "Source"')
    assert main.index('name = "ExecutionAuthorization"') < main.index('name = "Preflight"')
    edges = (
        (
            'output_artifacts = ["candidate_evidence"]',
            'input_artifacts  = ["source", "candidate_evidence", "preflight"]',
        ),
        ('output_artifacts = ["deployment_package"]', 'input_artifacts  = ["deployment_package"]'),
        ('output_artifacts = ["validated_package"]', 'input_artifacts  = ["validated_package"]'),
        ('output_artifacts = ["saved_plan"]', 'input_artifacts  = ["saved_plan"]'),
        ('output_artifacts = ["apply_evidence"]', 'input_artifacts  = ["apply_evidence"]'),
        ('output_artifacts = ["restore_handoff"]', None),
    )
    for output, next_input in edges:
        assert output in main
        if next_input:
            assert next_input in main

    expected_artifact_files = {
        "candidate": ("candidate-evidence.json", "candidate-module-hashes.json", "upgrade-gate.json"),
        "build": ("deployment-package.zip", "build-handoff.json"),
        "validate": ("validated-package.zip", "build-handoff.json"),
        "plan": ("deployment-package.zip", "ris-dev2-plan.tfplan", "plan-manifest.json", "plan-summary.json"),
        "apply": ("deployment-package.zip", "ris-dev2-plan.tfplan", "plan-manifest.json", "apply-metadata.json"),
        "verify": ("restore-handoff.json", "apply-metadata.json"),
        "restore_plan": ("restore-plan.json",),
        "restore_apply": ("restore-handoff.json", "restore-result.json"),
        "delta": ("delta-plan.json", "version-switch.json"),
    }
    buildspec_files = {"restore_plan": "restore", "restore_apply": "restore-apply"}
    for buildspec, expected_files in expected_artifact_files.items():
        filename = buildspec_files.get(buildspec, buildspec)
        text = (PIPELINE / f"buildspec-{filename}.yml").read_text(encoding="utf-8")
        assert "artifacts:" in text
        assert "files:" in text
        for name in expected_files:
            assert f"- {name}" in text

    plan = (PIPELINE / "buildspec-plan.yml").read_text(encoding="utf-8")
    assert "mapfile -t target_vars" in plan
    assert '"${target_vars[@]}" plan' in plan
    assert "runtime_preflight.py" in plan
    assert "scripts.upgrade.plan_policy import validate_plan_actions" in plan
    assert '"deployment_mode": mode' in plan
    assert '"approved_in_place_update_addresses"' in plan
    assert "Confirm the publisher update's before/after diff and rationale" in (
        PIPELINE / "main.tf"
    ).read_text(encoding="utf-8")

    main = (PIPELINE / "main.tf").read_text(encoding="utf-8")
    restore = (PIPELINE / "buildspec-restore.yml").read_text(encoding="utf-8")
    restore_script = (ROOT / "scripts" / "upgrade" / "restore.py").read_text(encoding="utf-8")
    assert 'for_each = var.enable_restore_stage ? [1] : []' in main
    assert 'name = "RestoreApproval"' in main
    assert 'name = "RestorePreflight"' in main
    assert 'name = "RestoreIdentity"' in main
    assert 'input_artifacts  = ["source", "restore_handoff", "restore_plan"]' in main
    assert 'output_artifacts = ["restore_result"]' in main
    assert '"restore_owner_approval_id"' in restore_script
    assert 'cognito-idp", "describe-user-pool"' in restore
    restore_apply = (PIPELINE / "buildspec-restore-apply.yml").read_text(encoding="utf-8")
    assert "--apply --approval-ref" in restore_apply
    assert "restore plan changed after approval" in restore_apply
    delta = (PIPELINE / "buildspec-delta.yml").read_text(encoding="utf-8")
    delta_script = (ROOT / "scripts" / "upgrade" / "delta.py").read_text(encoding="utf-8")
    assert 'for_each = var.enable_delta_stage ? [1] : []' in main
    assert 'name = "DeltaPlan"' in main
    assert 'name = "DeltaReview"' in main
    assert "approval_authorizes_switch" in delta_script
    assert "old-maintenance-evidence.json" in delta
    assert "version-switch.json" in delta
    assert '"partner_config_mutated": False' in delta


def test_codepipeline_waits_for_its_source_and_artifact_iam_policy():
    main = (PIPELINE / "main.tf").read_text(encoding="utf-8")
    pipeline = re.search(
        r'resource "aws_codepipeline" "upgrade"\s*\{(.*?)\n\}',
        main,
        re.DOTALL,
    )
    assert pipeline is not None
    assert re.search(
        r"^\s*depends_on\s*=\s*\[aws_iam_role_policy\.pipeline\]\s*$",
        pipeline.group(1),
        re.MULTILINE,
    )

    policy = re.search(
        r'resource "aws_iam_role_policy" "pipeline"\s*\{(.*?)\n\}',
        main,
        re.DOTALL,
    )
    assert policy is not None
    assert '"s3:GetBucketVersioning", "s3:GetBucketLocation"' in policy.group(1)
    assert "${var.source_bucket}" in policy.group(1)


def test_dev2_target_role_and_ssm_string_are_terraform_managed_and_minimal():
    main = (PIPELINE / "main.tf").read_text(encoding="utf-8")
    variables = (PIPELINE / "variables.tf").read_text(encoding="utf-8")
    role = re.search(
        r'resource "aws_iam_role" "dev2_target_execution"\s*\{(.*?)\n\}',
        main, re.DOTALL,
    )
    policy = re.search(
        r'resource "aws_iam_role_policy" "dev2_target_plan"\s*\{(.*?)\n\}',
        main, re.DOTALL,
    )
    parameter = re.search(
        r'resource "aws_ssm_parameter" "dev2_target_configuration"\s*\{(.*?)\n\}',
        main, re.DOTALL,
    )
    deploy_policy = re.search(
        r'resource "aws_iam_role_policy" "upgrade_deploy"\s*\{(.*?)\n\}',
        main, re.DOTALL,
    )
    assert role and policy and parameter and deploy_policy
    assert 'count = var.enable_runtime_target_access ? 1 : 0' in role.group(1)
    assert 'aws_iam_role.upgrade_deploy.arn' in role.group(1)
    assert 'aws_ssm_parameter.dev2_target_configuration[0].arn' not in main
    for action in ('"s3:GetObject"', '"s3:GetObjectVersion"', '"s3:ListBucket"',
                   '"dynamodb:DescribeTable"', '"dynamodb:GetItem"',
                   '"dynamodb:PutItem"', '"dynamodb:DeleteItem"'):
        assert action in policy.group(1)
    assert '"s3:PutObject"' not in policy.group(1)
    assert '"Resource" = "*"' not in policy.group(1)
    assert 'type        = "String"' in parameter.group(1)
    assert 'jsonencode(var.target_configuration)' in parameter.group(1)
    assert '"kms:Decrypt"' not in deploy_policy.group(1)
    assert '"target_configuration"' in variables
    assert 'target_configuration.enable_cloudtrail == false' in variables
    assert 'target_configuration.orders_lifecycle == "disabled"' in variables


def test_upgrade_maintenance_switch_blocks_api_writes_and_pauses_both_sqs_mappings():
    root_tf = (ROOT / "terraform" / "main.tf").read_text(encoding="utf-8")
    root_vars = (ROOT / "terraform" / "variables.tf").read_text(encoding="utf-8")
    lambda_tf = (ROOT / "terraform" / "modules" / "lambda" / "main.tf").read_text(encoding="utf-8")
    dispatch_tf = (ROOT / "terraform" / "modules" / "agent_transport" / "lambda.tf").read_text(encoding="utf-8")
    handler = (ROOT / "lambda" / "handler.py").read_text(encoding="utf-8")
    assert 'variable "upgrade_maintenance_mode"' in root_vars
    assert 'variable "upgrade_workers_paused"' in root_vars
    assert "RIS_UPGRADE_MAINTENANCE_MODE" in lambda_tf
    assert "RIS_UPGRADE_WORKERS_PAUSED" in lambda_tf
    assert "enabled          = !var.upgrade_workers_paused" in lambda_tf
    assert "enabled                            = !var.upgrade_workers_paused" in dispatch_tf
    assert "upgrade_maintenance_mode        = var.upgrade_maintenance_mode" in root_tf
    assert "upgrade_workers_paused          = var.upgrade_workers_paused" in root_tf
    assert "_assert_upgrade_writes_enabled()" in handler
    assert "_assert_upgrade_workers_enabled()" in handler


def test_b05_pipeline_wires_final_reconcile_partner_acceptance_and_write_release():
    main = (PIPELINE / "main.tf").read_text(encoding="utf-8")
    assert 'reconcile_plan  = "buildspec-reconcile-plan.yml"' in main
    assert 'reconcile_apply = "buildspec-reconcile-apply.yml"' in main
    for stage in ("FinalReconcilePlan", "FinalReconcileApproval", "FinalReconcile",
                  "PartnerSwitch", "PartnerAcceptanceCheck", "PartnerAcceptanceApproval",
                  "V2WriteRelease"):
        assert f'name = "{stage}"' in main
    assert 'input_artifacts  = ["source", "restore_handoff", "restore_result", "delta_plan", "final_reconcile_plan"]' in main
    assert 'output_artifacts = ["reconcile_result"]' in main
    assert 'output_artifacts = ["acceptance_evidence"]' in main
    reconcile_apply = (PIPELINE / "buildspec-reconcile-apply.yml").read_text(encoding="utf-8")
    assert "CODEPIPELINE_FINAL_DELTA_APPROVAL" in reconcile_apply
    assert "target_writes_paused" in reconcile_apply
    assert "v2_api_base_url" in (PIPELINE / "buildspec-delta.yml").read_text(encoding="utf-8")
    assert 'variable "target_v2_api_base_url"' in (PIPELINE / "variables.tf").read_text(encoding="utf-8")
    assert "${var.old_api_base_url}" in main and "${var.target_v2_api_base_url}" in main
    acceptance = (PIPELINE / "buildspec-acceptance.yml").read_text(encoding="utf-8")
    assert "partner_acceptance.py" in acceptance
    assert "acceptance_suite.py" in acceptance
    assert '"$receipt_dir/restore-result.json"' in acceptance
    assert "restore-result.json" in (PIPELINE / "buildspec-reconcile-apply.yml").read_text(encoding="utf-8")
    assert 'input_artifacts  = ["source", "candidate_evidence", "restore_handoff", "delta_plan", "reconcile_result"]' in main
    assert 'input_artifacts  = ["source", "restore_handoff", "restore_result"]' in main
    for group in ("ris_mays_integration", "gdpr_consent_erasure",
                  "security_identity_tenant", "upgrade_data_integrity"):
        assert group in (ROOT / "scripts" / "upgrade" / "acceptance_suite.py").read_text(encoding="utf-8")
        assert group in (PIPELINE / "buildspec-release-plan.yml").read_text(encoding="utf-8")
        assert group in (PIPELINE / "buildspec-release-apply.yml").read_text(encoding="utf-8")
    assert "V2WriteRelease" in main
    assert "local/synthetic tests are NOT legal/privacy approval" in main
    assert "RIS_PRIVACY_DATA_INVENTORY_V1.md" in main
    assert "third-party transfer decisions remain open" in main
    assert "generic/local test PASS is not a legal hold" in main


def test_b07_cleanup_is_default_disabled_ordered_and_bound_to_exact_artifacts():
    main = (PIPELINE / "main.tf").read_text(encoding="utf-8")
    variables = (PIPELINE / "variables.tf").read_text(encoding="utf-8")
    cleanup = (ROOT / "scripts" / "upgrade" / "cleanup.py").read_text(encoding="utf-8")
    assert 'variable "enable_cleanup_stage"' in variables
    assert re.search(r'variable "enable_cleanup_stage"\s*\{[^}]*default\s*=\s*false', variables)
    assert "!var.enable_cleanup_stage || var.enable_delta_stage" in main
    stages = ("RollbackWindowClosure", "OldCleanupPlan", "OldCleanupApproval",
              "OldCleanupApply", "OldCleanupVerify")
    positions = [main.index(f'name = "{stage}"') for stage in stages]
    assert positions == sorted(positions)
    assert positions[0] > main.index('name = "V2WriteRelease"')
    assert 'input_artifacts  = ["source", "deployment_package", "acceptance_evidence", "write_release_evidence"]' in main
    assert 'output_artifacts = ["old_cleanup_plan"]' in main
    assert 'input_artifacts  = ["source", "old_cleanup_plan", "acceptance_evidence", "write_release_evidence"]' in main
    assert 'output_artifacts = ["old_cleanup_apply"]' in main
    assert 'input_artifacts  = ["source", "old_cleanup_plan", "old_cleanup_apply"]' in main
    assert 'output_artifacts = ["old_cleanup_report"]' in main
    assert 'contains(["cleanup_plan", "cleanup_apply", "cleanup_verify"], each.key) ? aws_iam_role.cleanup_build[0].arn' in main
    assert "terraform_source_sha256" in cleanup
    assert "is_plan_safe(plan, \"ris-dev-old\", \"dev\")" in cleanup
    assert "evaluate_plan(plan)" in cleanup
    assert "verify_approved_cleanup_plan" in cleanup
    assert "PASS_OLD_TERRAFORM_CLEANUP_VERIFIED" in cleanup
    for buildspec in ("cleanup-plan", "cleanup-apply", "cleanup-verify"):
        text = (PIPELINE / f"buildspec-{buildspec}.yml").read_text(encoding="utf-8")
        assert "RIS_CLEANUP_ENABLED" in text
        assert "RIS_OLD_CLEANUP_ROLE_ARN" in text
        assert "terraform" in text
    cleanup_outputs = {
        "cleanup-plan": ("old-cleanup.tfplan", "old-cleanup-manifest.json", "old-terraform.zip"),
        "cleanup-apply": ("old-cleanup-apply.json",),
        "cleanup-verify": ("old-cleanup-report.json",),
    }
    for buildspec, outputs in cleanup_outputs.items():
        text = (PIPELINE / f"buildspec-{buildspec}.yml").read_text(encoding="utf-8")
        assert "artifacts:" in text and "files:" in text
        for output in outputs:
            assert f"- {output}" in text
    assert " apply -input=false -lock-timeout=5m \"$plan_dir/old-cleanup.tfplan\"" in (PIPELINE / "buildspec-cleanup-apply.yml").read_text(encoding="utf-8")
    assert " state pull > \"$workspace/final-state.json\"" in (PIPELINE / "buildspec-cleanup-verify.yml").read_text(encoding="utf-8")


def test_end_to_end_lifecycle_order_stop_resume_and_rollback_contract():
    main = (PIPELINE / "main.tf").read_text(encoding="utf-8")
    ordered_stages = (
        "Source", "ExecutionAuthorization", "Preflight", "CandidateEvidence", "BuildPackage", "Validate",
        "Plan", "Approval", "Apply", "Verify", "RestorePreflight",
        "RestoreApproval", "RestoreIdentity", "DeltaPlan", "DeltaReview",
        "FinalReconcilePlan", "FinalReconcileApproval", "FinalReconcile",
        "PartnerSwitch", "PartnerAcceptanceCheck", "PartnerAcceptanceApproval",
        "V2WriteReleasePlan", "V2WriteReleaseApproval", "V2WriteRelease",
        "RollbackWindowClosure", "OldCleanupPlan", "OldCleanupApproval",
        "OldCleanupApply", "OldCleanupVerify",
    )
    positions = [main.index(f'name = "{stage}"') for stage in ordered_stages]
    assert positions == sorted(positions)

    variables = (PIPELINE / "variables.tf").read_text(encoding="utf-8")
    for gate in ("enable_backup_stage", "enable_restore_stage", "enable_delta_stage",
                 "enable_cleanup_stage"):
        assert re.search(rf'variable "{gate}"\s*\{{[^}}]*default\s*=\s*false', variables)

    # Each mutating/finalization command has an explicit gate or approved-plan check;
    # a failed prerequisite exits before the command and cannot silently advance.
    for filename, stop_text in (
        ("buildspec-restore-apply.yml", "RESTORE STOP: feature gate is disabled"),
        ("buildspec-delta.yml", "DELTA STOP: stage is disabled"),
        ("buildspec-cleanup-apply.yml", "OLD CLEANUP APPLY STOP: B07 is disabled"),
        ("buildspec-release-apply.yml", "WRITE RELEASE APPLY STOP: B05 is disabled"),
    ):
        assert stop_text in (PIPELINE / filename).read_text(encoding="utf-8")

    acceptance = (ROOT / "scripts" / "upgrade" / "partner_acceptance.py").read_text(encoding="utf-8")
    runtime = (ROOT / "scripts" / "upgrade" / "target_runtime_evidence.py").read_text(encoding="utf-8")
    marker = (ROOT / "scripts" / "upgrade" / "release_marker.py").read_text(encoding="utf-8")
    assert "V2 writes were released; simple rollback is prohibited" in acceptance
    assert "write-release boundary marker already exists; simple rollback is prohibited" in runtime
    assert "write_marker(" in marker and 'ConditionExpression="attribute_not_exists(workId)"' in marker
    assert "write_release_marker_present" in (PIPELINE / "buildspec-release-apply.yml").read_text(encoding="utf-8")

    # Resume means a new/retried execution only from revalidated immutable inputs;
    # changed config, evidence, state serial, or plans require regeneration/reapproval.
    release_apply = (PIPELINE / "buildspec-release-apply.yml").read_text(encoding="utf-8")
    cleanup_apply = (PIPELINE / "buildspec-cleanup-apply.yml").read_text(encoding="utf-8")
    assert "verify_approved_plan" in release_apply
    assert "verify_approved_cleanup_plan" in cleanup_apply
    assert " state pull > " in release_apply and " state pull > " in cleanup_apply


def test_orchestra_c_handoff_and_release_matrix_preserve_open_gates():
    reports = ROOT / "docs" / "reports"
    matrix = (reports / "RIS-UPGRADE-ORCHESTRA-C-01-RELEASE-MATRIX.md").read_text(encoding="utf-8")
    handoff = (reports / "RIS-UPGRADE-ORCHESTRA-C-01-HANDOFF.md").read_text(encoding="utf-8")
    runbook = (ROOT / "docs" / "runbooks" / "RIS-UPGRADE-ORCHESTRA-C-01-OPERATOR-RUNBOOK.md").read_text(encoding="utf-8")
    for required in (
        "RIS_PRIVACY_DATA_INVENTORY_V1.md", "RIS_PRIVACY_CAPABILITY_CONTRACT.md",
        "RIS-PRIVACY-R08-GATE-B-ORCH-01-LEGAL-DECISIONS.md", "BLOCKED",
        "backup/PITR", "Third-party", "No AWS mutation", "145",
    ):
        assert required in matrix
    assert "No AWS mutation" in handoff and "Destroy" in handoff
    for required in ("STOP immediately", "Resume is **not**", "simple OLD rollback",
                     "durable WorkItems", "Legal", "B07"):
        assert required in runbook
