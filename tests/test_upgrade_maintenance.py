import pytest
import importlib.util
from pathlib import Path

from agents.runtime.upgrade_maintenance import (
    UpgradeMaintenanceActive,
    UpgradeMaintenanceUnavailable,
    assert_writes_enabled,
    assert_workers_enabled,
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
