"""One-run pytest-only activation for the Addition evidence bootstrap.

The permit is an HMAC attestation, not PrivacyEvidence. This module is loaded
only by the explicitly selected pytest child and is outside deployable bundles.
It is never imported by the productive eligibility or evidence-loader paths.
"""

from __future__ import annotations

import hashlib
import hmac
import json
import os
import re
import shutil
import subprocess
import time
from pathlib import Path
from typing import Any


ACTIVATION_ENV = "RIS_TEST_BOOTSTRAP_ATTESTATION"
KEY_ENV = "RIS_TEST_BOOTSTRAP_KEY"
SCHEMA = "RIS-PRIVACY-TEST-ACTIVATION/1"
PURPOSE = "isolated-addition-evidence-bootstrap"
MAX_AGE_SECONDS = 300
ACTIVATION_TEST_IDS = frozenset({
    "tests/test_addition_agent.py::TestAdditionRegistration::test_executes_through_existing_agent_body",
    "tests/test_addition_agent.py::TestAdditionRegistration::test_body_routes_by_capability_without_agent_id",
})
_BINDING_KEYS = frozenset({
    "package", "manifest_path", "manifest_sha256", "contract_path",
    "contract_file_sha256", "contract_sha256", "source_paths", "source_sha256",
    "test_paths", "test_args", "test_selection_sha256", "pytest_args",
    "activation_test_ids", "artifact_path", "artifact_sha256", "bootstrap_path",
    "bootstrap_sha256", "candidate_commit",
})
_used_nonces: set[str] = set()
_active: dict[str, Any] = {}


def _canonical(value: Any) -> bytes:
    return json.dumps(value, sort_keys=True, separators=(",", ":"),
                      ensure_ascii=False).encode("utf-8")


def sign_attestation(bindings: dict[str, Any], key: bytes, *, test_pid: int,
                     issued_at: int | None = None, nonce: str | None = None) -> dict[str, Any]:
    """Sign a short-lived permit in the installer parent process."""
    if len(key) < 32 or set(bindings) != _BINDING_KEYS:
        raise ValueError("invalid bootstrap signing key or binding schema")
    issued = int(time.time() if issued_at is None else issued_at)
    token = {
        "schema": SCHEMA, "purpose": PURPOSE, "test_pid": test_pid,
        "issued_at": issued, "expires_at": issued + MAX_AGE_SECONDS,
        "nonce": nonce or os.urandom(16).hex(), "bindings": bindings,
    }
    if not re.fullmatch(r"[0-9a-f]{32}", token["nonce"]):
        raise ValueError("invalid nonce")
    token["signature"] = hmac.new(key, _canonical(token), hashlib.sha256).hexdigest()
    return token


def verify_attestation(token: Any, key: bytes | None, bindings: dict[str, Any], *,
                       test_pid: int, now: int | None = None,
                       used_nonces: set[str] | None = None) -> tuple[bool, str]:
    """Verify all trust properties and consume the nonce exactly once."""
    if not isinstance(token, dict) or key is None or len(key) < 32:
        return False, "missing"
    fields = {"schema", "purpose", "test_pid", "issued_at", "expires_at",
              "nonce", "bindings", "signature"}
    if set(token) != fields or set(bindings) != _BINDING_KEYS:
        return False, "malformed"
    if token["schema"] != SCHEMA or token["purpose"] != PURPOSE:
        return False, "scope-mismatch"
    nonce = token["nonce"]
    if not isinstance(nonce, str) or not re.fullmatch(r"[0-9a-f]{32}", nonce):
        return False, "malformed"
    unsigned = {name: value for name, value in token.items() if name != "signature"}
    expected_sig = hmac.new(key, _canonical(unsigned), hashlib.sha256).hexdigest()
    if not isinstance(token["signature"], str) or not hmac.compare_digest(
            token["signature"], expected_sig):
        return False, "manipulated"
    if token["test_pid"] != test_pid:
        return False, "process-mismatch"
    issued, expires = token["issued_at"], token["expires_at"]
    if (not isinstance(issued, int) or isinstance(issued, bool)
            or not isinstance(expires, int) or isinstance(expires, bool)):
        return False, "malformed"
    current = int(time.time() if now is None else now)
    if issued > current + 5 or expires <= current or expires <= issued \
            or expires - issued > MAX_AGE_SECONDS:
        return False, "stale"
    if token["bindings"] != bindings:
        return False, "binding-mismatch"
    seen = _used_nonces if used_nonces is None else used_nonces
    if nonce in seen:
        return False, "reused"
    seen.add(nonce)
    return True, "valid"


def _sha(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def _content_sha(paths: list[Path], root: Path) -> str:
    digest = hashlib.sha256()
    for path in sorted(set(paths), key=lambda item: item.as_posix()):
        path = path.resolve()
        if root not in path.parents or not path.is_file():
            raise ValueError("bootstrap input missing or outside repository")
        digest.update(path.relative_to(root).as_posix().encode())
        digest.update(b"\0")
        digest.update(path.read_bytes())
        digest.update(b"\0")
    return digest.hexdigest()


def _verify_live_bindings(token: dict, config) -> dict:
    """Derive bindings again from files and the actual pytest invocation."""
    import yaml
    from agents.ecosystem.privacy_contract import declaration_digest, declaration_from_mapping

    root = Path(__file__).resolve().parents[1]
    raw = token.get("bindings")
    if not isinstance(raw, dict) or raw.get("package") != "addition-agent":
        raise ValueError("unexpected package")
    manifest_path = root / "agent-installations/addition-agent/manifest.yaml"
    manifest = yaml.safe_load(manifest_path.read_text(encoding="utf-8")) or {}
    privacy = manifest.get("privacy") or {}
    contract_path = root / "agent-installations/addition-agent" / privacy["contractPath"]
    artifact_path = root / privacy["evidenceArtifact"]
    sources, tests = privacy["sourcePaths"], privacy["testPaths"]
    test_args = privacy.get("testArgs", [])
    expected_cli = ["-p", "installer.privacy_test_bootstrap", "-q", "-ra",
                    *test_args, *tests]
    actual_cli = [str(arg) for arg in config.invocation_params.args]
    if actual_cli != expected_cli or test_args:
        raise ValueError("pytest arguments differ from complete manifest selection")
    selected = {Path(str(path)).resolve() for path in config.args}
    if selected != {(root / name).resolve() for name in tests}:
        raise ValueError("pytest selected paths differ from manifest")
    if raw.get("activation_test_ids") != sorted(ACTIVATION_TEST_IDS):
        raise ValueError("activation scope mismatch")
    if (raw.get("manifest_path") != manifest_path.relative_to(root).as_posix()
            or raw.get("contract_path") != contract_path.relative_to(root).as_posix()
            or raw.get("artifact_path") != artifact_path.relative_to(root).as_posix()
            or raw.get("source_paths") != sources or raw.get("test_paths") != tests
            or raw.get("test_args") != test_args or raw.get("pytest_args") != actual_cli):
        raise ValueError("manifest-bound selection mismatch")
    bootstrap_path = Path(__file__).resolve()
    if (raw.get("bootstrap_path") != bootstrap_path.relative_to(root).as_posix()
            or raw.get("bootstrap_sha256") != _sha(bootstrap_path)):
        raise ValueError("bootstrap plugin digest mismatch")
    git_executable = shutil.which("git")
    if not git_executable:
        raise ValueError("Git executable is unavailable")
    git_path = Path(git_executable).resolve()
    if not git_path.is_file():
        raise ValueError("resolved Git executable is not a file")
    head = subprocess.run([str(git_path), "rev-parse", "HEAD"], cwd=root,
                          capture_output=True, text=True, check=True).stdout.strip()
    if head != raw.get("candidate_commit"):
        raise ValueError("candidate commit changed after attestation")
    contract_data = json.loads(contract_path.read_text(encoding="utf-8"))
    declaration = declaration_from_mapping(contract_data)
    selection = {"paths": tests, "args": test_args}
    selection_sha = hashlib.sha256(_canonical(selection)).hexdigest()
    source_files = [root / name for name in sources]
    test_files = [root / name for name in tests]
    return {
        "package": "addition-agent",
        "manifest_path": manifest_path.relative_to(root).as_posix(),
        "manifest_sha256": _sha(manifest_path),
        "contract_path": contract_path.relative_to(root).as_posix(),
        "contract_file_sha256": _sha(contract_path),
        "contract_sha256": declaration_digest(declaration),
        "source_paths": sources,
        "source_sha256": _content_sha([manifest_path, contract_path,
                                        *source_files, *test_files], root),
        "test_paths": tests, "test_args": test_args,
        "test_selection_sha256": selection_sha,
        "pytest_args": actual_cli,
        "activation_test_ids": sorted(ACTIVATION_TEST_IDS),
        "artifact_path": artifact_path.relative_to(root).as_posix(),
        "artifact_sha256": _sha(artifact_path),
        "bootstrap_path": bootstrap_path.relative_to(root).as_posix(),
        "bootstrap_sha256": _sha(bootstrap_path),
        "candidate_commit": raw.get("candidate_commit"),
    }


def pytest_configure(config) -> None:
    global _active
    token_raw = os.environ.pop(ACTIVATION_ENV, None)
    key_raw = os.environ.pop(KEY_ENV, None)
    if not token_raw or not key_raw:
        raise RuntimeError("one-run test attestation required")
    try:
        token = json.loads(token_raw)
        key = bytes.fromhex(key_raw)
        expected = _verify_live_bindings(token, config)
    except Exception as exc:
        raise RuntimeError("test bootstrap binding verification failed") from exc
    ok, reason = verify_attestation(token, key, expected, test_pid=os.getpid())
    if not ok:
        raise RuntimeError(f"test bootstrap rejected: {reason}")
    if (os.environ.get("RIS_PRIVACY_LOCAL_SYNTHETIC") != "1"
            or os.environ.get("RIS_PRIVACY_NETWORK_DISABLED") != "1"
            or "MO_ORDERS_SRC" in os.environ
            or any(name.startswith("AWS_") for name in os.environ)):
        raise RuntimeError("bootstrap process isolation requirements not met")

    from agents.ecosystem.privacy_contract import declaration_from_mapping
    from agents.ecosystem import eligibility as eligibility_module
    from agents.addition_agent import ADDITION_AGENT_ID, ADDITION_CAPABILITY
    import agents.addition_agent.registry as addition_registry
    import agents.agent_body.executor as executor_module

    package = Path(__file__).resolve().parents[1] / "agent-installations/addition-agent"
    declaration = declaration_from_mapping(json.loads(
        (package / "privacy-contract.json").read_text(encoding="utf-8")))
    if declaration.capability != ADDITION_CAPABILITY or not declaration.synthetic_scope_only:
        raise RuntimeError("only synthetic Addition policy may use bootstrap")
    original_loader = addition_registry._load_local_privacy_material
    original_authorize = executor_module.authorize_direct_work_item
    _active = {"test_pid": token["test_pid"], "expires_at": token["expires_at"],
               "declaration": declaration, "package": package,
               "original_loader": original_loader,
               "original_authorize": original_authorize}

    def in_memory_declaration_only():
        # This is policy for the test descriptor, never evidence.
        return declaration, None, expected["source_sha256"], expected["artifact_sha256"]

    def test_only_authorize(registry, work_item):
        if _active["original_authorize"](registry, work_item):
            return True
        if (not _active or os.getpid() != _active["test_pid"]
                or time.time() >= _active["expires_at"]):
            return False
        # The activation is limited to the two original tests that exercise
        # normal AgentBody admission. Every other test remains fail-closed.
        current_node = getattr(config, "_ris_current_nodeid", None)
        if current_node not in ACTIVATION_TEST_IDS:
            return False
        if (not isinstance(work_item, dict)
                or work_item.get("capability") != ADDITION_CAPABILITY
                or work_item.get("agentId") not in (None, ADDITION_AGENT_ID)):
            return False
        matches = registry.list_by_capability(ADDITION_CAPABILITY)
        if len(matches) != 1:
            return False
        descriptor = matches[0]
        if (descriptor.agent_id != ADDITION_AGENT_ID
                or descriptor.privacy_declarations.get(ADDITION_CAPABILITY) != declaration):
            return False
        # Confirm the ordinary gate denies for exactly missing evidence; do
        # not alter Eligibility or make the descriptor runtime-eligible.
        check = eligibility_module.check_eligibility(
            descriptor.agent_id, descriptor, capability=ADDITION_CAPABILITY,
            tenant_id=work_item.get("tenantId"), user_id=work_item.get("userId"))
        return (not check.eligible and check.reasons == ["PRIVACY_EVIDENCE_MISSING"])

    addition_registry._load_local_privacy_material = in_memory_declaration_only
    executor_module.authorize_direct_work_item = test_only_authorize


def pytest_collection_finish(session) -> None:
    nodeids = {item.nodeid for item in session.items}
    if not ACTIVATION_TEST_IDS.issubset(nodeids):
        raise RuntimeError("required Addition bootstrap tests were not collected")
    # Require the exact three original manifest-selected files and no extras.
    expected = {Path(__file__).resolve().parents[1] / path for path in (
        "tests/test_addition_agent.py",
        "agent-installations/addition-agent/tests/test_addition_privacy_contract.py",
        "tests/test_privacy_capability_boundary.py",
        "tests/test_privacy_bootstrap_boundary.py",
    )}
    if {item.path.resolve() for item in session.items} != {p.resolve() for p in expected}:
        raise RuntimeError("bootstrap test collection differs from manifest selection")


def pytest_deselected(items) -> None:
    if items:
        raise RuntimeError("bootstrap forbids deselected tests")


def pytest_runtest_setup(item) -> None:
    if _active:
        item.config._ris_current_nodeid = item.nodeid


def pytest_runtest_teardown(item, nextitem) -> None:
    if hasattr(item.config, "_ris_current_nodeid"):
        del item.config._ris_current_nodeid


def pytest_unconfigure(config) -> None:
    global _active
    try:
        import agents.addition_agent.registry as addition_registry
        import agents.agent_body.executor as executor_module
        if _active.get("original_loader") is not None:
            addition_registry._load_local_privacy_material = _active["original_loader"]
        if _active.get("original_authorize") is not None:
            executor_module.authorize_direct_work_item = _active["original_authorize"]
    finally:
        _active = {}
        os.environ.pop(ACTIVATION_ENV, None)
        os.environ.pop(KEY_ENV, None)
