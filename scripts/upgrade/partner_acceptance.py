"""Verify pre-release V2 acceptance or an explicitly operator-switched OLD rollback."""
from __future__ import annotations

import argparse
import hashlib
import json
import re
import sys
import urllib.error
import urllib.parse
import urllib.request
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Callable
from scripts.upgrade.target_runtime_evidence import verify_evidence as verify_target_runtime_evidence


class AcceptanceError(ValueError):
    """Partner/API acceptance or rollback checks failed closed."""


class _NoRedirect(urllib.request.HTTPRedirectHandler):
    def redirect_request(self, req, fp, code, msg, headers, newurl):
        return None


def _require_fresh_runtime_evidence(evidence: dict[str, Any], *, now: datetime | None = None) -> None:
    value = evidence.get("observed_at")
    try:
        observed = datetime.fromisoformat(str(value).replace("Z", "+00:00"))
    except ValueError as exc:
        raise AcceptanceError("V2 runtime evidence timestamp is missing or invalid") from exc
    current = now or datetime.now(timezone.utc)
    if observed.tzinfo is None or (current - observed).total_seconds() > 300 or observed > current:
        raise AcceptanceError("V2 runtime evidence is stale; recollect immediately before acceptance/rollback")


def probe_health(base_url: str, *, opener: Callable[..., Any] | None = None) -> dict[str, Any]:
    parsed = urllib.parse.urlsplit(base_url)
    if parsed.scheme != "https" or not parsed.netloc or parsed.username or parsed.password or parsed.query or parsed.fragment:
        raise AcceptanceError("API base URL must be a plain HTTPS endpoint")
    url = base_url.rstrip("/") + "/health"
    request = urllib.request.Request(url, headers={"Accept": "application/json"}, method="GET")
    http = opener or urllib.request.build_opener(_NoRedirect())
    try:
        response = http.open(request, timeout=10)
        status = getattr(response, "status", response.getcode())
        payload = response.read(64 * 1024)
    except (OSError, urllib.error.URLError, urllib.error.HTTPError) as exc:
        raise AcceptanceError(f"API health probe failed: {type(exc).__name__}") from exc
    if status != 200:
        raise AcceptanceError(f"API health probe returned HTTP {status}")
    try:
        body = json.loads(payload)
    except (UnicodeDecodeError, json.JSONDecodeError) as exc:
        raise AcceptanceError("API health response is not valid JSON") from exc
    if not isinstance(body, dict) or body.get("status") != "ok":
        raise AcceptanceError("API health response did not report status=ok")
    return {"url": url, "http_status": status, "service": body.get("service"),
            "version": body.get("version"), "environment": body.get("environment")}


def verify_v2_acceptance(*, switch: dict[str, Any], reconcile: dict[str, Any],
                         target_runtime_evidence: dict[str, Any],
                         local_acceptance: dict[str, Any],
                         probe: Callable[[str], dict[str, Any]] = probe_health,
                         observed_at: datetime | None = None) -> dict[str, Any]:
    if switch.get("switch_type") != "MANUAL_PARTNER_RIS_API_BASE_URL" or switch.get("partner_config_mutated") is not False:
        raise AcceptanceError("switch artifact is not a manual partner-owned RIS_API_BASE_URL change")
    if switch.get("identity_reference_present") is not True or switch.get("identity_mode") != "external":
        raise AcceptanceError("verified existing Identity reference is not preserved")
    if switch.get("rollback_allowed_until_v2_write_release") is not True:
        raise AcceptanceError("switch artifact does not preserve the pre-write rollback boundary")
    if (reconcile.get("status") != "RECONCILED_STAGING_NO_WRITES"
            or reconcile.get("identity_mutation") != "NONE"
            or reconcile.get("target_writes_paused") is not True
            or reconcile.get("v2_writes_released") is not False
            or reconcile.get("counts", {}).get("unresolved_deletions", 1) != 0):
        raise AcceptanceError("final reconciliation receipt is missing or unsafe")
    verify_target_runtime_evidence(target_runtime_evidence)
    _require_fresh_runtime_evidence(target_runtime_evidence)
    local_digest = local_acceptance.get("evidence_sha256")
    local_payload = {key: value for key, value in local_acceptance.items() if key != "evidence_sha256"}
    required_groups = {
        "ris_mays_integration", "gdpr_consent_erasure",
        "security_identity_tenant", "upgrade_data_integrity",
    }
    if (local_acceptance.get("acceptance_type") != "O-RIS-UPGRADER-B06"
            or local_acceptance.get("status") != "PASS"
            or local_digest != hashlib.sha256(json.dumps(
                local_payload, sort_keys=True, separators=(",", ":")).encode()).hexdigest()
            or not isinstance(local_acceptance.get("groups"), dict)
            or not required_groups.issubset(local_acceptance["groups"])
            or any(group.get("status") != "PASS" for group in local_acceptance["groups"].values())
            or local_acceptance.get("data_integrity", {}).get("status") != "PASS"
            or local_acceptance.get("mays_orders_xrepo_integration", {}).get("status") != "PASS"):
        raise AcceptanceError("B06 integrated/privacy/security/data-integrity acceptance is missing or not PASS")
    result = {
        "schema_version": 1,
        "acceptance_type": "PARTNER_V2_PRE_WRITE_ACCEPTANCE",
        "status": "V2_HEALTHY_AWAITING_PARTNER_ACCEPTANCE_AND_WRITE_RELEASE_APPROVAL",
        "v2_api_base_url": switch["v2_api_base_url"],
        "v2_health": probe(switch["v2_api_base_url"]),
        "reconcile_current_archive_sha256": reconcile.get("current_archive_sha256"),
        "target_runtime_evidence_sha256": target_runtime_evidence["evidence_sha256"],
        "target_runtime_inventory_sha256": target_runtime_evidence["inventory_sha256"],
        "b06_acceptance_status": "PASS",
        "b06_acceptance_evidence_sha256": local_digest,
        "b06_acceptance_groups": {
            name: group.get("status") for name, group in local_acceptance["groups"].items()
        },
        "data_integrity_status": local_acceptance["data_integrity"]["status"],
        "candidate_integration_status": local_acceptance["mays_orders_xrepo_integration"]["status"],
        "runtime_state": {key: target_runtime_evidence.get(key) for key in (
            "inventory_sha256", "status", "api_write_fence_verified",
            "workers_paused_verified", "event_sources_disabled_verified",
            "queues_drained_verified", "active_work_items", "write_release_marker_present", "functions",
            "event_source_mapping_count", "queue_count")},
        "identity_mode": switch["identity_mode"],
        "identity_reference_present": True,
        "v2_writes_released": False,
        "rollback_allowed": True,
        "observed_at": (observed_at or datetime.now(timezone.utc)).astimezone(timezone.utc).isoformat().replace("+00:00", "Z"),
    }
    result["evidence_sha256"] = hashlib.sha256(
        json.dumps(result, sort_keys=True, separators=(",", ":")).encode()).hexdigest()
    return result


def verify_pre_release_rollback(*, switch: dict[str, Any], reconcile: dict[str, Any],
                                operator_confirmation: str,
                                target_runtime_evidence: dict[str, Any],
                                probe: Callable[[str], dict[str, Any]] = probe_health) -> dict[str, Any]:
    if not re.fullmatch(r"[A-Za-z0-9._:/-]{1,128}", operator_confirmation):
        raise AcceptanceError("partner operator rollback confirmation reference is required")
    if switch.get("rollback_allowed_until_v2_write_release") is not True:
        raise AcceptanceError("switch artifact does not allow rollback")
    if reconcile.get("v2_writes_released") is not False:
        raise AcceptanceError("V2 writes were released; simple rollback is prohibited")
    if (reconcile.get("status") != "RECONCILED_STAGING_NO_WRITES"
            or reconcile.get("target_writes_paused") is not True
            or reconcile.get("v2_writes_released") is not False
            or reconcile.get("counts", {}).get("unresolved_deletions", 1) != 0):
        raise AcceptanceError("final reconciliation must remain staged and write-paused")
    verify_target_runtime_evidence(target_runtime_evidence)
    _require_fresh_runtime_evidence(target_runtime_evidence)
    result = {
        "schema_version": 1,
        "acceptance_type": "PARTNER_OLD_PRE_RELEASE_ROLLBACK",
        "status": "OLD_HEALTHY_V2_WRITES_NEVER_RELEASED",
        "old_api_base_url": switch["old_api_base_url"],
        "old_health": probe(switch["old_api_base_url"]),
        "partner_operator_confirmation": operator_confirmation,
        "target_runtime_evidence_sha256": target_runtime_evidence["evidence_sha256"],
        "deletion_and_consent_state": "UNCHANGED; no data rollback performed",
        "v2_writes_released": False,
        "simple_rollback_after_v2_write_release": "PROHIBITED",
        "observed_at": datetime.now(timezone.utc).isoformat().replace("+00:00", "Z"),
    }
    result["evidence_sha256"] = hashlib.sha256(
        json.dumps(result, sort_keys=True, separators=(",", ":")).encode()).hexdigest()
    return result


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--mode", choices=("v2-acceptance", "rollback-old"), required=True)
    parser.add_argument("--switch-artifact", required=True, type=Path)
    parser.add_argument("--reconcile-receipt", required=True, type=Path)
    parser.add_argument("--target-runtime-evidence", required=True, type=Path)
    parser.add_argument("--local-acceptance", type=Path)
    parser.add_argument("--operator-confirmation")
    parser.add_argument("--output", required=True, type=Path)
    args = parser.parse_args()
    try:
        switch = json.loads(args.switch_artifact.read_text(encoding="utf-8"))
        receipt = json.loads(args.reconcile_receipt.read_text(encoding="utf-8"))
        runtime = json.loads(args.target_runtime_evidence.read_text(encoding="utf-8"))
        if args.mode == "v2-acceptance":
            if args.local_acceptance is None:
                raise AcceptanceError("B06 local acceptance artifact is required for V2 acceptance")
            local_acceptance = json.loads(args.local_acceptance.read_text(encoding="utf-8"))
            result = verify_v2_acceptance(switch=switch, reconcile=receipt,
                                          target_runtime_evidence=runtime,
                                          local_acceptance=local_acceptance,
                                          probe=probe_health)
        else:
            result = verify_pre_release_rollback(
                switch=switch, reconcile=receipt,
                target_runtime_evidence=runtime,
                operator_confirmation=args.operator_confirmation or "",
                probe=probe_health)
        args.output.write_text(json.dumps(result, indent=2, sort_keys=True) + "\n", encoding="utf-8")
        print(json.dumps({"status": result["status"], "evidence_sha256": result["evidence_sha256"]}, sort_keys=True))
        return 0
    except Exception as exc:
        print(f"PARTNER ACCEPTANCE STOP: {type(exc).__name__}: {exc}", file=sys.stderr)
        return 2


if __name__ == "__main__":
    raise SystemExit(main())
