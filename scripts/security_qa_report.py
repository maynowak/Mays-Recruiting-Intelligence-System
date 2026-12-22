"""Normalize supported security scanner outputs without retaining secrets."""

from __future__ import annotations

import argparse
import hashlib
import json
import os
import re
import subprocess
from datetime import date
from pathlib import Path
from typing import Any
from urllib.parse import urlparse


JOB_ENV = {
    "codeql": "CODEQL_RESULT",
    "bandit": "PYTHON_RESULT",
    "pip-audit": "PYTHON_RESULT",
    "gitleaks": "GITLEAKS_RESULT",
    "trivy": "TERRAFORM_RESULT",
}
PROVENANCE_SCHEMA_VERSION = 1
PROVENANCE_FILENAME = "provenance.json"
PRODUCER_JOB_ENV = {
    "codeql": "CODEQL_RESULT",
    "python-security": "PYTHON_RESULT",
    "gitleaks": "GITLEAKS_RESULT",
    "terraform-security": "TERRAFORM_RESULT",
}


def _actual_checkout_identity() -> tuple[str | None, str | None]:
    """Return repository identity and HEAD from this reporter's checkout."""
    root = Path(__file__).resolve().parents[1]
    try:
        commit = subprocess.run(
            ["git", "-C", str(root), "rev-parse", "--verify", "HEAD"],
            check=True, capture_output=True, text=True, timeout=5,
        ).stdout.strip().lower()
        remote = subprocess.run(
            ["git", "-C", str(root), "remote", "get-url", "origin"],
            check=True, capture_output=True, text=True, timeout=5,
        ).stdout.strip()
    except (OSError, subprocess.SubprocessError):
        return None, None
    if not re.fullmatch(r"[0-9a-f]{40,64}", commit):
        return None, None

    if "://" in remote:
        parsed = urlparse(remote)
        host, path = (parsed.hostname or "").lower(), parsed.path
    elif "@" in remote and ":" in remote:
        host, path = remote.rsplit("@", 1)[1].split(":", 1)
        host = host.lower()
    else:
        return None, None
    path = path.strip("/").removesuffix(".git")
    if not host or not path or path.count("/") != 1:
        return None, None
    return f"{host}/{path}".lower(), commit


def _provenance_error(code: str) -> dict[str, Any]:
    return {"valid": False, "status": "BLOCKED", "errors": [code],
            "validation_basis": "none", "independently_authenticated": False}


def _validate_provenance(
        artifacts: Path, candidate: str, trusted_context: Any,
        job_results: dict[str, str]) -> dict[str, Any]:
    """Compare artifact declarations with a separate expected-context input.

    `trusted_context` must be obtained by a trusted caller. This function
    validates equality and file bytes; it does not authenticate that caller.
    """
    errors: set[str] = set()
    if not isinstance(trusted_context, dict):
        return _provenance_error("missing_trusted_provenance_context")

    repository, checkout_sha = _actual_checkout_identity()
    if repository is None or checkout_sha is None:
        errors.add("actual_checkout_identity_unavailable")
    context_kind = trusted_context.get("context_kind")
    if trusted_context.get("schema_version") != PROVENANCE_SCHEMA_VERSION:
        errors.add("provenance_schema_version_invalid")
    expected = {
        "workflow_identity": os.environ.get("GITHUB_WORKFLOW_REF"),
        "workflow_run_id": os.environ.get("GITHUB_RUN_ID"),
        "run_attempt": os.environ.get("GITHUB_RUN_ATTEMPT"),
    }
    if not isinstance(candidate, str) or not re.fullmatch(
            r"[0-9a-f]{40,64}", candidate.lower()):
        errors.add("candidate_sha_invalid")
    if repository is None or trusted_context.get("repository") != repository:
        errors.add("repository_identity_mismatch")
    if (not isinstance(candidate, str)
            or trusted_context.get("candidate_sha") != candidate.lower()
            or candidate.lower() != checkout_sha):
        errors.add("candidate_or_checkout_sha_mismatch")
    if trusted_context.get("checkout_sha") != checkout_sha:
        errors.add("checkout_sha_mismatch")

    workflow_identity = trusted_context.get("workflow_identity")
    workflow_run_id = trusted_context.get("workflow_run_id")
    run_attempt = trusted_context.get("run_attempt")
    if (not isinstance(workflow_identity, str) or not workflow_identity
            or (expected["workflow_identity"] is not None
                and workflow_identity != expected["workflow_identity"])):
        errors.add("workflow_identity_mismatch")
    if (not isinstance(workflow_run_id, str) or not workflow_run_id
            or (expected["workflow_run_id"] is not None
                and workflow_run_id != expected["workflow_run_id"])):
        errors.add("workflow_run_id_mismatch")
    if (type(run_attempt) is not int or run_attempt < 1
            or (expected["run_attempt"] is not None
                and str(run_attempt) != expected["run_attempt"])):
        errors.add("workflow_run_attempt_mismatch")
    if context_kind == "trusted_provider":
        required_runtime = {
            "GITHUB_REPOSITORY": repository,
            "GITHUB_SHA": checkout_sha,
            "GITHUB_WORKFLOW_REF": workflow_identity,
            "GITHUB_RUN_ID": workflow_run_id,
            "GITHUB_RUN_ATTEMPT": str(run_attempt),
        }
        for env_key, expected_value in required_runtime.items():
            if (not os.environ.get(env_key)
                    or os.environ.get(env_key) != expected_value):
                errors.add(f"trusted_runtime_context_mismatch:{env_key}")
    elif context_kind == "synthetic_test" and os.environ.get("GITHUB_ACTIONS") == "true":
        errors.add("synthetic_context_rejected_in_hosted_actions")

    producers = trusted_context.get("producer_jobs")
    if not isinstance(producers, dict) or set(producers) != set(PRODUCER_JOB_ENV):
        errors.add("producer_job_set_invalid")
        producers = {}
    producers = {
        key: value for key, value in producers.items()
        if isinstance(value, dict)
    }
    for producer, env_key in PRODUCER_JOB_ENV.items():
        record = producers.get(producer)
        if (not isinstance(record, dict)
                or not isinstance(record.get("job_id"), str)
                or not record["job_id"]
                or not isinstance(record.get("result"), str)):
            errors.add(f"producer_identity_invalid:{producer}")
            continue
        if record["result"] != job_results.get(env_key, "UNKNOWN"):
            errors.add(f"producer_result_mismatch:{producer}")

    manifest_path = artifacts / PROVENANCE_FILENAME
    try:
        manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError):
        return {
            "valid": False, "status": "BLOCKED",
            "errors": sorted(errors | {"provenance_manifest_missing_or_invalid"}),
            "validation_basis": "caller_supplied_expected_context",
            "independently_authenticated": False,
        }
    if not isinstance(manifest, dict):
        errors.add("provenance_manifest_invalid")
        manifest = {}

    for field in ("schema_version", "repository", "candidate_sha",
                  "checkout_sha", "workflow_identity", "workflow_run_id",
                  "run_attempt", "producer_jobs"):
        if manifest.get(field) != trusted_context.get(field):
            errors.add(f"manifest_context_mismatch:{field}")

    expected_records = trusted_context.get("artifacts")
    declared_records = manifest.get("artifacts")
    if not isinstance(expected_records, list) or not isinstance(declared_records, list):
        errors.add("artifact_records_invalid")
        expected_records = []
        declared_records = []

    def index_records(records: list[Any], label: str) -> dict[str, dict[str, Any]]:
        indexed: dict[str, dict[str, Any]] = {}
        seen_paths: set[str] = set()
        for item in records:
            if not isinstance(item, dict):
                errors.add(f"{label}_record_invalid")
                continue
            artifact_id = item.get("artifact_id")
            path = item.get("path")
            if not isinstance(artifact_id, str) or not artifact_id:
                errors.add(f"{label}_artifact_identity_invalid")
                continue
            if artifact_id in indexed:
                errors.add(f"{label}_duplicate_artifact_identity")
                continue
            if path is not None:
                if (not isinstance(path, str) or Path(path).is_absolute()
                        or "\\" in path or ".." in Path(path).parts
                        or path in seen_paths):
                    errors.add(f"{label}_artifact_path_ambiguous")
                    continue
                seen_paths.add(path)
            indexed[artifact_id] = item
        return indexed

    trusted_by_id = index_records(expected_records, "trusted")
    declared_by_id = index_records(declared_records, "manifest")
    if set(trusted_by_id) != set(declared_by_id):
        errors.add("artifact_identity_set_mismatch")

    actual_files = {
        str(path.relative_to(artifacts)).replace("\\", "/")
        for path in artifacts.rglob("*")
        if path.is_file() and path != manifest_path
    }
    declared_paths = {
        str(item.get("path")).replace("\\", "/")
        for item in declared_records
        if isinstance(item, dict) and isinstance(item.get("path"), str)
    }
    if actual_files != declared_paths:
        errors.add("artifact_file_set_mismatch")

    artifact_integrity: dict[str, dict[str, str]] = {}
    compared_fields = (
        "artifact_id", "artifact_name", "path", "presence", "repository",
        "candidate_sha", "checkout_sha", "workflow_identity",
        "workflow_run_id", "run_attempt", "producer_job", "producer_job_id",
        "scanner", "tool_ref", "digest_scope", "sha256",
    )
    for artifact_id in sorted(set(trusted_by_id) & set(declared_by_id)):
        trusted = trusted_by_id[artifact_id]
        declared = declared_by_id[artifact_id]
        for field in compared_fields:
            if declared.get(field) != trusted.get(field):
                errors.add(f"artifact_metadata_mismatch:{field}")
        for field in ("repository", "candidate_sha", "checkout_sha",
                      "workflow_identity", "workflow_run_id", "run_attempt"):
            expected_value = (
                checkout_sha if field == "checkout_sha" else
                candidate.lower() if field == "candidate_sha"
                and isinstance(candidate, str) else
                trusted_context.get(field)
            )
            if trusted.get(field) != expected_value:
                errors.add(f"artifact_run_binding_mismatch:{field}")
        producer = trusted.get("producer_job")
        if producer not in producers:
            errors.add("artifact_producer_unknown")
        else:
            producer_data = producers[producer]
            if trusted.get("producer_job_id") != producer_data.get("job_id"):
                errors.add("artifact_producer_job_mismatch")
            if not isinstance(trusted.get("tool_ref"), str) or not trusted["tool_ref"]:
                errors.add("artifact_tool_identity_missing")
            path = trusted.get("path")
            if isinstance(path, str):
                name = Path(path).name.lower()
                expected_producer = (
                    "python-security" if any(marker in name for marker in (
                        "bandit", "pip-audit", "scanner-status",
                        "git-mode-audit", "npm-applicability",
                    )) else
                    "terraform-security" if "trivy" in name else
                    "codeql" if "codeql" in name and name.endswith(".sarif") else
                    "gitleaks" if "gitleaks" in name else None
                )
                if expected_producer is None or producer != expected_producer:
                    errors.add("artifact_scanner_producer_mismatch")
                expected_artifact_name = {
                    "python-security": "security-python",
                    "terraform-security": "security-terraform",
                    "codeql": "security-codeql",
                    "gitleaks": "gitleaks-report",
                }.get(producer)
                if trusted.get("artifact_name") != expected_artifact_name:
                    errors.add("artifact_name_producer_mismatch")
                if (not isinstance(trusted.get("scanner"), str)
                        or not trusted["scanner"]
                        or not isinstance(trusted.get("tool_ref"), str)
                        or not trusted["tool_ref"]):
                    errors.add("artifact_scanner_tool_identity_missing")
        path = trusted.get("path")
        if path is None:
            artifact_integrity[artifact_id] = {
                "presence": "NOT_EMITTED", "digest": "NOT_APPLICABLE",
            }
            if (trusted.get("presence") != "not_emitted"
                    or trusted.get("digest_scope") != "not_applicable"
                    or trusted.get("sha256") is not None):
                errors.add("no_report_sentinel_invalid")
            continue
        artifact_path = artifacts / path
        if (artifact_path.is_symlink()
                or not artifact_path.resolve().is_relative_to(artifacts.resolve())
                or not artifact_path.is_file()):
            artifact_integrity[artifact_id] = {
                "presence": "MISSING_OR_UNSAFE", "digest": "NOT_VERIFIED",
            }
            errors.add("mandatory_artifact_missing")
            continue
        if trusted.get("presence") != "present":
            errors.add("artifact_presence_invalid")
        if trusted.get("digest_scope") != "report_file_bytes":
            errors.add("artifact_digest_scope_invalid")
        expected_digest = trusted.get("sha256")
        if (not isinstance(expected_digest, str)
                or not re.fullmatch(r"[0-9a-f]{64}", expected_digest)):
            errors.add("artifact_digest_invalid")
            continue
        try:
            actual_digest = hashlib.sha256(artifact_path.read_bytes()).hexdigest()
        except OSError:
            errors.add("artifact_unreadable")
            continue
        if actual_digest != expected_digest:
            artifact_integrity[artifact_id] = {
                "presence": "PRESENT", "digest": "MISMATCH",
            }
            errors.add("artifact_digest_mismatch")
        else:
            artifact_integrity[artifact_id] = {
                "presence": "PRESENT", "digest": "MATCH",
            }

    # A Gitleaks file, if present, must be producer-bound; otherwise only the
    # explicit no-report record can authorize the R03 clean/no-SARIF exception.
    gitleaks_files = [
        item for item in trusted_by_id.values()
        if isinstance(item.get("path"), str)
        and "gitleaks" in Path(item["path"]).name.lower()
    ]
    gitleaks_sentinels = [
        item for item in trusted_by_id.values()
        if item.get("path") is None and item.get("scanner") == "gitleaks"
    ]
    if bool(gitleaks_files) == bool(gitleaks_sentinels):
        errors.add("gitleaks_report_presence_ambiguous")
    if gitleaks_sentinels:
        sentinel = gitleaks_sentinels[0]
        if (sentinel.get("artifact_name") != "gitleaks-no-report"
                or sentinel.get("producer_job") != "gitleaks"
                or sentinel.get("producer_job_id")
                != producers.get("gitleaks", {}).get("job_id")):
            errors.add("gitleaks_no_report_producer_mismatch")
        gitleaks_result = job_results.get("GITLEAKS_RESULT", "UNKNOWN")
        producer = producers.get("gitleaks", {})
        if producer.get("result") != gitleaks_result:
            errors.add("gitleaks_producer_result_mismatch")

    if context_kind not in {"synthetic_test", "trusted_provider"}:
        errors.add("trusted_context_kind_invalid")
    return {
        "valid": not errors,
        "status": ("VALIDATED_SYNTHETIC_CONTEXT" if not errors
                   and context_kind == "synthetic_test"
                   else "VALIDATED_AGAINST_CALLER_CONTEXT" if not errors
                   else "BLOCKED"),
        "errors": sorted(errors),
        "artifact_integrity": artifact_integrity,
        "validation_basis": ("synthetic_test_context" if context_kind == "synthetic_test"
                             else "caller_supplied_expected_context"),
        "independently_authenticated": False,
        "repository": repository,
        "candidate_sha": candidate.lower() if isinstance(candidate, str) else None,
        "checkout_sha": checkout_sha,
        "workflow_run_id": workflow_run_id if isinstance(workflow_run_id, str) else None,
        "run_attempt": run_attempt if type(run_attempt) is int else None,
    }


def _load(path: Path) -> Any:
    try:
        return json.loads(path.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError):
        return None


def _finding(tool: str, severity: str, rule: str, path: str,
             line: Any, cause: str, fingerprint: str = "",
             original_severity: str | None = None,
             security_severity: str | None = None) -> dict[str, Any]:
    return {
        "tool": tool,
        "severity": (severity or "UNKNOWN").upper(),
        "original_severity": original_severity or severity or "UNKNOWN",
        "security_severity": security_severity,
        "rule": rule or "unspecified",
        "path": path or "",
        "line": line,
        "root_cause": (cause or "No scanner explanation supplied.")[:500],
        "_scanner_fingerprint": fingerprint,
    }


def _stable_ids(findings: list[dict[str, Any]]) -> None:
    """Assign location-line-independent IDs; retain multiplicity for duplicates."""
    groups: dict[str, list[dict[str, Any]]] = {}
    for finding in findings:
        fingerprint = finding.pop("_scanner_fingerprint", "")
        identity = "\0".join((
            finding["tool"].casefold(), finding["rule"],
            finding["path"].replace("\\", "/").casefold(),
            fingerprint or finding["root_cause"].casefold().strip(),
        ))
        digest = hashlib.sha256(identity.encode("utf-8")).hexdigest()[:20]
        groups.setdefault(digest, []).append(finding)
    for digest, rows in groups.items():
        # Identical findings have no distinguishing scanner identity. A stable
        # ordinal preserves their count without depending on source line numbers.
        for occurrence, finding in enumerate(rows, start=1):
            finding["finding_id"] = f"{digest}-{occurrence}"


def compare_baseline(findings: list[dict[str, Any]], baseline: Any) -> dict[str, Any]:
    """Compare current normalized findings with the reviewed baseline."""
    if not isinstance(baseline, dict) or baseline.get("schema_version") != 1:
        raise ValueError("unsupported or invalid security baseline schema")
    entries = baseline.get("findings")
    if not isinstance(entries, list):
        raise ValueError("security baseline findings must be a list")
    known: dict[str, dict[str, Any]] = {}
    accepted_risk_missing_expiry: list[str] = []
    allowed = {"FIXED", "FALSE_POSITIVE", "EXPECTED_TEST_BEHAVIOR",
               "ACCEPTED_RISK", "BACKLOG", "OPEN"}
    for entry in entries:
        if not isinstance(entry, dict) or not entry.get("finding_id"):
            raise ValueError("baseline entry missing finding_id")
        if entry.get("disposition", "OPEN") not in allowed:
            raise ValueError("baseline entry has invalid disposition")
        disposition = entry.get("disposition", "OPEN")
        evidence = entry.get("decision_evidence", [])
        if disposition in {"FIXED", "FALSE_POSITIVE", "EXPECTED_TEST_BEHAVIOR"} \
                and (not isinstance(evidence, list) or not evidence):
            raise ValueError("reviewed baseline decision requires evidence")
        if disposition == "ACCEPTED_RISK":
            required = ("owner", "approval_reference", "decision_date")
            if any(not entry.get(field) for field in required) \
                    or not isinstance(evidence, list) or not evidence:
                raise ValueError("accepted risk requires owner, evidence, approval and expiry")
            try:
                date.fromisoformat(entry["decision_date"])
                if entry.get("expires_at"):
                    date.fromisoformat(entry["expires_at"])
            except (TypeError, ValueError):
                raise ValueError("accepted-risk dates must use ISO YYYY-MM-DD") from None
            if not entry.get("expires_at"):
                accepted_risk_missing_expiry.append(entry["finding_id"])
        if entry["finding_id"] in known:
            raise ValueError("duplicate finding_id in baseline")
        known[entry["finding_id"]] = entry
    current: dict[str, dict[str, Any]] = {}
    for row in findings:
        finding_id = row.get("finding_id")
        if not isinstance(finding_id, str) or not finding_id:
            raise ValueError("current finding missing a valid finding_id")
        if finding_id in current:
            raise ValueError("duplicate finding_id in current scan")
        current[finding_id] = row
    current_ids = set(current)
    severity_rank = {"UNKNOWN": -1, "LOW": 0, "WARNING": 0,
                     "MEDIUM": 1, "HIGH": 2, "CRITICAL": 3}
    common = current_ids & known.keys()
    changed = sorted(finding_id for finding_id in common
                     if current[finding_id].get("severity")
                     != known[finding_id].get("severity"))
    worsened = sorted(finding_id for finding_id in common
                      if severity_rank.get(current[finding_id].get("severity", "UNKNOWN"), -1)
                      > severity_rank.get(known[finding_id].get("severity", "UNKNOWN"), -1))
    expired = sorted(finding_id for finding_id in common
                     if known[finding_id].get("disposition") == "ACCEPTED_RISK"
                     and known[finding_id].get("expires_at")
                     and known[finding_id]["expires_at"] < date.today().isoformat())
    reopened = sorted(finding_id for finding_id in common
                      if known[finding_id].get("disposition") == "FIXED")
    return {
        "status": "COMPARISON_ONLY_NOT_GATE_ENFORCED",
        "new": sorted(current_ids - known.keys()),
        "changed": changed,
        "severity_worsened": worsened,
        "expired_decisions": expired,
        "accepted_risk_missing_expiry": sorted(
            finding_id for finding_id in accepted_risk_missing_expiry
            if finding_id in current),
        "reopened_fixed": reopened,
        "present": sorted(current_ids & known.keys()),
        "no_longer_present": sorted(known.keys() - current_ids),
        "open_or_unreviewed": sorted(
            finding_id for finding_id in current_ids
            if finding_id not in known
            or known[finding_id].get("disposition", "OPEN") == "OPEN"
            or known[finding_id].get("disposition", "OPEN") == "BACKLOG"
            or finding_id in expired or finding_id in worsened
            or finding_id in accepted_risk_missing_expiry
            or finding_id in changed or finding_id in reopened),
        "decisions": {finding_id: known[finding_id].get("disposition", "OPEN")
                      for finding_id in sorted(current_ids & known.keys())},
    }


def evaluate_gate(findings: list[dict[str, Any]], baseline: Any,
                  comparison: dict[str, Any], reports_complete: bool,
                  scanner_failures: list[str] | None = None,
                  approval_manifest: Any = None,
                  provenance_errors: list[str] | None = None) -> dict[str, Any]:
    """Fail closed on evidence gaps and policy blockers; never suppress findings."""
    blockers: list[str] = []
    if not reports_complete:
        blockers.append("mandatory_scanner_evidence_incomplete")
    if provenance_errors:
        blockers.append("mandatory_provenance_invalid")
    if scanner_failures:
        blockers.append("scanner_execution_failed")
    reviewed_ids = sorted(
        entry["finding_id"] for entry in baseline["findings"]
        if entry.get("disposition") in {"EXPECTED_TEST_BEHAVIOR", "FALSE_POSITIVE"}
        and entry.get("reviewer_approval_scope") != "SEPARATE_DECISION"
    )
    approval = baseline.get("reviewer_approval")
    expected_hash = hashlib.sha256("\n".join(reviewed_ids).encode()).hexdigest()
    if reviewed_ids and not (
        isinstance(approval, dict)
        and approval.get("status") == "APPROVED"
        and approval.get("reviewer") == "maynowak"
        and approval.get("approval_reference") == "RIS-SECURITY-GATE-ACTIVATION-03"
        and approval.get("baseline_version") == baseline.get("baseline_version")
        and isinstance(approval.get("approval_commit"), str)
        and len(approval["approval_commit"]) == 40
        and all(char in "0123456789abcdef" for char in approval["approval_commit"])
        and isinstance(approval.get("decision_date"), str)
        and approval.get("finding_count") == len(reviewed_ids)
        and approval.get("finding_ids_sha256") == expected_hash
    ):
        blockers.append("classified_findings_missing_valid_batch_reviewer_approval")
    elif reviewed_ids:
        try:
            date.fromisoformat(approval["decision_date"])
        except (TypeError, ValueError):
            blockers.append("classified_findings_missing_valid_batch_reviewer_approval")

    expected_reference = "RIS-PR25-B101-612-APPROVAL-2026-12-17"
    expected_hash = (
        "662b49e61845b6e75cd69b8d24f7d9eee1315a20dc8a3c8f51cf86b2a0bc8102"
    )
    packet = approval_manifest
    request = packet.get("owner_approval_request") if isinstance(packet, dict) else None
    if not isinstance(request, dict):
        request = {}
    packet_ids = request.get("finding_ids") if isinstance(request, dict) else None
    separate_ids = (
        set(packet_ids) if isinstance(packet_ids, list)
        and all(isinstance(item, str) and item for item in packet_ids) else set()
    )
    declared_separate_ids = {
        entry["finding_id"] for entry in baseline["findings"]
        if entry.get("decision_approval_reference") == expected_reference
        or entry["finding_id"] in separate_ids
    }
    if declared_separate_ids:
        packet_findings = packet.get("findings", []) if isinstance(packet, dict) else []
        approved_packet_rows = {
            row.get("finding_id"): row for row in packet_findings
            if isinstance(row, dict)
            and isinstance(row.get("owner_decision"), dict)
            and row["owner_decision"].get("status") == "APPROVED"
        } if isinstance(packet_findings, list) else {}
        assessment = packet.get("assessment", {}) if isinstance(packet, dict) else {}
        subset = (assessment.get("proposed_approval_set", {})
                  if isinstance(assessment, dict) else {})
        if not isinstance(subset, dict):
            subset = {}
        packet_scope = packet.get("scope", {}) if isinstance(packet, dict) else {}
        if not isinstance(packet_scope, dict):
            packet_scope = {}
        valid_packet = (
            isinstance(packet_ids, list)
            and all(isinstance(item, str) and item for item in packet_ids)
            and len(packet_ids) == len(set(packet_ids)) == 612
            and set(packet_ids) == set(approved_packet_rows)
            and declared_separate_ids == set(packet_ids)
            and request.get("status") == "APPROVED_EXACT_SCOPE"
            and request.get("disposition") == "EXPECTED_TEST_BEHAVIOR"
            and request.get("decision_scope_count") == 612
            and request.get("approval_reference") == expected_reference
            and request.get("canonical_sorted_id_sha256") == expected_hash
            and hashlib.sha256(
                ("\n".join(sorted(packet_ids)) + "\n").encode("utf-8")
            ).hexdigest() == expected_hash
            and subset.get("count") == 612
            and subset.get("status") == "APPROVED_EXACT_SCOPE"
            and subset.get("disposition") == "EXPECTED_TEST_BEHAVIOR"
            and subset.get("approval_reference") == expected_reference
            and subset.get("canonical_sorted_id_sha256") == expected_hash
            and packet_scope.get("count") == 615
            and packet_scope.get("canonical_sorted_id_sha256")
            == "7bd2dbf4879e3292dd8e4479d1adc955c96e06fc0592754a0a12c433a5a9f556"
        )
        baseline_rows = {
            entry["finding_id"]: entry for entry in baseline["findings"]
            if entry.get("finding_id") in separate_ids
        }
        source_rows = {
            row.get("finding_id"): row for row in packet_findings
            if isinstance(row, dict) and row.get("finding_id") in separate_ids
        } if isinstance(packet_findings, list) else {}
        valid_entries = (
            len(baseline_rows) == len(source_rows) == 612
            and all(
                (source := source_rows[finding_id]).get("disposition")
                == "EXPECTED_TEST_BEHAVIOR"
                and source.get("source_under_tests") is True
                and source.get("assert_at_reported_line") is True
                and isinstance(source.get("enclosing_pytest_test"), str)
                and bool(source["enclosing_pytest_test"])
                and (decision := source.get("owner_decision", {})).get("status")
                == "APPROVED"
                and decision.get("disposition") == "EXPECTED_TEST_BEHAVIOR"
                and decision.get("approval_reference") == expected_reference
                and decision.get("approved_subset_sha256") == expected_hash
                and baseline_rows[finding_id].get("disposition")
                == "EXPECTED_TEST_BEHAVIOR"
                and baseline_rows[finding_id].get("reviewer_approval_scope")
                == "SEPARATE_DECISION"
                and baseline_rows[finding_id].get("decision_approval_reference")
                == expected_reference
                and baseline_rows[finding_id].get("approved_subset_sha256")
                == expected_hash
                and baseline_rows[finding_id].get("tool") == source.get("tool")
                and baseline_rows[finding_id].get("rule") == source.get("rule")
                and baseline_rows[finding_id].get("path") == source.get("path")
                and baseline_rows[finding_id].get("severity") == source.get("severity")
                and isinstance(baseline_rows[finding_id].get("decision_evidence"), list)
                and any(
                    "reported-line assert and enclosing pytest-test evidence" in item
                    for item in baseline_rows[finding_id]["decision_evidence"]
                    if isinstance(item, str)
                )
                and any(
                    expected_reference in item and expected_hash in item
                    for item in baseline_rows[finding_id]["decision_evidence"]
                    if isinstance(item, str)
                )
                for finding_id in separate_ids
            )
        )
        if not (valid_packet and valid_entries):
            blockers.append("separate_decision_approval_invalid")

    for key in ("new", "changed", "severity_worsened", "expired_decisions",
                "accepted_risk_missing_expiry",
                "reopened_fixed"):
        if comparison.get(key):
            blockers.append(key)
    by_id = {row["finding_id"]: row for row in findings}
    if any(row.get("severity", "UNKNOWN").upper() == "UNKNOWN" for row in findings):
        blockers.append("unknown_severity")
    if comparison.get("open_or_unreviewed"):
        blockers.append("unapproved_findings")
    if any(by_id[finding_id].get("severity", "UNKNOWN").upper()
           in {"HIGH", "CRITICAL"}
           for finding_id in comparison.get("open_or_unreviewed", [])
           if finding_id in by_id):
        blockers.append("unresolved_high_or_critical_findings")
    return {"status": "PASS" if not blockers else "FAIL",
            "blockers": sorted(set(blockers))}


def collect(root: Path) -> tuple[list[dict[str, Any]], dict[str, str]]:
    findings: list[dict[str, Any]] = []
    statuses = {name: "BLOCKED_MISSING_REPORT" for name in JOB_ENV}
    evidence_issues: dict[str, str] = {}

    def mark_issue(scanner: str, issue: str) -> None:
        # A malformed or incomplete duplicate must not be hidden by another
        # matching report discovered later in the artifact directory.
        prior = evidence_issues.get(scanner)
        if prior != "REPORT_INVALID":
            evidence_issues[scanner] = issue

    for path in root.rglob("*.json"):
        name = path.name.lower()
        scanner = next(
            (item for item in ("bandit", "pip-audit", "trivy", "gitleaks")
             if item in name),
            None,
        )
        data = _load(path)
        if data is None:
            if scanner:
                mark_issue(scanner, "REPORT_INVALID")
            continue
        if scanner == "bandit":
            if not isinstance(data, dict):
                mark_issue(scanner, "REPORT_INCOMPLETE")
                continue
            results = data.get("results")
            errors = data.get("errors")
            metrics = data.get("metrics")
            if (not isinstance(results, list) or not isinstance(errors, list)
                    or errors or not isinstance(metrics, dict)):
                mark_issue(scanner, "REPORT_INCOMPLETE")
                continue
            if any(not isinstance(row, dict) for row in results):
                mark_issue(scanner, "REPORT_INCOMPLETE")
                continue
            statuses[scanner] = "REPORT_FOUND"
            for row in results if isinstance(results, list) else []:
                loc = row.get("issue_text", "")
                findings.append(_finding(
                    "Bandit", row.get("issue_severity", ""),
                    row.get("test_id", ""), row.get("filename", ""),
                    row.get("line_number"), loc))
        elif scanner == "pip-audit":
            if not isinstance(data, dict):
                mark_issue(scanner, "REPORT_INCOMPLETE")
                continue
            dependencies = data.get("dependencies")
            if not isinstance(dependencies, list):
                mark_issue(scanner, "REPORT_INCOMPLETE")
                continue
            if any(
                not isinstance(dep, dict)
                or not isinstance(dep.get("vulns", []), list)
                or any(not isinstance(vuln, dict)
                       for vuln in dep.get("vulns", []))
                for dep in dependencies
            ):
                mark_issue(scanner, "REPORT_INCOMPLETE")
                continue
            statuses[scanner] = "REPORT_FOUND"
            for dep in dependencies if isinstance(dependencies, list) else []:
                for vuln in dep.get("vulns", []):
                    findings.append(_finding(
                        "pip-audit", "UNKNOWN",
                        vuln.get("id", ""), dep.get("name", ""), None,
                        vuln.get("description", "")))
        elif scanner == "trivy":
            if not isinstance(data, dict):
                mark_issue(scanner, "REPORT_INCOMPLETE")
                continue
            results = data.get("Results")
            if data.get("SchemaVersion") != 2 or not isinstance(results, list):
                mark_issue(scanner, "REPORT_INCOMPLETE")
                continue
            if any(
                not isinstance(result, dict)
                or not isinstance(result.get("Misconfigurations") or [], list)
                or any(not isinstance(item, dict)
                       for item in (result.get("Misconfigurations") or []))
                for result in results
            ):
                mark_issue(scanner, "REPORT_INCOMPLETE")
                continue
            statuses[scanner] = "REPORT_FOUND"
            for result in results if isinstance(results, list) else []:
                for misconfig in result.get("Misconfigurations") or []:
                    findings.append(_finding(
                        "Trivy", misconfig.get("Severity", ""),
                        misconfig.get("ID", ""),
                        result.get("Target", "") or misconfig.get("CauseMetadata", {}).get("Resource", ""),
                        misconfig.get("CauseMetadata", {}).get("StartLine"),
                        misconfig.get("Message", "") or misconfig.get("Description", "")))
        elif scanner == "gitleaks":
            if not isinstance(data, list):
                mark_issue(scanner, "REPORT_INCOMPLETE")
                continue
            if any(not isinstance(row, dict) for row in data):
                mark_issue(scanner, "REPORT_INCOMPLETE")
                continue
            statuses[scanner] = "REPORT_FOUND"
            for row in data:
                # Deliberately do not copy Secret/Match fields into the report.
                findings.append(_finding(
                    "Gitleaks", "HIGH", row.get("RuleID", ""),
                    row.get("File", ""), row.get("StartLine"),
                    "Potential secret detected; matched value redacted."))

    for path in root.rglob("*.sarif"):
        name = path.name.lower()
        scanner = next(
            (item for item in ("codeql", "gitleaks") if item in name), None
        )
        data = _load(path)
        if data is None:
            if scanner:
                mark_issue(scanner, "REPORT_INVALID")
            continue
        if not isinstance(data, dict) or not isinstance(data.get("runs"), list):
            if scanner:
                mark_issue(scanner, "REPORT_INCOMPLETE")
            continue
        for run in data.get("runs", []):
            if not isinstance(run, dict):
                mark_issue(scanner, "REPORT_INCOMPLETE") if scanner else None
                continue
            sarif_tool = run.get("tool", {})
            driver_data = (sarif_tool.get("driver", {})
                           if isinstance(sarif_tool, dict) else {})
            if not isinstance(driver_data, dict):
                if scanner:
                    mark_issue(scanner, "REPORT_INCOMPLETE")
                continue
            driver = (driver_data.get("name", "") or path.stem).lower()
            if "codeql" in driver or "codeql" in path.name.lower():
                tool = "CodeQL"
            elif "gitleaks" in driver or "gitleaks" in path.name.lower():
                tool = "Gitleaks"
            else:
                continue
            report_scanner = "codeql" if tool == "CodeQL" else "gitleaks"
            rules_data = driver_data.get("rules", [])
            results_data = run.get("results", [])
            if (not isinstance(rules_data, list)
                    or any(not isinstance(rule, dict) for rule in rules_data)
                    or not isinstance(results_data, list)
                    or any(not isinstance(row, dict) for row in results_data)):
                mark_issue(report_scanner,
                           "REPORT_INCOMPLETE")
                continue
            statuses[report_scanner] = "REPORT_FOUND"
            rules = {rule.get("id"): rule for rule in rules_data}
            for row in results_data:
                rule = rules.get(row.get("ruleId"), {})
                loc = ((row.get("locations") or [{}])[0]
                       .get("physicalLocation", {}))
                artifact = (loc.get("artifactLocation", {}).get("uri", ""))
                region = loc.get("region", {})
                message = row.get("message", {}).get("text", "")
                properties = rule.get("properties", {})
                severity_value = properties.get("security-severity")
                if tool == "Gitleaks":
                    severity = "HIGH"
                elif severity_value is not None:
                    try:
                        score = float(severity_value)
                        severity = ("CRITICAL" if score >= 9 else
                                    "HIGH" if score >= 7 else
                                    "MEDIUM" if score >= 4 else "LOW")
                    except (TypeError, ValueError):
                        severity = "UNKNOWN"
                else:
                    level = str(row.get("level", "warning")).lower()
                    severity = {
                        "error": "HIGH",
                        "warning": "WARNING",
                        "note": "LOW",
                        "none": "LOW",
                    }.get(level, "UNKNOWN")
                findings.append(_finding(
                    tool, severity, row.get("ruleId", ""),
                    artifact, region.get("startLine"),
                    ("Potential secret detected; value redacted."
                      if tool == "Gitleaks" else
                      message or rule.get("shortDescription", {}).get("text", "")),
                      fingerprint=(
                          "" if tool == "Gitleaks" else
                          json.dumps(row.get("partialFingerprints", {}), sort_keys=True)),
                    original_severity=(
                        f"security-severity={severity_value};level={row.get('level', 'unknown')}"
                        if tool == "CodeQL" and severity_value is not None
                        else row.get("level", severity) if tool == "CodeQL"
                        else severity
                    ),
                    security_severity=(
                        str(severity_value)
                        if tool == "CodeQL" and severity_value is not None else None
                    )))

    for scanner, issue in evidence_issues.items():
        statuses[scanner] = issue
    _stable_ids(findings)
    return findings, statuses


def _python_scanner_outcome(scanner: str, exit_code: Any,
                            report_status: str,
                            findings: list[dict[str, Any]]) -> str:
    """Distinguish documented finding exits from scanner execution errors."""
    if report_status == "BLOCKED_MISSING_REPORT":
        return "MISSING_REPORT"
    if report_status != "REPORT_FOUND":
        return "EVIDENCE_ERROR"
    if type(exit_code) is not int:
        return "EXECUTION_STATUS_MISSING"
    scanner_findings = any(
        str(row.get("tool", "")).lower() == scanner.lower()
        for row in findings
    )
    if exit_code == 0:
        return "SUCCESS_WITH_FINDINGS" if scanner_findings else "CLEAN"
    # Bandit and pip-audit use exit 1 to signal findings; a valid report must
    # contain those findings. Other nonzero codes or contradictory outputs are
    # execution errors, not finding verdicts.
    if exit_code == 1 and scanner_findings:
        return "FINDINGS"
    return f"EXECUTION_ERROR_EXIT_{exit_code}"


def write_report(artifacts: Path, output: Path, candidate: str,
                 baseline_path: Path | None = None,
                 approval_path: Path | None = None,
                 trusted_context: Any = None) -> dict[str, Any]:
    findings, report_status = collect(artifacts)
    job_results = {
        env_key: os.environ.get(env_key, "UNKNOWN")
        for env_key in set(JOB_ENV.values())
    }
    provenance_validation = _validate_provenance(
        artifacts, candidate, trusted_context, job_results)
    statuses = {
        scanner: job_results[env_key]
        for scanner, env_key in JOB_ENV.items()
    }
    scanner_status_path = next(iter(artifacts.rglob("scanner-status.json")), None)
    scanner_status = _load(scanner_status_path) if scanner_status_path else None
    scanner_status_valid = (
        isinstance(scanner_status, dict)
        and type(scanner_status.get("bandit_exit")) is int
        and type(scanner_status.get("pip_audit_exit")) is int
    )
    scanner_exit_codes = {
        "bandit": scanner_status.get("bandit_exit"),
        "pip-audit": scanner_status.get("pip_audit_exit"),
    } if scanner_status_valid else {}
    findings.sort(key=lambda item: (item["severity"], item["tool"],
                                    item["path"], str(item["line"]), item["rule"]))
    mode_report = next(iter(artifacts.rglob("git-mode-audit.json")), None)
    mode_data = _load(mode_report) if mode_report else None
    mode_complete = isinstance(mode_data, dict) and mode_data.get("passed") is True
    python_outcomes = {
        scanner: _python_scanner_outcome(
            scanner, scanner_exit_codes.get(scanner), report_status[scanner],
            findings,
        )
        for scanner in ("bandit", "pip-audit")
    }
    scanner_artifacts_complete = all(
        report_status[name] == "REPORT_FOUND"
        or (name == "gitleaks" and statuses[name] == "success"
            and report_status[name] == "BLOCKED_MISSING_REPORT")
        for name in report_status
    )
    # Artifact completeness is independent of scanner verdicts, but requires
    # the explicit exit-status artifact used to distinguish findings from aborts.
    existing_completeness = (
        mode_complete and scanner_artifacts_complete and scanner_status_valid
    )
    # This workflow's Gitleaks job is the scanner action itself; successful
    # completion is its authoritative clean signal and intentionally emits no
    # SARIF/artifact. A failed job without a report remains missing evidence.
    if report_status["gitleaks"] != "REPORT_FOUND" and statuses["gitleaks"] == "success":
        statuses["gitleaks"] += ":CLEAN_NO_SARIF_EMITTED"
    scanner_outcomes: dict[str, str] = {}
    for scanner, state in report_status.items():
        if scanner in python_outcomes:
            outcome = python_outcomes[scanner]
            if (job_results["PYTHON_RESULT"] != "success"
                    and outcome in {"CLEAN", "SUCCESS_WITH_FINDINGS", "FINDINGS"}):
                outcome = "EXECUTION_ERROR_JOB_FAILED"
            scanner_outcomes[scanner] = outcome
            result = (
                "findings" if outcome == "FINDINGS"
                else "evidence_error" if outcome == "EVIDENCE_ERROR"
                else "failure" if outcome == "MISSING_REPORT"
                else "success" if outcome in {"CLEAN", "SUCCESS_WITH_FINDINGS"}
                else "failure"
            )
            report_state = (
                "REPORT_MISSING" if state == "BLOCKED_MISSING_REPORT" else state
            )
            statuses[scanner] = f"{result}:{report_state}"
            continue
        if state == "REPORT_FOUND":
            result = job_results[JOB_ENV[scanner]]
            if result == "success":
                scanner_outcomes[scanner] = (
                    "SUCCESS_WITH_FINDINGS"
                    if any(row.get("tool", "").lower() == scanner for row in findings)
                    else "CLEAN"
                )
            else:
                scanner_outcomes[scanner] = "EXECUTION_ERROR"
            statuses[scanner] = f"{result}:REPORT_FOUND"
        elif state in {"REPORT_INCOMPLETE", "REPORT_INVALID"}:
            scanner_outcomes[scanner] = "EVIDENCE_ERROR"
            statuses[scanner] = f"{state}"
        elif scanner != "gitleaks" or not statuses[scanner].endswith(
                ":CLEAN_NO_SARIF_EMITTED"):
            scanner_outcomes[scanner] = (
                "EXECUTION_ERROR"
                if job_results[JOB_ENV[scanner]] != "success"
                else "MISSING_REPORT"
            )
            statuses[scanner] += ":REPORT_MISSING"
        else:
            scanner_outcomes[scanner] = "CLEAN_NO_REPORT"
    npm_data = _load(next(iter(artifacts.rglob("npm-applicability.json")), Path("")))
    npm_status = "BLOCKED_MISSING_REPORT"
    if isinstance(npm_data, dict):
        manifests = npm_data.get("manifests")
        if isinstance(manifests, list):
            npm_status = "SCANNED" if manifests else "NOT_APPLICABLE"
    existing_completeness = (
        existing_completeness and npm_status != "BLOCKED_MISSING_REPORT"
    )
    reports_complete = existing_completeness and provenance_validation["valid"]
    job_names = {
        "CODEQL_RESULT": "codeql",
        "PYTHON_RESULT": "python-security",
        "GITLEAKS_RESULT": "gitleaks",
        "TERRAFORM_RESULT": "trivy",
    }
    scanner_failures = sorted(
        job_names[env_key]
        for env_key, result in job_results.items()
        if result != "success"
    )
    scanner_failures.extend(
        f"{scanner.lower()}-{outcome.lower().replace('_', '-')}"
        for scanner, outcome in python_outcomes.items()
        if outcome.startswith("EXECUTION_ERROR")
    )
    scanner_failures = sorted(set(scanner_failures))
    summary = {
        "candidate_sha": candidate or "UNKNOWN",
        "scan_coverage": statuses,
        "scanner_outcomes": scanner_outcomes,
        "scanner_exit_codes": scanner_exit_codes,
        "scanner_failures": scanner_failures,
        "scanner_status_evidence": (
            "REPORT_FOUND" if scanner_status_valid
            else "REPORT_INVALID" if scanner_status_path else "REPORT_MISSING"
        ),
        "finding_count": len(findings),
        "reports_complete": reports_complete,
        "existing_reports_complete": existing_completeness,
        "provenance_validation": provenance_validation,
        "git_index_mode_audit": mode_data or {"status": "BLOCKED_MISSING_REPORT"},
        "findings": findings,
        "npm_applicability": npm_status,
        "npm_manifests": npm_data.get("manifests", []) if isinstance(npm_data, dict) else [],
    }
    if baseline_path is not None:
        baseline = _load(baseline_path)
        manifest_path = approval_path or (
            Path(__file__).resolve().parents[1] / "docs/security/proposals/"
            "RIS-PR25-B101-EXPECTED-TEST-BEHAVIOR-50063119328.json"
        )
        approval_manifest = _load(manifest_path)
        try:
            summary["baseline_comparison"] = compare_baseline(findings, baseline)
            summary["gate"] = evaluate_gate(
                findings, baseline, summary["baseline_comparison"], reports_complete,
                scanner_failures=scanner_failures,
                provenance_errors=provenance_validation["errors"],
                approval_manifest=approval_manifest)
        except (TypeError, ValueError, KeyError):
            summary["baseline_comparison"] = {
                "status": "INVALID_BASELINE_FAIL_CLOSED",
                "new": [], "changed": [], "severity_worsened": [],
                "expired_decisions": [], "accepted_risk_missing_expiry": [],
                "reopened_fixed": [], "present": [], "no_longer_present": [],
                "open_or_unreviewed": sorted(
                    row.get("finding_id", "") for row in findings
                ),
                "decisions": {},
            }
            blockers = ["invalid_security_baseline"]
            if not reports_complete:
                blockers.append("mandatory_scanner_evidence_incomplete")
            if not provenance_validation["valid"]:
                blockers.append("mandatory_provenance_invalid")
            if scanner_failures:
                blockers.append("scanner_execution_failed")
            summary["gate"] = {
                "status": "FAIL", "blockers": sorted(set(blockers)),
            }
    output.mkdir(parents=True, exist_ok=True)
    (output / "summary.json").write_text(
        json.dumps(summary, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    lines = ["# RIS consolidated security scan", "",
             f"Candidate: `{summary['candidate_sha']}`", "",
             f"Total findings: **{len(findings)}**", "",
             f"Provenance validation: **{provenance_validation['status']}**", "",
             "## Scanner coverage", "", "| Scanner | Status |", "|---|---|"]
    lines.extend(f"| {name} | `{state}` |" for name, state in statuses.items())
    if scanner_exit_codes:
        lines.extend(["", "Scanner exit codes: " + ", ".join(
            f"{name}={code}" for name, code in sorted(scanner_exit_codes.items()))])
    lines.extend(["", "Git index mode audit: **" +
                  ("PASS" if mode_complete else "BLOCKED") + "**", ""])
    lines.extend(["", "## Findings", "",
                  "| Severity | Scanner | Rule | File:line | Root cause |",
                  "|---|---|---|---|---|"])
    if findings:
        for finding in findings:
            location = finding["path"]
            if finding["line"] is not None:
                location += f":{finding['line']}"
            cause = finding["root_cause"].replace("|", "\\|").replace("\n", " ")
            lines.append(f"| {finding['severity']} | {finding['tool']} | "
                         f"{finding['rule']} | `{location}` | {cause} |")
    else:
        lines.append("| — | — | — | — | No finding was present in available machine-readable reports. This is not a clean scan unless all mandatory report statuses are complete. |")
    lines.extend(["", f"npm applicability: **{npm_status}**", ""])
    (output / "summary.md").write_text("\n".join(lines), encoding="utf-8")
    return summary


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--artifacts", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--baseline", type=Path,
                        help="Versioned reviewed baseline used by the enforced security gate")
    parser.add_argument("--approval-manifest", type=Path,
                        help="Exact-set approval packet for separately approved findings")
    parser.add_argument("--trusted-provenance-context", type=Path,
                        help="Expected context from the trusted producer-context provider")
    args = parser.parse_args()
    trusted_context = (
        _load(args.trusted_provenance_context)
        if args.trusted_provenance_context is not None else None
    )
    if (isinstance(trusted_context, dict)
            and trusted_context.get("context_kind") == "synthetic_test"):
        trusted_context = None
    summary = write_report(args.artifacts, args.output,
                           os.environ.get("CANDIDATE_SHA", ""), args.baseline,
                           args.approval_manifest, trusted_context)
    print(json.dumps({"candidate_sha": summary["candidate_sha"],
                      "finding_count": summary["finding_count"],
                      "scan_coverage": summary["scan_coverage"],
                      "gate": summary.get("gate")}, sort_keys=True))
    return 1 if (not summary["provenance_validation"]["valid"]
                 or summary.get("gate", {}).get("status") == "FAIL") else 0


if __name__ == "__main__":
    raise SystemExit(main())
