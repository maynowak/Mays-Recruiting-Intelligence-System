import pytest

from installer.agent_install import AgentInstallError, _validate_privacy_test_args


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
