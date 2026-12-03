"""Offline regression tests for the narrowly scoped G06 IAM corrections."""

from pathlib import Path
import re
import pytest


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


def test_document_versions_require_owner_tagged_session_and_exact_prefix():
    source = LAMBDA_TF.read_text(encoding="utf-8")
    policy = _policy_resource(source, "lambda_documents")
    runtime = (ROOT / "lambda" / "handler.py").read_text(encoding="utf-8")
    document_keys = (ROOT / "lambda" / "documents.py").read_text(encoding="utf-8")
    version_adapter = (
        ROOT / "agents" / "ecosystem" / "privacy_s3_erasure.py"
    ).read_text(encoding="utf-8")

    # Owner context comes only from the verified durable operation/fence.
    assert 'f"tenant/{current.tenant_id}/users/"' in runtime
    assert 'f"{current.user_id}/documents/"' in runtime
    assert 'event.get("tenant_id")' not in runtime
    assert 'event.get("user_id")' not in runtime
    assert 'return f"tenant/{tenant}/users/{user_id}/documents/{doc_id}"' in document_keys
    assert '"Prefix": self.prefix' in version_adapter
    assert "list_object_versions(**kwargs)" in version_adapter

    # The base role has only the legacy list action. Version actions are
    # separately bound to PrincipalTag values supplied by the tagged session.
    assert '"s3:ListBucketVersions"' in policy
    assert '"s3:ListBucketVersions"' not in _policy_resource(source, "lambda_s3")
    assert 'Action   = ["s3:ListBucket"]' in policy
    assert "Resource = [var.documents_bucket_arn]" in policy
    assert '"s3:ListBucketMultipartUploads"' in policy
    assert '"s3:prefix" = ["tenant/*/users/*/documents/*"]' in policy
    assert '"s3:prefix" = "tenant/$${aws:PrincipalTag/tenant_id}/users/$${aws:PrincipalTag/user_id}/documents/"' in policy
    assert '"${var.documents_bucket_arn}/tenant/$${aws:PrincipalTag/tenant_id}/users/$${aws:PrincipalTag/user_id}/documents/*"' in policy
    assert '"aws:TagKeys" = ["tenant_id", "user_id"]' in source
    assert '"aws:PrincipalArn"' in source
    assert '"sts:AssumeRole", "sts:TagSession"' in policy
    assert 'OWNER_SCOPED_ROLE_ARN = aws_iam_role.lambda_execution.arn' in source
    # The untagged execution session cannot delete object versions.
    base_role_policy = _policy_resource(source, "lambda_s3")
    assert '"s3:DeleteObjectVersion"' not in base_role_policy
    assert '"${var.documents_bucket_arn}/*"' not in policy
    assert 'if not object_ref.key.startswith(self.prefix) or not object_ref.version_id:' in version_adapter
    assert 'VersionId=object_ref.version_id' in version_adapter


def test_version_adapter_binds_list_and_delete_to_verified_owner_only():
    import sys
    from pathlib import Path
    sys.path.insert(0, str(ROOT))
    from agents.ecosystem.privacy_s3_erasure import (
        ProductionFencedS3VersionedAdapter, S3ErasureConflict)

    class FakeS3:
        def __init__(self):
            self.listed = []
            self.deleted = []

        def list_object_versions(self, **kwargs):
            self.listed.append(kwargs)
            return {"Versions": [
                {"Key": "tenant/t1/users/u1/documents/a", "VersionId": "v-a"},
                {"Key": "tenant/t1/users/u2/documents/b", "VersionId": "v-b"}],
                "DeleteMarkers": []}

        def delete_object(self, **kwargs):
            self.deleted.append(kwargs)

    fake = FakeS3()
    calls = []
    adapter = ProductionFencedS3VersionedAdapter(
        client=fake, bucket="documents", prefix="ignored",
        verify_durable_fence=lambda _attempt, _action: {
            "tenant_id": "t1", "user_id": "u1"},
        owner_client_provider=lambda tenant, user: calls.append((tenant, user)) or fake)
    refs, cursor = adapter.inventory(attempt_id="attempt")
    assert cursor is None
    assert [ref.key for ref in refs] == ["tenant/t1/users/u1/documents/a"]
    assert fake.listed[0]["Prefix"] == "tenant/t1/users/u1/documents/"
    assert calls == [("t1", "u1")]
    with pytest.raises(S3ErasureConflict, match="outside the authorized prefix"):
        adapter.delete_version(attempt_id="attempt", object_ref=type(refs[0])(
            "tenant/t1/users/u2/documents/b", "v-b", False))
    assert fake.deleted == []
    adapter.delete_version(attempt_id="attempt", object_ref=refs[0])
    assert fake.deleted == [{"Bucket": "documents",
                             "Key": "tenant/t1/users/u1/documents/a",
                             "VersionId": "v-a"}]


@pytest.mark.parametrize("scope", [None, {},
    {"tenant_id": "t1/../t2", "user_id": "u1"},
    {"tenant_id": "t1", "user_id": "u1/other"}])
def test_version_adapter_fails_closed_for_missing_or_untrusted_owner(scope):
    import sys
    sys.path.insert(0, str(ROOT))
    from agents.ecosystem.privacy_s3_erasure import (
        ProductionFencedS3VersionedAdapter, S3ErasureConflict)
    provided = []
    adapter = ProductionFencedS3VersionedAdapter(
        client=object(), bucket="documents", prefix="tenant",
        verify_durable_fence=lambda _attempt, _action: scope,
        owner_client_provider=lambda *owner: provided.append(owner))
    with pytest.raises(S3ErasureConflict):
        adapter.inventory(attempt_id="attempt")
    assert provided == []
