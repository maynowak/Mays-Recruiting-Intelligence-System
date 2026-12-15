"""Fail-closed guard for the narrowly scoped V2 write-release Terraform plan."""
from __future__ import annotations

import hashlib
import json
from pathlib import Path
from typing import Any


class ReleasePlanError(ValueError):
    pass


def _diff_paths(before: Any, after: Any, prefix: str = "") -> list[tuple[str, Any, Any]]:
    if isinstance(before, dict) and isinstance(after, dict):
        paths = []
        for key in sorted(before.keys() | after.keys()):
            path = f"{prefix}.{key}" if prefix else key
            if key not in before or key not in after:
                paths.append((path, before.get(key), after.get(key)))
            else:
                paths.extend(_diff_paths(before[key], after[key], path))
        return paths
    if isinstance(before, list) and isinstance(after, list):
        paths = []
        for index in range(max(len(before), len(after))):
            path = f"{prefix}[{index}]"
            if index >= len(before) or index >= len(after):
                paths.append((path, before[index] if index < len(before) else None,
                              after[index] if index < len(after) else None))
            else:
                paths.extend(_diff_paths(before[index], after[index], path))
        return paths
    return [] if before == after else [(prefix, before, after)]


def validate_release_plan(plan: dict[str, Any]) -> dict[str, int]:
    counts = {"maintenance_flag": 0, "worker_pause_flag": 0, "mapping_enable": 0}
    for resource in plan.get("resource_changes", []):
        change = resource.get("change", {})
        actions = change.get("actions", [])
        if actions in ([], ["no-op"]):
            continue
        address = resource.get("address", "")
        kind = resource.get("type", "")
        if actions != ["update"] or kind not in ("aws_lambda_function", "aws_lambda_event_source_mapping"):
            raise ReleasePlanError(f"write-release plan contains non-update/non-Lambda change: {address} {actions}")
        if not address.startswith(("module.lambda.", "module.orders_reader[0].", "module.agent_transport[0].")):
            raise ReleasePlanError(f"write-release plan changes an out-of-scope resource: {address}")
        changed = _diff_paths(change.get("before"), change.get("after"))
        if not changed:
            raise ReleasePlanError(f"write-release plan has no inspectable changes: {address}")
        for path, before, after in changed:
            if kind == "aws_lambda_function" and path.endswith("environment[0].variables.RIS_UPGRADE_MAINTENANCE_MODE"):
                if before != "true" or after != "false":
                    raise ReleasePlanError("maintenance flag must transition only from true to false")
                counts["maintenance_flag"] += 1
            elif kind == "aws_lambda_function" and path.endswith("environment[0].variables.RIS_UPGRADE_WORKERS_PAUSED"):
                if before != "true" or after != "false":
                    raise ReleasePlanError("worker pause flag must transition only from true to false")
                counts["worker_pause_flag"] += 1
            elif kind == "aws_lambda_event_source_mapping" and path == "enabled":
                if before is not False or after is not True:
                    raise ReleasePlanError("worker event-source mapping must transition only from disabled to enabled")
                counts["mapping_enable"] += 1
            else:
                raise ReleasePlanError(f"write-release plan contains an unexpected attribute change: {address} {path}")
    if any(value < 1 for value in counts.values()):
        raise ReleasePlanError(f"write-release plan does not open every required control: {counts}")
    return counts


def build_manifest(*, plan_file: Path, plan_json_file: Path,
                   state: dict[str, Any], expected_account: str,
                   region: str, workspace: str) -> dict[str, Any]:
    counts = validate_release_plan(json.loads(plan_json_file.read_text(encoding="utf-8")))
    if not state.get("lineage") or not isinstance(state.get("serial"), int):
        raise ReleasePlanError("target state lineage/serial is missing")
    return {
        "schema_version": 1,
        "status": "V2_WRITE_RELEASE_PLAN_VALIDATED",
        "plan_sha256": hashlib.sha256(plan_file.read_bytes()).hexdigest(),
        "state_serial": state["serial"],
        "state_lineage": state["lineage"],
        "expected_account": expected_account,
        "region": region,
        "workspace": workspace,
        "changes": counts,
        "rollback_boundary": "CONDITIONAL_RELEASE_MARKER_PUT; thereafter separate data reconciliation required",
    }


def verify_approved_plan(*, manifest: dict[str, Any], plan_file: Path,
                         state: dict[str, Any], expected_account: str,
                         region: str, workspace: str) -> None:
    if manifest.get("status") != "V2_WRITE_RELEASE_PLAN_VALIDATED":
        raise ReleasePlanError("approved release plan manifest has an invalid status")
    if hashlib.sha256(plan_file.read_bytes()).hexdigest() != manifest.get("plan_sha256"):
        raise ReleasePlanError("saved release plan changed after approval")
    if (state.get("lineage") != manifest.get("state_lineage")
            or state.get("serial") != manifest.get("state_serial")):
        raise ReleasePlanError("Terraform state changed after release approval")
    if (manifest.get("expected_account") != expected_account
            or manifest.get("region") != region or manifest.get("workspace") != workspace):
        raise ReleasePlanError("approved release target account/region/workspace mismatch")
