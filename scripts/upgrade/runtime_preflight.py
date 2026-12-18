"""Offline input validation used by the CodeBuild Plan stage's runtime gate.

This module validates references received from the owner-provisioned SSM
SecureString. AWS checks (assume-role, state object, and lock table) remain in
the Plan CodeBuild buildspec; importing or testing this file never calls AWS.
"""
from __future__ import annotations

import argparse
import json
import re
from pathlib import Path
from typing import Any

DEV2_IDENTITY_APPROVAL_ID = "RIS-DEV2-IDENTITY-REFERENCE-01"
DEV2_BACKEND_APPROVAL_ID = "RIS-PIPELINE-END-TO-END-ACCEPTANCE-01/DEV2-RESUME"
DEV2_EMPTY_STATE_APPROVAL_ID = "RIS-PIPELINE-END-TO-END-ACCEPTANCE-01/DEV2-RESUME"
DEV2_EMPTY_STATE_LINEAGE = "a0bd361d-5cd1-a207-a8c0-e6888f0be082"
DEV2_EMPTY_STATE_SERIAL = 88


def validate_runtime_inputs(
    target: dict[str, Any], *, region: str, expected_account: str,
    backend_bucket: str, backend_region: str, backend_lock_table: str,
    backend_key: str, workspace: str,
) -> tuple[dict[str, Any], dict[str, Any]]:
    """Return sanitized Terraform variables and non-secret preflight evidence."""
    if not isinstance(target, dict):
        raise ValueError("owner-provisioned target configuration must be a JSON object")
    values = {
        "expected_account": expected_account,
        "backend_bucket": backend_bucket,
        "backend_region": backend_region,
        "backend_lock_table": backend_lock_table,
        "backend_key": backend_key,
    }
    missing_runtime = [key for key, value in values.items() if not isinstance(value, str) or not value.strip()]
    if missing_runtime:
        raise ValueError(f"runtime backend/target references missing: {', '.join(missing_runtime)}")
    if not re.fullmatch(r"[0-9]{12}", expected_account):
        raise ValueError("target account must be a 12-digit AWS account ID")
    if not re.fullmatch(r"[a-z]{2}(-gov)?-[a-z0-9-]+-[0-9]", backend_region):
        raise ValueError("backend region is malformed")
    if not re.fullmatch(r"[a-z]{2}(-gov)?-[a-z0-9-]+-[0-9]", region):
        raise ValueError("target region is malformed")
    if not re.fullmatch(r"[a-z0-9][a-z0-9.-]{1,61}[a-z0-9]", backend_bucket):
        raise ValueError("backend bucket name is malformed")
    if not re.fullmatch(r"[A-Za-z0-9_.-]{3,255}", backend_lock_table):
        raise ValueError("backend lock-table name is malformed")
    if (not backend_key or backend_key.startswith("/") or ".." in backend_key
            or "\\" in backend_key or "\n" in backend_key):
        raise ValueError("backend state key must be an explicit safe relative key")
    if workspace != "ris-dev2":
        raise ValueError("runtime target workspace must be exactly ris-dev2")

    required = (
        "external_cognito_user_pool_id", "external_cognito_account_id",
        "external_cognito_user_pool_arn", "external_cognito_issuer",
        "external_cognito_human_client_id", "external_cognito_m2m_client_id",
        "identity_reference_approval_id", "backend_reference_approval_id",
        "empty_state_installation_approval_id",
    )
    missing = [key for key in required if not isinstance(target.get(key), str) or not target[key].strip()]
    if missing:
        raise ValueError(f"owner-verified runtime references missing: {', '.join(missing)}")

    pool = target["external_cognito_user_pool_id"]
    pool_account = target["external_cognito_account_id"]
    expected = {
        "external_cognito_user_pool_id": rf"{re.escape(region)}_[A-Za-z0-9]+",
        "external_cognito_account_id": r"[0-9]{12}",
        "external_cognito_user_pool_arn": rf"arn:aws:cognito-idp:{re.escape(region)}:{pool_account}:userpool/{re.escape(pool)}",
        "external_cognito_issuer": rf"https://cognito-idp\.{re.escape(region)}\.amazonaws\.com/{re.escape(pool)}",
        "external_cognito_human_client_id": r"[A-Za-z0-9]+",
        "external_cognito_m2m_client_id": r"[A-Za-z0-9]+",
        "identity_reference_approval_id": r"[A-Za-z0-9._:/-]{1,128}",
        "backend_reference_approval_id": r"[A-Za-z0-9._:/-]{1,128}",
        "empty_state_installation_approval_id": r"[A-Za-z0-9._:/-]{1,128}",
    }
    invalid = [key for key, pattern in expected.items() if not re.fullmatch(pattern, target[key])]
    if invalid:
        raise ValueError(f"owner-verified runtime reference malformed or inconsistent: {', '.join(invalid)}")
    if target["identity_reference_approval_id"] != DEV2_IDENTITY_APPROVAL_ID:
        raise ValueError("identity approval ID does not match the DEV2 owner disposition")
    if target["backend_reference_approval_id"] != DEV2_BACKEND_APPROVAL_ID:
        raise ValueError("backend approval ID does not match the DEV2 owner disposition")
    if target["empty_state_installation_approval_id"] != DEV2_EMPTY_STATE_APPROVAL_ID:
        raise ValueError("empty-state approval ID does not match the DEV2 owner disposition")
    if target.get("identity_mode") != "external":
        raise ValueError("runtime Identity mode must be external")
    if target.get("owner_verified_identity_reference") is not True:
        raise ValueError("existing Cognito reference lacks explicit owner verification")
    if target.get("manage_cognito", False) or target.get("create_users", False):
        raise ValueError("runtime preflight forbids Cognito/User Pool management or user creation")
    if target.get("project_name") not in (None, workspace):
        raise ValueError("runtime target project_name mismatch")
    if target.get("environment") not in (None, "dev"):
        raise ValueError("runtime target environment must be dev")
    if target.get("aws_region") not in (None, region):
        raise ValueError("runtime target region mismatch")
    if target.get("enable_cloudtrail") is not False:
        raise ValueError("DEV2 test must explicitly disable the new account-wide CloudTrail")
    if target.get("health_public_cdn_enabled") is not False:
        raise ValueError("DEV2 test must explicitly disable CloudFront/OAC creation")
    if target.get("orders_lifecycle") != "disabled":
        raise ValueError("DEV2 test must keep the separate Mays-Orders lifecycle disabled")
    if target.get("enable_agent_transport") is not False:
        raise ValueError("DEV2 test must keep optional agent transport disabled")
    if target.get("enable_analysis_runtime") is not False:
        raise ValueError("DEV2 test must keep optional analysis runtime disabled")
    jobs_storage = target.get("enable_analysis_jobs_storage", True)
    if not isinstance(jobs_storage, bool):
        raise ValueError("enable_analysis_jobs_storage must be a boolean")
    if target.get("sqs_managed_sse_enabled", True) is not True:
        raise ValueError("DEV2 core SQS queues must use SQS-managed SSE-SQS")

    deployment_mode = target.get("deployment_mode", "install")
    if deployment_mode not in ("install", "upgrade"):
        raise ValueError("deployment_mode must be install or upgrade")
    approved_updates = target.get("approved_in_place_update_addresses", [])
    update_approval_id = target.get("in_place_update_approval_id", "")
    if not isinstance(approved_updates, list) or any(
        not isinstance(address, str) or not address.strip()
        for address in approved_updates
    ):
        raise ValueError("approved_in_place_update_addresses must be a list of addresses")
    if not isinstance(update_approval_id, str):
        raise ValueError("in_place_update_approval_id must be a string")
    if len(set(approved_updates)) != len(approved_updates):
        raise ValueError("approved in-place update addresses must be unique")
    if deployment_mode == "install" and (approved_updates or update_approval_id):
        raise ValueError("install mode cannot carry upgrade update approvals")
    if deployment_mode == "upgrade" and approved_updates and (
        not isinstance(update_approval_id, str) or not update_approval_id.strip()
    ):
        raise ValueError("upgrade updates require an explicit in_place_update_approval_id")

    metadata_keys = {
        "owner_verified_identity_reference", "identity_reference_approval_id",
        "backend_reference_approval_id", "manage_cognito", "create_users",
        "empty_state_installation_approval_id",
        "restore_owner_approval_id", "restore_tables", "restore_documents_bucket",
        "old_operating_window_approval_id",
        "old_operating_window_status", "old_operating_window_expires_at",
        "upgrade_runtime_inventory", "final_delta_approval_id",
        "restore_owner_approval_id",
        "deployment_mode", "approved_in_place_update_addresses",
        "in_place_update_approval_id",
    }
    terraform_vars = {key: value for key, value in target.items() if key not in metadata_keys}
    terraform_vars["sqs_managed_sse_enabled"] = True
    # Existing DEV2 owns this bucket. The default preserves its Terraform state
    # across the new gate; retirement requires an explicit false plus a reviewed
    # plan. Fresh installs use the root Terraform default (false).
    terraform_vars["enable_analysis_jobs_storage"] = jobs_storage
    evidence = {
        "identity_reference_status": "OWNER_VERIFIED_EXTERNAL_REFERENCE_PRESENT",
        "identity_owner_approval_id": target["identity_reference_approval_id"],
        "backend_owner_approval_id": target["backend_reference_approval_id"],
        "empty_state_owner_approval_id": target["empty_state_installation_approval_id"],
        "expected_empty_state_lineage": DEV2_EMPTY_STATE_LINEAGE,
        "expected_empty_state_serial": DEV2_EMPTY_STATE_SERIAL,
        "backend_status": "EXPLICIT_REFERENCES_PRESENT_AWS_CHECKS_PENDING",
        "backend_bucket": backend_bucket,
        "backend_region": backend_region,
        "backend_lock_table": backend_lock_table,
        "workspace_state_key": f"env:/{workspace}/{backend_key}",
        "expected_account": expected_account,
        "workspace": workspace,
        "deployment_mode": deployment_mode,
        "approved_in_place_update_addresses": approved_updates,
        "in_place_update_approval_id": update_approval_id,
    }
    return terraform_vars, evidence


def validate_plan_state(state: dict[str, Any], evidence: dict[str, Any]) -> str:
    """Permit only the explicitly owner-approved DEV2 empty initial state."""
    if not isinstance(state, dict):
        raise ValueError("remote target state must be a JSON object")
    lineage = state.get("lineage")
    serial = state.get("serial")
    resources = state.get("resources")
    outputs = state.get("outputs", {})
    if not isinstance(lineage, str) or not lineage or not isinstance(serial, int) or serial <= 0:
        raise ValueError("remote target state lineage/serial is missing")
    if not isinstance(resources, list) or not isinstance(outputs, dict):
        raise ValueError("remote target state inventory/output shape is invalid")
    if resources:
        return "EXISTING_NON_EMPTY_STATE"
    if evidence.get("empty_state_owner_approval_id") != DEV2_EMPTY_STATE_APPROVAL_ID:
        raise ValueError("empty remote state lacks the explicit DEV2 owner disposition")
    if lineage != DEV2_EMPTY_STATE_LINEAGE or serial != DEV2_EMPTY_STATE_SERIAL or outputs:
        raise ValueError("empty remote state does not match the approved DEV2 lineage/serial/output baseline")
    return "OWNER_APPROVED_DEV2_EMPTY_INSTALLATION_STATE"


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--target-config", required=True, type=Path)
    parser.add_argument("--region", required=True)
    parser.add_argument("--expected-account", required=True)
    parser.add_argument("--backend-bucket", required=True)
    parser.add_argument("--backend-region", required=True)
    parser.add_argument("--backend-lock-table", required=True)
    parser.add_argument("--backend-key", required=True)
    parser.add_argument("--workspace", required=True)
    parser.add_argument("--terraform-vars-output", required=True, type=Path)
    parser.add_argument("--evidence-output", required=True, type=Path)
    args = parser.parse_args()
    try:
        target = json.loads(args.target_config.read_text(encoding="utf-8"))
        variables, evidence = validate_runtime_inputs(
            target, region=args.region, expected_account=args.expected_account,
            backend_bucket=args.backend_bucket, backend_region=args.backend_region,
            backend_lock_table=args.backend_lock_table, backend_key=args.backend_key,
            workspace=args.workspace,
        )
        args.terraform_vars_output.write_text(json.dumps(variables, indent=2) + "\n", encoding="utf-8")
        args.evidence_output.write_text(json.dumps(evidence, indent=2) + "\n", encoding="utf-8")
        print("Runtime preflight input checks PASS; AWS state-object/table checks remain in the Plan stage.")
        return 0
    except (OSError, ValueError, json.JSONDecodeError) as exc:
        parser.exit(2, f"RUNTIME PREFLIGHT BLOCKED: {exc}\n")
        return 2


if __name__ == "__main__":
    raise SystemExit(main())
