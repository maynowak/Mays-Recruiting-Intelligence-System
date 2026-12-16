import json
import os
import pathlib
import sys
from unittest.mock import patch

import pytest

ROOT = pathlib.Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from agents.orders.owner_assertion import (
    OwnerAssertionProvider, OwnerResolutionError, SyntheticOwnerResolver,
    bind_owner_resolution,
)
from agents.orders.real import RealMaysOrdersAdapter
from agents.orders.function import process_orders_work

MO_SRC = os.environ.get("MO_ORDERS_SRC")
if MO_SRC:
    sys.path.insert(0, MO_SRC)
    from owner_assertion import verify_assertion
else:
    verify_assertion = None

KEY = json.loads((ROOT / "tests/fixtures/ris-mo-owner-test-key.json").read_text())
BODY = {"customer": {"name": "Synthetic", "email": "synthetic@example.test"},
        "items": [{"sku": "synthetic", "quantity": 1, "unitPrice": 2}],
        "currency": "EUR"}
SOURCE = {"iss": "https://cognito.synthetic/issuer", "sub": "synthetic-subject"}
MAPPING = {(SOURCE["iss"], SOURCE["sub"]): {
    "ownerId": "synthetic-provider-owner",
    "consumerId": "cognito:synthetic-pool#synthetic-client",
    "tenantId": "tenant-synthetic",
}}


def provider():
    return OwnerAssertionProvider(
        resolver=SyntheticOwnerResolver(MAPPING), private_jwk=KEY,
        issuer="ris-test", audience="mays-test", actor_id="ris-worker-test",
        clock=lambda: 1040,
    )


def test_versioned_synthetic_resolver_fails_closed():
    resolver = SyntheticOwnerResolver(MAPPING)
    assert resolver.resolve(issuer=SOURCE["iss"], subject=SOURCE["sub"])["resolverVersion"] == "RIS-MO-RESOLVER/1"
    item = {"issuer": SOURCE["iss"], "userId": SOURCE["sub"],
            "tenantId": "tenant-synthetic"}
    assert resolver.bind_work_item(item) == {
        "resolverVersion": "RIS-MO-RESOLVER/1",
        "ownerId": "synthetic-provider-owner",
        "consumerId": "cognito:synthetic-pool#synthetic-client",
        "tenantId": "tenant-synthetic",
    }
    admitted = bind_owner_resolution({**item, "workId": "work-1"}, resolver)
    assert admitted["ownerResolution"]["ownerId"] == "synthetic-provider-owner"
    with pytest.raises(OwnerResolutionError):
        bind_owner_resolution(admitted, resolver)
    with pytest.raises(OwnerResolutionError):
        resolver.bind_work_item({**item, "tenantId": "tenant-foreign"})
    with pytest.raises(OwnerResolutionError):
        resolver.resolve(issuer=SOURCE["iss"], subject="unmapped")


@pytest.mark.skipif(verify_assertion is None, reason="run in isolated XRepo contract profile")
def test_ris_assertion_is_accepted_by_mays_verifier_and_request_bound():
    assertion = provider()(work_item={"issuer": SOURCE["iss"], "userId": SOURCE["sub"],
                                       "tenantId": "tenant-synthetic",
                                       "ownerResolution": SyntheticOwnerResolver(MAPPING).bind_work_item({
                                           "issuer": SOURCE["iss"], "userId": SOURCE["sub"],
                                           "tenantId": "tenant-synthetic"}),
                                       "workId": "work-synthetic-01"},
                           operation="POST /delegated/orders", body=BODY,
                           order_id="ord_synthetic_01", idempotency_key="idem-01")
    public_key = {key: value for key, value in KEY.items() if key != "d"}
    env = {"RIS_OWNER_PUBLIC_JWKS": json.dumps({"keys": [public_key]}),
           "RIS_OWNER_ISSUER": "ris-test", "RIS_OWNER_AUDIENCE": "mays-test"}
    with patch.dict(os.environ, env):
        claims = verify_assertion(assertion, operation="POST /delegated/orders",
                                  body=BODY, path_order_id="ord_synthetic_01", now=1040)
        assert claims["ownerId"] == "synthetic-provider-owner"
        assert claims["consumerId"] == "cognito:synthetic-pool#synthetic-client"
        with pytest.raises(Exception):
            verify_assertion(assertion, operation="POST /delegated/orders",
                             body={**BODY, "currency": "USD"}, now=1040)


def test_assertion_creation_rejects_absent_or_changed_admission_binding():
    work = {"issuer": SOURCE["iss"], "userId": SOURCE["sub"],
            "tenantId": "tenant-synthetic", "workId": "work-1",
            "orderId": "ord_1"}
    with pytest.raises(OwnerResolutionError):
        provider()(work_item=work, operation="POST /delegated/orders",
                    body=BODY, order_id="ord_1", idempotency_key="idem-1")
    work["ownerResolution"] = {**SyntheticOwnerResolver(MAPPING).bind_work_item(work),
                               "ownerId": "foreign"}
    with pytest.raises(OwnerResolutionError):
        provider()(work_item=work, operation="POST /delegated/orders",
                    body=BODY, order_id="ord_1", idempotency_key="idem-1")


def test_adapter_sends_assertion_to_additive_route_without_user_jwt():
    seen = {}
    def request(method, url, headers, body, timeout):
        seen.update(method=method, url=url, headers=headers, body=body)
        return 201, {"orderId": "ord_synthetic_01", "status": "PENDING"}
    adapter = RealMaysOrdersAdapter(
        base_url="https://orders.synthetic", token_provider=lambda: "must-not-forward",
        request_fn=request,
        owner_assertion_provider=lambda **kwargs: "synthetic.assertion.signature",
        service_authenticator=lambda method, url, headers, body, timeout: {
            **headers, "Authorization": "AWS4-HMAC-SHA256 synthetic",
        },
    )
    result = adapter.submit_order(
        {"workId": "work-synthetic-01", "orderId": "ord_synthetic_01"},
        "orders.create", BODY, tenant_id="tenant-synthetic",
        idempotency_key="idem-01",
    )
    assert result.success
    assert seen["url"].endswith("/delegated/orders")
    assert seen["headers"]["X-RIS-Owner-Assertion"] == "synthetic.assertion.signature"
    assert seen["headers"]["Authorization"].startswith("AWS4-HMAC-SHA256")
    assert "must-not-forward" not in str(seen["headers"])


def test_worker_creation_fails_closed_without_resolver_and_signer():
    result = process_orders_work({
        "workId": "work-unmapped", "capability": "orders.create",
        "payload": {"customer": {"name": "Synthetic",
                                   "email": "synthetic@example.test"},
                    "items": [{"sku": "synthetic", "quantity": 1,
                               "unitPrice": 1}], "currency": "EUR"},
    })
    assert result["success"] is False
    assert result["error"]["type"] == "IDENTITY_MAPPING_UNAVAILABLE"
