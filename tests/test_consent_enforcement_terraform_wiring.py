from pathlib import Path
import re


ROOT = Path(__file__).resolve().parents[1]


def _text(path):
    return (ROOT / path).read_text(encoding="utf-8")


def test_rollout_flags_are_wired_end_to_end_and_default_off():
    root_variables = _text("terraform/variables.tf")
    root_module = _text("terraform/main.tf")
    module_variables = _text("terraform/modules/lambda/variables.tf")
    lambda_environment = _text("terraform/modules/lambda/main.tf")

    flags = {
        "cv_storage_consent_enforced": "CV_STORAGE_CONSENT_ENFORCED",
        "search_profile_storage_consent_enforced": "SEARCH_PROFILE_STORAGE_CONSENT_ENFORCED",
        "consent_notice_state_enforced": "CONSENT_NOTICE_STATE_ENFORCED",
    }
    for variable, environment_name in flags.items():
        for declarations in (root_variables, module_variables):
            match = re.search(
                rf'variable\s+"{variable}"\s*\{{([^}}]*)\}}', declarations, re.S
            )
            assert match, f"missing Terraform variable {variable}"
            assert re.search(r"\bdefault\s*=\s*false\b", match.group(1))
        assert re.search(rf"{variable}\s*=\s*var\.{variable}", root_module)
        assert re.search(
            rf'{environment_name}\s*=\s*var\.{variable}\s*\?\s*"true"\s*:\s*"false"',
            lambda_environment,
        )


def test_application_consent_remains_default_off():
    source = _text("terraform/variables.tf")
    match = re.search(
        r'variable\s+"application_consent_enforced"\s*\{([^}]*)\}', source, re.S
    )
    assert match
    assert re.search(r"\bdefault\s*=\s*false\b", match.group(1))
