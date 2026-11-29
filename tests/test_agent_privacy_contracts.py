"""Bounded synthetic contract checks for local-only agent package evidence."""

import json
from pathlib import Path

from agents.dummy.agents import DummyAgentA, DummyAgentB
from agents.ecosystem.privacy_contract import (
    declaration_from_mapping, validate_capability_input,
    validate_capability_result,
)
from agents.orders.adapter import OrderResult, OrdersResultType
from agents.orders.function import process_orders_work

ROOT = Path(__file__).resolve().parents[1]


def _contract(package):
    return declaration_from_mapping(json.loads(
        (ROOT / "agent-installations" / package / "privacy-contract.json")
        .read_text(encoding="utf-8")))


def test_dummy_a_is_bounded():
    contract = _contract("dummy-a-agent")
    assert validate_capability_input(contract, {"probe": "synthetic"})
    assert not validate_capability_input(contract, {"probe": "synthetic", "email": "x"})
    assert not validate_capability_input(contract, {"probe": "x" * 65})
    result = DummyAgentA().process_work({
        "workId": "dummy-a-test", "payload": {"probe": "synthetic"}})
    assert validate_capability_result(contract, result)
    assert not validate_capability_result(contract, {
        **result, "data": {**result["data"], "unreviewed": True}})


def test_dummy_b_is_bounded():
    contract = _contract("dummy-b-agent")
    assert validate_capability_input(contract, {"probe": "synthetic"})
    assert not validate_capability_input(contract, {"message": "unbounded"})
    assert not validate_capability_input(contract, {"probe": "x" * 65})
    result = DummyAgentB().process_work({
        "workId": "dummy-b-test", "payload": {"probe": "synthetic"}})
    assert validate_capability_result(contract, result)


def test_reference_contract_excludes_unbounded_data_and_bounds_payload():
    contract = _contract("reference-agent")
    assert validate_capability_input(contract, {"message": "synthetic", "count": 10})
    assert not validate_capability_input(contract, {"data": "unbounded"})
    assert not validate_capability_input(contract, {"message": "x" * 257})
    assert not validate_capability_input(contract, {"count": 1001})


class SyntheticOrdersPort:
    port_id = "synthetic-orders-port"

    def submit_order(self, work_item, capability, payload=None, **kwargs):
        return OrderResult(
            success=True, order_id="synthetic-order-1",
            result_type=OrdersResultType.PENDING,
            data={"order_status": "PENDING", "http_status": 201})

    def get_order_status(self, order_id):
        return OrderResult(
            success=True, order_id=order_id,
            result_type=OrdersResultType.PENDING,
            data={"order_status": "PENDING", "http_status": 200})


def _synthetic_factory(_work_item):
    return SyntheticOrdersPort()


def test_orders_create_uses_synthetic_port():
    result = process_orders_work({
        "workId": "orders-create-test", "capability": "orders.create",
        "payload": {"customer": {"name": "Synthetic"},
                    "items": [{"sku": "synthetic", "quantity": 1,
                               "unitPrice": 1}], "currency": "EUR"}},
        _synthetic_factory)
    assert result["success"] is True
    contract = _contract("orders-create-agent")
    assert validate_capability_result(contract, result)


def test_orders_status_uses_synthetic_port():
    result = process_orders_work({
        "workId": "orders-status-test", "capability": "orders.status",
        "payload": {"orderId": "synthetic-order-1"}}, _synthetic_factory)
    assert result["success"] is True
    contract = _contract("orders-status-agent")
    assert validate_capability_result(contract, result)


def test_orders_cancel_uses_synthetic_port():
    result = process_orders_work({
        "workId": "orders-cancel-test", "capability": "orders.cancel",
        "payload": {"orderId": "synthetic-order-1"}}, _synthetic_factory)
    assert result["success"] is True
    contract = _contract("orders-cancel-agent")
    assert validate_capability_result(contract, result)
