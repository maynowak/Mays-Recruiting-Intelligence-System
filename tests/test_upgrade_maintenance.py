import pytest
import importlib.util
from pathlib import Path

from agents.runtime.upgrade_maintenance import (
    UpgradeMaintenanceActive,
    UpgradeMaintenanceUnavailable,
    assert_writes_enabled,
    assert_workers_enabled,
)
from datetime import datetime, timezone

from scripts.upgrade.maintenance_evidence import (
    latest_zero_concurrency_fence,
    validate_inventory_lists,
)


def test_normal_mode_allows_write_admission(monkeypatch):
    monkeypatch.delenv("RIS_UPGRADE_MAINTENANCE_MODE", raising=False)
    assert_writes_enabled()


def test_maintenance_mode_blocks_write_admission(monkeypatch):
    monkeypatch.setenv("RIS_UPGRADE_MAINTENANCE_MODE", "true")
    with pytest.raises(UpgradeMaintenanceActive):
        assert_writes_enabled()


def test_malformed_maintenance_flag_fails_closed(monkeypatch):
    monkeypatch.setenv("RIS_UPGRADE_MAINTENANCE_MODE", "yes")
    with pytest.raises(UpgradeMaintenanceUnavailable):
        assert_writes_enabled()


def test_api_write_entry_returns_503_while_maintenance_is_active(monkeypatch):
    root = Path(__file__).resolve().parents[1]
    spec = importlib.util.spec_from_file_location(
        "ris_upgrade_maintenance_handler", root / "lambda" / "handler.py")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    monkeypatch.setenv("RIS_UPGRADE_MAINTENANCE_MODE", "true")
    response = module.handler({"httpMethod": "POST", "path": "/work"}, None)
    assert response["statusCode"] == 503
    assert response["headers"]["Retry-After"] == "60"


def test_sqs_worker_entry_does_not_ack_during_maintenance(monkeypatch):
    root = Path(__file__).resolve().parents[1]
    spec = importlib.util.spec_from_file_location(
        "ris_upgrade_maintenance_handler_sqs", root / "lambda" / "handler.py")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    monkeypatch.setenv("RIS_UPGRADE_WORKERS_PAUSED", "true")
    with pytest.raises(UpgradeMaintenanceActive):
        module.handler({"Records": [{"messageId": "synthetic"}]}, None)


def test_workers_can_drain_while_api_is_in_maintenance(monkeypatch):
    monkeypatch.setenv("RIS_UPGRADE_MAINTENANCE_MODE", "true")
    monkeypatch.setenv("RIS_UPGRADE_WORKERS_PAUSED", "false")
    assert_workers_enabled()


def test_old_evidence_inventory_rejects_omitted_mays_orders_writers():
    actual = {
        "api_functions": ["ris-api"],
        "worker_functions": ["ris-worker"],
        "mays_orders_writer_functions": ["mays-api-writer"],
        "mays_orders_worker_functions": ["mays-worker"],
        "event_source_mapping_uuids": ["ris-mapping"],
        "mays_orders_event_source_mapping_uuids": ["mays-mapping"],
        "queue_urls": ["ris-queue"],
        "mays_orders_queue_urls": ["mays-queue"],
    }
    validate_inventory_lists(actual, actual)
    incomplete = {**actual, "mays_orders_writer_functions": []}
    with pytest.raises(ValueError, match="mays_orders_writer_functions"):
        validate_inventory_lists(incomplete, actual)


def test_mays_orders_concurrency_fence_requires_matching_cloudtrail_event():
    now = datetime.now(timezone.utc)
    matching = {
        "CloudTrailEvent": '{"requestParameters":{"functionName":"mays-writer","reservedConcurrentExecutions":0}}',
        "EventTime": now,
        "Resources": [{"ResourceName": "arn:aws:lambda:eu-central-1:123456789012:function:mays-writer"}],
    }
    assert latest_zero_concurrency_fence("mays-writer", "arn:aws:lambda:eu-central-1:123456789012:function:mays-writer", [matching]) == now
    wrong = {**matching,
             "CloudTrailEvent": '{"requestParameters":{"functionName":"someone-else","reservedConcurrentExecutions":0}}',
             "Resources": [{"ResourceName": "arn:aws:lambda:eu-central-1:123456789012:function:someone-else"}]}
    with pytest.raises(ValueError, match="does not prove"):
        latest_zero_concurrency_fence("mays-writer", "arn:aws:lambda:eu-central-1:123456789012:function:mays-writer", [wrong])
