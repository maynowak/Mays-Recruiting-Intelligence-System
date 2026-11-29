import subprocess

from scripts.unified_tests import Job, parse_result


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
