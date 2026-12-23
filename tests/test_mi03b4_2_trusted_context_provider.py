"""Synthetic, local-only contracts for the B4.2 context provider."""

import json
import subprocess
import urllib.error
from pathlib import Path

import pytest

from scripts import trusted_context_provider as provider
from scripts.security_qa_report import write_report
from provenance_test_support import build_synthetic_provenance, npm_applicability_record


def _sha(n="a"):
    return n * 40


def _identity():
    return provider.RuntimeIdentity(
        repository="maynowak/mays-recruiting-intelligence-system",
        candidate_sha=_sha(), checkout_sha=_sha(),
        workflow_identity="maynowak/Mays-Recruiting-Intelligence-System/"
        ".github/workflows/security.yml@refs/heads/main",
        workflow_ref="maynowak/Mays-Recruiting-Intelligence-System/"
        ".github/workflows/security.yml@refs/heads/main",
        run_id=123, run_attempt=2, event="push", source_sha=None,
        event_sha=None, checkout_root="synthetic-checkout",
    )


def _run(identity=None, **changes):
    identity = identity or _identity()
    value = {
        "id": identity.run_id,
        "run_attempt": identity.run_attempt,
        "repository": {"full_name": "maynowak/Mays-Recruiting-Intelligence-System"},
        "path": provider.WORKFLOW_PATH,
        "head_sha": identity.candidate_sha,
        "event": identity.event,
        "referenced_workflows": None,
    }
    value.update(changes)
    return value


def _jobs(identity=None):
    identity = identity or _identity()
    return [
        {
            "id": 800 + i, "name": name, "run_id": identity.run_id,
            "run_attempt": identity.run_attempt, "head_sha": identity.candidate_sha,
            "status": "completed", "conclusion": "success",
        }
        for i, name in enumerate(provider.PRODUCER_NAMES.values())
    ]


def _context(identity=None, jobs=None, **run_changes):
    identity = identity or _identity()
    return provider.build_context(identity, _run(identity, **run_changes),
                                  _jobs(identity) if jobs is None else jobs)


def _runtime_env(tmp_path, head, **changes):
    env = {
        "GITHUB_REPOSITORY": "maynowak/Mays-Recruiting-Intelligence-System",
        "GITHUB_SHA": head,
        "GITHUB_WORKFLOW_REF": "maynowak/Mays-Recruiting-Intelligence-System/"
        ".github/workflows/security.yml@refs/heads/main",
        "GITHUB_RUN_ID": "321",
        "GITHUB_RUN_ATTEMPT": "1",
        "GITHUB_EVENT_NAME": "push",
    }
    env.update(changes)
    return env


def test_tc01_valid_canonical_repository_and_runtime_identity(tmp_path):
    import subprocess

    root = tmp_path / "checkout"
    root.mkdir()
    subprocess.run(["git", "init", str(root)], check=True, capture_output=True)
    subprocess.run(["git", "-C", str(root), "config", "user.email", "test@example.invalid"], check=True)
    subprocess.run(["git", "-C", str(root), "config", "user.name", "Synthetic"], check=True)
    (root / "f").write_text("x", encoding="utf-8")
    subprocess.run(["git", "-C", str(root), "add", "f"], check=True)
    subprocess.run(["git", "-C", str(root), "commit", "-m", "synthetic"], check=True, capture_output=True)
    head = subprocess.check_output(["git", "-C", str(root), "rev-parse", "HEAD"], text=True).strip()
    subprocess.run(["git", "-C", str(root), "remote", "add", "origin",
                    "https://github.com/maynowak/Mays-Recruiting-Intelligence-System.git"], check=True)
    identity = provider.resolve_runtime_identity(_runtime_env(tmp_path, head), root)
    assert identity.repository == "maynowak/mays-recruiting-intelligence-system"
    assert identity.candidate_sha == identity.checkout_sha == head


@pytest.mark.parametrize("env_patch,code", [
    ({"GITHUB_SHA": ""}, "candidate_sha_invalid"),
    ({"GITHUB_SHA": "z" * 40}, "candidate_sha_invalid"),
])
def test_tc02_invalid_or_missing_candidate_sha(tmp_path, env_patch, code):
    with pytest.raises(provider.ContextError, match=code):
        provider.resolve_runtime_identity(_runtime_env(tmp_path, _sha(), **env_patch))


def test_tc03_actual_git_checkout_matches_candidate(monkeypatch, tmp_path):
    monkeypatch.setattr(provider, "_git", lambda root, *args:
                        str(root) if args == ("rev-parse", "--show-toplevel")
                        else _sha() if args == ("rev-parse", "--verify", "HEAD")
                        else "https://github.com/maynowak/Mays-Recruiting-Intelligence-System.git")
    monkeypatch.setattr(provider.Path, "resolve", lambda self, strict=False: self)
    monkeypatch.setattr(provider.Path, "is_dir", lambda self: True)
    identity = provider.resolve_runtime_identity(_runtime_env(tmp_path, _sha()), tmp_path)
    assert identity.checkout_sha == identity.candidate_sha


def test_tc04_wrong_checkout_sha_fails_closed(monkeypatch, tmp_path):
    monkeypatch.setattr(provider, "_git", lambda root, *args:
                        str(root) if args == ("rev-parse", "--show-toplevel")
                        else _sha("b") if args == ("rev-parse", "--verify", "HEAD")
                        else "https://github.com/maynowak/Mays-Recruiting-Intelligence-System.git")
    monkeypatch.setattr(provider.Path, "resolve", lambda self, strict=False: self)
    monkeypatch.setattr(provider.Path, "is_dir", lambda self: True)
    with pytest.raises(provider.ContextError, match="candidate_checkout_mismatch"):
        provider.resolve_runtime_identity(_runtime_env(tmp_path, _sha()), tmp_path)


def test_tc05_wrong_repository_or_checkout_context(monkeypatch, tmp_path):
    monkeypatch.setattr(provider, "_git", lambda root, *args:
                        str(root) if args == ("rev-parse", "--show-toplevel")
                        else _sha() if args == ("rev-parse", "--verify", "HEAD")
                        else "https://github.com/other/repo.git")
    monkeypatch.setattr(provider.Path, "resolve", lambda self, strict=False: self)
    monkeypatch.setattr(provider.Path, "is_dir", lambda self: True)
    with pytest.raises(provider.ContextError, match="checkout_repository_mismatch"):
        provider.resolve_runtime_identity(_runtime_env(tmp_path, _sha()), tmp_path)


def test_tc06_valid_run_identity():
    assert _context()["workflow_run_id"] == "123"


def test_tc07_run_from_different_candidate_rejected():
    with pytest.raises(provider.ContextError, match="run_identity_mismatch"):
        _context(head_sha=_sha("b"))


def test_tc08_wrong_workflow_identity_rejected():
    with pytest.raises(provider.ContextError, match="run_identity_mismatch"):
        _context(path=".github/workflows/other.yml")


def test_tc09_wrong_run_attempt_rejected():
    with pytest.raises(provider.ContextError, match="run_identity_mismatch"):
        _context(run_attempt=1)


def test_tc10_jobs_from_another_attempt_rejected():
    jobs = _jobs()
    jobs[0]["run_attempt"] = 1
    with pytest.raises(provider.ContextError, match="producer_identity_mismatch:codeql"):
        _context(jobs=jobs)


def test_tc11_exact_run_scoped_producer_mapping():
    context = _context()
    assert set(context["producer_jobs"]) == set(provider.PRODUCER_NAMES)
    assert context["producer_jobs"]["codeql"]["job_id"] == "800"


def test_tc12_missing_producer_rejected():
    with pytest.raises(provider.ContextError, match="missing_producer_job:gitleaks"):
        _context(jobs=_jobs()[:-2])


def test_tc13_ambiguous_producer_rejected():
    jobs = _jobs()
    jobs.append(dict(jobs[0], id=999))
    with pytest.raises(provider.ContextError, match="ambiguous_producer_job:codeql"):
        _context(jobs=jobs)


@pytest.mark.parametrize("conclusion", ["failure", "cancelled", "skipped"])
def test_tc14_non_success_producer_preserved_not_promoted(conclusion):
    jobs = _jobs()
    jobs[0]["conclusion"] = conclusion
    assert _context(jobs=jobs)["producer_jobs"]["codeql"]["result"] == conclusion


def test_tc15_in_progress_producer_blocks_completeness():
    jobs = _jobs()
    jobs[0]["status"], jobs[0]["conclusion"] = "in_progress", None
    context = _context(jobs=jobs)
    assert context["producer_jobs"]["codeql"]["result"] == "INCOMPLETE"
    assert context["context_completeness"].startswith("INCOMPLETE")


def test_tc16_multiple_scanners_share_python_security_producer():
    assert {provider.SCANNER_PRODUCER[key] for key in
            ("bandit", "pip-audit", "git-mode", "npm-inventory")} == {"python-security"}


def test_tc17_static_job_name_is_not_authenticated_job_id():
    detail = _context()["producer_job_details"]["python-security"]
    assert detail["mapping_basis"] == "unique_exact_display_name_not_static_job_id"
    assert detail["job_id"].isdigit()


def test_tc18_paginated_jobs_are_read_until_total_count():
    calls = []

    class Response:
        status = 200
        def __init__(self, value):
            self.value = json.dumps(value).encode()
        def read(self, limit):
            return self.value

    def opener(request, timeout):
        calls.append(request.full_url)
        page = int(request.full_url.rsplit("page=", 1)[1])
        payload = ({"total_count": 101, "jobs": [{"id": i} for i in range(100)]}
                   if page == 1 else {"total_count": 101, "jobs": [{"id": 101}]})
        return Response(payload)

    client = provider.GitHubActionsMetadataClient("synthetic-token", opener, lambda _: None)
    assert len(client.list_attempt_jobs(_identity().repository, 123, 2)) == 101
    assert len(calls) == 2
    assert all("/attempts/2/jobs?" in call for call in calls)


@pytest.mark.parametrize("status,code", [(401, "authentication_failure"), (403, "permission_denied")])
def test_tc19_authentication_and_permission_errors_fail_closed(status, code):
    def opener(request, timeout):
        raise urllib.error.HTTPError(request.full_url, status, "safe", {}, None)
    client = provider.GitHubActionsMetadataClient("synthetic", opener, lambda _: None)
    with pytest.raises(provider.ContextError, match=code):
        client.get_attempt(_identity().repository, 123, 2)


def test_tc20_rate_limit_retries_are_bounded_and_fail_closed():
    calls = []
    def opener(request, timeout):
        calls.append(1)
        raise urllib.error.HTTPError(request.full_url, 429, "safe", {}, None)
    client = provider.GitHubActionsMetadataClient("synthetic", opener, lambda _: None)
    with pytest.raises(provider.ContextError, match="rate_limited"):
        client.get_attempt(_identity().repository, 123, 2)
    assert len(calls) == provider.MAX_RETRIES + 1


def test_tc20_rate_limit_403_is_not_misreported_as_permission_denied():
    def opener(request, timeout):
        raise urllib.error.HTTPError(
            request.full_url, 403, "safe",
            {"X-RateLimit-Remaining": "0"}, None,
        )
    client = provider.GitHubActionsMetadataClient("synthetic", opener, lambda _: None)
    with pytest.raises(provider.ContextError, match="rate_limited"):
        client.get_attempt(_identity().repository, 123, 2)


def test_tc21_malformed_or_incomplete_platform_response_rejected():
    def opener(request, timeout):
        class Response:
            status = 200
            def read(self, limit):
                return b'{"jobs":'
        return Response()
    client = provider.GitHubActionsMetadataClient("synthetic", opener, lambda _: None)
    with pytest.raises(provider.ContextError, match="invalid_response"):
        client.list_attempt_jobs(_identity().repository, 123, 2)


def test_tc22_sidecar_cannot_construct_trusted_context():
    context = _context()
    assert context["artifacts"] == []
    assert "provenance" not in context
    assert context["context_completeness"] == "INCOMPLETE_B4_3_ARTIFACT_BINDING_REQUIRED"


def test_tc23_synthetic_metadata_cannot_claim_hosted_authentication():
    context = _context()
    assert context["hosted_authentication"] == "NOT_CLAIMED"
    assert context["independently_authenticated"] is False


def test_tc24_separate_codeql_check_is_not_inferred():
    jobs = _jobs()
    jobs.append({
        "id": 999, "name": "GitHub CodeQL check", "run_id": 123,
        "run_attempt": 2, "head_sha": _sha(), "status": "completed",
        "conclusion": "success",
    })
    context = _context(jobs=jobs)
    assert set(context["producer_jobs"]) == set(provider.PRODUCER_NAMES)


def test_tc25_gitleaks_no_upload_does_not_manufacture_artifact():
    context = _context()
    assert context["producer_jobs"]["gitleaks"]["job_id"]
    assert context["artifacts"] == []


def test_tc26_run_ownership_does_not_establish_artifact_job_ownership():
    context = _context()
    assert context["workflow_run_id"] == "123"
    assert context["context_completeness"] == "INCOMPLETE_B4_3_ARTIFACT_BINDING_REQUIRED"


def test_tc27_tokens_excluded_from_context_and_error_text():
    secret = "ghp_abcdefghijklmnopqrstuvwxyz123456"
    client = provider.GitHubActionsMetadataClient(secret)
    assert secret not in repr(_context())
    assert secret not in str(provider.ContextError("authentication_failure"))
    assert client._token == secret  # retained only in private client state


def test_tc28_no_active_workflow_or_permission_expansion():
    staged = open(".github/workflow-staging/security.yml.disabled", encoding="utf-8").read()
    assert "actions: read" in staged
    assert "actions: write" not in staged
    assert "security-events: write" in staged  # historical CodeQL permission
    assert not __import__("pathlib").Path(".github/workflows/security.yml").exists()


def test_tc29_b2_reporter_context_compatibility_and_incomplete_artifacts(
        tmp_path, monkeypatch):
    checkout_sha = subprocess.check_output(
        ["git", "rev-parse", "--verify", "HEAD"], text=True).strip().lower()
    remote = subprocess.check_output(
        ["git", "remote", "get-url", "origin"], text=True).strip()
    repository = provider._remote_repository(remote)
    identity = provider.RuntimeIdentity(
        repository=repository, candidate_sha=checkout_sha,
        checkout_sha=checkout_sha,
        workflow_identity=f"{repository}/{provider.WORKFLOW_PATH}@refs/heads/main",
        workflow_ref=f"{repository}/{provider.WORKFLOW_PATH}@refs/heads/main",
        run_id=123, run_attempt=2, event="push", source_sha=None,
        event_sha=None, checkout_root=str(Path.cwd()),
    )
    context = _context(identity)
    assert context["context_kind"] == "trusted_provider"
    assert {"repository", "candidate_sha", "checkout_sha", "workflow_identity",
            "workflow_run_id", "run_attempt", "producer_jobs", "artifacts"} <= set(context)
    assert context["artifacts"] == []

    artifacts = tmp_path / "artifacts"
    artifacts.mkdir()
    (artifacts / "bandit.json").write_text(
        '{"errors":[],"metrics":{},"results":[]}', encoding="utf-8")
    (artifacts / "pip-audit.json").write_text(
        '{"dependencies":[]}', encoding="utf-8")
    (artifacts / "trivy.json").write_text(
        '{"SchemaVersion":2,"Results":[]}', encoding="utf-8")
    (artifacts / "codeql.sarif").write_text(json.dumps({
        "runs": [{"tool": {"driver": {"name": "CodeQL", "rules": []}},
                  "results": []}],
    }), encoding="utf-8")
    (artifacts / "scanner-status.json").write_text(
        '{"bandit_exit":0,"pip_audit_exit":0}', encoding="utf-8")
    (artifacts / "npm-applicability.json").write_text(
        json.dumps(npm_applicability_record()), encoding="utf-8")
    (artifacts / "git-mode-audit.json").write_text(
        '{"passed":true}', encoding="utf-8")
    for key, value in {
        "GITHUB_REPOSITORY": repository,
        "GITHUB_SHA": checkout_sha,
        "GITHUB_WORKFLOW_REF": context["workflow_identity"],
        "GITHUB_RUN_ID": context["workflow_run_id"],
        "GITHUB_RUN_ATTEMPT": str(context["run_attempt"]),
        "CODEQL_RESULT": "success",
        "PYTHON_RESULT": "success",
        "GITLEAKS_RESULT": "success",
        "TERRAFORM_RESULT": "success",
    }.items():
        monkeypatch.setenv(key, value)
    build_synthetic_provenance(artifacts)
    sidecar_path = artifacts / "provenance.json"
    sidecar = json.loads(sidecar_path.read_text(encoding="utf-8"))
    sidecar["workflow_identity"] = context["workflow_identity"]
    sidecar["workflow_run_id"] = context["workflow_run_id"]
    sidecar["run_attempt"] = context["run_attempt"]
    sidecar["producer_jobs"] = context["producer_jobs"]
    for record in sidecar["artifacts"]:
        record.update(
            workflow_identity=context["workflow_identity"],
            workflow_run_id=context["workflow_run_id"],
            run_attempt=context["run_attempt"],
            producer_job_id=context["producer_jobs"][
                record["producer_job"]]["job_id"],
        )
    sidecar_path.write_text(json.dumps(sidecar), encoding="utf-8")
    baseline = tmp_path / "baseline.json"
    baseline.write_text(json.dumps({
        "schema_version": 1, "baseline_version": "synthetic-provider-contract",
        "findings": [],
    }), encoding="utf-8")
    result = write_report(
        artifacts, artifacts / "report", checkout_sha, baseline,
        trusted_context=context,
    )
    assert result["gate"]["status"] == "FAIL"
    assert "artifact_identity_set_mismatch" in result[
        "provenance_validation"]["errors"]
    assert result["provenance_validation"]["independently_authenticated"] is False


def test_tc30_b43_b44_dependencies_cannot_claim_complete_provenance_or_pass():
    context = _context()
    assert context["context_completeness"] == "INCOMPLETE_B4_3_ARTIFACT_BINDING_REQUIRED"
    assert context["hosted_authentication"] == "NOT_CLAIMED"
    assert context["producer_jobs"]["python-security"]["result"] == "success"
    assert provider.SCANNER_PRODUCER["npm-inventory"] == "python-security"
    assert provider.SCANNER_PRODUCER["npm-inventory"] != "npm-audit"
