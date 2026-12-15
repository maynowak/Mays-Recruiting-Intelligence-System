"""Fail-closed install/upgrade action policy for the DEV2 saved plan."""

from __future__ import annotations

from collections.abc import Iterable


PROTECTED_PREFIXES = (
    "aws_cloudfront_",
    "aws_cloudtrail",
    "aws_wafv2_",
    "aws_waf_",
    "aws_kms_key",
    "aws_kms_alias",
    "aws_cognito_",
    "aws_route53_",
    "aws_acm_",
)
FOREIGN_MODULE_PREFIXES = (
    "module.mays_orders",
    "module.orders_reader",
    "module.monitoring_orders",
)
UPDATE_RATIONALES = {
    "module.health_plane.aws_lambda_function.health_publisher": (
        "Candidate publisher package intent: paginated private health-state "
        "listing and cloudwatch_alarm allowlist; verify this exact plan's "
        "changed attributes and source_code_hash before Apply approval."
    )
}
SAFE_LAMBDA_PREVIEW_ATTRIBUTES = (
    "function_name",
    "runtime",
    "handler",
    "role",
    "timeout",
    "memory_size",
    "source_code_hash",
    "package_type",
    "architectures",
    "code_signing_config_arn",
)


def _attribute_changes(before: object, after: object, prefix: str = "") -> list[str]:
    if isinstance(before, dict) and isinstance(after, dict):
        names = sorted(set(before) | set(after))
        changed = []
        for name in names:
            path = f"{prefix}.{name}" if prefix else name
            changed.extend(_attribute_changes(before.get(name), after.get(name), path))
        return changed
    if isinstance(before, list) and isinstance(after, list):
        changed = []
        for index in range(max(len(before), len(after))):
            left = before[index] if index < len(before) else None
            right = after[index] if index < len(after) else None
            changed.extend(_attribute_changes(left, right, f"{prefix}[{index}]"))
        return changed
    return [] if before == after else [prefix]


def validate_plan_actions(
    plan: dict,
    *,
    mode: str,
    state_inventory_status: str,
    approved_in_place_updates: Iterable[str] = (),
    in_place_update_approval_id: str = "",
) -> list[dict]:
    """Return audited changes or reject actions outside the approved mode.

    Install mode is create-only. Upgrade mode permits creates and only exact,
    allowlisted Lambda in-place updates. Deletes and replacements remain
    forbidden. Applying any saved plan still requires CodePipeline manual
    approval against its exact manifest and plan hash.
    """
    if mode not in {"install", "upgrade"}:
        raise ValueError(f"unsupported deployment mode: {mode!r}")

    approved = set(approved_in_place_updates)
    if mode == "install":
        if approved or in_place_update_approval_id:
            raise ValueError("install mode cannot carry upgrade update approvals")
        if state_inventory_status != "OWNER_APPROVED_DEV2_EMPTY_INSTALLATION_STATE":
            raise ValueError("install mode requires the owner-approved empty DEV2 state")
    else:
        if state_inventory_status != "EXISTING_NON_EMPTY_STATE":
            raise ValueError("upgrade mode requires an existing non-empty DEV2 state")
        if approved and not in_place_update_approval_id.strip():
            raise ValueError("allowlisted in-place updates require an approval reference")

    resources = plan.get("resource_changes")
    if not isinstance(resources, list):
        raise ValueError("plan JSON has no list-shaped resource_changes")

    seen_updates: set[str] = set()
    recorded: list[dict] = []
    for resource in resources:
        actions = resource.get("change", {}).get("actions", [])
        if resource.get("mode") == "data":
            if actions not in ([], ["no-op"], ["read"]):
                raise ValueError(
                    f"unexpected Terraform data-source action: "
                    f"{resource.get('address')}: {actions}"
                )
            continue
        if actions in ([], ["no-op"], ["read"]):
            continue

        address = resource.get("address", "")
        resource_type = resource.get("type", "")
        if address.startswith(FOREIGN_MODULE_PREFIXES):
            raise ValueError(f"Mays-Orders is outside the DEV2 test scope: {address}")
        if resource_type.startswith(PROTECTED_PREFIXES):
            raise ValueError(
                f"protected service is outside the DEV2 test scope: "
                f"{address} ({resource_type})"
            )
        if "delete" in actions:
            raise ValueError(f"delete/replacement is forbidden: {address}: {actions}")

        if actions == ["create"]:
            pass
        elif (
            mode == "upgrade"
            and actions == ["update"]
            and resource_type == "aws_lambda_function"
            and address in approved
        ):
            seen_updates.add(address)
            before = resource.get("change", {}).get("before") or {}
            after = resource.get("change", {}).get("after") or {}
            recorded.append({
                "address": address,
                "type": resource_type,
                "actions": actions,
                "rationale": UPDATE_RATIONALES.get(address, "Explicitly allowlisted in upgrade target configuration."),
                "diff": {
                    "changed_attributes": _attribute_changes(before, after),
                    "safe_before_after": {
                        key: {"before": before.get(key), "after": after.get(key)}
                        for key in SAFE_LAMBDA_PREVIEW_ATTRIBUTES
                        if before.get(key) != after.get(key)
                    },
                },
            })
            continue
        else:
            raise ValueError(
                f"{mode} mode does not permit this resource action: {address}: {actions}"
            )

        recorded.append({"address": address, "type": resource_type, "actions": actions})

    unused = approved - seen_updates
    if unused:
        raise ValueError(
            "approved in-place update address absent from the plan: "
            + ", ".join(sorted(unused))
        )
    return recorded
