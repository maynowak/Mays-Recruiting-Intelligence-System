"""Offline AWS API-contract tests for the existing versioned S3 adapter."""

from datetime import datetime, timezone

import boto3
import pytest
from botocore.config import Config
from botocore.exceptions import ClientError
from botocore.stub import Stubber

from agents.ecosystem.privacy_s3_erasure import (
    FencedS3VersionedAdapter,
    S3ErasureConflict,
    S3VersionRef,
)


BUCKET = "synthetic-erasure-bucket"
PREFIX = "synthetic/tenant/user/"
NOW = datetime(2026, 12, 1, tzinfo=timezone.utc)


def make_client():
    # Explicit dummy credentials and a non-routable endpoint ensure no
    # ambient credentials or live AWS endpoint can be used by these tests.
    return boto3.client(
        "s3", region_name="us-east-1",
        endpoint_url="https://s3.invalid",
        aws_access_key_id="synthetic-access-key",
        aws_secret_access_key="synthetic-secret-key",
        config=Config(signature_version="s3v4"),
    )


def test_stubber_version_listing_paginates_versions_and_delete_markers():
    client = make_client()
    fences = []
    adapter = FencedS3VersionedAdapter(
        client=client, bucket=BUCKET, prefix=PREFIX,
        before_action=lambda attempt, action: fences.append((attempt, action)))
    stubber = Stubber(client)
    stubber.add_response("list_object_versions", {
        "IsTruncated": True,
        "Versions": [{
            "Key": PREFIX + "cv/a.pdf", "VersionId": "version-1",
            "IsLatest": True, "LastModified": NOW,
        }],
        "DeleteMarkers": [{
            "Key": PREFIX + "cv/a.pdf", "VersionId": "marker-1",
            "IsLatest": False, "LastModified": NOW,
        }],
        "NextKeyMarker": PREFIX + "cv/a.pdf",
        "NextVersionIdMarker": "marker-1",
    }, {"Bucket": BUCKET, "Prefix": PREFIX})
    stubber.add_response("list_object_versions", {
        "IsTruncated": False,
        "Versions": [{
            "Key": PREFIX + "cv/a.pdf", "VersionId": "version-0",
            "IsLatest": False, "LastModified": NOW,
        }],
        "DeleteMarkers": [],
    }, {
        "Bucket": BUCKET, "Prefix": PREFIX,
        "KeyMarker": PREFIX + "cv/a.pdf", "VersionIdMarker": "marker-1",
    })

    with stubber:
        first, cursor = adapter.inventory(attempt_id="attempt-synthetic")
        second, next_cursor = adapter.inventory(
            attempt_id="attempt-synthetic", cursor_ref=cursor)
        stubber.assert_no_pending_responses()

    assert [ref.version_id for ref in first] == ["version-1", "marker-1"]
    assert first[1].delete_marker is True
    assert [ref.version_id for ref in second] == ["version-0"]
    assert next_cursor is None
    assert fences == [
        ("attempt-synthetic", "inventory"),
        ("attempt-synthetic", "inventory"),
    ]


def test_stubber_delete_uses_explicit_version_id_for_delete_markers_too():
    client = make_client()
    fences = []
    adapter = FencedS3VersionedAdapter(
        client=client, bucket=BUCKET, prefix=PREFIX,
        before_action=lambda attempt, action: fences.append((attempt, action)))
    stubber = Stubber(client)
    stubber.add_response("delete_object", {}, {
        "Bucket": BUCKET, "Key": PREFIX + "cv/a.pdf", "VersionId": "marker-1",
    })
    with stubber:
        adapter.delete_version(
            attempt_id="attempt-synthetic",
            object_ref=S3VersionRef(PREFIX + "cv/a.pdf", "marker-1", True))

    assert fences == [("attempt-synthetic", "delete")]


def test_foreign_prefix_is_rejected_before_any_s3_request():
    client = make_client()
    fences = []
    adapter = FencedS3VersionedAdapter(
        client=client, bucket=BUCKET, prefix=PREFIX,
        before_action=lambda attempt, action: fences.append((attempt, action)))
    stubber = Stubber(client)
    with stubber:
        with pytest.raises(S3ErasureConflict):
            adapter.delete_version(
                attempt_id="attempt-synthetic",
                object_ref=S3VersionRef("synthetic/tenant/foreign/a.pdf", "v1"))
        stubber.assert_no_pending_responses()
    assert fences == [("attempt-synthetic", "delete")]


def test_stale_fence_blocks_s3_request_before_inventory_or_delete():
    client = make_client()

    def stale_fence(_attempt, _action):
        raise S3ErasureConflict("stale synthetic attempt")

    adapter = FencedS3VersionedAdapter(
        client=client, bucket=BUCKET, prefix=PREFIX,
        before_action=stale_fence)
    stubber = Stubber(client)
    with stubber:
        with pytest.raises(S3ErasureConflict):
            adapter.inventory(attempt_id="stale-attempt")
        with pytest.raises(S3ErasureConflict):
            adapter.delete_version(
                attempt_id="stale-attempt",
                object_ref=S3VersionRef(PREFIX + "a.pdf", "v1"))
        stubber.assert_no_pending_responses()


def test_partial_s3_delete_failure_is_not_swallowed_or_reported_as_success():
    client = make_client()
    adapter = FencedS3VersionedAdapter(
        client=client, bucket=BUCKET, prefix=PREFIX,
        before_action=lambda *_args: None)
    stubber = Stubber(client)
    stubber.add_client_error(
        "delete_object", service_error_code="InternalError",
        service_message="synthetic partial failure", http_status_code=500,
        expected_params={
            "Bucket": BUCKET, "Key": PREFIX + "cv/a.pdf", "VersionId": "v1",
        })
    with stubber:
        with pytest.raises(ClientError) as error:
            adapter.delete_version(
                attempt_id="attempt-synthetic",
                object_ref=S3VersionRef(PREFIX + "cv/a.pdf", "v1"))
    assert error.value.response["Error"]["Code"] == "InternalError"
