"""Synthetic, explicitly non-hosted provenance fixtures for reporter tests."""

import hashlib
import json
import os
import subprocess
from pathlib import Path
from typing import Any

from scripts.security_qa_report import (
    _actual_checkout_identity, write_report as production_write_report,
)


PRODUCER_BY_FILE = {
    "bandit.json": ("security-python", "python-security", "Bandit", "bandit==1.9.4"),
    "pip-audit.json": ("security-python", "python-security", "pip-audit", "pip-audit==2.9.0"),
    "scanner-status.json": ("security-python", "python-security", "scanner-status", "python-security-job"),
    "git-mode-audit.json": ("security-python", "python-security", "git-mode-audit", "git-mode-audit-v1"),
    "npm-applicability.json": ("security-python", "python-security", "npm-applicability", "npm-applicability-v1"),
}
PRODUCERS = {
    "codeql": ("security-codeql", "codeql", "CodeQL", "github/codeql-action/analyze@pinned"),
    "python-security": ("security-python", "python-security", "Python scanners", "python-security-job"),
    "gitleaks": ("gitleaks-report", "gitleaks", "Gitleaks", "gitleaks/gitleaks-action@pinned"),
    "terraform-security": ("security-terraform", "terraform-security", "Trivy", "aquasecurity/trivy-action@pinned"),
}
RESULT_ENVS = {
    "codeql": "CODEQL_RESULT",
    "python-security": "PYTHON_RESULT",
    "gitleaks": "GITLEAKS_RESULT",
    "terraform-security": "TERRAFORM_RESULT",
}


def npm_applicability_record(manifests=()):
    manifests = list(manifests)
    if manifests:
        rule_id = "npm-manifest-inventory-present-v1"
        status = "APPLICABLE"
        reason_code = "SUPPORTED_NPM_MANIFESTS_PRESENT"
        rationale = (
            "Supported npm manifests were inventoried; this reporter does not "
            "execute npm audit."
        )
    else:
        rule_id = "npm-manifest-inventory-empty-v1"
        status = "NOT_APPLICABLE"
        reason_code = "NO_SUPPORTED_NPM_MANIFESTS"
        rationale = "No supported npm manifest files were inventoried."
    return {
        "schema_version": 1,
        "manifests": manifests,
        "applicability": {
            "status": status,
            "rule_id": rule_id,
            "reason_code": reason_code,
            "rationale": rationale,
            "evidence": {
                "manifest_count": len(manifests),
                "manifest_paths": manifests,
            },
        },
    }


def current_checkout_sha() -> str:
    return subprocess.check_output(
        ["git", "rev-parse", "--verify", "HEAD"], text=True,
    ).strip().lower()


def _file_metadata(path: Path) -> tuple[str, str, str, str]:
    name = path.name.lower()
    if "bandit" in name:
        return "security-python", "python-security", "Bandit", "bandit==1.9.4"
    if "pip-audit" in name:
        return "security-python", "python-security", "pip-audit", "pip-audit==2.9.0"
    if "scanner-status" in name:
        return PRODUCER_BY_FILE["scanner-status.json"]
    if "git-mode-audit" in name:
        return PRODUCER_BY_FILE["git-mode-audit.json"]
    if "npm-applicability" in name:
        return PRODUCER_BY_FILE["npm-applicability.json"]
    if "trivy" in name:
        return "security-terraform", "terraform-security", "Trivy", "aquasecurity/trivy-action@pinned"
    if "codeql" in name and path.suffix.lower() == ".sarif":
        return "security-codeql", "codeql", "CodeQL", "github/codeql-action/analyze@pinned"
    if "gitleaks" in name:
        return "gitleaks-report", "gitleaks", "Gitleaks", "gitleaks/gitleaks-action@pinned"
    raise AssertionError(f"Unmapped synthetic artifact file: {path.name}")


def build_synthetic_provenance(
        artifacts: Path, *, candidate_sha: str | None = None,
        manifest_mutator=None, context_mutator=None) -> dict[str, Any]:
    """Write sidecar declarations and return a separate synthetic expected context."""
    repository, checkout_sha = _actual_checkout_identity()
    assert repository and checkout_sha
    candidate_sha = candidate_sha or checkout_sha
    workflow_identity = "synthetic-test/.github/workflows/security.yml@refs/test"
    run_id = "synthetic-run-1001"
    attempt = 1
    producer_jobs = {
        key: {
            "job_id": f"synthetic-job-{key}",
            "result": os.environ.get(env_key, "UNKNOWN"),
        }
        for key, env_key in RESULT_ENVS.items()
    }

    records: list[dict[str, Any]] = []
    for path in sorted(artifacts.rglob("*")):
        if not path.is_file() or path.name == "provenance.json":
            continue
        relpath = str(path.relative_to(artifacts)).replace("\\", "/")
        artifact_name, producer_job, scanner, tool_ref = _file_metadata(path)
        records.append({
            "artifact_id": f"{artifact_name}:{relpath}",
            "artifact_name": artifact_name,
            "path": relpath,
            "presence": "present",
            "repository": repository,
            "candidate_sha": candidate_sha,
            "checkout_sha": checkout_sha,
            "workflow_identity": workflow_identity,
            "workflow_run_id": run_id,
            "run_attempt": attempt,
            "producer_job": producer_job,
            "producer_job_id": producer_jobs[producer_job]["job_id"],
            "scanner": scanner,
            "tool_ref": tool_ref,
            "digest_scope": "report_file_bytes",
            "sha256": hashlib.sha256(path.read_bytes()).hexdigest(),
        })
    if not any(row["producer_job"] == "gitleaks" for row in records):
        records.append({
            "artifact_id": "gitleaks-no-report",
            "artifact_name": "gitleaks-no-report",
            "path": None,
            "presence": "not_emitted",
            "repository": repository,
            "candidate_sha": candidate_sha,
            "checkout_sha": checkout_sha,
            "workflow_identity": workflow_identity,
            "workflow_run_id": run_id,
            "run_attempt": attempt,
            "producer_job": "gitleaks",
            "producer_job_id": producer_jobs["gitleaks"]["job_id"],
            "scanner": "gitleaks",
            "tool_ref": "gitleaks/gitleaks-action@pinned",
            "digest_scope": "not_applicable",
            "sha256": None,
        })

    context: dict[str, Any] = {
        "schema_version": 1,
        "context_kind": "synthetic_test",
        "repository": repository,
        "candidate_sha": candidate_sha,
        "checkout_sha": checkout_sha,
        "workflow_identity": workflow_identity,
        "workflow_run_id": run_id,
        "run_attempt": attempt,
        "producer_jobs": producer_jobs,
        "artifacts": [dict(row) for row in records],
    }
    manifest = {
        key: value for key, value in context.items()
        if key != "context_kind"
    }
    if manifest_mutator:
        manifest_mutator(manifest)
    if context_mutator:
        context_mutator(context)
    (artifacts / "provenance.json").write_text(
        json.dumps(manifest, sort_keys=True), encoding="utf-8")
    return context


def write_report_with_synthetic_context(
        artifacts: Path, output: Path, candidate: str,
        baseline_path: Path | None = None,
        approval_path: Path | None = None) -> dict[str, Any]:
    """Compatibility adapter for historical tests; evidence remains synthetic."""
    real_candidate = current_checkout_sha()
    context = build_synthetic_provenance(artifacts, candidate_sha=real_candidate)
    return production_write_report(
        artifacts, output, real_candidate, baseline_path, approval_path,
        trusted_context=context,
    )
