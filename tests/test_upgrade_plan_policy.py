"""Regression coverage for installation versus guarded upgrade plans."""

import pytest

from scripts.upgrade.plan_policy import validate_plan_actions


EMPTY = "OWNER_APPROVED_DEV2_EMPTY_INSTALLATION_STATE"
NONEMPTY = "EXISTING_NON_EMPTY_STATE"
PUBLISHER = "module.health_plane.aws_lambda_function.health_publisher"


def _resource(address, resource_type, actions, *, mode="managed"):
    return {
        "address": address,
        "type": resource_type,
        "mode": mode,
        "change": {"actions": actions},
    }


def _publisher_update(before=None, after=None):
    resource = _resource(PUBLISHER, "aws_lambda_function", ["update"])
    resource["change"].update({
        "before": before or {},
        "after": after or {},
    })
    return resource


def _plan(*resources):
    return {"resource_changes": list(resources)}


def test_install_mode_allows_only_creates_in_owner_approved_empty_state():
    result = validate_plan_actions(
        _plan(_resource("aws_lambda_function.api", "aws_lambda_function", ["create"])),
        mode="install",
        state_inventory_status=EMPTY,
    )
    assert result[0]["actions"] == ["create"]


def test_install_mode_rejects_update_even_for_the_publisher():
    with pytest.raises(ValueError, match="install mode does not permit"):
        validate_plan_actions(
            _plan(_resource(PUBLISHER, "aws_lambda_function", ["update"])),
            mode="install",
            state_inventory_status=EMPTY,
        )


def test_upgrade_allows_only_explicitly_approved_publisher_in_place_update():
    result = validate_plan_actions(
        _plan(_resource(PUBLISHER, "aws_lambda_function", ["update"])),
        mode="upgrade",
        state_inventory_status=NONEMPTY,
        approved_in_place_updates=[PUBLISHER],
        in_place_update_approval_id="RIS-UPGRADE-INTENT-01",
    )
    assert result == [{
        "address": PUBLISHER,
        "type": "aws_lambda_function",
        "actions": ["update"],
        "rationale": (
            "Candidate publisher package intent: paginated private health-state "
            "listing and cloudwatch_alarm allowlist; verify this exact plan's "
            "changed attributes and source_code_hash before Apply approval."
        ),
        "diff": {"changed_attributes": [], "safe_before_after": {}},
    }]


def test_publisher_update_summary_shows_code_hash_and_attribute_names_not_secrets():
    result = validate_plan_actions(
        _plan(_publisher_update(
            before={
                "function_name": "ris-dev2-dev-health-publisher",
                "source_code_hash": "old-hash",
                "environment": {"variables": {"HEALTH_BUCKET": "private-name"}},
            },
            after={
                "function_name": "ris-dev2-dev-health-publisher",
                "source_code_hash": "new-hash",
                "environment": {"variables": {"HEALTH_BUCKET": "private-name"}},
            },
        )),
        mode="upgrade",
        state_inventory_status=NONEMPTY,
        approved_in_place_updates=[PUBLISHER],
        in_place_update_approval_id="RIS-UPGRADE-INTENT-01",
    )
    diff = result[0]["diff"]
    assert diff["changed_attributes"] == ["source_code_hash"]
    assert diff["safe_before_after"]["source_code_hash"] == {
        "before": "old-hash",
        "after": "new-hash",
    }
    assert "private-name" not in repr(diff)


def test_upgrade_requires_approval_reference_for_allowlisted_update():
    with pytest.raises(ValueError, match="require an approval reference"):
        validate_plan_actions(
            _plan(_resource(PUBLISHER, "aws_lambda_function", ["update"])),
            mode="upgrade",
            state_inventory_status=NONEMPTY,
            approved_in_place_updates=[PUBLISHER],
        )


def test_upgrade_rejects_unlisted_update_and_unused_allowlist_entry():
    with pytest.raises(ValueError, match="does not permit"):
        validate_plan_actions(
            _plan(_resource("aws_lambda_function.other", "aws_lambda_function", ["update"])),
            mode="upgrade",
            state_inventory_status=NONEMPTY,
            approved_in_place_updates=[PUBLISHER],
            in_place_update_approval_id="RIS-UPGRADE-INTENT-01",
        )
    with pytest.raises(ValueError, match="absent from the plan"):
        validate_plan_actions(
            _plan(_resource("aws_lambda_function.other", "aws_lambda_function", ["create"])),
            mode="upgrade",
            state_inventory_status=NONEMPTY,
            approved_in_place_updates=[PUBLISHER],
            in_place_update_approval_id="RIS-UPGRADE-INTENT-01",
        )


@pytest.mark.parametrize("actions", [["delete"], ["delete", "create"], ["create", "delete"]])
def test_upgrade_never_permits_delete_or_replacement(actions):
    with pytest.raises(ValueError, match="delete/replacement is forbidden"):
        validate_plan_actions(
            _plan(_resource(PUBLISHER, "aws_lambda_function", actions)),
            mode="upgrade",
            state_inventory_status=NONEMPTY,
            approved_in_place_updates=[PUBLISHER],
            in_place_update_approval_id="RIS-UPGRADE-INTENT-01",
        )


@pytest.mark.parametrize(
    "address,resource_type",
    [
        ("aws_cloudfront_distribution.site", "aws_cloudfront_distribution"),
        ("aws_cognito_user_pool.main", "aws_cognito_user_pool"),
        ("module.mays_orders.aws_sqs_queue.orders", "aws_sqs_queue"),
    ],
)
def test_protected_and_foreign_resources_remain_blocked(address, resource_type):
    with pytest.raises(ValueError):
        validate_plan_actions(
            _plan(_resource(address, resource_type, ["update"])),
            mode="upgrade",
            state_inventory_status=NONEMPTY,
            approved_in_place_updates=[address],
            in_place_update_approval_id="RIS-UPGRADE-INTENT-01",
        )


def test_upgrade_mode_cannot_be_used_for_empty_install_state():
    with pytest.raises(ValueError, match="existing non-empty"):
        validate_plan_actions(
            _plan(_resource(PUBLISHER, "aws_lambda_function", ["update"])),
            mode="upgrade",
            state_inventory_status=EMPTY,
            approved_in_place_updates=[PUBLISHER],
            in_place_update_approval_id="RIS-UPGRADE-INTENT-01",
        )
