"""Minimal agent installation orchestrator.

This is orchestration only: it discovers versioned packages under
``agent-installations/``, validates their manifests/contracts, and records
explicit stage evidence. It does not create a second runtime, does not enable
agents, and never applies infrastructure without an explicit, separate gate.

Stages:
DISCOVER -> ANALYZE -> COMPATIBILITY -> RISK REVIEW -> PACKAGE ->
VALIDATE -> PLAN -> APPLY -> E2E -> HANDOFF
"""

from __future__ import annotations

import argparse
import hashlib
import json
import os
import re
import shutil
import sys
import subprocess
import tempfile
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Dict, List, Optional

from installer import agent_lifecycle as _lifecycle

STAGES = [
    "discover", "analyze", "compatibility", "risk-review", "package",
    "validate", "privacy-evidence", "plan", "apply", "e2e", "handoff",
]
# Lifecycle actions are owned by installer.agent_lifecycle (single source).
LIFECYCLE_ACTIONS = _lifecycle.ACTIONS
REQUIRED_FILES = (
    "manifest.yaml", "risks.md", "operations.md", "handoff.md",
    "lifecycle.yaml", "uninstall.md", "partner-bindings.md", "retention.md",
)
REQUIRED_DIRS = ("contracts", "tests")
REQUIRED_MANIFEST_KEYS = (
    "agentId", "capability", "sha", "transport", "resultBody", "ordersPin",
)
DEFAULT_ROOT = Path(__file__).resolve().parent.parent / "agent-installations"


class AgentInstallError(RuntimeError):
    """A package or stage could not be validated."""


def _git_command(*args: str) -> List[str]:
    """Resolve Git once per invocation; subprocesses never search PATH."""
    executable = shutil.which("git")
    if not executable:
        raise AgentInstallError("Git executable is unavailable")
    resolved = Path(executable).resolve()
    if not resolved.is_file():
        raise AgentInstallError("resolved Git executable is not a file")
    return [str(resolved), *args]


def _latest_input_commit(repo_root: Path, inputs: List[Path]) -> str:
    """Return the newest commit that changed any bound evidence input."""
    relative = []
    for path in inputs:
        resolved = path.resolve()
        if repo_root.resolve() not in resolved.parents:
            raise AgentInstallError("source provenance input is outside repository")
        relative.append(resolved.relative_to(repo_root.resolve()).as_posix())
    result = subprocess.run(
        _git_command("log", "-1", "--format=%H", "HEAD", "--", *sorted(set(relative))),
        cwd=repo_root, capture_output=True, text=True, check=True)
    commit = result.stdout.strip()
    if not re.fullmatch(r"[0-9a-f]{40}", commit):
        raise AgentInstallError("could not establish source-input commit provenance")
    return commit


def _now() -> str:
    return datetime.now(timezone.utc).isoformat()


def discover(root: Path) -> List[Path]:
    if not root.is_dir():
        raise AgentInstallError(f"package root not found: {root}")
    packages = sorted(p.parent for p in root.glob("*/manifest.yaml")
                      if not p.parent.name.startswith("_"))
    if not packages:
        raise AgentInstallError(f"no agent packages under {root}")
    return packages


def _read(path: Path) -> str:
    return path.read_text(encoding="utf-8")


def analyze(package: Path) -> Dict[str, Any]:
    manifest = package / "manifest.yaml"
    if not manifest.is_file():
        raise AgentInstallError(f"manifest.yaml missing in {package}")
    text = _read(manifest)
    missing = [key for key in REQUIRED_MANIFEST_KEYS if f"{key}:" not in text]
    if missing:
        raise AgentInstallError(
            f"manifest {manifest} misses required keys: {missing}")
    return {"package": str(package), "manifest": text}


def compatibility(package: Path, info: Dict[str, Any]) -> Dict[str, Any]:
    text = info["manifest"]
    for required in ("transport: \"1\"", "resultBody:", "ordersPin:"):
        if required not in text:
            raise AgentInstallError(
                f"{package.name}: manifest is not Transport V1 compatible "
                f"(missing {required!r})")
    return {"transport": "1", "ordersPin": _value(text, "ordersPin")}


def risk_review(package: Path) -> Dict[str, Any]:
    risks = package / "risks.md"
    if not risks.is_file():
        raise AgentInstallError(f"{package.name}: risks.md missing")
    body = _read(risks)
    if "Stop conditions" not in body and "stop" not in body.lower():
        raise AgentInstallError(
            f"{package.name}: risks.md has no stop conditions")
    return {"risks": str(risks)}


def package_check(package: Path) -> Dict[str, Any]:
    missing = [name for name in REQUIRED_FILES if not (package / name).is_file()]
    missing += [name for name in REQUIRED_DIRS if not (package / name).is_dir()]
    if missing:
        raise AgentInstallError(
            f"{package.name}: package incomplete, missing {missing}")
    return {"files": sorted(p.name for p in package.iterdir())}


def validate(package: Path, info: Dict[str, Any]) -> Dict[str, Any]:
    compatibility(package, info)
    package_check(package)
    risk_review(package)
    for key in ("sha", "ordersPin"):
        value = _value(info["manifest"], key)
        if not re.fullmatch(r"[0-9a-f]{40}", value or ""):
            raise AgentInstallError(
                f"{package.name}: {key} must be a full 40-char lowercase git "
                f"SHA, got {value!r}")
    privacy = _privacy_inputs(package, info)
    return {"validated": True, "agentId": _value(info["manifest"], "agentId")}


def _privacy_inputs(package: Path, info: Dict[str, Any]) -> tuple[dict, dict, Path]:
    """Load a package privacy declaration; a manifest alone is not evidence."""
    try:
        import yaml
        manifest_data = yaml.safe_load(info["manifest"])
    except Exception as exc:
        raise AgentInstallError(f"{package.name}: invalid YAML manifest: {exc}") from exc
    privacy = (manifest_data or {}).get("privacy")
    if not isinstance(privacy, dict):
        raise AgentInstallError(f"{package.name}: privacy declaration missing")
    contract_name = privacy.get("contractPath")
    tests = privacy.get("testPaths")
    sources = privacy.get("sourcePaths")
    test_args = privacy.get("testArgs", [])
    if (not isinstance(contract_name, str) or not contract_name
            or not isinstance(tests, list) or not tests
            or not isinstance(sources, list) or not sources
            or not isinstance(test_args, list)
            or any(not isinstance(arg, str) for arg in test_args)):
        raise AgentInstallError(
            f"{package.name}: privacy contractPath, testPaths and sourcePaths are required")
    _validate_privacy_test_args(package.name, test_args)
    contract_path = (package / contract_name).resolve()
    if package.resolve() not in contract_path.parents or not contract_path.is_file():
        raise AgentInstallError(f"{package.name}: privacy contract path is missing/unsafe")
    try:
        contract = json.loads(contract_path.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as exc:
        raise AgentInstallError(f"{package.name}: invalid privacy contract JSON: {exc}") from exc
    from agents.ecosystem.privacy_contract import (
        PRIVACY_CONTRACT_VERSION, declaration_from_mapping,
    )
    if privacy.get("contractVersion") != PRIVACY_CONTRACT_VERSION:
        raise AgentInstallError(f"{package.name}: unsupported privacy contract version")
    try:
        declaration = declaration_from_mapping(contract)
    except (TypeError, ValueError) as exc:
        raise AgentInstallError(f"{package.name}: invalid privacy contract fields: {exc}") from exc
    if declaration.capability != _value(info["manifest"], "capability"):
        raise AgentInstallError(f"{package.name}: privacy capability does not match manifest")
    if declaration.order_result_disposition not in {"forbidden", "reference-only", "allowlisted"}:
        raise AgentInstallError(f"{package.name}: invalid ORDER_RESULT disposition")
    repo_root = Path(__file__).resolve().parent.parent
    resolved_tests = [_resolve_repo_file(repo_root, value, package, "test") for value in tests]
    resolved_sources = [_resolve_repo_file(repo_root, value, package, "source") for value in sources]
    return privacy, contract, contract_path


def _validate_privacy_test_args(package_name: str, test_args: list[str]) -> None:
    """Reject pytest selectors that can silently exclude failing required tests."""
    if not test_args:
        return
    # Package-scoped names (e.g. TestCvParserAgent) are allowed when multiple
    # independent agents share one original test module. All other pytest
    # arguments are denied so --ignore/--deselect/markers/-k boolean expressions
    # cannot silently remove failing required tests from evidence.
    if (len(test_args) != 2 or test_args[0] not in {"-k", "--keyword"}
            or not re.fullmatch(r"[A-Za-z_][A-Za-z0-9_]*", test_args[1])
            or test_args[1].lower() in {"not", "and", "or"}):
        raise AgentInstallError(
            f"{package_name}: privacy testArgs allow only one positive class/test selector")


def _resolve_repo_file(repo_root: Path, value: Any, package: Path, label: str) -> Path:
    if not isinstance(value, str) or not value:
        raise AgentInstallError(f"{package.name}: invalid privacy {label} path")
    path = (repo_root / value).resolve()
    if repo_root not in path.parents or not path.is_file():
        raise AgentInstallError(f"{package.name}: privacy {label} file missing/unsafe: {value}")
    return path


def _content_digest(files: List[Path], repo_root: Path) -> str:
    from agents.ecosystem.privacy_contract import privacy_source_digest
    return privacy_source_digest(files, repo_root)


def _evidence_snapshot(repo_root: Path) -> Dict[str, str]:
    """Hash every current package evidence file before an isolated test run."""
    result = {}
    for package in sorted((repo_root / "agent-installations").glob("*")):
        if not package.is_dir():
            continue
        for name in ("privacy-evidence.json", "privacy-test-report.json"):
            path = package / name
            if path.is_file():
                result[path.relative_to(repo_root).as_posix()] = hashlib.sha256(
                    path.read_bytes()).hexdigest()
    return result


def _assert_existing_evidence_is_preserved(
    repo_root: Path, snapshot: Dict[str, str],
) -> None:
    """Reject test-time writes and replacement of evidence not tied to a baseline."""
    current = _evidence_snapshot(repo_root)
    if current != snapshot:
        raise AgentInstallError("privacy evidence files changed during test execution")
    backup_manifest = os.environ.get("RIS_PRIVACY_EVIDENCE_BACKUP_MANIFEST")
    backup_hashes: Dict[str, str] = {}
    if backup_manifest:
        try:
            backup = json.loads(Path(backup_manifest).read_text(encoding="utf-8"))
            backup_hashes = {item["path"]: item["sha256"]
                             for item in backup["files"]}
        except (OSError, KeyError, TypeError, json.JSONDecodeError) as exc:
            raise AgentInstallError("invalid evidence backup manifest") from exc
    for relative, digest in snapshot.items():
        baseline = subprocess.run(
            _git_command("rev-parse", f"HEAD:{relative}"), cwd=repo_root,
            capture_output=True, text=True, check=False)
        working = subprocess.run(
            _git_command("hash-object", f"--path={relative}", relative),
            cwd=repo_root, capture_output=True, text=True, check=False)
        baseline_object = baseline.stdout.strip() if baseline.returncode == 0 else None
        working_object = working.stdout.strip() if working.returncode == 0 else None
        # Compare through Git's clean filters so core.autocrlf checkouts do not
        # look like replaced evidence. The in-process before/after snapshot
        # above remains a raw-byte comparison; external backup manifests retain
        # their existing raw SHA-256 binding.
        if (working_object != baseline_object
                and digest != backup_hashes.get(relative)):
            raise AgentInstallError(
                f"existing evidence lacks a verified HEAD/backup baseline: {relative}")


def _atomic_write(path: Path, data: bytes) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.NamedTemporaryFile(dir=path.parent, prefix=f".{path.name}.",
                                     delete=False) as stream:
        temporary = Path(stream.name)
        stream.write(data)
        stream.flush()
        os.fsync(stream.fileno())
    os.replace(temporary, path)


def _verify_candidate_evidence(
    *, repo_root: Path, package: Path, manifest_path: Path, contract_path: Path,
    source_files: List[Path], test_files: List[Path], source_sha: str,
    artifact_path: Path, artifact_sha: str, selection_sha: str,
    report_data: dict, report_bytes: bytes, evidence_data: dict,
) -> None:
    """Independently validate all candidate bindings before installation."""
    from agents.ecosystem.privacy_contract import (
        PRIVACY_CONTRACT_VERSION, PrivacyEvidence, declaration_digest,
        declaration_from_mapping, validate_capability_privacy,
    )
    report = json.loads(report_bytes)
    declaration = declaration_from_mapping(json.loads(
        contract_path.read_text(encoding="utf-8")))
    actual_source = _content_digest(
        [manifest_path, contract_path, *source_files, *test_files], repo_root)
    actual_artifact = hashlib.sha256(artifact_path.read_bytes()).hexdigest()
    expected_report = {
        "exitCode": 0, "sourceSha256": actual_source,
        "artifactSha256": actual_artifact,
        "testPaths": evidence_data["test_paths"],
        "testArgs": evidence_data["test_args"],
    }
    if (actual_source != source_sha or actual_artifact != artifact_sha
            or any(report.get(key) != value for key, value in expected_report.items())
            or hashlib.sha256(report_bytes).hexdigest()
               != evidence_data.get("test_report_sha256")):
        raise AgentInstallError("candidate report/source/artifact binding verification failed")
    integrity = report.get("testIntegrity") or {}
    scoped_deselection = report.get("deselectedTests", 0)
    allowed_scoped_deselection = bool(
        scoped_deselection
        and any(arg in {"-k", "--keyword"} for arg in evidence_data["test_args"])
        and integrity.get("allowed_scoped_deselected") == scoped_deselection
        and integrity.get("unexpected_deselected", 0) == 0)
    if (integrity.get("status") != "PASS" or integrity.get("tests_run", 0) < 1
            or any(integrity.get(key, 0) for key in (
                "failed", "skipped", "xfailed", "xpassed", "collection_errors",
                "unexpected_skipped", "unexpected_xfailed", "unexpected_deselected"))
            or report.get("requiredTestsSkipped")
            or (scoped_deselection and not allowed_scoped_deselection)):
        raise AgentInstallError("candidate report does not prove complete passing tests")
    evidence = PrivacyEvidence(**{
        name: evidence_data[name] for name in PrivacyEvidence.__dataclass_fields__
    })
    if (evidence.source_sha != actual_source
            or evidence.artifact_sha256 != actual_artifact
            or evidence.contract_sha256 != declaration_digest(declaration)
            or evidence.test_selection_sha256 != selection_sha
            or evidence.test_report_sha256 != hashlib.sha256(report_bytes).hexdigest()
            or evidence.contract_version != PRIVACY_CONTRACT_VERSION):
        raise AgentInstallError("candidate Build Evidence digest verification failed")
    validation = validate_capability_privacy(
        agent_id=evidence.agent_id, agent_version=evidence.agent_version,
        capability=evidence.capability, declaration=declaration, evidence=evidence,
        source_sha=actual_source, artifact_sha256=actual_artifact)
    if not validation.valid:
        raise AgentInstallError(
            f"candidate Build Evidence rejected by normal verifier: {validation.reason}")


def _stage_fingerprint(package: Path, repo_root: Path) -> str:
    files = [path for path in package.rglob("*") if path.is_file()
             and path.name not in {"install-status.json", "privacy-evidence.json",
                                   "privacy-test-report.json"}]
    manifest = package / "manifest.yaml"
    if manifest.is_file():
        try:
            import yaml
            privacy = (yaml.safe_load(manifest.read_text(encoding="utf-8")) or {}).get("privacy", {})
            for name in (privacy.get("contractPath"), *(privacy.get("sourcePaths") or []),
                         *(privacy.get("testPaths") or [])):
                if name:
                    path = (repo_root / name).resolve()
                    if repo_root in path.parents and path.is_file():
                        files.append(path)
        except Exception:
            # Invalid/missing references remain part of the current package
            # fingerprint and will be rejected by the stage validator.
            pass
    # Temporary package fixtures may live outside the RIS checkout. Keep their
    # fingerprint deterministic without weakening privacy-evidence provenance:
    # evidence generation/verification continues to use _content_digest, which
    # rejects every source path outside the repository root.
    repo_root = repo_root.resolve()
    package_root = package.resolve()
    keyed_files: dict[str, Path] = {}
    for path in files:
        resolved = path.resolve()
        if not resolved.is_file():
            raise AgentInstallError("package fingerprint input is missing")
        if resolved == repo_root or repo_root in resolved.parents:
            label = "repo/" + resolved.relative_to(repo_root).as_posix()
        elif resolved != package_root and package_root in resolved.parents:
            label = "package/" + resolved.relative_to(package_root).as_posix()
        else:
            raise AgentInstallError("package fingerprint input is outside its roots")
        keyed_files[label] = resolved
    digest = hashlib.sha256(b"RIS-AGENT-PACKAGE-FINGERPRINT/1\0")
    for label, path in sorted(keyed_files.items()):
        digest.update(label.encode("utf-8"))
        digest.update(b"\0")
        digest.update(path.read_bytes().replace(b"\r\n", b"\n"))
        digest.update(b"\0")
    return digest.hexdigest()


def generate_privacy_evidence(package: Path, artifact_path: Path) -> Dict[str, Any]:
    """Run declared original tests and bind their report to source/contract/artifact."""
    repo_root = Path(__file__).resolve().parent.parent
    info = analyze(package)
    privacy, contract, contract_path = _privacy_inputs(package, info)
    import yaml
    manifest_data = yaml.safe_load(info["manifest"])
    test_paths = manifest_data["privacy"]["testPaths"]
    test_args = manifest_data["privacy"].get("testArgs", [])
    source_paths = manifest_data["privacy"]["sourcePaths"]
    declared_artifact = (repo_root / manifest_data["privacy"]["evidenceArtifact"]).resolve()
    artifact_path = artifact_path.resolve()
    if artifact_path != declared_artifact:
        raise AgentInstallError("privacy evidence artifact must match manifest evidenceArtifact")
    build_command = [sys.executable, "lambda/build_zip.py", "--bundle", "agent"]
    build_result = subprocess.run(build_command, cwd=repo_root,
                                  capture_output=True, text=True, check=False)
    if build_result.returncode != 0 or not artifact_path.is_file():
        raise AgentInstallError("declared deterministic agent artifact build failed")
    try:
        import zipfile
        with zipfile.ZipFile(artifact_path) as archive:
            names = set(archive.namelist())
        required = {"agents/ecosystem/privacy_contract.py"}
        required.update(
            name for name in source_paths
            if name.startswith("agents/") and Path(name).suffix == ".py")
        if not required.issubset(names):
            raise AgentInstallError("built artifact omits declared agent/privacy runtime")
    except (OSError, zipfile.BadZipFile) as exc:
        raise AgentInstallError("built privacy evidence artifact is not a valid ZIP") from exc
    test_files = [_resolve_repo_file(repo_root, p, package, "test") for p in test_paths]
    source_files = [_resolve_repo_file(repo_root, p, package, "source") for p in source_paths]
    manifest_path = package / "manifest.yaml"
    source_sha = _content_digest(
        [manifest_path, contract_path, *source_files, *test_files], repo_root)
    selection = {"paths": test_paths, "args": test_args}
    selection_sha = hashlib.sha256(json.dumps(selection, sort_keys=True, separators=(",", ":"),
                                        ensure_ascii=False).encode()).hexdigest()
    # The only permitted bootstrap is Addition's isolated, synthetic test
    # cycle. All other packages continue through the ordinary pytest path.
    bootstrap = package.name == "addition-agent"
    plugin_args: list[str] = []
    env = dict(os.environ)
    if bootstrap:
        if test_args:
            raise AgentInstallError(
                "Addition bootstrap requires the complete manifest test selection")
        from installer.privacy_test_bootstrap import (
            ACTIVATION_TEST_IDS,
        )
        import zipfile
        with zipfile.ZipFile(artifact_path) as archive:
            archive_names = set(archive.namelist())
        if any(name.startswith("installer/privacy_test_bootstrap")
               or name.startswith("tests/") for name in archive_names):
            raise AgentInstallError(
                "test bootstrap plugin or test files leaked into deployable artifact")
        try:
            candidate_commit = subprocess.run(
                _git_command("rev-parse", "HEAD"), cwd=repo_root,
                capture_output=True, text=True, check=True).stdout.strip()
            if not re.fullmatch(r"[0-9a-f]{40}", candidate_commit):
                raise ValueError("invalid HEAD")
            committed_inputs = [manifest_path, contract_path, *source_files, *test_files]
            bootstrap_path = repo_root / "installer/privacy_test_bootstrap.py"
            committed_inputs.append(bootstrap_path)
            relative_inputs = [path.relative_to(repo_root).as_posix()
                               for path in committed_inputs]
            clean = subprocess.run(
                _git_command("diff", "--quiet", "HEAD", "--", *relative_inputs),
                cwd=repo_root, check=False)
            untracked = subprocess.run(
                _git_command("ls-files", "--error-unmatch", "--",
                             *relative_inputs), cwd=repo_root,
                capture_output=True, text=True,
                check=False)
            if clean.returncode != 0 or untracked.returncode != 0:
                raise AgentInstallError(
                    "bootstrap source/manifest/test inputs must be committed exactly")
            pytest_args = ["-p", "installer.privacy_test_bootstrap", "-q", "-ra",
                           *test_args, *test_paths]
            declaration = __import__(
                "agents.ecosystem.privacy_contract", fromlist=["declaration_from_mapping"]
            ).declaration_from_mapping(contract)
            bindings = {
                "package": package.name,
                "manifest_path": manifest_path.relative_to(repo_root).as_posix(),
                "manifest_sha256": hashlib.sha256(manifest_path.read_bytes()).hexdigest(),
                "contract_path": contract_path.relative_to(repo_root).as_posix(),
                "contract_file_sha256": hashlib.sha256(contract_path.read_bytes()).hexdigest(),
                "contract_sha256": __import__(
                    "agents.ecosystem.privacy_contract",
                    fromlist=["declaration_digest"],
                ).declaration_digest(declaration),
                "source_paths": source_paths,
                "source_sha256": source_sha,
                "test_paths": test_paths,
                "test_args": test_args,
                "test_selection_sha256": selection_sha,
                "pytest_args": pytest_args,
                "activation_test_ids": sorted(ACTIVATION_TEST_IDS),
                "artifact_path": artifact_path.relative_to(repo_root).as_posix(),
                "artifact_sha256": hashlib.sha256(artifact_path.read_bytes()).hexdigest(),
                "bootstrap_path": bootstrap_path.relative_to(repo_root).as_posix(),
                "bootstrap_sha256": hashlib.sha256(bootstrap_path.read_bytes()).hexdigest(),
                "candidate_commit": candidate_commit,
            }
        except (OSError, subprocess.CalledProcessError, ValueError) as exc:
            raise AgentInstallError("could not establish committed bootstrap bindings") from exc
        env["RIS_TEST_BOOTSTRAP_BINDINGS"] = json.dumps(
            bindings, sort_keys=True, separators=(",", ":"))
        plugin_args = ["-p", "installer.privacy_test_bootstrap"]
    command = [sys.executable, "scripts/unified_test_process.py", "--pytest", "--",
               *plugin_args, "-q", "-ra", *test_args, *test_paths]
    for key in tuple(env):
        if (key.startswith("AWS_") or key.startswith("RIS_TEST_BOOTSTRAP_")
                or key in {"MO_ORDERS_SRC", "API_BASE_URL"}):
            env.pop(key, None)
    if bootstrap:
        # pytest imports the explicit plugin before loading repository
        # conftest.py; expose only this RIS tree, never the Mays source.
        env["PYTHONPATH"] = str(repo_root)
        env["RIS_TEST_BOOTSTRAP_BINDINGS"] = json.dumps(
            bindings, sort_keys=True, separators=(",", ":"))
    env["RIS_PRIVACY_LOCAL_SYNTHETIC"] = "1"
    env["RIS_PRIVACY_NETWORK_DISABLED"] = "1"
    env["RIS_ENVIRONMENT"] = "test"
    evidence_before = _evidence_snapshot(repo_root)
    completed = subprocess.run(command, cwd=repo_root, env=env,
                               capture_output=True, text=True, check=False)
    _assert_existing_evidence_is_preserved(repo_root, evidence_before)
    output = (completed.stdout or "") + "\n" + (completed.stderr or "")
    from scripts.unified_tests import Job, parse_result
    test_result = parse_result(
        Job(package.name, "RIS", str(repo_root), "pytest", command[4:],
            allows_scoped_deselection=any(arg in {"-k", "--keyword"}
                                          for arg in test_args)),
        completed, 0.0)
    skipped = test_result.get("skipped", 0)
    deselected = test_result.get("deselected", 0)
    report = {
        "buildCommand": build_command,
        "buildExitCode": build_result.returncode,
        "buildStdout": build_result.stdout,
        "buildStderr": build_result.stderr,
        "command": command, "exitCode": completed.returncode,
        "testPaths": test_paths, "testArgs": test_args, "stdout": completed.stdout,
        "stderr": completed.stderr, "sourceSha256": source_sha,
        "artifactSha256": hashlib.sha256(artifact_path.read_bytes()).hexdigest(),
        "testIntegrity": {
            key: test_result.get(key, 0) for key in (
                "status", "tests_run", "passed", "failed", "skipped",
                "xfailed", "xpassed", "deselected", "collection_errors",
                "unexpected_skipped", "unexpected_xfailed",
                "unexpected_deselected", "allowed_scoped_deselected")
        },
        "requiredTestsSkipped": skipped > 0, "deselectedTests": deselected,
    }
    report_bytes = (json.dumps(report, sort_keys=True, separators=(",", ":")) + "\n").encode()
    report_path = package / "privacy-test-report.json"
    if completed.returncode != 0 or test_result.get("status") != "PASS":
        raise AgentInstallError(
            f"{package.name}: test integrity is {test_result.get('status')}; "
            "required tests failed, skipped, deselected, xfailed, xpassed, "
            "or did not collect; final evidence not written")
    from agents.ecosystem.privacy_contract import (
        PRIVACY_CONTRACT_VERSION, PrivacyEvidence, declaration_from_mapping,
        declaration_digest,
    )
    declaration = declaration_from_mapping(contract)
    artifact_sha = report["artifactSha256"]
    # Store artifact paths repo-relative so runtime can verify the local artifact.
    artifact_rel = artifact_path.relative_to(repo_root).as_posix()
    source_commit = _latest_input_commit(
        repo_root, [manifest_path, contract_path, *source_files, *test_files,
                    repo_root / "installer/privacy_test_bootstrap.py"])
    evidence = PrivacyEvidence(
        agent_id=_value(info["manifest"], "agentId"),
        agent_version=str((manifest_data.get("agent") or {}).get("runtimeAgentVersion") or
                          (manifest_data.get("package") or {}).get("version") or ""),
        capability=declaration.capability,
        contract_version=PRIVACY_CONTRACT_VERSION,
        contract_sha256=declaration_digest(declaration),
        source_sha=source_sha,
        test_report_sha256=hashlib.sha256(report_bytes).hexdigest(),
        artifact_sha256=artifact_sha,
        tests_passed=True, required_tests_skipped=False,
        source_commit=source_commit,
        test_selection_sha256=selection_sha,
        build_tool_version="lambda.build_zip --bundle agent; deterministic bundle v1",
    )
    evidence_data = {
        **evidence.__dict__, "test_paths": test_paths,
        "test_args": test_args, "source_paths": source_paths,
        "artifact_path": artifact_rel,
        "contract_path": contract_path.relative_to(repo_root).as_posix(),
        "manifest_path": manifest_path.relative_to(repo_root).as_posix(),
        "test_report_path": report_path.relative_to(repo_root).as_posix(),
    }
    evidence_path = package / "privacy-evidence.json"
    # Independently recalculate all candidate bindings before either final
    # evidence file becomes visible to normal runtime loading.
    _verify_candidate_evidence(
        repo_root=repo_root, package=package, manifest_path=manifest_path,
        contract_path=contract_path, source_files=source_files,
        test_files=test_files, source_sha=source_sha,
        artifact_path=artifact_path, artifact_sha=artifact_sha,
        selection_sha=selection_sha, report_data=report,
        report_bytes=report_bytes, evidence_data=evidence_data)
    _assert_existing_evidence_is_preserved(repo_root, evidence_before)
    old_report = report_path.read_bytes() if report_path.is_file() else None
    old_evidence = evidence_path.read_bytes() if evidence_path.is_file() else None
    evidence_bytes = (json.dumps(evidence_data, indent=2, sort_keys=True) + "\n").encode()
    try:
        _atomic_write(report_path, report_bytes)
        _atomic_write(evidence_path, evidence_bytes)
        # Independently exercise the ordinary filesystem loader after atomic
        # installation. Roll back both files if normal verification disagrees.
        from agents.ecosystem.local_privacy import load_local_privacy_material
        loaded = load_local_privacy_material(package.name, declaration.capability)
        if (loaded[0] != declaration or loaded[1] != evidence
                or loaded[2] != source_sha or loaded[3] != artifact_sha):
            raise AgentInstallError(
                "normal privacy evidence loader rejected candidate")
    except Exception as exc:
        if old_report is None:
            report_path.unlink(missing_ok=True)
        else:
            _atomic_write(report_path, old_report)
        if old_evidence is None:
            evidence_path.unlink(missing_ok=True)
        else:
            _atomic_write(evidence_path, old_evidence)
        if isinstance(exc, AgentInstallError):
            raise AgentInstallError(
                f"{exc}; previous evidence files restored") from exc
        raise AgentInstallError(
            "atomic evidence installation failed; previous files restored") from exc
    return {"evidence": str(evidence_path), "sourceSha256": source_sha,
            "contractSha256": evidence.contract_sha256,
            "testReportSha256": evidence.test_report_sha256,
            "artifactSha256": artifact_sha, "sourceCommit": source_commit,
            "testPaths": test_paths, "status": "PASSED"}


def _value(text: str, key: str) -> str:
    for line in text.splitlines():
        stripped = line.strip()
        if stripped.startswith(f"{key}:"):
            return stripped.split(":", 1)[1].strip().strip('"')
    return ""


def _load_status(path: Path) -> Dict[str, Any]:
    if path.is_file():
        try:
            return json.loads(path.read_text(encoding="utf-8"))
        except ValueError as exc:
            raise AgentInstallError(f"invalid status file {path}: {exc}") from exc
    return {"stages": {}}


def _save_status(path: Path, status: Dict[str, Any]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    status["updatedAt"] = _now()
    path.write_text(json.dumps(status, indent=2, sort_keys=True) + "\n",
                    encoding="utf-8")


def run_stage(stage: str, package: Path, status_path: Path, *, artifact_path: Optional[Path] = None,
              execute: bool = False, allow_apply: bool = False,
              yes: bool = False, force: bool = False) -> Dict[str, Any]:
    if stage not in STAGES:
        raise AgentInstallError(f"unknown stage {stage!r}")
    manifest_text = _read(package / "manifest.yaml") if (package / "manifest.yaml").is_file() else ""
    if package.name == "_template" or "\n  status: template" in manifest_text \
            or manifest_text.startswith("package:\n  status: template"):
        raise AgentInstallError(
            "_template and template-status packages are scaffolds, not deployable agents")
    status = _load_status(status_path)
    previous = status["stages"].get(stage, {})
    repo_root = Path(__file__).resolve().parent.parent
    fingerprint = _stage_fingerprint(package, repo_root)
    if stage == "privacy-evidence":
        try:
            import yaml
            data = yaml.safe_load(manifest_text)
            if artifact_path is None:
                artifact_path = repo_root / data["privacy"]["evidenceArtifact"]
            artifact = Path(artifact_path).resolve()
            if artifact.is_file():
                fingerprint = hashlib.sha256(
                    (fingerprint + hashlib.sha256(artifact.read_bytes()).hexdigest()).encode()
                ).hexdigest()
            else:
                fingerprint = hashlib.sha256((fingerprint + "|missing-artifact").encode()).hexdigest()
        except Exception:
            fingerprint = hashlib.sha256((fingerprint + "|invalid-artifact-config").encode()).hexdigest()
    if (previous.get("status") == "PASSED" and not force
            and previous.get("inputFingerprint") == fingerprint):
        return {"stage": stage, "status": "SKIPPED", "reason": "already passed"}

    info = analyze(package)
    result: Dict[str, Any] = {"stage": stage, "status": "PASSED", "at": _now()}
    if stage == "discover":
        result["packages"] = [str(p) for p in discover(package.parent)]
    elif stage == "analyze":
        result["manifest"] = str(package / "manifest.yaml")
    elif stage == "compatibility":
        result.update(compatibility(package, info))
    elif stage == "risk-review":
        result.update(risk_review(package))
    elif stage == "package":
        result.update(package_check(package))
    elif stage == "validate":
        result.update(validate(package, info))
    elif stage == "privacy-evidence":
        if artifact_path is None:
            try:
                import yaml
                manifest_data = yaml.safe_load(info["manifest"])
                artifact_name = manifest_data["privacy"]["evidenceArtifact"]
                artifact_path = repo_root / artifact_name
            except Exception as exc:
                raise AgentInstallError(
                    "privacy-evidence stage requires a valid evidenceArtifact or --artifact") from exc
        if artifact_path is None:
            raise AgentInstallError("privacy-evidence stage requires --artifact")
        result.update(generate_privacy_evidence(package, artifact_path))
    elif stage == "plan":
        if not execute:
            result.update({"executed": False,
                           "command": "terraform plan (reviewed workspace only)"})
        else:
            result.update({"executed": True,
                           "command": "python lambda/build_zip.py --bundle all; "
                                      "python -m installer.build_mays_orders_module "
                                      "--project-name ris-dev2 --force; terraform plan"})
    elif stage == "apply":
        if not (execute and allow_apply and yes):
            raise AgentInstallError(
                "apply requires --execute --allow-apply --yes and a separate "
                "approval gate; package creation never enables an agent")
        result.update({
            "executed": False,
            "scope": "ris-dev2 test only",
            "requires": "reviewed terraform plan + --shared-teardown-intent "
                        "when shared infrastructure would change",
            "note": "this stage records approval only; it runs no terraform",
        })
    elif stage == "e2e":
        result.update({"executed": bool(execute),
                       "checklist": "docs/reports/RIS-AGENT-INSTALLATION-HANDOFF-08.md"})
    elif stage == "handoff":
        result.update({"artifact": "docs/releases/ris-agent-installation-08.json"})

    status["agentId"] = _value(info["manifest"], "agentId") or package.name
    status["packageVersion"] = _value(info["manifest"], "version")
    result["inputFingerprint"] = fingerprint
    status["stages"][stage] = result
    _save_status(status_path, status)
    return result


def main(argv: Optional[List[str]] = None) -> int:
    parser = argparse.ArgumentParser(description="Agent installation orchestrator")
    parser.add_argument("--root", default=str(DEFAULT_ROOT))
    parser.add_argument("--agent", help="package directory name")
    parser.add_argument("--stage", choices=STAGES)
    parser.add_argument("--all", action="store_true")
    parser.add_argument("--status-file")
    parser.add_argument("--execute", action="store_true")
    parser.add_argument("--allow-apply", action="store_true")
    parser.add_argument("--yes", action="store_true")
    parser.add_argument("--force", action="store_true")
    parser.add_argument("--artifact", help="built artifact used for privacy evidence")
    parser.add_argument(
        "--action",
        choices=[a.lower() for a in LIFECYCLE_ACTIONS]
        + [a.lower().replace("_", "-") for a in LIFECYCLE_ACTIONS],
        help="run an agent lifecycle action instead of an install stage")
    parser.add_argument("--inventory", help="JSON inventory for lifecycle impact")
    parser.add_argument("--lifecycle-state")
    parser.add_argument("--lifecycle-audit")
    parser.add_argument("--purge-confirm", help="exact agentId to confirm PURGE")
    parser.add_argument("--actor", help="operator identity for the audit log")
    parser.add_argument("--approval", help="approval/ticket reference")
    parser.add_argument("--reason", help="short reason for the action")
    args = parser.parse_args(argv)

    root = Path(args.root).resolve()
    try:
        if args.action:
            if not args.agent:
                raise AgentInstallError("--agent is required with --action")
            result = _lifecycle.run(
                args.action, root / args.agent, execute=args.execute,
                inventory_path=Path(args.inventory) if args.inventory else None,
                state_path=Path(args.lifecycle_state) if args.lifecycle_state else None,
                audit_path=(Path(args.lifecycle_audit)
                            if args.lifecycle_audit else None),
                purge_confirm=args.purge_confirm,
                actor=args.actor, approval=args.approval,
                reason=args.reason)
            print(json.dumps(result, indent=2, sort_keys=True))
            return 0 if result["status"] != "BLOCKED" else 2
        if args.stage:
            if not args.agent:
                raise AgentInstallError("--agent is required with --stage")
            package = root / args.agent
            status_path = Path(args.status_file) if args.status_file else (
                package / "install-status.json")
            result = run_stage(args.stage, package, status_path,
                               artifact_path=Path(args.artifact) if args.artifact else None,
                               execute=args.execute, allow_apply=args.allow_apply,
                               yes=args.yes, force=args.force)
            print(json.dumps(result, indent=2, sort_keys=True))
            return 0
        packages = discover(root)
        print(json.dumps({"packages": [str(p) for p in packages]}, indent=2))
        return 0
    except AgentInstallError as exc:
        print(f"ERROR: {exc}", file=sys.stderr)
        return 2


if __name__ == "__main__":
    raise SystemExit(main())
