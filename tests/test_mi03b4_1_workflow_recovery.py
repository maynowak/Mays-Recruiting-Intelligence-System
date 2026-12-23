"""Static W01-W15 contracts for the inactive PR #25 workflow staging copy."""

import re
import subprocess
from pathlib import Path

import yaml

from workflow_source_provenance import verify_workflow_source


ROOT = Path(__file__).parents[1]
STAGED_WORKFLOW = ROOT / ".github" / "workflow-staging" / "security.yml.disabled"
ACTIVE_WORKFLOW_DIR = ROOT / ".github" / "workflows"
PINNED_SOURCE_SHA = "ca77948c0dfc39cd596aa06f929575fa5cf2f088"
PINNED_SOURCE_BLOB = "22690901449632af3fbcc49defbcf9090b6e9076"
STAGED_WORKFLOW_PATH = ".github/workflow-staging/security.yml.disabled"
PINNED_SOURCE_SHA256 = (
    "3d6a0782cb3c9279f9e0499da64b0fed321c8b0f07c2b855f4ed2034abf6e6f9"
)


def _workflow():
    return yaml.load(
        STAGED_WORKFLOW.read_text(encoding="utf-8"),
        Loader=yaml.BaseLoader,
    )


def _job_steps(job_id):
    return _workflow()["jobs"][job_id]["steps"]


def _step(job_id, name):
    return next(step for step in _job_steps(job_id) if step.get("name") == name)


def _uploads():
    result = {}
    workflow = _workflow()
    for job_id, job in workflow["jobs"].items():
        for step in job["steps"]:
            if not step.get("uses", "").startswith("actions/upload-artifact@"):
                continue
            artifact_name = step.get("with", {}).get("name")
            paths = step.get("with", {}).get("path", "")
            result[artifact_name] = [
                line.strip().replace("\\", "/")
                for line in paths.splitlines()
                if line.strip()
            ]
    return result


def test_w01_exact_historical_source_provenance():
    doc = (ROOT / "docs/security/mi-03b4.1/WORKFLOW-RECOVERY.md").read_text(
        encoding="utf-8"
    )
    target_revision = subprocess.check_output(
        ["git", "-C", str(ROOT), "rev-parse", "HEAD"], text=True,
    ).strip()

    assert PINNED_SOURCE_SHA in doc
    assert PINNED_SOURCE_BLOB in doc
    result = verify_workflow_source(
        ROOT,
        source_revision=PINNED_SOURCE_SHA,
        target_revision=target_revision,
        path=STAGED_WORKFLOW_PATH,
        source_path=".github/workflows/security.yml",
        expected_blob=PINNED_SOURCE_BLOB,
        expected_sha256=PINNED_SOURCE_SHA256,
        expected_length=12089,
    )
    assert result["source_blob"] == result["target_blob"] == PINNED_SOURCE_BLOB
    assert result["canonical_sha256"] == PINNED_SOURCE_SHA256
    assert result["canonical_length"] == 12089


def test_w02_staged_workflow_definition_parses():
    workflow = _workflow()

    assert workflow["name"] == "RIS Security QA"
    assert set(workflow["on"]) == {
        "push", "pull_request", "workflow_dispatch", "workflow_call",
    }
    assert set(workflow["jobs"]) == {
        "codeql",
        "python-security",
        "gitleaks",
        "terraform-security",
        "security-report",
        "security-gate",
    }
    job_ids = set(workflow["jobs"])
    for job in workflow["jobs"].values():
        assert job.get("runs-on")
        assert isinstance(job.get("steps"), list)
        assert all(
            step.get("uses") or step.get("run")
            for step in job["steps"]
        )
        needs = job.get("needs", [])
        if isinstance(needs, str):
            needs = [needs]
        assert set(needs) <= job_ids


def test_w03_all_historical_producers_and_aggregator_are_represented():
    workflow = _workflow()

    assert workflow["jobs"]["codeql"]["name"] == "CodeQL (Actions + Python)"
    assert workflow["jobs"]["python-security"]["name"] == "Bandit and pip-audit"
    assert workflow["jobs"]["gitleaks"]["name"] == "Gitleaks secret scan"
    assert workflow["jobs"]["terraform-security"]["name"] == (
        "Trivy Terraform misconfiguration scan"
    )
    assert workflow["jobs"]["security-report"]["name"] == (
        "Consolidate scanner evidence"
    )
    assert workflow["jobs"]["security-gate"]["name"] == "Security baseline gate"
    python_steps = "\n".join(
        step.get("name", "") for step in workflow["jobs"]["python-security"]["steps"]
    )
    assert "Audit tracked Git executable modes" in python_steps
    assert "Record npm applicability" in python_steps


def test_w04_historical_action_pins_and_scanner_policy_are_preserved():
    content = STAGED_WORKFLOW.read_text(encoding="utf-8")
    expected_refs = {
        "actions/checkout@11d5960a326750d5838078e36cf38b85af677262",
        "actions/setup-python@a26af69be951a213d495a4c3e4e4022e16d87065",
        "github/codeql-action/init@915412ff23e8b7659517e607487dbeae018f2934",
        "github/codeql-action/analyze@915412ff23e8b7659517e607487dbeae018f2934",
        "gitleaks/gitleaks-action@ff98106e4c7b2bc287b24eaf42907196329070c7",
        "aquasecurity/trivy-action@ed142fd0673e97e23eac54620cfb913e5ce36c25",
        "actions/upload-artifact@ea165f8d65b6e75b540449e92b4886f43607fa02",
        "actions/download-artifact@d3f86a106a0bac45b974a628896c90dbdf5c8093",
    }

    assert expected_refs <= set(re.findall(r"(?m)^\s+- uses: ([^\s]+)", content))
    assert "'bandit==1.9.4'" in content
    assert "'pip-audit==2.9.0'" in content
    assert 'version: v0.76.2' in content
    assert 'exit-code: "0"' in content
    assert "severity: HIGH,CRITICAL" in content


def test_w05_canonical_artifact_identities_are_preserved():
    uploads = _uploads()

    assert {
        "security-codeql",
        "security-python",
        "security-terraform",
    } <= set(uploads)
    assert uploads["security-codeql"] == [
        "${{ runner.temp }}/codeql-results.sarif"
    ]
    assert uploads["security-python"] == [
        "bandit.json",
        "pip-audit.json",
        "scanner-status.json",
        "npm-applicability.json",
        "git-mode-audit.json",
    ]
    assert uploads["security-terraform"] == ["terraform/trivy-terraform.json"]
    # B1's canonical identity is retained as a conditional no-report producer;
    # this source explicitly disables Gitleaks artifact upload.
    assert "gitleaks-report" not in uploads
    assert 'GITLEAKS_ENABLE_UPLOAD_ARTIFACT: "false"' in (
        STAGED_WORKFLOW.read_text(encoding="utf-8")
    )


def test_w06_reporter_inputs_are_mapped_or_explicitly_residual():
    workflow = _workflow()
    report_job = workflow["jobs"]["security-report"]
    report_step = next(
        step for step in report_job["steps"]
        if step.get("id") == "report"
    )
    report_command = report_step["run"]
    report_env = report_step["env"]

    assert report_job["needs"] == [
        "codeql", "python-security", "gitleaks", "terraform-security"
    ]
    assert report_env["CODEQL_RESULT"] == "${{ needs.codeql.result }}"
    assert report_env["PYTHON_RESULT"] == "${{ needs.python-security.result }}"
    assert report_env["GITLEAKS_RESULT"] == "${{ needs.gitleaks.result }}"
    assert report_env["TERRAFORM_RESULT"] == (
        "${{ needs.terraform-security.result }}"
    )
    assert "--artifacts" in report_command
    assert "--baseline" in report_command
    assert "--approval-manifest" in report_command
    # B3 requires an independent expected context; this historical invocation
    # does not provide it and is deliberately only staged, not runnable.
    assert "--trusted-provenance-context" not in report_command
    uploads = _uploads()
    assert "scanner-status.json" in uploads["security-python"]
    assert "git-mode-audit.json" in uploads["security-python"]
    assert "npm-applicability.json" in uploads["security-python"]


def test_w07_declared_upload_paths_do_not_collide_under_merge_multiple():
    workflow = _workflow()
    report_job = workflow["jobs"]["security-report"]
    download = next(
        step for step in report_job["steps"]
        if step.get("uses", "").startswith("actions/download-artifact@")
    )
    assert download["with"]["merge-multiple"] == "true"

    flattened = []
    for artifact, paths in _uploads().items():
        if artifact not in {"security-codeql", "security-python", "security-terraform"}:
            continue
        for path in paths:
            flattened.append((Path(path).name, artifact, path))
    basenames = [record[0] for record in flattened]

    assert len(basenames) == len(set(basenames)), flattened
    assert {record[0] for record in flattened} == {
        "codeql-results.sarif",
        "bandit.json",
        "pip-audit.json",
        "scanner-status.json",
        "npm-applicability.json",
        "git-mode-audit.json",
        "trivy-terraform.json",
    }


def test_w08_static_job_names_are_not_run_scoped_job_identity():
    workflow = _workflow()
    content = STAGED_WORKFLOW.read_text(encoding="utf-8")
    producer_ids = {
        "codeql",
        "python-security",
        "gitleaks",
        "terraform-security",
    }

    assert producer_ids <= set(workflow["jobs"])
    assert "github.run_id" not in content
    assert "github.run_attempt" not in content
    assert "actions.listJobsForWorkflowRun" not in content
    assert "run-scoped job ids are not supplied" in (
        (ROOT / "docs/security/mi-03b4.1/WORKFLOW-RECOVERY.md")
        .read_text(encoding="utf-8")
        .lower()
    )


def test_w09_staging_location_cannot_register_as_a_hosted_workflow():
    relative = STAGED_WORKFLOW.relative_to(ROOT).as_posix()

    assert relative == ".github/workflow-staging/security.yml.disabled"
    assert STAGED_WORKFLOW.suffix == ".disabled"
    assert not STAGED_WORKFLOW.is_relative_to(ACTIVE_WORKFLOW_DIR)
    assert not (ACTIVE_WORKFLOW_DIR / "security.yml").exists()


def test_w10_main_ci_has_no_reference_to_staged_security_workflow():
    active_workflows = [
        path for path in ACTIVE_WORKFLOW_DIR.iterdir()
        if path.is_file() and path.suffix in {".yml", ".yaml"}
    ]
    assert active_workflows
    for path in active_workflows:
        content = path.read_text(encoding="utf-8")
        assert ".github/workflow-staging" not in content
        assert "security.yml.disabled" not in content


def test_w11_permissions_match_historical_source_without_expansion():
    workflow = _workflow()

    assert workflow["permissions"] == {"contents": "read"}
    assert workflow["jobs"]["codeql"]["permissions"] == {
        "actions": "read",
        "contents": "read",
        "security-events": "write",
    }
    assert workflow["jobs"]["gitleaks"]["permissions"] == {
        "contents": "read",
        "pull-requests": "read",
    }
    for job_id in ("python-security", "terraform-security", "security-gate"):
        assert workflow["jobs"][job_id]["permissions"] == {"contents": "read"}
    assert workflow["jobs"]["security-report"]["permissions"] == {
        "contents": "read",
        "actions": "read",
    }


def test_w12_applicable_npm_inventory_without_audit_remains_blocking():
    workflow = _workflow()
    inventory = _step("python-security", "Record npm applicability")["run"]
    reporter = (ROOT / "scripts/security_qa_report.py").read_text(encoding="utf-8")

    assert "npm audit " not in inventory
    assert "'status': 'SCANNED' if manifests else 'NOT_APPLICABLE'" in inventory
    assert "npm_audit_not_run_for_applicable_inventory" in reporter
    assert "schema_version" not in inventory
    assert "'applicability':" not in inventory


def test_w13_codeql_sarif_and_job_result_stay_distinct():
    workflow = _workflow()
    codeql = workflow["jobs"]["codeql"]
    report_run = next(
        step["run"] for step in workflow["jobs"]["security-report"]["steps"]
        if step.get("id") == "report"
    )
    report_env = next(
        step["env"] for step in workflow["jobs"]["security-report"]["steps"]
        if step.get("id") == "report"
    )

    assert any("codeql-results.sarif" in step.get("with", {}).get("path", "")
               for step in codeql["steps"])
    assert report_env["CODEQL_RESULT"] == "${{ needs.codeql.result }}"
    assert "CODEQL_CHECK_RESULT" not in report_run
    assert "create-check-run" not in STAGED_WORKFLOW.read_text(encoding="utf-8")
    assert "security-events: write" in STAGED_WORKFLOW.read_text(encoding="utf-8")


def test_w14_unavailable_dependencies_explicitly_block_operational_acceptance():
    contract = (
        ROOT / "docs/security/mi-03b4.1/WORKFLOW-RECOVERY.md"
    ).read_text(encoding="utf-8")

    for package in ("B4.2", "B4.3", "B4.4", "B4.5", "B4.6"):
        assert package in contract
    assert "OPERATIONAL_ACCEPTANCE=BLOCKED" in contract
    assert "trusted hosted context" in contract.lower()
    assert "archive/file digest" in contract.lower()


def test_w15_staging_preserves_policy_inputs_without_activating_gate():
    workflow = _workflow()
    content = STAGED_WORKFLOW.read_text(encoding="utf-8")
    report_job = workflow["jobs"]["security-report"]
    gate_job = workflow["jobs"]["security-gate"]

    assert "docs/security/RIS-SECURITY-FINDINGS-BASELINE-V1.json" in content
    assert "docs/security/proposals/RIS-PR25-B101-EXPECTED-TEST-BEHAVIOR-50063119328.json" in content
    assert "needs.security-report.outputs.gate_status" in content
    assert report_job["if"] == "always()"
    assert gate_job["if"] == "always()"
    assert "test \"$REPORTS_COMPLETE\" = true" in gate_job["steps"][0]["run"]
    assert "test \"$GATE_STATUS\" = PASS" in gate_job["steps"][0]["run"]
    assert "security-gate" not in {
        path.name for path in ACTIVE_WORKFLOW_DIR.iterdir()
    }
