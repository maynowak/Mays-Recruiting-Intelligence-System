from datetime import datetime, timezone

import pytest

from scripts.upgrade.partner_acceptance import (
    AcceptanceError,
    verify_pre_release_rollback,
    verify_v2_acceptance,
)
from scripts.upgrade.target_runtime_evidence import build_evidence


SWITCH = {
    "switch_type": "MANUAL_PARTNER_RIS_API_BASE_URL",
    "old_api_base_url": "https://old.example.test",
    "v2_api_base_url": "https://v2.example.test",
    "partner_config_mutated": False,
    "identity_mode": "external",
    "identity_reference_present": True,
    "rollback_allowed_until_v2_write_release": True,
}
RECONCILE = {
    "status": "RECONCILED_STAGING_NO_WRITES",
    "current_archive_sha256": "a" * 64,
    "identity_mutation": "NONE",
    "target_writes_paused": True,
    "v2_writes_released": False,
    "counts": {"unresolved_deletions": 0},
}
RUNTIME = build_evidence(
    inventory_sha256="c" * 64,
    api_functions=[{"FunctionName": "ris-api", "Environment": {"Variables": {
        "RIS_UPGRADE_MAINTENANCE_MODE": "true", "RIS_UPGRADE_WORKERS_PAUSED": "true"}}}],
    worker_functions=[{"FunctionName": "ris-worker", "Environment": {"Variables": {
        "RIS_UPGRADE_MAINTENANCE_MODE": "true", "RIS_UPGRADE_WORKERS_PAUSED": "true"}}}],
    mappings=[{"State": "Disabled", "Enabled": False}],
    queues=[{"ApproximateNumberOfMessages": 0, "ApproximateNumberOfMessagesNotVisible": 0}],
    active_work_items=0, write_release_marker_present=False,
    observed_at=datetime.now(timezone.utc),
)


def _healthy(url):
    return {"url": url + "/health", "http_status": 200,
            "service": "ris", "version": "v2", "environment": "dev"}


def test_v2_health_acceptance_keeps_write_release_gated():
    evidence = verify_v2_acceptance(switch=SWITCH, reconcile=RECONCILE,
                                    target_runtime_evidence=RUNTIME, probe=_healthy)
    assert evidence["status"] == "V2_HEALTHY_AWAITING_PARTNER_ACCEPTANCE_AND_WRITE_RELEASE_APPROVAL"
    assert evidence["v2_writes_released"] is False
    assert evidence["rollback_allowed"] is True
    assert evidence["reconcile_current_archive_sha256"] == "a" * 64


def test_v2_acceptance_fails_if_identity_or_reconciliation_is_unverified():
    with pytest.raises(AcceptanceError, match="Identity"):
        verify_v2_acceptance(
            switch={**SWITCH, "identity_reference_present": False},
            reconcile=RECONCILE, target_runtime_evidence=RUNTIME, probe=_healthy)
    with pytest.raises(AcceptanceError, match="receipt"):
        verify_v2_acceptance(
            switch=SWITCH, reconcile={**RECONCILE, "target_writes_paused": False},
            target_runtime_evidence=RUNTIME, probe=_healthy)


def test_pre_release_rollback_verifies_old_without_data_reversal():
    evidence = verify_pre_release_rollback(
        switch=SWITCH, reconcile=RECONCILE,
        operator_confirmation="PARTNER-CHANGE-482", target_runtime_evidence=RUNTIME, probe=_healthy)
    assert evidence["status"] == "OLD_HEALTHY_V2_WRITES_NEVER_RELEASED"
    assert evidence["deletion_and_consent_state"].startswith("UNCHANGED")
    assert evidence["simple_rollback_after_v2_write_release"] == "PROHIBITED"


def test_pre_release_rollback_is_blocked_after_write_release():
    with pytest.raises(AcceptanceError, match="released"):
        verify_pre_release_rollback(
            switch=SWITCH, reconcile={**RECONCILE, "v2_writes_released": True},
            operator_confirmation="PARTNER-CHANGE-482", target_runtime_evidence=RUNTIME, probe=_healthy)
