import importlib.util
from pathlib import Path


MODULE = Path(__file__).parents[1] / "scripts" / "validate_release.py"
SPEC = importlib.util.spec_from_file_location("validate_release", MODULE)
validator = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(validator)


def test_current_unpublished_candidate_is_valid_read_only():
    assert validator.validate(check_git=False) == []


def test_semver_rejects_leading_zero_release_version():
    assert not validator.SEMVER.fullmatch("01.0.0")
