"""Storage lifecycle contracts for RIS-STORAGE-CONSOLIDATION-01."""

from pathlib import Path

from installer.shared_infra_guard import evaluate_plan


ROOT = Path(__file__).resolve().parents[1]


def text(path: str) -> str:
    return (ROOT / path).read_text(encoding="utf-8")


def test_generic_data_bucket_has_no_remaining_terraform_or_iam_wiring():
    root = text("terraform/main.tf")
    iam = text("terraform/modules/iam/main.tf")

    assert 'resource "aws_s3_bucket" "data"' not in root
    assert 'resource "aws_s3_bucket_versioning" "data"' not in root
    assert 'resource "aws_s3_bucket_server_side_encryption_configuration" "data"' not in root
    assert 'resource "aws_s3_bucket_public_access_block" "data"' not in root
    assert "aws_s3_bucket.data" not in root
    assert "ris-dev2-dev-data" not in iam
    assert "health-state" in root


def test_documents_bucket_contract_remains_intact():
    root = text("terraform/main.tf")
    documents = text("terraform/modules/documents/main.tf")
    lambda_module = text("terraform/modules/lambda/main.tf")
    handlers = text("lambda/documents.py")

    assert 'module "documents"' in root
    assert 'resource "aws_s3_bucket" "documents"' in documents
    assert 'resource "aws_s3_bucket_versioning" "documents"' in documents
    assert 'status = "Enabled"' in documents
    assert "tenant/{tenantId}/users/{userId}/documents/{docId}" in documents
    assert "DOCUMENTS_BUCKET" in lambda_module
    assert "tenant/{tenant}/users/{user_id}/documents/{doc_id}" in handlers
    assert "delete_all_for_user" in text("lambda/documents.py")


def test_analysis_jobs_storage_is_gated_migrated_and_destroy_protected():
    root_variables = text("terraform/variables.tf")
    root = text("terraform/main.tf")
    module = text("terraform/modules/analysis_runtime/main.tf")
    module_variables = text("terraform/modules/analysis_runtime/variables.tf")
    module_outputs = text("terraform/modules/analysis_runtime/outputs.tf")
    preflight = text("scripts/upgrade/runtime_preflight.py")

    assert 'variable "enable_analysis_jobs_storage"' in root_variables
    assert "default     = false" in root_variables.split(
        'variable "enable_analysis_jobs_storage"', 1
    )[1].split("\n}", 1)[0]
    assert "enable_analysis_jobs_storage = var.enable_analysis_jobs_storage" in root
    assert "jobs_storage_enabled = var.enable_analysis_runtime || var.enable_analysis_jobs_storage" in module

    for resource in (
        'aws_s3_bucket" "jobs"',
        'aws_s3_bucket_public_access_block" "jobs"',
        'aws_s3_bucket_server_side_encryption_configuration" "jobs"',
        'aws_s3_bucket_lifecycle_configuration" "jobs"',
    ):
        block = module.split(f'resource "{resource}', 1)[1].split("\n}", 1)[0]
        assert "count  = local.jobs_storage_enabled ? 1 : 0" in block
        assert "prevent_destroy = true" in block

    for resource in (
        "aws_s3_bucket.jobs",
        "aws_s3_bucket_public_access_block.jobs",
        "aws_s3_bucket_server_side_encryption_configuration.jobs",
        "aws_s3_bucket_lifecycle_configuration.jobs",
    ):
        assert f"from = {resource}\n  to   = {resource}[0]" in module

    assert "jobs_storage_enabled ? aws_s3_bucket.jobs[0].bucket : \"\"" in module_outputs
    assert 'target.get("enable_analysis_jobs_storage", True)' in preflight
    assert "explicit false plus a reviewed" in preflight


def test_data_bucket_retirement_requires_scoped_shared_teardown():
    addresses = (
        ("aws_s3_bucket.data", "aws_s3_bucket"),
        ("aws_s3_bucket_versioning.data", "aws_s3_bucket_versioning"),
        ("aws_s3_bucket_server_side_encryption_configuration.data",
         "aws_s3_bucket_server_side_encryption_configuration"),
        ("aws_s3_bucket_public_access_block.data",
         "aws_s3_bucket_public_access_block"),
    )
    plan = {
        "complete": True,
        "errored": False,
        "variables": {},
        "resource_changes": [
            {
                "address": address,
                "type": resource_type,
                "change": {
                    "actions": ["delete"],
                    "before": {"bucket": "ris-dev2-dev-data"},
                },
            }
            for address, resource_type in addresses
        ],
    }

    unscoped = evaluate_plan(plan)
    assert not unscoped.safe
    assert unscoped.code == "ROOT_DATA_BUCKET_DESTRUCTION_BLOCKED"

    authorized = evaluate_plan(
        plan,
        "CHG-approved DEV2 retirement",
        allow_dev2_root_data_teardown=True,
    )
    assert authorized.safe
    assert authorized.code == "SHARED_TEARDOWN_AUTHORIZED"
    assert len(authorized.findings) == 4

    documents_plan = {
        **plan,
        "resource_changes": [{
            "address": "module.documents.aws_s3_bucket.documents",
            "type": "aws_s3_bucket",
            "change": {"actions": ["delete"]},
        }],
    }
    protected = evaluate_plan(documents_plan)
    assert not protected.safe
    assert protected.code == "MISSING_OR_FALSE_TRANSPORT_FLAG"
