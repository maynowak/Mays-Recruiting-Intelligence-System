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
    }
    invalid = [key for key, pattern in expected.items() if not re.fullmatch(pattern, target[key])]
    if invalid:
        raise ValueError(f"owner-verified runtime reference malformed or inconsistent: {', '.join(invalid)}")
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

    metadata_keys = {
        "owner_verified_identity_reference", "identity_reference_approval_id",
        "backend_reference_approval_id", "manage_cognito", "create_users",
        "restore_owner_approval_id", "restore_tables", "restore_documents_bucket",
        "old_operating_window_approval_id",
        "old_operating_window_status", "old_operating_window_expires_at",
        "upgrade_runtime_inventory", "final_delta_approval_id",
        "restore_owner_approval_id",
    }
    terraform_vars = {key: value for key, value in target.items() if key not in metadata_keys}
    evidence = {
        "identity_reference_status": "OWNER_VERIFIED_EXTERNAL_REFERENCE_PRESENT",
        "identity_owner_approval_id": target["identity_reference_approval_id"],
        "backend_owner_approval_id": target["backend_reference_approval_id"],
        "backend_status": "EXPLICIT_REFERENCES_PRESENT_AWS_CHECKS_PENDING",
        "backend_bucket": backend_bucket,
        "backend_region": backend_region,
        "backend_lock_table": backend_lock_table,
        "workspace_state_key": f"env:/{workspace}/{backend_key}",
        "expected_account": expected_account,
        "workspace": workspace,
    }
    return terraform_vars, evidence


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


if __name__ == "__main__":
    raise SystemExit(main())
