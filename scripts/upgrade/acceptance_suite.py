"""Run isolated B06 acceptance groups and validate final data-integrity evidence."""
from __future__ import annotations

import argparse
import hashlib
import json
import os
import re
import subprocess
import sys
import tempfile
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Callable

from scripts.upgrade.backup import verify_backup
from scripts.upgrade.delta import DATASETS


ROOT = Path(__file__).resolve().parents[2]
GROUPS: dict[str, tuple[str, ...]] = {
    "ris_mays_integration": (
        # Mays originals, module build, and cross-repository contract/E2E
        # profiles run in the earlier CandidateTests stage. They are checked
        # from its artifact; these are the complementary RIS integration tests.
        "tests/test_real_orders_adapter.py",
        "tests/test_orders_adapter.py",
        "tests/test_orders_reader.py",
        "tests/test_orders_reader_agent_gate.py",
        "tests/test_order_transport_contract.py",
        "tests/test_agent_order_body.py",
        "tests/test_agent_order_order_description.py",
    ),
    "gdpr_consent_erasure": (
        "tests/test_application_privacy_contract.py",
        "tests/test_application_erasure.py",
        "tests/test_privacy_receipt_contract.py",
        "tests/test_privacy_lifecycle_evidence.py",
        "tests/test_privacy_erasure_security.py",
        "tests/test_privacy_erasure_repository.py",
        "tests/test_privacy_erasure_contract.py",
        "tests/test_privacy_receipt_journal.py",
        "tests/test_r08_c0f_s3_erasure.py",
        "tests/test_r08_c1a_profile_only_erasure.py",
        "tests/test_r08_c1b_document_erasure_integration.py",
        "tests/test_public_application_erasure.py",
        "tests/test_cv_storage_consent_route.py",
        "tests/test_cv_storage_consent_gate.py",
        "tests/test_partner_privacy_inspection.py",
    ),
    "security_identity_tenant": (
        "tests/test_partner_security_boundary.py",
        "tests/test_partner_profile_cursor_security.py",
        "tests/test_application_api_security.py",
        "tests/test_health_security.py",
        "tests/test_tenant_resolution_l03.py",
        "tests/test_subject_fence.py",
        "tests/test_g2c6_identity_orders_modes.py",
        "tests/test_secure_documents.py",
    ),
    "upgrade_data_integrity": (
        "tests/test_upgrade_backup.py",
        "tests/test_upgrade_delta.py",
        "tests/test_upgrade_restore.py",
        "tests/test_upgrade_reconcile.py",
        "tests/test_partner_profile_integrity_idempotency.py",
        "tests/test_partner_cv_document_api.py",
    ),
}
REQUIRED_CANDIDATE_PROFILES = (
    "mays-originals", "module-build", "xrepo-contract", "xrepo-e2e",
)
REQUIRED_DATASETS = frozenset((*DATASETS.keys(), "documents"))
COUNT_FIELDS = (
    "new_count", "changed_count", "deleted_count", "deletion_ledger_backed_count",
    "unresolved_deletion_count",
)
HASH_FIELDS = ("new_keys_sha256", "changed_keys_sha256", "deleted_keys_sha256")
AWS_SECRET_ENV_KEYS = {
    "AWS_PROFILE", "AWS_DEFAULT_PROFILE", "AWS_ACCESS_KEY_ID", "AWS_SECRET_ACCESS_KEY",
    "AWS_SESSION_TOKEN", "AWS_SECURITY_TOKEN", "AWS_WEB_IDENTITY_TOKEN_FILE",
    "AWS_ROLE_ARN", "AWS_CONTAINER_CREDENTIALS_FULL_URI",
    "AWS_CONTAINER_CREDENTIALS_RELATIVE_URI", "AWS_ENDPOINT_URL",
    "AWS_ENDPOINT_URL_DYNAMODB", "AWS_ENDPOINT_URL_SQS", "AWS_ENDPOINT_URL_STS",
    "RIS_TEST_DYNAMODB_ENDPOINT", "API_BASE_URL", "MO_E2E_LIVE",
}


class AcceptanceBlocked(ValueError):
    """Required provenance or data-integrity evidence is absent/invalid."""


def sha256_file(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as stream:
        for block in iter(lambda: stream.read(1024 * 1024), b""):
            digest.update(block)
    return digest.hexdigest()


def validate_candidate_evidence(evidence: Any) -> dict[str, Any]:
    if not isinstance(evidence, dict) or evidence.get("status") != "PASS_INTEGRATED_PIN_ONLY_NOT_DEPLOY_AUTHORIZATION":
        raise AcceptanceBlocked("Mays-Orders CandidateTests evidence is missing or not PASS")
    profiles = evidence.get("profiles")
    if not isinstance(profiles, dict):
        raise AcceptanceBlocked("Mays-Orders/XRepo profile evidence is missing")
    states = {name: profiles.get(name, {}).get("status") for name in REQUIRED_CANDIDATE_PROFILES}
    if any(value != "PASS" for value in states.values()):
        raise AcceptanceBlocked(f"required Mays-Orders/XRepo profiles are not all PASS: {states}")
    commit = evidence.get("mays_orders_commit")
    if not isinstance(commit, str) or not re.fullmatch(r"[0-9a-f]{40}", commit):
        raise AcceptanceBlocked("Mays-Orders integrated source commit is absent/invalid")
    return {"status": "PASS", "mays_orders_commit": commit, "profiles": states}


def validate_data_integrity(*, delta_plan: Any, reconcile_receipt: Any,
                            archive: Path, sidecar: Path) -> dict[str, Any]:
    if not isinstance(delta_plan, dict) or not isinstance(reconcile_receipt, dict):
        raise AcceptanceBlocked("delta plan and reconciliation receipt must be JSON objects")
    digest = sha256_file(archive)
    if (delta_plan.get("status") != "DELTA_CLASSIFIED_NO_WRITES"
            or delta_plan.get("current_archive_sha256") != digest
            or delta_plan.get("writes_performed") is not False):
        raise AcceptanceBlocked("final snapshot is not the reviewed, no-write delta archive")
    archive_proof = verify_backup(archive, sidecar)
    summary = delta_plan.get("dataset_summary")
    if not isinstance(summary, dict) or not REQUIRED_DATASETS.issubset(summary):
        raise AcceptanceBlocked("final snapshot omits one or more required partner/CV/document/order datasets")
    totals = delta_plan.get("counts")
    if not isinstance(totals, dict) or totals.get("unresolved_deletions") != 0:
        raise AcceptanceBlocked("final snapshot contains unresolved deletion-ledger decisions")
    if delta_plan.get("missing_prior_deletion_ledger_entries") != 0:
        raise AcceptanceBlocked("final snapshot omits a previously recorded deletion-ledger entry")
    for dataset, row in summary.items():
        if not isinstance(row, dict):
            raise AcceptanceBlocked(f"invalid delta summary for {dataset}")
        for field in COUNT_FIELDS:
            if not isinstance(row.get(field), int) or row[field] < 0:
                raise AcceptanceBlocked(f"invalid {field} in data-integrity summary for {dataset}")
        if row["unresolved_deletion_count"] != 0:
            raise AcceptanceBlocked(f"unresolved deletion found for {dataset}")
        if row["deleted_count"] > row["deletion_ledger_backed_count"]:
            raise AcceptanceBlocked(f"unledgered deletion found for {dataset}")
        if any(not isinstance(row.get(field), str) or not re.fullmatch(r"[0-9a-f]{64}", row[field])
               for field in HASH_FIELDS):
            raise AcceptanceBlocked(f"missing stable-key hashes for {dataset}")
    if (reconcile_receipt.get("status") != "RECONCILED_STAGING_NO_WRITES"
            or reconcile_receipt.get("current_archive_sha256") != digest
            or reconcile_receipt.get("dataset_summary") != summary
            or reconcile_receipt.get("counts") != totals
            or reconcile_receipt.get("identity_mutation") != "NONE"
            or reconcile_receipt.get("target_writes_paused") is not True
            or reconcile_receipt.get("v2_writes_released") is not False):
        raise AcceptanceBlocked("V2 reconcile receipt is not bound to the reviewed complete final snapshot")
    apply_counts = reconcile_receipt.get("apply_counts")
    if (not isinstance(apply_counts, dict)
            or any(not isinstance(value, int) or value < 0 for value in apply_counts.values())):
        raise AcceptanceBlocked("V2 reconciliation write/idempotency counts are missing or invalid")
    readback = reconcile_receipt.get("target_readback")
    expected_readback = reconcile_receipt.get("expected_target_readback")
    if (not isinstance(readback, dict) or readback.get("status") != "VERIFIED"
            or readback.get("consistency") != "DYNAMODB_CONSISTENT_READ_AND_S3_GET_OR_HEAD"
            or not isinstance(expected_readback, dict)
            or any(not isinstance(readback.get(field), int) or readback[field] != expected
                   for field, expected in expected_readback.items())
            or any(not isinstance(readback.get(field), str)
                   or not re.fullmatch(r"[0-9a-f]{64}", readback[field])
                   for field in ("items_sha256", "documents_sha256", "tombstone_absence_sha256"))):
        raise AcceptanceBlocked("consistent target read-back for partner/CV/document/order data or tombstone absences is missing/invalid")
    return {
        "status": "PASS",
        "archive_sha256": digest,
        "archive_files_verified": archive_proof["files_verified"],
        "required_datasets_verified": sorted(REQUIRED_DATASETS),
        "partner_profiles_and_cv_data": summary["partner_profiles"],
        "documents_and_cvs": summary["documents"],
        "completed_orders": summary["completed_results"],
        "all_removals_deletion_ledger_backed": True,
        "reconcile_apply_counts": apply_counts,
        "target_readback": readback,
    }


def _isolated_environment(sandbox: Path) -> dict[str, str]:
    env = dict(os.environ)
    for key in list(env):
        if (key.startswith("AWS_") or key.startswith("MO_ORDERS_")
                or key in AWS_SECRET_ENV_KEYS):
            env.pop(key, None)
    env.pop("PYTHONPATH", None)
    env["AWS_EC2_METADATA_DISABLED"] = "true"
    env["AWS_CONFIG_FILE"] = str(sandbox / "empty-aws-config")
    env["AWS_SHARED_CREDENTIALS_FILE"] = str(sandbox / "empty-aws-credentials")
    return env


def _pytest_counts(output: str) -> dict[str, int]:
    result: dict[str, int] = {}
    for name in ("passed", "failed", "errors", "skipped", "xfailed", "xpassed"):
        match = re.search(rf"(\d+)\s+{name}\b", output)
        if match:
            result[name] = int(match.group(1))
    return result


def _run_group(name: str, tests: tuple[str, ...], sandbox: Path,
               runner: Callable[..., Any]) -> dict[str, Any]:
    missing = [test for test in tests if not (ROOT / test).is_file()]
    if missing:
        return {"status": "BLOCKED", "tests": list(tests), "reason": f"acceptance test files missing: {missing}"}
    command = [sys.executable, "-m", "scripts.unified_test_process", "--pytest",
               "-q", "--tb=short", *tests]
    try:
        completed = runner(command, cwd=ROOT, env=_isolated_environment(sandbox),
                           text=True, capture_output=True, check=False)
    except OSError as exc:
        return {"status": "BLOCKED", "tests": list(tests),
                "reason": f"isolated acceptance runner could not start: {type(exc).__name__}"}
    output = (completed.stdout or "") + "\n" + (completed.stderr or "")
    summary = output[-1200:]
    counts = _pytest_counts(output)
    return {
        "status": "PASS" if completed.returncode == 0 else "FAIL",
        "tests": list(tests),
        "counts": counts,
        "output_sha256": hashlib.sha256(output.encode("utf-8", errors="replace")).hexdigest(),
        "summary": summary,
    }


def run_acceptance(*, candidate_file: Path, delta_file: Path,
                   reconcile_file: Path, archive: Path, sidecar: Path,
                   output: Path, runner: Callable[..., Any] = subprocess.run) -> dict[str, Any]:
    now = datetime.now(timezone.utc).isoformat().replace("+00:00", "Z")
    report: dict[str, Any] = {
        "schema_version": 1,
        "acceptance_type": "O-RIS-UPGRADER-B06",
        "status": "BLOCKED",
        "execution": "LOCAL_TESTS_NETWORK_ISOLATED_LIVE_RUNTIME_NOT_ASSERTED",
        "generated_at": now,
        "groups": {},
    }
    try:
        candidate = json.loads(candidate_file.read_text(encoding="utf-8"))
        delta = json.loads(delta_file.read_text(encoding="utf-8"))
        reconcile = json.loads(reconcile_file.read_text(encoding="utf-8"))
        report["mays_orders_xrepo_integration"] = validate_candidate_evidence(candidate)
        report["data_integrity"] = validate_data_integrity(
            delta_plan=delta, reconcile_receipt=reconcile, archive=archive, sidecar=sidecar)
    except (OSError, ValueError, KeyError, TypeError) as exc:
        report["status"] = "BLOCKED"
        report["blocker"] = f"{type(exc).__name__}: {exc}"
        report["evidence_sha256"] = hashlib.sha256(
            json.dumps(report, sort_keys=True, separators=(",", ":")).encode()).hexdigest()
        output.parent.mkdir(parents=True, exist_ok=True)
        output.write_text(json.dumps(report, indent=2, sort_keys=True) + "\n", encoding="utf-8")
        return report

    with tempfile.TemporaryDirectory(prefix="ris-b06-acceptance-") as temporary:
        sandbox = Path(temporary)
        (sandbox / "empty-aws-config").write_text("", encoding="utf-8")
        (sandbox / "empty-aws-credentials").write_text("", encoding="utf-8")
        for name, tests in GROUPS.items():
            report["groups"][name] = _run_group(name, tests, sandbox, runner)
    states = [item.get("status") for item in report["groups"].values()]
    report["status"] = ("PASS" if all(state == "PASS" for state in states)
                        else "BLOCKED" if "BLOCKED" in states else "FAIL")
    report["evidence_sha256"] = hashlib.sha256(
        json.dumps(report, sort_keys=True, separators=(",", ":")).encode()).hexdigest()
    output.parent.mkdir(parents=True, exist_ok=True)
    output.write_text(json.dumps(report, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    return report


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--candidate-evidence", required=True, type=Path)
    parser.add_argument("--delta-plan", required=True, type=Path)
    parser.add_argument("--reconcile-receipt", required=True, type=Path)
    parser.add_argument("--archive", required=True, type=Path)
    parser.add_argument("--sidecar", required=True, type=Path)
    parser.add_argument("--output", required=True, type=Path)
    args = parser.parse_args()
    report = run_acceptance(candidate_file=args.candidate_evidence,
                            delta_file=args.delta_plan,
                            reconcile_file=args.reconcile_receipt,
                            archive=args.archive, sidecar=args.sidecar,
                            output=args.output)
    print(json.dumps({"status": report["status"], "evidence_sha256": report["evidence_sha256"],
                      "groups": {key: value.get("status") for key, value in report["groups"].items()}},
                     sort_keys=True))
    return 0 if report["status"] == "PASS" else (2 if report["status"] == "BLOCKED" else 1)


if __name__ == "__main__":
    raise SystemExit(main())
