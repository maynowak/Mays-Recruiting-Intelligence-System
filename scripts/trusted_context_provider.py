"""Build a fail-closed, independently sourced GitHub Actions run context.

This module intentionally does not authenticate a caller or artifact. Runtime
environment values are platform-provided inputs, Git checkout facts are read
locally, and run/job metadata is fetched separately from the GitHub REST API.
"""

from __future__ import annotations

import json
import os
import re
import subprocess
import time
import urllib.error
import urllib.parse
import urllib.request
from dataclasses import dataclass
from pathlib import Path
from typing import Any, Callable


API_HOST = "api.github.com"
API_VERSION = "2026-03-10"
MAX_PAGES = 20
MAX_JOBS = 2000
TIMEOUT_SECONDS = 5
MAX_RETRIES = 2
REPOSITORY = "maynowak/Mays-Recruiting-Intelligence-System"
WORKFLOW_PATH = ".github/workflows/security.yml"

# Static YAML job IDs remain declarations. The API exposes only run-scoped IDs
# and display names, so this exact mapping is not a platform-authenticated ID.
PRODUCER_NAMES = {
    "codeql": "CodeQL (Actions + Python)",
    "python-security": "Bandit and pip-audit",
    "gitleaks": "Gitleaks secret scan",
    "terraform-security": "Trivy Terraform misconfiguration scan",
}
SCANNER_PRODUCER = {
    "codeql": "codeql",
    "bandit": "python-security",
    "pip-audit": "python-security",
    "git-mode": "python-security",
    "npm-inventory": "python-security",
    "gitleaks": "gitleaks",
    "trivy": "terraform-security",
}
SHA_RE = re.compile(r"^[0-9a-f]{40,64}$")
REPO_RE = re.compile(r"^[A-Za-z0-9_.-]+/[A-Za-z0-9_.-]+$")
POSITIVE_INT_RE = re.compile(r"^[1-9][0-9]*$")


class ContextError(ValueError):
    """Stable, redaction-safe provider error."""

    def __init__(self, code: str):
        self.code = code
        super().__init__(code)


@dataclass(frozen=True)
class RuntimeIdentity:
    repository: str
    candidate_sha: str
    checkout_sha: str
    workflow_identity: str
    workflow_ref: str
    run_id: int
    run_attempt: int
    event: str
    source_sha: str | None
    event_sha: str | None
    checkout_root: str


@dataclass(frozen=True)
class Job:
    job_id: int
    name: str
    status: str
    conclusion: str | None
    run_id: int
    run_attempt: int
    head_sha: str


class _NoRedirect(urllib.request.HTTPRedirectHandler):
    def redirect_request(self, req, fp, code, msg, headers, newurl):  # noqa: ANN001
        raise ContextError("api_redirect_rejected")


def _canonical_repo(value: str) -> str:
    if not isinstance(value, str) or not REPO_RE.fullmatch(value):
        raise ContextError("repository_identity_invalid")
    owner, name = value.split("/", 1)
    return f"{owner.lower()}/{name.lower()}"


def _git(root: Path, *args: str) -> str:
    try:
        result = subprocess.run(
            ["git", "-C", str(root), *args],
            check=True, capture_output=True, text=True, timeout=TIMEOUT_SECONDS,
        )
    except (OSError, subprocess.SubprocessError) as exc:
        raise ContextError("checkout_context_invalid") from exc
    return result.stdout.strip()


def _remote_repository(remote: str) -> str:
    # Accept only github.com HTTPS/SSH remotes. Never use a remote URL as an
    # API target; it is parsed solely to compare repository identity.
    match = re.fullmatch(
        r"(?:https://github\.com/|git@github\.com:)([^?#]+?)(?:\.git)?/?",
        remote, re.IGNORECASE,
    )
    if not match:
        raise ContextError("checkout_repository_mismatch")
    return _canonical_repo(match.group(1))


def _event_payload_sha(event_path: str | None, event: str) -> str | None:
    if event != "pull_request":
        return None
    if not event_path:
        raise ContextError("runtime_identity_incomplete")
    try:
        payload = json.loads(Path(event_path).read_text(encoding="utf-8"))
        sha = payload["pull_request"]["head"]["sha"]
    except (OSError, ValueError, KeyError, TypeError):
        raise ContextError("runtime_identity_incomplete") from None
    if not isinstance(sha, str) or not SHA_RE.fullmatch(sha):
        raise ContextError("runtime_identity_invalid")
    return sha


def resolve_runtime_identity(
    env: dict[str, str] | None = None, checkout: Path | None = None,
) -> RuntimeIdentity:
    env = os.environ if env is None else env
    root = Path.cwd() if checkout is None else checkout
    try:
        root = root.resolve(strict=True)
    except OSError:
        raise ContextError("checkout_context_invalid") from None
    top = Path(_git(root, "rev-parse", "--show-toplevel")).resolve()
    if top != root or not root.is_dir():
        raise ContextError("checkout_context_invalid")
    actual_sha = _git(root, "rev-parse", "--verify", "HEAD").lower()
    if not SHA_RE.fullmatch(actual_sha):
        raise ContextError("checkout_sha_invalid")
    repo = _canonical_repo(env.get("GITHUB_REPOSITORY", ""))
    if _remote_repository(_git(root, "remote", "get-url", "origin")) != repo:
        raise ContextError("checkout_repository_mismatch")
    candidate = env.get("GITHUB_SHA", "").lower()
    if not SHA_RE.fullmatch(candidate):
        raise ContextError("candidate_sha_invalid")
    if candidate != actual_sha:
        raise ContextError("candidate_checkout_mismatch")
    run_id = env.get("GITHUB_RUN_ID", "")
    attempt = env.get("GITHUB_RUN_ATTEMPT", "")
    if not POSITIVE_INT_RE.fullmatch(run_id) or not POSITIVE_INT_RE.fullmatch(attempt):
        raise ContextError("runtime_identity_invalid")
    workflow_ref = env.get("GITHUB_WORKFLOW_REF", "")
    event = env.get("GITHUB_EVENT_NAME", "")
    if not workflow_ref or not event:
        raise ContextError("runtime_identity_incomplete")
    expected_prefix = f"{repo}/"
    if (not workflow_ref[:len(expected_prefix)].casefold()
            == expected_prefix.casefold()
            or not workflow_ref[len(expected_prefix):].startswith(WORKFLOW_PATH + "@")):
        raise ContextError("workflow_identity_mismatch")
    # B2's established field is compared directly to GITHUB_WORKFLOW_REF and
    # therefore includes the @ref suffix. Keep the path/ref separate only as
    # an explicitly named alias; do not silently change the B2 field meaning.
    workflow_identity = workflow_ref
    workflow_source = env.get("GITHUB_WORKFLOW_SHA")
    if workflow_source is not None and not SHA_RE.fullmatch(workflow_source.lower()):
        raise ContextError("workflow_source_revision_invalid")
    source_sha = workflow_source.lower() if workflow_source else None
    pr_head = _event_payload_sha(env.get("GITHUB_EVENT_PATH"), event)
    return RuntimeIdentity(
        repository=repo,
        candidate_sha=candidate,
        checkout_sha=actual_sha,
        workflow_identity=workflow_identity,
        workflow_ref=workflow_ref,
        run_id=int(run_id),
        run_attempt=int(attempt),
        event=event,
        source_sha=source_sha,
        event_sha=pr_head,
        checkout_root=str(root),
    )


class GitHubActionsMetadataClient:
    """Minimal read-only REST adapter; no configurable host or redirects."""

    def __init__(
        self, token: str,
        opener: Callable[..., Any] | None = None,
        sleeper: Callable[[float], None] = time.sleep,
    ):
        if not isinstance(token, str) or not token.strip():
            raise ContextError("authentication_failure")
        self._token = token
        self._opener = opener or urllib.request.build_opener(_NoRedirect())
        self._sleeper = sleeper

    @staticmethod
    def _api_error(status: int) -> str:
        if status in (401,):
            return "authentication_failure"
        if status in (403,):
            return "permission_denied"
        if status == 404:
            return "missing_run_or_attempt"
        if status == 429:
            return "rate_limited"
        if status >= 500:
            return "api_unavailable"
        return "invalid_response"

    def _get_json(self, path: str) -> dict[str, Any]:
        if not path.startswith("/repos/") or "://" in path or ".." in path:
            raise ContextError("api_request_invalid")
        url = f"https://{API_HOST}{path}"
        request = urllib.request.Request(
            url, method="GET", headers={
                "Accept": "application/vnd.github+json",
                "Authorization": f"Bearer {self._token}",
                "X-GitHub-Api-Version": API_VERSION,
                "User-Agent": "RIS-trusted-context-provider",
            },
        )
        for retry in range(MAX_RETRIES + 1):
            try:
                response = (
                    self._opener.open(request, timeout=TIMEOUT_SECONDS)
                    if hasattr(self._opener, "open")
                    else self._opener(request, timeout=TIMEOUT_SECONDS)
                )
                status = getattr(response, "status", 200)
                if status != 200:
                    raise ContextError(self._api_error(status))
                raw = response.read(2_000_001)
                if len(raw) > 2_000_000:
                    raise ContextError("invalid_response")
                data = json.loads(raw.decode("utf-8"))
                if not isinstance(data, dict):
                    raise ContextError("invalid_response")
                return data
            except ContextError:
                raise
            except urllib.error.HTTPError as exc:
                retry_after = exc.headers.get("Retry-After") if exc.headers else None
                remaining = (
                    exc.headers.get("X-RateLimit-Remaining")
                    if exc.headers else None
                )
                rate_limited = (
                    exc.code == 429
                    or (exc.code == 403 and
                        (retry_after is not None or remaining == "0"))
                )
                code = "rate_limited" if rate_limited else self._api_error(exc.code)
                if (exc.code >= 500 or rate_limited) and retry < MAX_RETRIES:
                    self._sleeper(min(0.1 * (2 ** retry), 0.4))
                    continue
                raise ContextError(code) from None
            except (TimeoutError, urllib.error.URLError, OSError):
                if retry < MAX_RETRIES:
                    self._sleeper(min(0.1 * (2 ** retry), 0.4))
                    continue
                raise ContextError("api_timeout_or_network_error") from None
            except (UnicodeDecodeError, json.JSONDecodeError):
                raise ContextError("invalid_response") from None
        raise ContextError("api_unavailable")

    def get_attempt(self, repository: str, run_id: int, attempt: int) -> dict[str, Any]:
        _validate_run_attempt_parameters(run_id, attempt)
        owner, name = _api_repo_parts(repository)
        path = (f"/repos/{owner}/{name}/actions/runs/{run_id}/"
                f"attempts/{attempt}")
        return self._get_json(path)

    def list_attempt_jobs(
        self, repository: str, run_id: int, attempt: int,
    ) -> list[dict[str, Any]]:
        _validate_run_attempt_parameters(run_id, attempt)
        owner, name = _api_repo_parts(repository)
        all_jobs: list[dict[str, Any]] = []
        expected_total: int | None = None
        for page in range(1, MAX_PAGES + 1):
            query = urllib.parse.urlencode({"per_page": 100, "page": page})
            data = self._get_json(
                f"/repos/{owner}/{name}/actions/runs/{run_id}/"
                f"attempts/{attempt}/jobs?{query}"
            )
            total, jobs = data.get("total_count"), data.get("jobs")
            if (type(total) is not int or total < 0 or not isinstance(jobs, list)
                    or any(not isinstance(job, dict) for job in jobs)):
                raise ContextError("invalid_response")
            if expected_total is None:
                expected_total = total
                if total > MAX_JOBS:
                    raise ContextError("incomplete_metadata")
            elif total != expected_total:
                raise ContextError("incomplete_metadata")
            all_jobs.extend(jobs)
            if len(all_jobs) > MAX_JOBS or len(all_jobs) > expected_total:
                raise ContextError("invalid_response")
            if len(all_jobs) == expected_total:
                return all_jobs
            if not jobs:
                raise ContextError("incomplete_metadata")
        raise ContextError("incomplete_metadata")


def _api_repo_parts(repository: str) -> tuple[str, str]:
    repo = _canonical_repo(repository)
    owner, name = repo.split("/", 1)
    return urllib.parse.quote(owner, safe=""), urllib.parse.quote(name, safe="")


def _validate_run_attempt_parameters(run_id: int, attempt: int) -> None:
    if (type(run_id) is not int or run_id < 1
            or type(attempt) is not int or attempt < 1):
        raise ContextError("runtime_identity_invalid")


def _validate_run(run: dict[str, Any], identity: RuntimeIdentity) -> None:
    repository = run.get("repository")
    full_name = repository.get("full_name") if isinstance(repository, dict) else None
    path = run.get("path")
    if (_canonical_repo(str(full_name or "")) != identity.repository
            or run.get("id") != identity.run_id
            or run.get("run_attempt") != identity.run_attempt):
        raise ContextError("run_identity_mismatch")
    if (path != WORKFLOW_PATH
            or run.get("head_sha") != identity.candidate_sha
            or run.get("event") != identity.event):
        raise ContextError("run_identity_mismatch")


def resolve_producer_jobs(
    jobs: list[dict[str, Any]], identity: RuntimeIdentity,
) -> dict[str, dict[str, Any]]:
    matched: dict[str, dict[str, Any]] = {}
    for static_id, exact_name in PRODUCER_NAMES.items():
        candidates = [job for job in jobs if job.get("name") == exact_name]
        if not candidates:
            raise ContextError(f"missing_producer_job:{static_id}")
        if len(candidates) != 1:
            raise ContextError(f"ambiguous_producer_job:{static_id}")
        job = candidates[0]
        if (type(job.get("id")) is not int or job["id"] <= 0
                or job.get("run_id") != identity.run_id
                or job.get("run_attempt") != identity.run_attempt
                or job.get("head_sha") != identity.candidate_sha
                or job.get("status") not in {
                    "queued", "in_progress", "completed", "waiting",
                    "requested", "pending",
                }):
            raise ContextError(f"producer_identity_mismatch:{static_id}")
        status, conclusion = job["status"], job.get("conclusion")
        if status != "completed" or conclusion not in {
            "success", "failure", "neutral", "cancelled", "skipped",
            "timed_out", "action_required",
        }:
            result = "INCOMPLETE"
        else:
            result = conclusion
        matched[static_id] = {
            "job_id": str(job["id"]),
            "display_name": exact_name,
            "status": status,
            "conclusion": conclusion,
            "result": result,
            "mapping_basis": "unique_exact_display_name_not_static_job_id",
        }
    return matched


def build_context(
    identity: RuntimeIdentity,
    run: dict[str, Any],
    jobs: list[dict[str, Any]],
) -> dict[str, Any]:
    _validate_run(run, identity)
    producer_records = resolve_producer_jobs(jobs, identity)
    referenced = run.get("referenced_workflows")
    if referenced is not None and not isinstance(referenced, list):
        raise ContextError("invalid_response")
    referenced_workflows = []
    for item in referenced or []:
        if (not isinstance(item, dict) or not isinstance(item.get("path"), str)
                or not isinstance(item.get("sha"), str)
                or not SHA_RE.fullmatch(item["sha"])):
            raise ContextError("invalid_response")
        referenced_workflows.append({
            "path": item["path"],
            "sha": item["sha"],
            "ref": item.get("ref") if isinstance(item.get("ref"), str) else None,
        })
    return {
        "schema_version": 1,
        "context_kind": "trusted_provider",
        "repository": identity.repository,
        "candidate_sha": identity.candidate_sha,
        "checkout_sha": identity.checkout_sha,
        "workflow_identity": identity.workflow_identity,
        "workflow_ref": identity.workflow_ref,
        # GITHUB_WORKFLOW_SHA is runtime-provided. referenced_workflows, where
        # present, describe reusable workflows and are kept separately because
        # their source revision is not necessarily this workflow's revision.
        "workflow_source_revision": identity.source_sha,
        "referenced_workflows": referenced_workflows,
        "workflow_run_id": str(identity.run_id),
        "run_attempt": identity.run_attempt,
        "event": identity.event,
        "event_source_sha": identity.event_sha,
        "checked_source_sha": identity.checkout_sha,
        "producer_jobs": {
            key: {"job_id": value["job_id"], "result": value["result"]}
            for key, value in producer_records.items()
        },
        "producer_job_details": producer_records,
        # B4.3 must independently bind these to platform artifact metadata and
        # actual file bytes. Never import them from provenance.json here.
        "artifacts": [],
        "context_completeness": "INCOMPLETE_B4_3_ARTIFACT_BINDING_REQUIRED",
        "hosted_authentication": "NOT_CLAIMED",
        "independently_authenticated": False,
    }


def resolve_context(
    client: GitHubActionsMetadataClient,
    identity: RuntimeIdentity,
) -> dict[str, Any]:
    run = client.get_attempt(identity.repository, identity.run_id, identity.run_attempt)
    jobs = client.list_attempt_jobs(
        identity.repository, identity.run_id, identity.run_attempt)
    return build_context(identity, run, jobs)


def main() -> int:
    """CLI intentionally omitted: callers must wire output and secret handling."""
    raise SystemExit("Use the provider API from an explicitly authorized runtime.")


if __name__ == "__main__":
    main()
