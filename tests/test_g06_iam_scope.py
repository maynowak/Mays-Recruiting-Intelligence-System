"""Offline regression tests for the narrowly scoped G06 IAM corrections."""

from pathlib import Path
import re

import pytest


ROOT = Path(__file__).resolve().parents[1]
LAMBDA_TF = ROOT / "terraform" / "modules" / "lambda" / "main.tf"


def _policy_resource(source: str, name: str, *, required: bool = True):
    match = re.search(
        rf'resource "aws_iam_role_policy" "{re.escape(name)}"\s*\{{(.*?)\n\}}',
        source,
        re.DOTALL,
    )
    if required:
        assert match, f"missing IAM policy resource {name}"
    return match.group(1) if match else None


def _assert_optional_dormant_policy(
    source: str,
    *,
    module_variables_source: str,
    policy_name: str,
    environment_flag: str,
    table_arn_variable: str,
    expected_actions: set[str],
    environment_flag_variable: str | None = None,
):
    """Keep disabled features grant-free, and constrain any future grant."""
    if environment_flag_variable is None:
        assert re.search(
            rf'{re.escape(environment_flag)}\s*=\s*"false"',
            source,
        ), f"{environment_flag} must remain disabled in the current target contract"
    else:
        assert re.search(
            rf'{re.escape(environment_flag)}\s*=\s*tostring\('
            rf'var\.{re.escape(environment_flag_variable)}\)',
            source,
        ), f"{environment_flag} must use its explicit opt-in variable"
        variable = re.search(
            rf'variable\s+"{re.escape(environment_flag_variable)}"\s*\{{(.*?)\n\}}',
            module_variables_source,
            re.DOTALL,
        )
        assert variable and re.search(
            r"default\s*=\s*false\b", variable.group(1)
        ), f"{environment_flag_variable} must remain disabled by default"

    policy = _policy_resource(source, policy_name, required=False)
    if policy is None:
        policy_blocks = re.findall(
            r'resource "aws_iam_role_policy" "[^"]+"\s*\{(.*?)\n\}',
            source,
            re.DOTALL,
        )
        assert all(table_arn_variable not in block for block in policy_blocks), (
            f"{table_arn_variable} must not receive an effective inline-policy grant"
        )
        assert all(
            not re.search(r'"dynamodb:\*"', block)
            for block in policy_blocks
        ), "wildcard DynamoDB actions must not grant dormant feature access"
        assert all(
            not (
                re.search(r'"dynamodb:[A-Za-z*]+"\s*,?', block)
                and re.search(r'Resource\s*=\s*\[\s*"\*"\s*\]', block)
            )
            for block in policy_blocks
        ), "wildcard resources must not grant dormant feature access"
        return

    # A future separately approved activation must make the grant conditional
    # and keep its action/resource set exact; an unconditional dormant grant
    # is not an acceptable implementation.
    count = re.search(
        r"count\s*=\s*var\.([A-Za-z0-9_]+)\s*\?\s*1\s*:\s*0",
        policy,
    )
    assert count, "future dormant-feature grant must be controlled by a boolean opt-in"
    variable = re.search(
        rf'variable\s+"{re.escape(count.group(1))}"\s*\{{(.*?)\n\}}',
        module_variables_source,
        re.DOTALL,
    )
    assert variable and re.search(r"default\s*=\s*false\b", variable.group(1)), (
        "future dormant-feature IAM opt-in must default to false"
    )
    actions = set(re.findall(r'"dynamodb:[A-Za-z]+"\s*,?', policy))
    actions = {action.strip('", ') for action in actions}
    assert actions == expected_actions
    assert f"Resource = [var.{table_arn_variable}]" in policy
    assert 'Resource = ["*"]' not in policy


def test_future_upload_cutover_policy_contract_rejects_unconditional_or_broad_grants():
    source_prefix = 'ERASURE_UPLOAD_CUTOVER_ENABLED = "false"\n'
    variables = '''variable "upload_cutover_enabled" {
  type    = bool
  default = false
}'''
    allowed_policy = '''resource "aws_iam_role_policy" "lambda_upload_cutover" {
  count = var.upload_cutover_enabled ? 1 : 0
  policy = jsonencode({
    Action = ["dynamodb:GetItem", "dynamodb:PutItem"]
    Resource = [var.upload_cutover_table_arn]
  })
}'''
    _assert_optional_dormant_policy(
        source_prefix + allowed_policy,
        module_variables_source=variables,
        policy_name="lambda_upload_cutover",
        environment_flag="ERASURE_UPLOAD_CUTOVER_ENABLED",
        table_arn_variable="upload_cutover_table_arn",
        expected_actions={"dynamodb:GetItem", "dynamodb:PutItem"},
    )

    broad_policy = allowed_policy.replace(
        "Resource = [var.upload_cutover_table_arn]",
        'Resource = ["*"]',
    )
    with pytest.raises(AssertionError):
        _assert_optional_dormant_policy(
            source_prefix + broad_policy,
            module_variables_source=variables,
            policy_name="lambda_upload_cutover",
            environment_flag="ERASURE_UPLOAD_CUTOVER_ENABLED",
            table_arn_variable="upload_cutover_table_arn",
            expected_actions={"dynamodb:GetItem", "dynamodb:PutItem"},
        )

    unconditional_policy = allowed_policy.replace(
        "count = var.upload_cutover_enabled ? 1 : 0\n", ""
    )
    with pytest.raises(AssertionError):
        _assert_optional_dormant_policy(
            source_prefix + unconditional_policy,
            module_variables_source=variables,
            policy_name="lambda_upload_cutover",
            environment_flag="ERASURE_UPLOAD_CUTOVER_ENABLED",
            table_arn_variable="upload_cutover_table_arn",
            expected_actions={"dynamodb:GetItem", "dynamodb:PutItem"},
        )


def test_future_deletion_ledger_policy_contract_is_table_scoped():
    source = '''DELETION_LEDGER_ENABLED = "false"
resource "aws_iam_role_policy" "lambda_deletion_ledger" {
  count = var.deletion_ledger_enabled ? 1 : 0
  policy = jsonencode({
    Action = ["dynamodb:GetItem", "dynamodb:PutItem", "dynamodb:Scan"]
    Resource = [var.deletion_ledger_table_arn]
  })
}'''
    variables = '''variable "deletion_ledger_enabled" {
  type    = bool
  default = false
}'''
    _assert_optional_dormant_policy(
        source,
        module_variables_source=variables,
        policy_name="lambda_deletion_ledger",
        environment_flag="DELETION_LEDGER_ENABLED",
        table_arn_variable="deletion_ledger_table_arn",
        expected_actions={
            "dynamodb:Scan",
            "dynamodb:GetItem",
            "dynamodb:PutItem",
        },
    )


def test_disabled_upload_cutover_has_no_effective_grant_and_future_grant_is_narrow():
    source = LAMBDA_TF.read_text(encoding="utf-8")
    module_variables = (
        ROOT / "terraform" / "modules" / "lambda" / "variables.tf"
    ).read_text(encoding="utf-8")
    _assert_optional_dormant_policy(
        source,
        module_variables_source=module_variables,
        policy_name="lambda_upload_cutover",
        environment_flag="ERASURE_UPLOAD_CUTOVER_ENABLED",
        table_arn_variable="upload_cutover_table_arn",
        expected_actions={"dynamodb:GetItem", "dynamodb:PutItem"},
        environment_flag_variable="erasure_upload_cutover_enabled",
    )


def test_disabled_deletion_ledger_has_no_effective_grant_and_future_grant_is_narrow():
    source = LAMBDA_TF.read_text(encoding="utf-8")
    module_variables = (
        ROOT / "terraform" / "modules" / "lambda" / "variables.tf"
    ).read_text(encoding="utf-8")
    _assert_optional_dormant_policy(
        source,
        module_variables_source=module_variables,
        policy_name="lambda_deletion_ledger",
        environment_flag="DELETION_LEDGER_ENABLED",
        table_arn_variable="deletion_ledger_table_arn",
        expected_actions={
            "dynamodb:Scan",
            "dynamodb:GetItem",
            "dynamodb:PutItem",
        },
    )


def test_document_version_permissions_are_limited_to_c1b_document_paths():
    source = LAMBDA_TF.read_text(encoding="utf-8")
    policy = _policy_resource(source, "lambda_documents")
    runtime = (ROOT / "lambda" / "handler.py").read_text(encoding="utf-8")
    document_keys = (ROOT / "lambda" / "documents.py").read_text(encoding="utf-8")
    version_adapter = (
        ROOT / "agents" / "ecosystem" / "privacy_s3_erasure.py"
    ).read_text(encoding="utf-8")

    # The operation owner prefix is computed from verified durable operation
    # context, not a client-supplied identity. The existing per-action callback
    # checks operation, freeze and phase before each S3 request.
    assert 'f"tenant/{current.tenant_id}/users/"' in runtime
    assert 'f"{current.user_id}/documents/"' in runtime
    assert 'event.get("tenant_id")' not in runtime
    assert 'event.get("user_id")' not in runtime
    assert 'return f"tenant/{tenant}/users/{user_id}/documents/{doc_id}"' in document_keys
    assert '"Prefix": self.prefix' in version_adapter
    assert "list_object_versions(**kwargs)" in version_adapter

    # Version inventory is scoped to the document path, not the bucket's other
    # tenant data or a bucket-wide list action.
    assert 'Action   = ["s3:ListBucketVersions"]' in policy
    assert '"s3:prefix" = ["tenant/*/users/*/documents/*"]' in policy
    assert 'Resource = [var.documents_bucket_arn]' in policy
    assert '"s3:ListBucketVersions"' not in policy.split(
        'Action   = ["s3:ListBucket"]', 1)[1].split("},", 1)[0]

    # Preserve the distinct legacy ListBucket use; do not broaden its action.
    assert 'Action   = ["s3:ListBucket"]' in policy
    assert "Resource = [var.documents_bucket_arn]" in policy
    assert '"s3:ListBucketMultipartUploads"' in policy
    assert '"s3:prefix" = ["tenant/*/users/*/documents/*"]' in policy

    # No trusted per-request IAM identity mechanism exists on this shared role.
    assert "sts:TagSession" not in source
    assert "aws:PrincipalTag" not in source
    assert 'resource "aws_iam_role" "owner' not in source

    # Version deletion remains document-path scoped in IAM and exact-owner
    # scoped in the adapter; it requires a concrete VersionId.
    assert 'Action   = ["s3:DeleteObjectVersion"]' in policy
    version_delete = policy.split(
        'Action   = ["s3:DeleteObjectVersion"]', 1)[1].split("},", 1)[0]
    assert '"${var.documents_bucket_arn}/tenant/*/users/*/documents/*"' in version_delete
    assert '"${var.documents_bucket_arn}/tenant/*"' not in version_delete
    assert '"${var.documents_bucket_arn}/*"' not in policy
    assert 'if not object_ref.key.startswith(self.prefix) or not object_ref.version_id:' in version_adapter
    assert 'VersionId=object_ref.version_id' in version_adapter
