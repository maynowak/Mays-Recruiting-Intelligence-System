import subprocess
from pathlib import Path
import tempfile
import yaml

from scripts.unified_tests import Job, parse_result, profile_jobs, pytest_skip_evidence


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


def test_native_profile_is_native_only():
    jobs = profile_jobs("RIS_NATIVE", Path("missing-mays"))
    assert [job.key for job in jobs] == ["ris_native"]
    assert all(not job.mays_source for job in jobs)


def test_workflow_native_dispatch_excludes_monolithic_gate_and_uploads_evidence():
    workflow = yaml.safe_load(Path(".github/workflows/mays-compatibility-qa.yml").read_text())
    assert workflow["jobs"]["security-qa"]["if"] == "${{ inputs.native_only != true }}"
    assert workflow["jobs"]["pinned-local-qa"]["if"] == "${{ inputs.native_only != true }}"
    native = workflow["jobs"]["native-only-qa"]
    assert native["if"] == "${{ inputs.native_only == true }}"
    commands = "\n".join(step.get("run", "") for step in native["steps"])
    assert "RIS_NATIVE" in commands
    assert "UPGRADE_GATE" not in commands
    assert "MO_ORDERS_SRC" in native["env"] and native["env"]["MO_ORDERS_SRC"] == ""
