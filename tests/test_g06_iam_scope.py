"""Offline regression tests for the narrowly scoped G06 IAM corrections."""

from pathlib import Path
import re


ROOT = Path(__file__).resolve().parents[1]
LAMBDA_TF = ROOT / "terraform" / "modules" / "lambda" / "main.tf"


def _policy_resource(source: str, name: str) -> str:
    match = re.search(
        rf'resource "aws_iam_role_policy" "{re.escape(name)}"\s*\{{(.*?)\n\}}',
        source,
        re.DOTALL,
    )
    assert match, f"missing IAM policy resource {name}"
    return match.group(1)


def test_upload_cutover_read_is_allowed_only_on_cutover_table():
    source = LAMBDA_TF.read_text(encoding="utf-8")
    policy = _policy_resource(source, "lambda_upload_cutover")

    assert '"dynamodb:GetItem"' in policy
    assert '"dynamodb:PutItem"' in policy
    assert "var.upload_cutover_table_arn" in policy
    assert "var.documents_bucket_arn" not in policy
    assert "Resource = [\"*\"]" not in policy
    assert '"dynamodb:Scan"' not in policy
    assert '"dynamodb:Query"' not in policy


def test_document_version_listing_fails_closed_without_owner_bound_iam_context():
    source = LAMBDA_TF.read_text(encoding="utf-8")
    policy = _policy_resource(source, "lambda_documents")
    runtime = (ROOT / "lambda" / "handler.py").read_text(encoding="utf-8")
    document_keys = (ROOT / "lambda" / "documents.py").read_text(encoding="utf-8")
    version_adapter = (
        ROOT / "agents" / "ecosystem" / "privacy_s3_erasure.py"
    ).read_text(encoding="utf-8")

    # The operation owner prefix is computed from the verified operation
    # context, not a client-supplied owner field. The shared execution role
    # still cannot bind that application value to IAM.
    assert 'f"tenant/{current.tenant_id}/users/"' in runtime
    assert 'f"{current.user_id}/documents/"' in runtime
    assert 'event.get("tenant_id")' not in runtime
    assert 'event.get("user_id")' not in runtime
    assert 'return f"tenant/{tenant}/users/{user_id}/documents/{doc_id}"' in document_keys
    assert '"Prefix": self.prefix' in version_adapter
    assert "list_object_versions(**kwargs)" in version_adapter

    # Consequently no wildcard or unscoped ListBucketVersions grant is allowed.
    assert '"s3:ListBucketVersions"' not in policy
    assert '"s3:ListBucketVersions"' not in source

    # Preserve the distinct legacy ListBucket use; do not broaden its action.
    assert 'Action   = ["s3:ListBucket"]' in policy
    assert "Resource = [var.documents_bucket_arn]" in policy
    assert '"s3:ListBucketVersions"' not in policy
    assert '"s3:ListBucketMultipartUploads"' in policy
    assert '"s3:prefix" = ["tenant/*/users/*/documents/*"]' in policy

    # There is no trusted per-request IAM identity mechanism on this role:
    # neither role assumption/session tags nor principal-tag policy variables.
    assert "sts:TagSession" not in source
    assert "aws:PrincipalTag" not in source
    assert 'resource "aws_iam_role" "owner' not in source

    # Object deletion is tenant-tree scoped in IAM and exact-owner scoped in
    # the runtime adapter; it always requires the requested VersionId.
    object_statement = policy.split('Action = [', 1)[1].split(']', 1)[0]
    assert '"s3:DeleteObjectVersion"' in object_statement
    assert '"${var.documents_bucket_arn}/tenant/*"' in policy
    assert '"${var.documents_bucket_arn}/*"' not in policy
    assert 'if not object_ref.key.startswith(self.prefix) or not object_ref.version_id:' in version_adapter
    assert 'VersionId=object_ref.version_id' in version_adapter
