"""Adversarial tests for the isolated Addition test activation attestation."""

import json
from pathlib import Path
from zipfile import ZipFile

from installer.agent_install import _git_command
import installer.privacy_test_bootstrap as plugin
from agents.ecosystem.privacy_contract import privacy_source_digest


KEY = b"k" * 32
TEST_PID = 12345
BINDINGS = {
    "package": "addition-agent", "manifest_path": "agent-installations/addition-agent/manifest.yaml",
    "manifest_sha256": "a" * 64, "contract_path": "agent-installations/addition-agent/privacy-contract.json",
    "contract_file_sha256": "b" * 64, "contract_sha256": "c" * 64,
    "source_paths": ["agents/addition_agent/agent.py"], "source_sha256": "d" * 64,
    "test_paths": ["tests/test_addition_agent.py"], "test_args": [],
    "test_selection_sha256": "e" * 64,
    "pytest_args": ["-p", "installer.privacy_test_bootstrap", "-q", "-ra", "tests/test_addition_agent.py"],
    "activation_test_ids": [
        "tests/test_addition_agent.py::TestAdditionRegistration::test_body_routes_by_capability_without_agent_id",
        "tests/test_addition_agent.py::TestAdditionRegistration::test_executes_through_existing_agent_body",
    ], "artifact_path": "terraform/lambda.zip", "artifact_sha256": "f" * 64,
    "bootstrap_path": "installer/privacy_test_bootstrap.py",
    "bootstrap_sha256": "0" * 64, "candidate_commit": "1" * 40,
}


def test_missing_attestation_fails_closed():
    assert plugin.verify_attestation(None, KEY, BINDINGS, test_pid=TEST_PID) == (False, "missing")
    assert plugin.verify_attestation({}, None, BINDINGS, test_pid=TEST_PID) == (False, "missing")


def test_source_digest_is_checkout_and_order_independent_but_content_sensitive(tmp_path):
    first = tmp_path / "a" / "source.py"
    second = tmp_path / "b" / "test_source.py"
    first.parent.mkdir()
    second.parent.mkdir()
    first.write_bytes(b"value = 1\r\n")
    second.write_bytes(b"assert value == 1\n")

    crlf_digest = privacy_source_digest([first, second, first], tmp_path)
    first.write_bytes(b"value = 1\n")
    lf_digest = privacy_source_digest([second, first], tmp_path)
    assert crlf_digest == lf_digest

    second.write_bytes(b"assert value == 2\n")
    assert privacy_source_digest([first, second], tmp_path) != lf_digest

    outside = tmp_path.parent / "outside.py"
    outside.write_text("value = 1\n", encoding="utf-8")
    try:
        try:
            privacy_source_digest([outside], tmp_path)
        except ValueError as exc:
            assert "unsafe" in str(exc)
        else:
            raise AssertionError("out-of-root digest input was accepted")
    finally:
        outside.unlink(missing_ok=True)


def test_git_commands_use_a_resolved_executable_not_a_partial_path(monkeypatch, tmp_path):
    import installer.agent_install as agent_install

    executable = tmp_path / "git.exe"
    executable.write_bytes(b"test executable placeholder")
    monkeypatch.setattr(agent_install.shutil, "which", lambda name: str(executable))
    assert _git_command("rev-parse", "HEAD") == [
        str(executable.resolve()), "rev-parse", "HEAD",
    ]


def test_manipulated_and_mismatched_attestations_fail_closed():
    token = plugin.sign_attestation(BINDINGS, KEY, test_pid=TEST_PID, issued_at=1000)
    altered = json.loads(json.dumps(token))
    altered["bindings"]["artifact_sha256"] = "0" * 64
    assert plugin.verify_attestation(altered, KEY, BINDINGS, test_pid=TEST_PID,
                                     now=1001)[1] == "manipulated"
    changed = {**BINDINGS, "artifact_sha256": "0" * 64}
    assert plugin.verify_attestation(token, KEY, changed, test_pid=TEST_PID,
                                     now=1001)[1] == "binding-mismatch"


def test_stale_and_wrong_process_attestations_fail_closed():
    stale = plugin.sign_attestation(BINDINGS, KEY, test_pid=TEST_PID,
                                    issued_at=1000 - plugin.MAX_AGE_SECONDS - 1)
    assert plugin.verify_attestation(stale, KEY, BINDINGS, test_pid=TEST_PID,
                                     now=1000)[1] == "stale"
    fresh = plugin.sign_attestation(BINDINGS, KEY, test_pid=TEST_PID, issued_at=1000)
    assert plugin.verify_attestation(fresh, KEY, BINDINGS, test_pid=TEST_PID + 1,
                                     now=1001)[1] == "process-mismatch"


def test_attestation_nonce_is_single_use():
    token = plugin.sign_attestation(BINDINGS, KEY, test_pid=TEST_PID, issued_at=1000,
                                    nonce="a" * 32)
    seen = set()
    assert plugin.verify_attestation(token, KEY, BINDINGS, test_pid=TEST_PID,
                                     now=1001, used_nonces=seen) == (True, "valid")
    assert plugin.verify_attestation(token, KEY, BINDINGS, test_pid=TEST_PID,
                                     now=1001, used_nonces=seen) == (False, "reused")


def test_productive_eligibility_does_not_consume_environment_attestation(monkeypatch):
    from agents.ecosystem.eligibility import check_eligibility
    from agents.ecosystem.privacy_contract import PRIVACY_CONTRACT_VERSION, declaration_from_mapping
    from agents.ecosystem.registry import AgentDescriptor, AgentStatus

    root = Path(__file__).resolve().parents[1]
    policy = declaration_from_mapping(json.loads((root / BINDINGS["contract_path"])
                                                  .read_text(encoding="utf-8")))
    token = plugin.sign_attestation(BINDINGS, KEY, test_pid=TEST_PID, issued_at=1000)
    monkeypatch.setenv("RIS_PRIVACY_LOCAL_SYNTHETIC", "1")
    monkeypatch.setenv("RIS_PRIVACY_NETWORK_DISABLED", "1")
    monkeypatch.setenv("RIS_TEST_BOOTSTRAP_ATTESTATION", json.dumps(token))
    monkeypatch.setenv("RIS_TEST_BOOTSTRAP_KEY", KEY.hex())
    descriptor = AgentDescriptor(
        agent_id="addition_agent", name="addition_agent", version="1.0.0",
        status=AgentStatus.ACTIVE, capabilities=[policy.capability],
        privacy_contract_version=PRIVACY_CONTRACT_VERSION,
        privacy_declarations={policy.capability: policy}, privacy_evidence={},
    )
    result = check_eligibility(descriptor.agent_id, descriptor,
                               capability=policy.capability)
    assert not result.eligible
    assert "PRIVACY_EVIDENCE_MISSING" in result.reasons


def test_pytest_teardown_drops_activation_and_restores_runtime_symbols(monkeypatch):
    import agents.addition_agent.registry as addition_registry
    import agents.agent_body.executor as executor_module

    loader = lambda: None
    authorizer = lambda registry, item: False
    monkeypatch.setattr(plugin, "_active", {
        "expires_at": 0, "original_loader": loader,
        "original_authorize": authorizer,
    })
    monkeypatch.setattr(addition_registry, "_load_local_privacy_material", lambda: "patched")
    monkeypatch.setattr(executor_module, "authorize_direct_work_item", lambda *_: True)
    monkeypatch.setenv(plugin.ACTIVATION_ENV, "one-run-token")
    monkeypatch.setenv(plugin.KEY_ENV, "one-run-key")

    plugin.pytest_unconfigure(None)

    assert addition_registry._load_local_privacy_material is loader
    assert executor_module.authorize_direct_work_item is authorizer
    assert plugin._active == {}
    assert plugin.ACTIVATION_ENV not in __import__("os").environ
    assert plugin.KEY_ENV not in __import__("os").environ


def test_deployable_artifact_excludes_bootstrap_plugin_and_tests():
    root = Path(__file__).resolve().parents[1]
    artifact = root / "terraform/lambda.zip"
    if not artifact.is_file():
        return
    with ZipFile(artifact) as archive:
        names = archive.namelist()
    assert not any(name.startswith("installer/privacy_test_bootstrap") for name in names)
    assert not any(name.startswith("tests/") for name in names)
