from scripts.git_mode_audit import audit_entries


def test_text_fixture_must_not_be_executable_in_git_index():
    result = audit_entries([
        "100755 abcdef 0\tscripts/parallel_tests.sh",
        "100755 123456 0\tsource/outputs/test.txt",
    ])
    assert result["tracked_executable_paths"] == [
        "scripts/parallel_tests.sh", "source/outputs/test.txt"]
    assert result["unexpected_executable_paths"] == ["source/outputs/test.txt"]
    assert result["passed"] is False


def test_allowlisted_executable_scripts_are_retained():
    result = audit_entries([
        "100755 abcdef 0\tscripts/parallel_tests.sh",
        "100755 123456 0\ttools/ris_admin/cli.py",
        "100644 deadbeef 0\tsource/outputs/test.txt",
    ])
    assert result["unexpected_executable_paths"] == []
    assert result["passed"] is True
