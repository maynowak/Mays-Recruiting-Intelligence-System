import subprocess

import pytest

from installer.agent_install import AgentInstallError, _validate_privacy_test_args
from scripts.unified_tests import Job, child_environment, parse_result


@pytest.mark.parametrize("args", [
    ["-k", "not executes_through_existing_agent_body"],
    ["-k", "TestAddition and not test_success"],
    ["--ignore", "tests/test_sensitive.py"],
    ["--deselect", "tests/test_sensitive.py::test_gate"],
    ["-m", "not integration"],
])
def test_evidence_selection_rejects_suppressing_arguments(args):
    with pytest.raises(AgentInstallError):
        _validate_privacy_test_args("synthetic-agent", args)


@pytest.mark.parametrize("args", [
    [],
    ["-k", "TestCvParserAgent"],
    ["--keyword", "TestJobParserAgent"],
])
def test_evidence_selection_allows_explicit_package_scope(args):
    _validate_privacy_test_args("synthetic-agent", args)


def test_privacy_evidence_job_uses_shared_runner_job_schema():
    job = Job(
        "addition-agent", "RIS", ".", "pytest", [],
        allows_scoped_deselection=False,
    )
    assert job.key == "addition-agent"
    assert job.allows_scoped_deselection is False


def test_shared_runner_reports_pytest_test_count_for_privacy_evidence():
    job = Job("addition-agent", "RIS", ".", "pytest", [])
    result = parse_result(
        job,
        subprocess.CompletedProcess(
            ["pytest"], 0, stdout="102 passed, 1 warning in 0.64s\n", stderr=""),
        0.64,
    )
    assert result["status"] == "PASS"
    assert result["tests_run"] == 102


def test_synthetic_privacy_opt_in_is_scoped_to_isolated_ris_jobs(tmp_path):
    base = {
        "RIS_PRIVACY_LOCAL_SYNTHETIC": "1",
        "RIS_PRIVACY_NETWORK_DISABLED": "1",
    }
    xrepo = Job("xrepo_e2e", "RIS", ".", "pytest", [], mays_source=True)
    env = child_environment(
        base, xrepo, mays_source=tmp_path, module_dir=None, module_sha="",
        source_commit="", sandbox_dir=tmp_path,
    )
    assert env["RIS_PRIVACY_LOCAL_SYNTHETIC"] == "1"
    assert env["RIS_PRIVACY_NETWORK_DISABLED"] == "1"
    native = child_environment(
        base, Job("native", "RIS", ".", "pytest", []),
        mays_source=tmp_path, module_dir=None, module_sha="", source_commit="",
        sandbox_dir=tmp_path,
    )
    assert native["RIS_PRIVACY_LOCAL_SYNTHETIC"] == "1"
    assert native["RIS_PRIVACY_NETWORK_DISABLED"] == "1"
    provider = child_environment(
        base, Job("provider", "MAYS_ORDERS", ".", "pytest", []),
        mays_source=tmp_path, module_dir=None, module_sha="", source_commit="",
        sandbox_dir=tmp_path,
    )
    assert "RIS_PRIVACY_LOCAL_SYNTHETIC" not in provider
    assert "RIS_PRIVACY_NETWORK_DISABLED" not in provider
