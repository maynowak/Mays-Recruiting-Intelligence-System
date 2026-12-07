"""Fail-closed OLD cleanup inventory, exact destroy-plan, and verification guards."""
from __future__ import annotations

import hashlib
import json
import math
import re
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

from installer.ris import PROTECTED_PLAN_RESOURCE_TYPES, is_plan_safe
from installer.shared_infra_guard import evaluate_plan


CLEANUP_ID = "ris-dev-old-to-ris-dev2"
PROTECTED_TYPES = frozenset({
    *PROTECTED_PLAN_RESOURCE_TYPES,
    "aws_cognito_user", "aws_cognito_identity_pool", "aws_cognito_identity_pool_roles_attachment",
    "aws_cognito_user_pool_ui_customization",
    "aws_cloudfront_distribution", "aws_cloudfront_origin_access_control",
    "aws_cloudfront_cache_policy", "aws_cloudfront_origin_request_policy",
})
REQUIRED_B06_GROUPS = frozenset({
    "ris_mays_integration", "gdpr_consent_erasure",
    "security_identity_tenant", "upgrade_data_integrity",
})
APPROVAL_REF = re.compile(r"[A-Za-z0-9._:/-]{1,128}\Z")
RESOURCE_ADDRESS = re.compile(r"[A-Za-z0-9_][A-Za-z0-9_.\[\]\"-]*\Z")
SHA256 = re.compile(r"[0-9a-f]{64}\Z")


class CleanupError(ValueError):
    """Cleanup was not fully authorized, scoped, or verifiable."""


def sha256_file(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as stream:
        for block in iter(lambda: stream.read(1024 * 1024), b""):
            digest.update(block)
    return digest.hexdigest()


def _canonical_sha256(value: Any) -> str:
    return hashlib.sha256(json.dumps(value, sort_keys=True, separators=(",", ":")).encode()).hexdigest()


def _timestamp(value: Any, label: str) -> datetime:
    if not isinstance(value, str):
        raise CleanupError(f"{label} timestamp is missing")
    try:
        parsed = datetime.fromisoformat(value.replace("Z", "+00:00"))
    except ValueError as exc:
        raise CleanupError(f"{label} timestamp is invalid") from exc
    if parsed.tzinfo is None:
        raise CleanupError(f"{label} timestamp must include a timezone")
    return parsed.astimezone(timezone.utc)


def _require_ref(value: Any, label: str) -> str:
    if not isinstance(value, str) or not APPROVAL_REF.fullmatch(value):
        raise CleanupError(f"{label} requires an explicit owner/reference ID")
    return value


def _check_successful_release(acceptance: Any, release: Any) -> dict[str, Any]:
    if not isinstance(acceptance, dict) or acceptance.get("b06_acceptance_status") != "PASS":
        raise CleanupError("B06 acceptance must be PASS before OLD cleanup")
    groups = acceptance.get("b06_acceptance_groups")
    if not isinstance(groups, dict) or not REQUIRED_B06_GROUPS.issubset(groups):
        raise CleanupError("complete B06 acceptance group evidence is required")
    if any(groups.get(name) != "PASS" for name in REQUIRED_B06_GROUPS):
        raise CleanupError("one or more B06 acceptance groups did not PASS")
    acceptance_digest = acceptance.get("evidence_sha256")
    acceptance_payload = {key: value for key, value in acceptance.items() if key != "evidence_sha256"}
    if (acceptance.get("acceptance_type") != "PARTNER_V2_PRE_WRITE_ACCEPTANCE"
            or acceptance.get("status") != "V2_HEALTHY_AWAITING_PARTNER_ACCEPTANCE_AND_WRITE_RELEASE_APPROVAL"
            or not isinstance(acceptance_digest, str) or not SHA256.fullmatch(acceptance_digest)
            or hashlib.sha256(json.dumps(acceptance_payload, sort_keys=True, separators=(",", ":")).encode()).hexdigest() != acceptance_digest
            or acceptance.get("data_integrity_status") != "PASS"
            or acceptance.get("candidate_integration_status") != "PASS"
            or acceptance.get("v2_writes_released") is not False
            or acceptance.get("rollback_allowed") is not True):
        raise CleanupError("partner acceptance evidence digest, B06 status, or data-integrity result is invalid")

    if not isinstance(release, dict) or release.get("status") != "V2_WRITE_RELEASE_COMPLETE":
        raise CleanupError("successful V2 write-release evidence is required before cleanup")
    release_digest = release.get("evidence_sha256")
    release_payload = {key: value for key, value in release.items() if key != "evidence_sha256"}
    if (not isinstance(release_digest, str) or not SHA256.fullmatch(release_digest)
            or hashlib.sha256(json.dumps(release_payload, sort_keys=True, separators=(",", ":")).encode()).hexdigest() != release_digest):
        raise CleanupError("V2 write-release evidence digest is invalid")
    if release.get("acceptance_evidence_sha256") != acceptance.get("evidence_sha256"):
        raise CleanupError("write-release evidence is not bound to the B06 partner acceptance")
    write_evidence = release.get("write_release_evidence")
    if (not isinstance(write_evidence, dict)
            or write_evidence.get("evidence_type") != "RIS_V2_WRITE_RELEASE"
            or write_evidence.get("status") != "V2_WRITES_RELEASED"
            or write_evidence.get("write_release_marker_present") is not True
            or write_evidence.get("api_write_release_verified") is not True
            or write_evidence.get("workers_release_verified") is not True
            or write_evidence.get("event_sources_enabled_verified") is not True):
        raise CleanupError("durable V2 write-release marker and runtime verification are required")
    if release.get("rollback") != "SIMPLE_OLD_SWITCH_PROHIBITED_AFTER_THIS_BOUNDARY":
        raise CleanupError("post-write rollback boundary is not explicitly recorded")
    return write_evidence


def validate_cleanup_config(config: Any, *, acceptance: Any, release: Any,
                            now: datetime | None = None) -> dict[str, Any]:
    """Validate complete owner-provided cleanup inventory and all preconditions."""
    if not isinstance(config, dict) or config.get("schema_version") != 1:
        raise CleanupError("owner-provisioned cleanup config schema_version=1 is required")
    if config.get("cleanup_id") != CLEANUP_ID:
        raise CleanupError("cleanup ID does not match the approved OLD-to-V2 upgrade")
    if config.get("old_project_name") != "ris-dev-old" or config.get("environment") != "dev":
        raise CleanupError("cleanup target must be exactly the ris-dev-old dev installation")
    for key in ("old_account_id", "old_region", "backend_bucket", "backend_region", "backend_lock_table", "backend_key"):
        if not isinstance(config.get(key), str) or not config[key].strip():
            raise CleanupError(f"explicit OLD cleanup backend/account reference is required: {key}")
    if not re.fullmatch(r"[0-9]{12}", config["old_account_id"]):
        raise CleanupError("OLD AWS account ID is malformed")
    if not re.fullmatch(r"[a-z]{2}(-gov)?-[a-z0-9-]+-[0-9]", config["old_region"]):
        raise CleanupError("OLD AWS region is malformed")
    if not re.fullmatch(r"[a-z]{2}(-gov)?-[a-z0-9-]+-[0-9]", config["backend_region"]):
        raise CleanupError("OLD Terraform backend region is malformed")
    if not re.fullmatch(r"[a-z0-9][a-z0-9.-]{1,61}[a-z0-9]", config["backend_bucket"]):
        raise CleanupError("OLD state bucket is malformed")
    if not re.fullmatch(r"[A-Za-z0-9_.-]{3,255}", config["backend_lock_table"]):
        raise CleanupError("OLD state lock table is malformed")
    if (not config["backend_key"] or config["backend_key"].startswith("/")
            or ".." in config["backend_key"] or "\\" in config["backend_key"]):
        raise CleanupError("OLD backend state key is not a safe relative key")
    source_bucket = config.get("terraform_source_bucket")
    source_key = config.get("terraform_source_key")
    source_sha = config.get("terraform_source_sha256")
    if (not isinstance(source_bucket, str) or not re.fullmatch(r"[a-z0-9][a-z0-9.-]{1,61}[a-z0-9]", source_bucket)
            or not isinstance(source_key, str) or not source_key.startswith("old-config/")
            or source_key.startswith("/") or ".." in source_key or "\\" in source_key
            or not isinstance(source_sha, str) or not SHA256.fullmatch(source_sha)):
        raise CleanupError("exact owner-provided OLD Terraform source archive bucket/key/SHA-256 is required")

    if config.get("rollback_window_status") != "CLOSED":
        raise CleanupError("rollback window must be explicitly CLOSED before cleanup")
    rollback_ref = _require_ref(config.get("rollback_window_close_ref"), "rollback-window closure")
    closed_at = _timestamp(config.get("rollback_window_closed_at"), "rollback-window closure")
    current_time = now or datetime.now(timezone.utc)
    if closed_at > current_time:
        raise CleanupError("rollback-window closure timestamp is in the future")
    cleanup_ref = _require_ref(config.get("cleanup_owner_approval_ref"), "cleanup owner approval")
    role_scope_ref = _require_ref(config.get("old_cleanup_role_scope_evidence_ref"), "OLD cleanup role scope")

    retention = config.get("retention_evidence")
    if not isinstance(retention, dict):
        raise CleanupError("backup-retention and GDPR-clearance evidence is required")
    if retention.get("backup_status") not in ("RETAINED_OUTSIDE_CLEANUP_SCOPE", "EXPIRED_PER_POLICY"):
        raise CleanupError("backup retention is not satisfied outside the REMOVE scope")
    backup_ref = _require_ref(retention.get("backup_reference"), "backup retention")
    if not isinstance(retention.get("backup_archive_sha256"), str) or not SHA256.fullmatch(retention["backup_archive_sha256"]):
        raise CleanupError("retained/expired backup must be bound to the approved archive SHA-256")
    if retention.get("gdpr_status") != "CLEAR_FOR_CLEANUP":
        raise CleanupError("GDPR erasure/retention obligations are not explicitly clear for cleanup")
    gdpr_ref = _require_ref(retention.get("gdpr_clearance_ref"), "GDPR clearance")

    vars_object = config.get("terraform_vars")
    if not isinstance(vars_object, dict) or vars_object.get("project_name") != "ris-dev-old":
        raise CleanupError("exact OLD Terraform variables, including project_name=ris-dev-old, are required")
    if vars_object.get("environment") != "dev" or vars_object.get("aws_region") != config["old_region"]:
        raise CleanupError("OLD Terraform variables do not match environment/region")

    entries = config.get("cleanup_inventory")
    if not isinstance(entries, list) or not entries:
        raise CleanupError("owner-approved KEEP/REMOVE cleanup inventory is required")
    seen: set[str] = set()
    keep: list[dict[str, Any]] = []
    remove: list[dict[str, Any]] = []
    for entry in entries:
        if not isinstance(entry, dict):
            raise CleanupError("cleanup inventory entries must be objects")
        address = entry.get("address")
        resource_type = entry.get("resource_type")
        decision = entry.get("decision")
        if not isinstance(address, str) or not RESOURCE_ADDRESS.fullmatch(address) or "*" in address:
            raise CleanupError("cleanup inventory requires exact non-wildcard Terraform resource addresses")
        if address in seen:
            raise CleanupError(f"duplicate cleanup inventory address: {address}")
        seen.add(address)
        if not isinstance(resource_type, str) or not resource_type.startswith("aws_"):
            raise CleanupError(f"invalid AWS resource type for {address}")
        if decision not in ("KEEP", "REMOVE"):
            raise CleanupError(f"resource must be explicitly classified KEEP or REMOVE: {address}")
        if (resource_type in PROTECTED_TYPES
                or resource_type.startswith(("aws_cognito_", "aws_route53_", "aws_acm_", "aws_cloudfront_"))) and decision != "KEEP":
            raise CleanupError(f"protected Identity/DNS/ACM/CloudFront resource cannot be REMOVE: {address}")
        estimate = entry.get("monthly_cost_estimate_usd")
        if (isinstance(estimate, bool) or not isinstance(estimate, (int, float))
                or not math.isfinite(float(estimate)) or estimate < 0):
            raise CleanupError(f"a nonnegative monthly cost estimate is required for {address}")
        _require_ref(entry.get("cost_evidence_ref"), f"cost estimate for {address}")
        if decision == "KEEP":
            if entry.get("ownership_status") not in ("TRANSFERRED_OUT_OF_OLD_STATE", "EXTERNALLY_MANAGED"):
                raise CleanupError(f"KEEP resource must be transferred out of OLD state or externally managed: {address}")
            _require_ref(entry.get("ownership_evidence_ref"), f"KEEP ownership transfer for {address}")
            if not isinstance(entry.get("resource_id"), str) or not entry["resource_id"].strip():
                raise CleanupError(f"resource ID is required to report retained resource: {address}")
            keep.append(entry)
        else:
            if entry.get("old_only_no_v2_dependency") is not True:
                raise CleanupError(f"REMOVE resource is not confirmed OLD-only/no V2 dependency: {address}")
            _require_ref(entry.get("v2_dependency_evidence_ref"), f"V2 dependency clearance for {address}")
            if entry.get("data_disposition") not in (
                    "NO_PERSISTENT_DATA", "BACKUP_RETENTION_SATISFIED", "GDPR_ERASURE_SATISFIED",
                    "BACKUP_AND_GDPR_SATISFIED"):
                raise CleanupError(f"backup/GDPR data disposition is missing for REMOVE resource: {address}")
            _require_ref(entry.get("data_disposition_ref"), f"data disposition for {address}")
            remove.append(entry)
    if not remove:
        raise CleanupError("cleanup inventory has no explicitly approved OLD REMOVE resources")
    _check_successful_release(acceptance, release)
    return {
        "cleanup_id": CLEANUP_ID,
        "old_project_name": "ris-dev-old",
        "environment": "dev",
        "old_account_id": config["old_account_id"],
        "old_region": config["old_region"],
        "terraform_source_bucket": source_bucket,
        "terraform_source_key": source_key,
        "terraform_source_sha256": source_sha,
        "rollback_window_close_ref": rollback_ref,
        "rollback_window_closed_at": closed_at.isoformat().replace("+00:00", "Z"),
        "cleanup_owner_approval_ref": cleanup_ref,
        "old_cleanup_role_scope_evidence_ref": role_scope_ref,
        "backup_retention": {"status": retention["backup_status"], "reference": backup_ref,
                              "archive_sha256": retention["backup_archive_sha256"]},
        "gdpr_clearance": {"status": retention["gdpr_status"], "reference": gdpr_ref},
        "keep": keep,
        "remove": remove,
        "terraform_vars": vars_object,
    }


def state_resource_addresses(state: Any) -> dict[str, str]:
    if not isinstance(state, dict) or not isinstance(state.get("resources"), list):
        raise CleanupError("Terraform state resource inventory is missing")
    addresses: dict[str, str] = {}
    for resource in state["resources"]:
        if resource.get("mode", "managed") != "managed":
            continue
        prefix = resource.get("module", "")
        base = ".".join(part for part in (prefix, resource.get("type"), resource.get("name")) if part)
        for instance in resource.get("instances", []):
            index = instance.get("index_key")
            address = base
            if isinstance(index, int):
                address += f"[{index}]"
            elif isinstance(index, str):
                address += f"[{json.dumps(index)}]"
            if address in addresses:
                raise CleanupError(f"duplicate managed resource address in Terraform state: {address}")
            addresses[address] = str(resource.get("type", ""))
    return addresses


def _guard_plan(plan: dict[str, Any], config_summary: dict[str, Any]) -> list[dict[str, Any]]:
    safe, reason = is_plan_safe(plan, "ris-dev-old", "dev")
    if not safe:
        raise CleanupError(f"existing installer destroy protection blocked cleanup: {reason}")
    shared = evaluate_plan(plan)
    if not shared.safe or shared.code != "NO_SHARED_DESTROY":
        raise CleanupError(f"existing shared-infrastructure destroy protection blocked cleanup: {shared.code}: {shared.message}")

    entries = {entry["address"]: entry for entry in [*config_summary["keep"], *config_summary["remove"]]}
    remove_addresses = {entry["address"] for entry in config_summary["remove"]}
    planned: list[dict[str, Any]] = []
    for change in plan.get("resource_changes", []):
        actions = change.get("change", {}).get("actions", [])
        if actions in ([], ["no-op"], ["read"]):
            continue
        address = change.get("address")
        resource_type = change.get("type")
        if actions != ["delete"]:
            raise CleanupError(f"cleanup destroy plan contains an unexpected action: {address} {actions}")
        if address not in remove_addresses:
            raise CleanupError(f"destroy plan contains a resource not explicitly classified REMOVE: {address}")
        if entries[address]["resource_type"] != resource_type:
            raise CleanupError(f"cleanup inventory resource type mismatch: {address}")
        if (resource_type in PROTECTED_TYPES
                or resource_type.startswith(("aws_cognito_", "aws_route53_", "aws_acm_", "aws_cloudfront_"))):
            raise CleanupError(f"cleanup destroy plan attempts to remove a protected resource: {address}")
        planned.append({"address": address, "resource_type": resource_type, "actions": ["delete"]})
    planned_addresses = {row["address"] for row in planned}
    if len(planned_addresses) != len(planned):
        raise CleanupError("destroy plan contains duplicate resource addresses")
    if planned_addresses != remove_addresses:
        missing = sorted(remove_addresses - planned_addresses)
        extra = sorted(planned_addresses - remove_addresses)
        raise CleanupError(f"destroy plan and approved REMOVE inventory differ; missing={missing}, extra={extra}")
    return sorted(planned, key=lambda row: row["address"])


def build_cleanup_manifest(*, plan_file: Path, plan_json: dict[str, Any], state: dict[str, Any],
                           config: dict[str, Any], acceptance: dict[str, Any],
                           release: dict[str, Any]) -> dict[str, Any]:
    summary = validate_cleanup_config(config, acceptance=acceptance, release=release)
    state_addresses = state_resource_addresses(state)
    state_set = set(state_addresses)
    remove_set = {entry["address"] for entry in summary["remove"]}
    keep_set = {entry["address"] for entry in summary["keep"]}
    if not remove_set.issubset(state_set):
        raise CleanupError(f"approved REMOVE resources are not all in the OLD state: {sorted(remove_set - state_set)}")
    if keep_set.intersection(state_set):
        raise CleanupError(f"KEEP resources remain under OLD Terraform state ownership; controlled transfer required first: {sorted(keep_set & state_set)}")
    if state_set != remove_set:
        raise CleanupError(f"OLD Terraform state contains unclassified resources: {sorted(state_set - remove_set)}")
    for address, resource_type in state_addresses.items():
        if summary["remove"] and next(entry for entry in summary["remove"] if entry["address"] == address)["resource_type"] != resource_type:
            raise CleanupError(f"OLD state resource type differs from approved inventory: {address}")
    planned = _guard_plan(plan_json, summary)
    if not state.get("lineage") or not isinstance(state.get("serial"), int):
        raise CleanupError("OLD Terraform state lineage/serial is missing")
    if not isinstance(config.get("terraform_vars_sha256"), str) or not SHA256.fullmatch(config["terraform_vars_sha256"]):
        raise CleanupError("owner-approved OLD Terraform variables SHA-256 is required")
    keep_cost = round(sum(float(item["monthly_cost_estimate_usd"]) for item in summary["keep"]), 6)
    remove_cost = round(sum(float(item["monthly_cost_estimate_usd"]) for item in summary["remove"]), 6)
    write_evidence = _check_successful_release(acceptance, release)
    return {
        "schema_version": 1,
        "cleanup_id": CLEANUP_ID,
        "status": "OLD_CLEANUP_PLAN_VALIDATED_NO_WRITES",
        "old_project_name": "ris-dev-old",
        "environment": "dev",
        "old_account_id": config["old_account_id"],
        "old_region": config["old_region"],
        "terraform_source_sha256": config["terraform_source_sha256"],
        "old_workspace": "ris-dev-old",
        "backend_bucket": config["backend_bucket"],
        "backend_region": config["backend_region"],
        "backend_lock_table": config["backend_lock_table"],
        "backend_key": config["backend_key"],
        "state_serial": state["serial"],
        "state_lineage": state["lineage"],
        "plan_sha256": sha256_file(plan_file),
        "terraform_vars_sha256": config["terraform_vars_sha256"],
        "cleanup_config_sha256": _canonical_sha256(config),
        "acceptance_evidence_sha256": acceptance["evidence_sha256"],
        "write_release_evidence_sha256": release.get("evidence_sha256"),
        "write_release_marker_present": write_evidence["write_release_marker_present"],
        "rollback_window_status": "CLOSED",
        "rollback_window_close_ref": summary["rollback_window_close_ref"],
        "cleanup_owner_approval_ref": summary["cleanup_owner_approval_ref"],
        "old_cleanup_role_scope_evidence_ref": summary["old_cleanup_role_scope_evidence_ref"],
        "retention_evidence": {"backup": summary["backup_retention"], "gdpr": summary["gdpr_clearance"]},
        "remove_resources": [
            {**row,
             "v2_dependency_evidence_ref": next(entry for entry in summary["remove"] if entry["address"] == row["address"])["v2_dependency_evidence_ref"],
             "data_disposition": next(entry for entry in summary["remove"] if entry["address"] == row["address"])["data_disposition"],
             "data_disposition_ref": next(entry for entry in summary["remove"] if entry["address"] == row["address"])["data_disposition_ref"],
             "monthly_cost_estimate_usd": float(next(entry for entry in summary["remove"] if entry["address"] == row["address"])["monthly_cost_estimate_usd"]),
             "cost_evidence_ref": next(entry for entry in summary["remove"] if entry["address"] == row["address"])["cost_evidence_ref"]}
            for row in planned
        ],
        "keep_resources": [
            {"address": item["address"], "resource_type": item["resource_type"],
             "resource_id": item["resource_id"], "ownership_status": item["ownership_status"],
             "ownership_evidence_ref": item["ownership_evidence_ref"],
             "monthly_cost_estimate_usd": float(item["monthly_cost_estimate_usd"]),
             "cost_evidence_ref": item["cost_evidence_ref"]}
            for item in sorted(summary["keep"], key=lambda row: row["address"])
        ],
        "cost_estimates_usd": {"remaining_keep_monthly": keep_cost,
                                "remove_scope_monthly": remove_cost,
                                "currency": "USD", "source": "OWNER_PROVIDED_PER_RESOURCE_ESTIMATES"},
        "writes_performed": False,
    }


def verify_approved_cleanup_plan(*, manifest: dict[str, Any], plan_file: Path,
                                 plan_json: dict[str, Any], state: dict[str, Any],
                                 config: dict[str, Any], acceptance: dict[str, Any],
                                 release: dict[str, Any]) -> None:
    current = build_cleanup_manifest(plan_file=plan_file, plan_json=plan_json, state=state,
                                     config=config, acceptance=acceptance, release=release)
    if manifest.get("status") != "OLD_CLEANUP_PLAN_VALIDATED_NO_WRITES":
        raise CleanupError("approved cleanup plan manifest status is invalid")
    if current != manifest:
        changed = sorted(key for key in set(current) | set(manifest)
                         if current.get(key) != manifest.get(key))
        raise CleanupError(f"cleanup plan/config/state/evidence changed after approval: {changed}")


def build_cleanup_report(*, manifest: dict[str, Any], apply_result: dict[str, Any],
                         final_state: dict[str, Any], empty_plan: dict[str, Any]) -> dict[str, Any]:
    receipt_digest = apply_result.get("evidence_sha256")
    receipt_payload = {key: value for key, value in apply_result.items() if key != "evidence_sha256"}
    if apply_result.get("status") != "OLD_CLEANUP_APPLY_COMPLETE":
        raise CleanupError("OLD cleanup apply receipt is missing or not complete")
    if (not isinstance(receipt_digest, str) or not SHA256.fullmatch(receipt_digest)
            or hashlib.sha256(json.dumps(receipt_payload, sort_keys=True, separators=(",", ":")).encode()).hexdigest() != receipt_digest):
        raise CleanupError("OLD cleanup apply receipt digest is invalid")
    remaining = state_resource_addresses(final_state)
    if remaining:
        raise CleanupError(f"OLD Terraform state still manages resources after cleanup: {sorted(remaining)}")
    outstanding = []
    for change in empty_plan.get("resource_changes", []):
        actions = change.get("change", {}).get("actions", [])
        if actions not in ([], ["no-op"], ["read"]):
            outstanding.append({"address": change.get("address"), "actions": actions})
    if outstanding:
        raise CleanupError(f"post-cleanup destroy verification found outstanding actions: {outstanding}")
    if apply_result.get("plan_sha256") != manifest.get("plan_sha256"):
        raise CleanupError("cleanup apply receipt does not identify the approved saved plan")
    if (apply_result.get("acceptance_evidence_sha256") != manifest.get("acceptance_evidence_sha256")
            or apply_result.get("write_release_evidence_sha256") != manifest.get("write_release_evidence_sha256")
            or apply_result.get("rollback_window_close_ref") != manifest.get("rollback_window_close_ref")
            or apply_result.get("cleanup_config_sha256") != manifest.get("cleanup_config_sha256")):
        raise CleanupError("cleanup apply receipt is not bound to approved acceptance/release/rollback evidence")
    return {
        "schema_version": 1,
        "cleanup_id": CLEANUP_ID,
        "status": "PASS_OLD_TERRAFORM_CLEANUP_VERIFIED",
        "old_project_name": "ris-dev-old",
        "old_account_id": manifest["old_account_id"],
        "old_region": manifest["old_region"],
        "approved_plan_sha256": manifest["plan_sha256"],
        "cleanup_config_sha256": manifest["cleanup_config_sha256"],
        "acceptance_evidence_sha256": manifest["acceptance_evidence_sha256"],
        "write_release_evidence_sha256": manifest["write_release_evidence_sha256"],
        "rollback_window_close_ref": manifest["rollback_window_close_ref"],
        "destroyed_resources": manifest["remove_resources"],
        "old_terraform_state_resource_count": 0,
        "remaining_keep_resources": manifest["keep_resources"],
        "cost_estimates_usd": manifest["cost_estimates_usd"],
        "cost_note": "Owner-provided monthly estimates; not a live Cost Explorer bill. KEEP resources are outside OLD state ownership.",
        "verification": "OLD_STATE_EMPTY_AND_POST_CLEANUP_DESTROY_PLAN_HAS_NO_ACTIONS",
        "unmanaged_aws_resources_independently_discovered": False,
    }
