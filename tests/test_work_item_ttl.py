from datetime import datetime, timedelta, timezone
from decimal import Decimal

import pytest

from agents.runtime.work_item import (
    DEFAULT_EXPIRY_DAYS,
    build_work_item,
    work_item_expiry_epoch,
)


def test_new_work_item_uses_numeric_ttl_and_preserves_30_day_duration():
    now = datetime(2026, 12, 4, 12, 30, tzinfo=timezone.utc)
    item = build_work_item(
        agent_id="reference_agent", capability="reference.echo", payload={},
        tenant_id="tenant-1", user_id="user-1", now=now,
    )

    assert type(item["expiresAt"]) is int
    assert item["expiresAt"] == int(
        (now + timedelta(days=DEFAULT_EXPIRY_DAYS)).timestamp())


@pytest.mark.parametrize("legacy_iso", [
    "2027-01-03T12:30:00+00:00",
    "2027-01-03T13:30:00+01:00",
    "2027-01-03T12:30:00Z",
])
def test_existing_iso_work_item_ttl_values_keep_the_same_expiry(legacy_iso):
    assert work_item_expiry_epoch(legacy_iso) == 1_798_979_400


@pytest.mark.parametrize("numeric", [1_798_979_400, Decimal("1798979400")])
def test_numeric_dynamodb_ttl_values_are_preserved(numeric):
    assert work_item_expiry_epoch(numeric) == 1_798_979_400


@pytest.mark.parametrize("invalid", [True, 1.5, "not-a-date", None])
def test_invalid_work_item_ttl_values_are_rejected(invalid):
    with pytest.raises(ValueError, match="expiresAt"):
        work_item_expiry_epoch(invalid)
