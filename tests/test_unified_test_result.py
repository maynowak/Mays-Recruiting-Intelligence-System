import subprocess
import os
from pathlib import Path
import tempfile
import pytest
from defusedxml.common import EntitiesForbidden
import yaml

from scripts.unified_tests import Job, parse_result, profile_jobs, pytest_skip_evidence
import scripts.unified_tests as unified


def test_non_strict_xpass_is_not_reported_as_pass():
    job = Job("security", "RIS", ".", "pytest", ["-q", "tests"])
    completed = subprocess.CompletedProcess(
        args=["pytest", "-q"], returncode=0,
        stdout="1 passed, 1 xpassed in 0.10s\n", stderr="")

    result = parse_result(job, completed, 0.1)

    assert result["xpassed"] == 1
    assert result["status"] == "FAIL"


def test_normal_pytest_success_stays_pass():
    job = Job("security", "RIS", ".", "pytest", ["-q", "tests"])
    completed = subprocess.CompletedProcess(
        args=["pytest", "-q"], returncode=0,
        stdout="2 passed in 0.10s\n", stderr="")

    result = parse_result(job, completed, 0.1)

    assert result["passed"] == 2
    assert result["status"] == "PASS"


def test_skip_xfail_and_unexpected_deselection_cannot_be_green():
    job = Job("security", "RIS", ".", "pytest", ["-q", "tests"])
    completed = subprocess.CompletedProcess(
        args=["pytest", "-q"], returncode=0,
        stdout="1 passed, 1 skipped, 1 xfailed, 2 deselected in 0.10s\n", stderr="")

    result = parse_result(job, completed, 0.1)

    assert result["status"] == "BLOCKED"
    assert result["unexpected_skipped"] == 1
    assert result["unexpected_xfailed"] == 1
    assert result["unexpected_deselected"] == 2


def test_explicit_scoped_selection_reports_its_deselections():
    job = Job("scoped", "RIS", ".", "pytest", ["-k", "target"],
              allows_scoped_deselection=True)
    completed = subprocess.CompletedProcess(
        args=["pytest", "-k", "target"], returncode=0,
        stdout="1 passed, 5 deselected in 0.10s\n", stderr="")

    result = parse_result(job, completed, 0.1)

    assert result["status"] == "PASS"
    assert result["allowed_scoped_deselected"] == 5
    assert result["unexpected_deselected"] == 0


def test_collection_errors_block_even_with_zero_exit_code():
    job = Job("collection", "RIS", ".", "pytest", ["tests"])
    completed = subprocess.CompletedProcess(
        args=["pytest"], returncode=0,
        stdout="ERROR collecting tests/test_x.py\n1 passed in 0.1s\n", stderr="")

    result = parse_result(job, completed, 0.1)

    assert result["collection_errors"] == 1
    assert result["status"] == "BLOCKED"


def test_collection_error_with_pytest_decoration_is_counted():
    job = Job("collection", "RIS", ".", "pytest", ["tests"])
    completed = subprocess.CompletedProcess(
        args=["pytest"], returncode=2,
        stdout="_____________ ERROR collecting tests/test_x.py _____________\n", stderr="")
    row = parse_result(job, completed, 0.01)
    assert row["collection_errors"] == 1


def test_empty_collection_cannot_be_a_pass():
    job = Job("empty", "RIS", ".", "pytest", ["tests/missing.py"])
    completed = subprocess.CompletedProcess(
        args=["pytest"], returncode=0,
        stdout="0 passed in 0.01s\n", stderr="")

    result = parse_result(job, completed, 0.01)

    assert result["tests_run"] == 0
    assert result["status"] == "BLOCKED"


def test_junit_skip_evidence_keeps_nodeid_reason_and_individual_count():
    with tempfile.TemporaryDirectory() as directory:
        report = Path(directory) / "pytest.xml"
        report.write_text(
            '<testsuite><testcase classname="tests.test_a.TestA" name="test_one">'
            '<skipped message="requires optional service">context</skipped>'
            '</testcase><testcase classname="tests.test_a.TestA" name="test_two"/>'
            '</testsuite>', encoding="utf-8")
        assert pytest_skip_evidence(report) == [{
            "nodeid": "tests.test_a.TestA::test_one",
            "reason": "requires optional service", "count": 1,
        }]


def test_fixed_exact_node_allowlist_counts_and_profile_mapping():
    expected = {
        "MODULE_BUILD_9": ("MODULE_BUILD", 9, 1),
        "XREPO_CONTRACT_16": ("XREPO_CONTRACT", 16, 4),
        "XREPO_E2E_39": ("XREPO_E2E", 39, 4),
    }
    for group, (profile, count, job_count) in expected.items():
        selected_profile, nodeids = unified.exact_node_group(group)
        assert (selected_profile, len(nodeids), len(set(nodeids))) == (profile, count, count)
        jobs = unified.exact_node_jobs(group, Path("isolated-mays-source"))
        selected = {arg for job in jobs for arg in job.args if "::" in arg}
        assert selected == {unified.pytest_node_argument(nodeid) for nodeid in nodeids}
        assert len(jobs) == job_count and all(job.kind == "pytest" for job in jobs)
        if group.startswith("XREPO_"):
            assert all(job.python_path.endswith("lambda" + os.sep + "src") for job in jobs)
            assert all(job.mays_source for job in jobs)


def test_unknown_exact_node_group_is_rejected():
    import pytest
    with pytest.raises(ValueError, match="unknown exact-node group"):
        unified.exact_node_group("LIVE")


def test_junit_node_result_capture_preserves_each_outcome_and_reason():
    with tempfile.TemporaryDirectory() as directory:
        report = Path(directory) / "nodes.xml"
        report.write_text(
            '<testsuite><testcase classname="tests.test_a.TestA" name="test_ok"/>'
            '<testcase classname="tests.test_a.TestA" name="test_skip">'
            '<skipped message="missing approved fixture"/></testcase>'
            '<testcase classname="tests.test_a.TestA" name="test_fail">'
            '<failure message="assertion mismatch">details</failure></testcase></testsuite>',
            encoding="utf-8")
        assert unified.pytest_node_evidence(report) == [
            {"nodeid": "tests.test_a.TestA::test_ok", "status": "PASS", "reason": ""},
            {"nodeid": "tests.test_a.TestA::test_skip", "status": "SKIP", "reason": "missing approved fixture"},
            {"nodeid": "tests.test_a.TestA::test_fail", "status": "FAIL", "reason": "assertion mismatch"},
        ]


def test_junit_reports_reject_entity_expansion():
    with tempfile.TemporaryDirectory() as directory:
        report = Path(directory) / "results.xml"
        report.write_text(
            '<!DOCTYPE testsuite [<!ENTITY x "expanded">]>'
            '<testsuite><testcase name="case"><failure>&x;</failure>'
            '</testcase></testsuite>', encoding="utf-8")

        with pytest.raises(EntitiesForbidden):
            unified.pytest_node_evidence(report)


def test_native_profile_is_native_only():
    jobs = profile_jobs("RIS_NATIVE", Path("missing-mays"))
    assert [job.key for job in jobs] == ["ris_native"]
    assert all(not job.mays_source for job in jobs)


def test_workflow_native_dispatch_excludes_monolithic_gate_and_uploads_evidence():
    workflow = yaml.safe_load(Path(".github/workflows/mays-compatibility-qa.yml").read_text())
    default_condition = "${{ inputs.native_only != true && (github.event_name != 'workflow_dispatch' || inputs.exact_node_group == 'NONE') }}"
    assert workflow["jobs"]["security-qa"]["if"] == default_condition
    assert workflow["jobs"]["pinned-local-qa"]["if"] == default_condition
    native = workflow["jobs"]["native-only-qa"]
    assert native["if"] == "${{ inputs.native_only == true }}"
    commands = "\n".join(step.get("run", "") for step in native["steps"])
    assert "RIS_NATIVE" in commands
    assert "UPGRADE_GATE" not in commands
    assert "MO_ORDERS_SRC" in native["env"] and native["env"]["MO_ORDERS_SRC"] == ""


def test_workflow_exact_group_is_additive_isolated_and_artifact_backed():
    workflow = yaml.safe_load(Path(".github/workflows/mays-compatibility-qa.yml").read_text())
    jobs = workflow["jobs"]
    default_condition = "${{ inputs.native_only != true && (github.event_name != 'workflow_dispatch' || inputs.exact_node_group == 'NONE') }}"
    assert jobs["security-qa"]["if"] == default_condition
    assert jobs["pinned-local-qa"]["if"] == default_condition
    exact = jobs["exact-node-qa"]
    assert exact["if"] == "${{ inputs.exact_node_group != 'NONE' && inputs.native_only != true && (github.ref != 'refs/heads/main' || inputs.ris_source_sha == github.sha) }}"
    checkouts = [step for step in exact["steps"] if step.get("uses") == "actions/checkout@v4"]
    assert [step["name"] for step in checkouts] == [
        "Checkout exact workflow harness", "Checkout exact RIS test source",
    ]
    assert checkouts[1]["with"]["ref"] == "${{ inputs.ris_source_sha }}"
    assert checkouts[1]["with"]["path"] == "_ris_source"
    commands = "\n".join(step.get("run", "") for step in exact["steps"])
    assert "--exact-node-group" in commands
    assert "--ris-source-root" in commands
    assert "UPGRADE_GATE" not in commands and "LIVE" not in commands
    upload = next(step for step in exact["steps"] if step.get("uses", "").startswith("actions/upload-artifact"))
    assert "${{ runner.temp }}/qa/" in upload["with"]["path"]
    triggers = workflow.get("on", workflow.get(True))
    assert "ris_source_sha" in triggers["workflow_dispatch"]["inputs"]
