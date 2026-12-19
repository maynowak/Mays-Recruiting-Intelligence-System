"""Version-bound, process-isolated local RIS and Mays-Orders test profiles.

This runner never performs network/AWS operations. LIVE is a permanently locked
inventory profile; live verification remains a separately authorized workflow.
"""

from __future__ import annotations

import argparse
import hashlib
import ipaddress
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
import time
from defusedxml import ElementTree as ET
from urllib.parse import urlsplit
from dataclasses import asdict, dataclass, replace
from datetime import datetime, timezone
from pathlib import Path
from typing import Sequence


ROOT = Path(__file__).resolve().parents[1]
DEFAULT_MAYS = ROOT / "installer" / "projects" / "mays_order_builder"
VERSIONS_FILE = ROOT / "installer" / "mays-orders-test-versions.json"
SUPPORT_RUNNER = ROOT / "scripts" / "unified_test_process.py"
DEFAULT_REPORT = ROOT / "docs" / "reports" / "RIS-MAYS-ORDERS-UNIFIED-TESTSUITE-19F2.results.json"
EXACT_NODE_GROUPS_FILE = ROOT / "scripts" / "exact_node_groups.json"
EXACT_NODE_GROUP_PROFILES = {
    "MODULE_BUILD_9": "MODULE_BUILD",
    "XREPO_CONTRACT_16": "XREPO_CONTRACT",
    "XREPO_E2E_39": "XREPO_E2E",
}
EXPECTED_WORKER_BUNDLE_SHA256 = "b6776fa20bcf035be5a4a764f939d09edf5de0c1360130411e4ea381c028952a"
AWS_ENV_KEYS = {
    "AWS_PROFILE", "AWS_DEFAULT_PROFILE", "AWS_ACCESS_KEY_ID", "AWS_SECRET_ACCESS_KEY",
    "AWS_SESSION_TOKEN", "AWS_SECURITY_TOKEN", "AWS_WEB_IDENTITY_TOKEN_FILE",
    "AWS_ROLE_ARN", "AWS_CONTAINER_CREDENTIALS_FULL_URI",
    "AWS_CONTAINER_CREDENTIALS_RELATIVE_URI", "AWS_ENDPOINT_URL",
    "AWS_ENDPOINT_URL_DYNAMODB", "AWS_ENDPOINT_URL_SQS", "AWS_ENDPOINT_URL_STS",
    "RIS_TEST_DYNAMODB_ENDPOINT", "API_BASE_URL", "COGNITO_CLIENT_ID",
    "TEST_USER_EMAIL", "TEST_USER_PASSWORD", "MO_E2E_LIVE",
}
PROFILES = (
    "RIS_NATIVE", "RIS_PRIVACY", "MAYS_MODULE", "XREPO_CONTRACT", "XREPO_E2E",
    "MODULE_BUILD", "UPGRADE_GATE", "FULL", "LIVE",
)


@dataclass
class Job:
    key: str
    repository: str
    cwd: str
    kind: str
    args: list[str]
    python_path: str = ""
    mays_source: bool = False
    module_artifact: bool = False
    allows_scoped_deselection: bool = False
    exact_nodeids: list[str] | None = None


def load_versions() -> dict:
    return json.loads(VERSIONS_FILE.read_text(encoding="utf-8"))


def sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as stream:
        for block in iter(lambda: stream.read(1024 * 1024), b""):
            digest.update(block)
    return digest.hexdigest()


def is_upgrade_candidate_version(version_name: str) -> bool:
    """Keep QA-only upgrade candidates distinct from the active provider pin."""
    return version_name.startswith("upgrade_candidate")


def _loopback_dynamodb_endpoint(value: str | None) -> str | None:
    """Retain only a deliberately configured, plain-HTTP loopback endpoint.

    The Unified Runner strips ambient AWS endpoints from child processes. CI's
    ephemeral DynamoDB Local service is safe to pass through only when the
    endpoint is syntactically valid and resolves by literal name/address to
    loopback; the subprocess network guard independently enforces this boundary.
    """
    if not value:
        return None
    try:
        parsed = urlsplit(value)
        host = parsed.hostname
        port = parsed.port
        is_loopback = bool(host and host.lower() == "localhost")
        if host and not is_loopback:
            is_loopback = ipaddress.ip_address(host.split("%", 1)[0]).is_loopback
    except ValueError:
        return None
    if (parsed.scheme != "http" or not is_loopback or port is None
            or not 1 <= port <= 65535 or parsed.username or parsed.password
            or parsed.query or parsed.fragment or parsed.path not in ("", "/")):
        return None
    return value


def child_environment(base: dict[str, str], job: Job, *, mays_source: Path,
                      module_dir: Path | None, module_sha: str, source_commit: str,
                      sandbox_dir: Path) -> dict[str, str]:
    env = dict(base)
    local_dynamodb_endpoint = _loopback_dynamodb_endpoint(
        env.get("RIS_TEST_DYNAMODB_ENDPOINT")
    )
    for key in AWS_ENV_KEYS:
        env.pop(key, None)
    # Never inherit an ambient cross-repository namespace.
    env.pop("PYTHONPATH", None)
    env.pop("MO_ORDERS_SRC", None)
    env.pop("MO_ORDERS_MODULE", None)
    env.pop("MO_ORDERS_MODULE_ZIP_SHA256", None)
    env.pop("MO_ORDERS_SOURCE_COMMIT", None)
    env.pop("MO_ORDERS_EXPECTED_COMMIT", None)
    env.pop("MO_DSGVO_SOURCE", None)
    env.pop("RIS_PRIVACY_LOCAL_SYNTHETIC", None)
    env.pop("RIS_PRIVACY_NETWORK_DISABLED", None)
    if job.repository == "RIS":
        # Only process-isolated RIS QA gets synthetic execution authority; the
        # subprocess wrapper separately denies non-loopback network access.
        env["RIS_PRIVACY_LOCAL_SYNTHETIC"] = "1"
        env["RIS_PRIVACY_NETWORK_DISABLED"] = "1"
        env["RIS_ENVIRONMENT"] = "test"
        if local_dynamodb_endpoint:
            env["RIS_TEST_DYNAMODB_ENDPOINT"] = local_dynamodb_endpoint
    if job.python_path:
        env["PYTHONPATH"] = job.python_path
    if job.mays_source:
        env["MO_ORDERS_SRC"] = str(mays_source / "lambda" / "src")
        env["MO_ORDERS_EXPECTED_COMMIT"] = source_commit
    if job.module_artifact and module_dir is not None:
        env["MO_ORDERS_MODULE"] = str(module_dir)
        env["MO_ORDERS_MODULE_ZIP_SHA256"] = module_sha
        env["MO_ORDERS_SOURCE_COMMIT"] = source_commit
    env["AWS_EC2_METADATA_DISABLED"] = "true"
    # AWS CLI/SDK children must not discover a real profile from the host.
    env["AWS_CONFIG_FILE"] = str(sandbox_dir / "empty-aws-config")
    env["AWS_SHARED_CREDENTIALS_FILE"] = str(sandbox_dir / "empty-aws-credentials")
    return env


def _pytest(key: str, cwd: Path, files: Sequence[str], *, mays_source=False,
            module_artifact=False, python_path="", allows_scoped_deselection=False) -> Job:
    return Job(key, "RIS", str(cwd), "pytest", ["-q", "-ra", *files], python_path,
               mays_source, module_artifact, allows_scoped_deselection)


def _mays_pytest(key: str, mays: Path, files: Sequence[str]) -> Job:
    return Job(key, "MAYS_ORDERS", str(mays), "pytest", ["-q", "-ra", *files],
               str(mays))


def _unittest(key: str, repo: str, cwd: Path, start: str, python_path="") -> Job:
    return Job(key, repo, str(cwd), "unittest", [start], python_path)


def profile_jobs(profile: str, mays: Path, *, version_key: str = "integrated") -> list[Job]:
    ris_tests = ROOT / "tests"
    mays_root = mays
    lambda_src = mays / "lambda" / "src"
    xrepo_contract_tests = [
        "tests/test_mo_contract_compat.py",
        "tests/test_cross_repo_mo_contract.py",
        "tests/test_order_transport_contract.py",
        "tests/test_agent_order_body.py",
        "tests/test_agent_order_order_description.py",
        "tests/test_dispatch_ingress_env.py",
    ]
    if version_key == "dsgvo_candidate":
        xrepo_contract_tests.extend([
            "tests/test_mo_privacy_owner_contract.py",
            "tests/test_ris_mo_owner_contract.py",
        ])
    jobs: dict[str, list[Job]] = {
        "RIS_NATIVE": [
            _pytest("ris_native", ROOT, ["tests/"]),
        ],
        "RIS_PRIVACY": [
            _pytest("privacy_capability_and_addition", ROOT, [
                "tests/test_ecosystem_privacy_contract.py",
                "tests/test_privacy_capability_boundary.py",
                "tests/test_addition_agent.py",
                "agent-installations/addition-agent/tests/test_addition_privacy_contract.py",
            ]),
            _pytest("privacy_application_and_lifecycle", ROOT, [
                "tests/test_application_privacy_contract.py",
                "tests/test_privacy_erasure_contract.py",
                "tests/test_privacy_lifecycle_evidence.py",
                "tests/test_privacy_receipt_contract.py",
                "tests/test_consent_gate.py",
            ]),
            _pytest("runtime_lifecycle_fences", ROOT, [
                "tests/test_subject_fence.py",
                "tests/test_privacy_erasure_repository.py",
                "tests/test_privacy_erasure_security.py",
                "tests/test_application_erasure.py",
            ]),
            _pytest("runtime_result_fence_races", ROOT, [
                "tests/test_worker_pipeline.py",
                "-k", "result_persist_race_with_erasure_fence or "
                     "completed_result_replay_is_suppressed_after_fence or "
                     "result_persistence_uses_atomic_fence",
            ], allows_scoped_deselection=True),
            _pytest("reference_dummy_originals", ROOT, [
                "tests/test_reference_agent.py",
                "tests/test_agent_body.py",
                "tests/test_multi_agent_ecosystem.py",
                "tests/test_agent_status_normalization.py",
                "tests/test_worker_entitlement_recheck.py",
            ]),
            _pytest("ats_originals_and_result_link", ROOT, [
                "tests/test_ats_domain_agent.py",
                "tests/test_ats_result_link.py",
            ]),
            _pytest("cv_job_parser_originals", ROOT, [
                "tests/test_parser_agents.py",
                "tests/test_parser_runtime_modes.py",
                "tests/test_parser_timeouts.py",
            ]),
            _pytest("analysis_originals", ROOT, [
                "tests/test_analysis_runner_pipeline.py",
                "tests/test_analysis_order_boundary.py",
                "tests/test_analysis_entitlements.py",
                "tests/test_analysis_ecosystem_wiring.py",
            ]),
            _pytest("privacy_package_contracts", ROOT, [
                "tests/test_privacy_package_material.py",
                "tests/test_privacy_test_selection.py",
                "tests/test_git_mode_audit.py",
                "tests/test_unified_test_result.py",
                "tests/test_analysis_agent_privacy.py",
            ]),
            _pytest("orders_jwt_identity_synthetic", ROOT, [
                "tests/test_orders_jwt_identity_synthetic.py",
            ]),
            Job("orders_provider_original", "MAYS_ORDERS", str(mays_root),
                "blocked", ["original provider tests require exact checkout provenance"]),
            Job("orders_provider_jwt_verifier", "MAYS_ORDERS", str(mays_root),
                "blocked", ["provider JWT verification requires exact checkout provenance"]),
        ],
        "MAYS_MODULE": [
            _unittest("mays_lambda", "MAYS_ORDERS", mays / "lambda", "tests",
                      os.pathsep.join((str(mays / "lambda"), str(lambda_src)))),
            _mays_pytest("mays_module_builder", mays, ["module_builder/tests"]),
            Job("mays_installer", "MAYS_ORDERS", str(mays_root),
                "unittest_module", ["installer.tests.test_installer"], str(mays_root)),
            _unittest("mays_seed_tools", "MAYS_ORDERS", mays / "scripts", "tests",
                      str(mays / "scripts")),
            _mays_pytest("mays_cognito_backup", mays, ["cognito_backup/tests"]),
        ],
        "XREPO_CONTRACT": [
            _pytest("xrepo_contract", ROOT, xrepo_contract_tests,
                    mays_source=True, python_path=str(lambda_src)),
        ],
        "XREPO_E2E": [
            _pytest("xrepo_e2e", ROOT, [
                "tests/test_mo_dispatch_handoff.py",
                "tests/test_agent_order_dispatch_e2e.py",
                "tests/test_partner_e2e_real.py",
                "tests/test_lambda_bridge_e2e.py",
            ], mays_source=True, python_path=str(lambda_src)),
        ],
        "MODULE_BUILD": [
            _mays_pytest("mays_module_builder", mays, ["module_builder/tests"]),
            Job("mays_installer", "MAYS_ORDERS", str(mays_root),
                "unittest_module", ["installer.tests.test_installer"], str(mays_root)),
            _pytest("ris_builder_contract", ROOT, [
                "tests/test_build_mays_orders_transport_outputs.py",
                "tests/test_orders_aws_name_limits.py",
            ]),
            _pytest("generated_module_artifact", ROOT, [
                "tests/test_generated_module_artifact.py",
            ], module_artifact=True),
        ],
    }
    if profile in jobs:
        return jobs[profile]
    if profile in ("FULL", "UPGRADE_GATE"):
        # Keep outputs as per-profile/per-group results; overlap is explicitly
        # reported and never summed as if each execution were an independent test.
        order = ("RIS_NATIVE", "MAYS_MODULE", "XREPO_CONTRACT", "XREPO_E2E", "MODULE_BUILD")
        selected = ("RIS_NATIVE", "MAYS_MODULE", "XREPO_CONTRACT", "XREPO_E2E", "MODULE_BUILD")
        result: list[Job] = []
        seen: set[str] = set()
        for name in order:
            if name not in selected:
                continue
            for job in profile_jobs(name, mays, version_key=version_key):
                # Reuse identical job identity within a profile expansion.
                identity = json.dumps(asdict(job), sort_keys=True)
                if identity not in seen:
                    seen.add(identity)
                    result.append(job)
        return result
    return []


def privacy_provider_jobs(mays_source: Path, *, provenance_verified: bool) -> list[Job]:
    """Select provider privacy checks only for the verified exact checkout."""
    if not provenance_verified:
        return [
            Job("orders_provider_original", "MAYS_ORDERS", str(mays_source),
                "blocked", ["original provider tests require exact clean pinned checkout"]),
            Job("orders_provider_jwt_verifier", "MAYS_ORDERS", str(mays_source),
                "blocked", ["provider JWT verification requires exact clean pinned checkout"]),
        ]
    lambda_src = mays_source / "lambda" / "src"
    python_path = os.pathsep.join((str(mays_source / "lambda"), str(lambda_src)))
    lambda_tests = mays_source / "lambda" / "tests"
    if (lambda_tests / "test_ownership.py").is_file():
        ownership_test = "lambda/tests/test_ownership.py"
    elif (lambda_tests / "test_order_access_authorization.py").is_file():
        ownership_test = "lambda/tests/test_order_access_authorization.py"
    else:
        return [
            _unittest("orders_provider_original", "MAYS_ORDERS",
                      mays_source / "lambda", "tests", python_path),
            Job("orders_provider_jwt_verifier", "MAYS_ORDERS", str(mays_source),
                "blocked", ["exact checkout has no registered ownership test file"]),
        ]
    if not (lambda_tests / "test_index.py").is_file():
        return [
            _unittest("orders_provider_original", "MAYS_ORDERS",
                      mays_source / "lambda", "tests", python_path),
            Job("orders_provider_jwt_verifier", "MAYS_ORDERS", str(mays_source),
                "blocked", ["exact checkout is missing lambda/tests/test_index.py"]),
        ]
    return [
        _unittest("orders_provider_original", "MAYS_ORDERS",
                  mays_source / "lambda", "tests", python_path),
        Job("orders_provider_jwt_verifier", "MAYS_ORDERS", str(mays_source),
            "pytest",
            ["-q", "-ra", ownership_test, "lambda/tests/test_index.py"],
            python_path),
    ]


def verify_provenance(mays: Path, version_name: str, versions: dict) -> tuple[dict, list[str]]:
    entry = versions["versions"].get(version_name)
    if not entry:
        return {}, [f"unknown Mays-Orders test version: {version_name}"]
    problems: list[str] = []
    if not mays.is_dir():
        return entry, [f"Mays-Orders checkout not found: {mays}"]
    commands = [
        ["git", "-C", str(mays), "rev-parse", "HEAD"],
        ["git", "-C", str(mays), "status", "--porcelain"],
    ]
    results = [subprocess.run(cmd, capture_output=True, text=True, encoding="utf-8",
                              errors="replace", check=False) for cmd in commands]
    if any(r.returncode for r in results):
        return entry, ["Mays-Orders checkout is not a readable Git repository"]
    actual = results[0].stdout.strip()
    if actual != entry["commit"]:
        problems.append(f"Mays checkout HEAD {actual} != required {entry['commit']}")
    if results[1].stdout.strip():
        problems.append("Mays-Orders checkout is dirty; refusing a stale/modified source")
    if version_name == "integrated":
        pin_path = ROOT / "installer" / "mays-orders-builder.pinned.json"
        builder_path = ROOT / "installer" / "build_mays_orders_module.py"
        try:
            pin_commit = json.loads(pin_path.read_text(encoding="utf-8"))["commit"]
            builder_text = builder_path.read_text(encoding="utf-8")
        except (OSError, KeyError, json.JSONDecodeError) as exc:
            problems.append(f"cannot verify active builder pin: {exc}")
        else:
            pin_constant = re.search(r'^PINNED_COMMIT\s*=\s*["\']([0-9a-f]{40})["\']',
                                     builder_text, re.MULTILINE)
            if pin_commit != entry["commit"]:
                problems.append("test version differs from mays-orders-builder.pinned.json")
            if not pin_constant or pin_constant.group(1) != entry["commit"]:
                problems.append("test version differs from builder PINNED_COMMIT")
    return entry, problems


def resolve_module_manifest_commit(
    manifest_commit: str, mays_source: Path,
) -> tuple[str | None, str | None]:
    """Resolve the generated manifest's short SHA in the verified exact checkout."""
    if not re.fullmatch(r"[0-9a-f]{7,40}", str(manifest_commit)):
        return None, "generated module manifest has an invalid source commit"
    result = subprocess.run(
        ["git", "-C", str(mays_source), "rev-parse", "--verify",
         f"{manifest_commit}^{{commit}}"],
        capture_output=True, text=True, encoding="utf-8", errors="replace",
        check=False,
    )
    if result.returncode:
        return None, (
            "generated module manifest source commit cannot be resolved "
            "in the exact Mays checkout"
        )
    return result.stdout.strip(), None


def parse_result(job: Job, completed: subprocess.CompletedProcess[str], duration: float) -> dict:
    text = (completed.stdout or "") + "\n" + (completed.stderr or "")
    unittest_match = re.search(r"Ran (\d+) tests? in ([\d.]+)s", text)
    summary_lines = re.findall(
        r"(?m)^.*(?:passed|failed|skipped|xfailed|xpassed).+\bin\s+[\d.]+s"
        r"(?:\s+\([^\r\n]*\))?\s*$", text
    )
    pytest_summary = summary_lines[-1] if summary_lines else ""
    if unittest_match:
        outcome = re.search(r"(?m)^(OK|FAILED)(?: \(([^\n]+)\))?$", text)
        status_text = (outcome.group(2) or "") if outcome else ""
        numbers = {key: 0 for key in ("failures", "errors", "skipped")}
        for value, key in re.findall(r"(\d+) (failures?|errors?|skipped)", status_text):
            normalized = "failures" if key.startswith("failure") else key
            numbers[normalized] = int(value)
        for key in numbers:
            match = re.search(rf"\b{key}=(\d+)", status_text)
            if match:
                numbers[key] = int(match.group(1))
        total = int(unittest_match.group(1))
        counts = {
            "passed": max(0, total - numbers["failures"] - numbers["errors"] - numbers["skipped"]),
            "failed": numbers["failures"] + numbers["errors"],
            "skipped": numbers["skipped"], "subtests_passed": 0,
            "duration_seconds": float(unittest_match.group(2)), "tests_run": total,
        }
    elif pytest_summary:
        def count(label: str, *, negative_prefix: str | None = None) -> int:
            prefix = rf"(?<!{re.escape(negative_prefix)} )" if negative_prefix else ""
            match = re.search(prefix + rf"\b(\d+) {label}\b", pytest_summary)
            return int(match.group(1)) if match else 0

        duration_match = re.search(r"\bin\s+([\d.]+)s", pytest_summary)
        counts = {
            "passed": count("passed", negative_prefix="subtests"),
            "failed": count("failed"), "skipped": count("skipped"),
            "deselected": count("deselected"), "xfailed": count("xfailed"),
            "xpassed": count("xpassed"), "subtests_passed": count("subtests? passed"),
            "duration_seconds": float(duration_match.group(1)) if duration_match else duration,
        }
        counts["tests_run"] = sum(counts[key] for key in
                                  ("passed", "failed", "skipped", "xfailed", "xpassed"))
    else:
        counts = {"passed": 0, "failed": 0, "skipped": 0, "subtests_passed": 0,
                  "duration_seconds": duration, "summary_parse": "unrecognized"}
    status = "PASS" if completed.returncode == 0 else "FAIL"
    if unittest_match and (int(unittest_match.group(1)) == 0 or not outcome):
        status = "BLOCKED"
    if unittest_match and outcome and outcome.group(1) == "OK":
        counts["tests_run"] = int(unittest_match.group(1))
    if counts.get("summary_parse") == "unrecognized":
        status = "BLOCKED"
    if not counts.get("tests_run"):
        status = "BLOCKED"
    collection_errors = len(re.findall(r"(?m)^.*\bERROR collecting ", text))
    allowed_deselection = bool(
        counts.get("deselected", 0)
        and job.allows_scoped_deselection
        and any(arg in {"-k", "--keyword"} for arg in job.args)
    )
    # pytest treats non-strict XPASS as success (exit code 0). In a security
    # gate that can hide a regression when an expected failure starts passing;
    # require the marker to be reviewed/removed rather than silently green.
    if counts.get("xpassed", 0):
        status = "FAIL"
    # A reported test failure remains FAIL even if the same invocation also
    # contains skips/xfails. BLOCKED is reserved for otherwise non-failing
    # runs whose required coverage could not be established.
    if (counts.get("xfailed", 0) or counts.get("skipped", 0)) and not counts.get("failed", 0):
        status = "BLOCKED"
    if counts.get("deselected", 0) and not allowed_deselection:
        status = "BLOCKED"
    if collection_errors:
        status = "BLOCKED"
    return {
        "group": job.key, "repository": job.repository, "status": status,
        "return_code": completed.returncode, **counts,
        "unexpected_skipped": counts.get("skipped", 0),
        "unexpected_xfailed": counts.get("xfailed", 0),
        "unexpected_deselected": (counts.get("deselected", 0)
                                   if not allowed_deselection else 0),
        "allowed_scoped_deselected": (counts.get("deselected", 0)
                                      if allowed_deselection else 0),
        "collection_errors": collection_errors,
        "command": completed.args,
        "stdout_tail": (completed.stdout or "")[-5000:],
        "stderr_tail": (completed.stderr or "")[-3000:],
    }


def pytest_skip_evidence(path: Path) -> list[dict]:
    """Return every skipped pytest case from its native JUnit XML report."""
    root = ET.parse(path).getroot()
    cases = []
    for case in root.iter("testcase"):
        skipped = case.find("skipped")
        if skipped is None:
            continue
        cases.append({
            "nodeid": "::".join(part for part in (
                case.attrib.get("classname", ""), case.attrib.get("name", "")) if part),
            "reason": skipped.attrib.get("message", "") or (skipped.text or "").strip(),
            "count": 1,
        })
    return cases


def pytest_node_evidence(path: Path) -> list[dict]:
    """Return a status row for every collected pytest node from JUnit XML."""
    root = ET.parse(path).getroot()
    rows = []
    for case in root.iter("testcase"):
        nodeid = "::".join(part for part in (
            case.attrib.get("classname", ""), case.attrib.get("name", "")) if part)
        skipped = case.find("skipped")
        failure = case.find("failure")
        error = case.find("error")
        if skipped is not None:
            status = "SKIP"
            reason = skipped.attrib.get("message", "") or (skipped.text or "").strip()
        elif failure is not None:
            status = "FAIL"
            reason = failure.attrib.get("message", "") or (failure.text or "").strip()
        elif error is not None:
            status = "ERROR"
            message = error.attrib.get("message", "")
            detail = (error.text or "").strip()
            reason = f"{message}: {detail}" if message and detail else message or detail
        else:
            status, reason = "PASS", ""
        rows.append({"nodeid": nodeid, "status": status, "reason": reason})
    return rows


def exact_node_group(group: str) -> tuple[str, list[str]]:
    """Resolve only the repository-owned fixed QA node allowlist."""
    if group not in EXACT_NODE_GROUP_PROFILES:
        raise ValueError(f"unknown exact-node group: {group}")
    data = json.loads(EXACT_NODE_GROUPS_FILE.read_text(encoding="utf-8"))
    nodeids = data.get("groups", {}).get(group)
    if not isinstance(nodeids, list) or not nodeids or any(not isinstance(n, str) for n in nodeids):
        raise ValueError(f"invalid repository allowlist for exact-node group: {group}")
    expected_count = int(group.rsplit("_", 1)[1])
    if len(nodeids) != expected_count or len(set(nodeids)) != expected_count:
        raise ValueError(f"allowlist count/uniqueness mismatch for exact-node group: {group}")
    return EXACT_NODE_GROUP_PROFILES[group], nodeids


def pytest_node_argument(nodeid: str) -> str:
    """Translate the Acceptance-11 JUnit-style ID to pytest's path-style selector."""
    left, separator, test_name = nodeid.rpartition("::")
    if not separator:
        raise ValueError(f"invalid allowlisted nodeid: {nodeid}")
    parts = left.split(".")
    if len(parts) < 2 or parts[0] != "tests" or not parts[1].startswith("test_"):
        raise ValueError(f"invalid allowlisted test module: {nodeid}")
    module = "/".join(parts[:2]) + ".py"
    classes = parts[2:]
    return module + ("::" + "::".join(classes) if classes else "") + "::" + test_name


def exact_node_jobs(group: str, mays: Path, *, version_key: str = "integrated") -> list[Job]:
    """Narrow an existing mandatory profile to one fixed exact-node group."""
    profile, nodeids = exact_node_group(group)
    wanted = set(nodeids)
    narrowed = []
    for job in profile_jobs(profile, mays, version_key=version_key):
        if job.kind != "pytest":
            continue
        test_files = [arg for arg in job.args if arg.startswith("tests/") and arg.endswith(".py")]
        for test_file in test_files:
            module_name = Path(test_file).with_suffix("").as_posix().replace("/", ".")
            matching = [node for node in nodeids
                        if node.startswith(module_name + ".") or node.startswith(module_name + "::")]
            if not matching:
                continue
            narrowed.append(replace(
                job, key=f"{job.key}_{Path(test_file).stem}",
                args=[test_file, *(pytest_node_argument(n) for n in matching)],
                exact_nodeids=matching,
            ))
    selected_ids = {arg for job in narrowed for arg in job.args if "::" in arg}
    expected_args = {pytest_node_argument(nodeid) for nodeid in wanted}
    if selected_ids != expected_args or not narrowed:
        raise ValueError("allowlisted exact nodeids do not map to existing profile jobs")
    return narrowed


def run_job(job: Job, *, python: str, base_env: dict[str, str], mays_source: Path,
            module_dir: Path | None, module_sha: str, source_commit: str,
            junit_output: Path | None = None) -> dict:
    if job.kind == "blocked":
        return {"group": job.key, "repository": job.repository, "status": "BLOCKED",
                "reason": job.args[0], "passed": 0, "failed": 0, "skipped": 0,
                "collection_errors": 0, "subtests_passed": 0,
                "duration_seconds": 0.0}
    if job.module_artifact and module_dir is None:
        return {"group": job.key, "repository": job.repository, "status": "BLOCKED",
                "reason": "Generated module artifact not present; no build/mutation attempted.",
                "passed": 0, "failed": 0, "skipped": 0, "collection_errors": 0,
                "subtests_passed": 0, "duration_seconds": 0.0}
    sandbox_context = tempfile.TemporaryDirectory(prefix="ris-qa-sandbox-")
    sandbox_dir = Path(sandbox_context.name)
    (sandbox_dir / "empty-aws-config").write_text("", encoding="utf-8")
    (sandbox_dir / "empty-aws-credentials").write_text("", encoding="utf-8")
    snapshot_context = sandbox_context if job.repository == "MAYS_ORDERS" else None
    try:
        if snapshot_context:
            snapshot_root = sandbox_dir / "source"
            clone = subprocess.run(
                ["git", "clone", "--no-hardlinks", "--local", "--no-checkout",
                 str(mays_source), str(snapshot_root)],
                capture_output=True, text=True, encoding="utf-8", errors="replace",
                check=False,
            )
            if clone.returncode:
                return {"group": job.key, "repository": job.repository, "status": "BLOCKED",
                        "reason": "could not create isolated local Git clone",
                        "passed": 0, "failed": 0, "skipped": 0,
                        "collection_errors": 0, "subtests_passed": 0,
                        "duration_seconds": 0.0, "source_commit": source_commit,
                        "details": clone.stderr[-2000:]}
            checkout = subprocess.run(
                ["git", "-C", str(snapshot_root), "checkout", "--detach", source_commit],
                capture_output=True, text=True, encoding="utf-8", errors="replace",
                check=False,
            )
            if checkout.returncode:
                return {"group": job.key, "repository": job.repository, "status": "BLOCKED",
                        "reason": "could not checkout exact verified source commit",
                        "passed": 0, "failed": 0, "skipped": 0,
                        "collection_errors": 0, "subtests_passed": 0,
                        "duration_seconds": 0.0, "source_commit": source_commit,
                        "details": checkout.stderr[-2000:]}
            old_root = str(mays_source)
            job = replace(
                job,
                cwd=job.cwd.replace(old_root, str(snapshot_root)),
                python_path=job.python_path.replace(old_root, str(snapshot_root)),
            )
    except OSError as exc:
        return {"group": job.key, "repository": job.repository, "status": "BLOCKED",
                "reason": f"failed to materialize read-only versioned test snapshot: {exc}",
                "passed": 0, "failed": 0, "skipped": 0,
                "collection_errors": 0, "subtests_passed": 0,
                "duration_seconds": 0.0, "source_commit": source_commit}

    command = [python, str(SUPPORT_RUNNER)]
    junit_path = sandbox_dir / "pytest-junit.xml"
    if job.kind == "pytest":
        command.extend(["--pytest", *job.args, f"--junitxml={junit_path}"])
    if job.kind == "unittest":
        command.extend(["--unittest-start", job.args[0]])
        if job.args[0] == "installer/tests":
            command.extend(["--unittest-top-level", "."])
    if job.kind == "unittest_module":
        command.extend(["--unittest-module", job.args[0]])
    env = child_environment(base_env, job, mays_source=mays_source,
                            module_dir=module_dir, module_sha=module_sha,
                            source_commit=source_commit, sandbox_dir=sandbox_dir)
    started = time.monotonic()
    try:
        completed = subprocess.run(command, cwd=job.cwd, env=env, capture_output=True,
                                   text=True, encoding="utf-8", errors="replace",
                                   check=False)
    except OSError as exc:
        completed = subprocess.CompletedProcess(command, 127, "", str(exc))
    elapsed = time.monotonic() - started
    result = parse_result(job, completed, elapsed)
    if job.kind == "pytest":
        try:
            result["skipped_tests"] = pytest_skip_evidence(junit_path)
            result["node_results"] = pytest_node_evidence(junit_path)
            result["skip_evidence_status"] = "COMPLETE"
            if job.exact_nodeids is not None:
                by_node = {item["nodeid"]: item for item in result["node_results"]}
                exact = [by_node.get(nodeid) for nodeid in job.exact_nodeids]
                result["passed"] = sum(item is not None and item["status"] == "PASS" for item in exact)
                result["failed"] = sum(item is not None and item["status"] in ("FAIL", "ERROR") for item in exact)
                result["skipped"] = sum(item is not None and item["status"] == "SKIP" for item in exact)
                result["tests_run"] = len(result["node_results"])
                if result["failed"] or completed.returncode not in (0, 1):
                    result["status"] = "FAIL"
                elif result["passed"] == len(job.exact_nodeids) and len(result["node_results"]) == len(job.exact_nodeids) and completed.returncode == 0:
                    result["status"] = "PASS"
                else:
                    result["status"] = "BLOCKED"
            if junit_output is not None:
                junit_output.parent.mkdir(parents=True, exist_ok=True)
                shutil.copyfile(junit_path, junit_output)
                result["junit_xml"] = str(junit_output)
        except (OSError, ET.ParseError) as exc:
            result["skipped_tests"] = []
            result["skip_evidence_status"] = f"UNAVAILABLE: {exc}"
            result["status"] = "BLOCKED"
    if job.repository == "MAYS_ORDERS":
        result["source_commit"] = source_commit
        result["source_mode"] = "temporary_detached_git_clone"
    sandbox_context.cleanup()
    return result


def main(argv: Sequence[str] | None = None) -> int:
    global ROOT, DEFAULT_MAYS, VERSIONS_FILE, SUPPORT_RUNNER, DEFAULT_REPORT
    versions = load_versions()
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("profile", choices=PROFILES)
    parser.add_argument("--mays-version", default="integrated",
                        choices=tuple(versions["versions"]))
    parser.add_argument("--mays-source", type=Path, default=DEFAULT_MAYS)
    parser.add_argument(
        "--module-artifact-dir", type=Path,
        help="Read-only generated module artifact to contract-test (e.g. isolated candidate build).",
    )
    parser.add_argument("--ris-python", default=sys.executable)
    parser.add_argument("--mays-python", default=sys.executable)
    parser.add_argument("--json-report", type=Path, default=DEFAULT_REPORT)
    parser.add_argument("--ris-source-root", type=Path,
                        help="Execute selected tests from this exact RIS checkout while using this runner harness.")
    parser.add_argument("--exact-node-group", choices=tuple(EXACT_NODE_GROUP_PROFILES),
                        help="Run only one repository-allowlisted exact node group.")
    args = parser.parse_args(argv)

    if args.ris_source_root is not None:
        ROOT = args.ris_source_root.resolve()
        DEFAULT_MAYS = ROOT / "installer" / "projects" / "mays_order_builder"
        VERSIONS_FILE = ROOT / "installer" / "mays-orders-test-versions.json"
        SUPPORT_RUNNER = ROOT / "scripts" / "unified_test_process.py"
        DEFAULT_REPORT = ROOT / "docs" / "reports" / "RIS-MAYS-ORDERS-UNIFIED-TESTSUITE-19F2.results.json"

    version_key = args.mays_version
    profile = args.profile
    exact_group = args.exact_node_group
    expected_nodeids: list[str] = []
    if exact_group:
        required_profile: str | None = None
        try:
            required_profile, expected_nodeids = exact_node_group(exact_group)
        except (ValueError, OSError, json.JSONDecodeError) as exc:
            parser.error(str(exc))
        if required_profile is None:
            parser.error(f"{exact_group} did not resolve to a required profile")
        if profile != required_profile:
            parser.error(f"{exact_group} requires existing profile {required_profile}")
    if profile == "LIVE":
        mays_entry, provenance_errors = versions["versions"][version_key], []
    else:
        mays_entry, provenance_errors = verify_provenance(
            args.mays_source, version_key, versions
        )
    created = datetime.now(timezone.utc).isoformat()
    ris_commit = ""
    if profile != "LIVE":
        ris_commit = subprocess.run(
            ["git", "-C", str(ROOT), "rev-parse", "HEAD"],
            capture_output=True, text=True, encoding="utf-8", errors="replace",
        ).stdout.strip()
    result = {
        "schema_version": 1,
        "created_at": created,
        "profile": profile,
        "ris_commit": ris_commit,
        "mays_orders": {
            "version_key": version_key,
            "expected_commit": mays_entry.get("commit"),
            "release": mays_entry.get("release"),
            "checkout": str(args.mays_source),
            "provenance_status": "VERIFIED" if not provenance_errors else "BLOCKED",
            "errors": provenance_errors,
        },
        "platform": sys.platform,
        "python": sys.version,
        "artifact_hashes": {
            "worker_bundle_terraform/lambda.zip": (
                sha256(ROOT / "terraform" / "lambda.zip")
                if (ROOT / "terraform" / "lambda.zip").is_file() else None
            ),
            "worker_bundle_expected": EXPECTED_WORKER_BUNDLE_SHA256,
            "worker_bundle_matches_baseline": (
                sha256(ROOT / "terraform" / "lambda.zip") == EXPECTED_WORKER_BUNDLE_SHA256
                if (ROOT / "terraform" / "lambda.zip").is_file() else False
            ),
            "mays_test_version_map": sha256(VERSIONS_FILE),
        },
        "live_profile": "LOCKED_NOT_EXECUTED",
        "aggregate_counts": "Per-group only; overlapping profile executions are not summed.",
        "groups": [],
        "profile_status": "PENDING",
    }

    if profile == "LIVE":
        result["profile_status"] = "BLOCKED"
        result["groups"].append({"group": "live_inventory", "status": "BLOCKED",
                                 "reason": "LIVE is intentionally locked; use a separate approved live-test task."})
    elif provenance_errors and profile not in ("RIS_PRIVACY", "RIS_NATIVE"):
        result["profile_status"] = "BLOCKED"
        result["groups"].append({"group": "provenance", "status": "BLOCKED",
                                 "reason": "; ".join(provenance_errors)})
    else:
        module_dir = args.module_artifact_dir or (ROOT / "terraform" / "modules" / "mays_orders")
        manifest_path = module_dir / "module-builder.manifest.json"
        artifact_path = module_dir / "lambda" / "dist" / "lambda.zip"
        module_manifest = None
        module_sha = ""
        resolved_commit = None
        artifact_errors: list[str] = []
        if manifest_path.is_file() and artifact_path.is_file():
            module_manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
            module_sha = sha256(artifact_path)
            expected_sha = module_manifest.get("artifacts_sha256", {}).get("lambda/dist/lambda.zip")
            if expected_sha != module_sha:
                artifact_errors.append("generated-module ZIP hash differs from its manifest")
            manifest_commit = module_manifest.get("source", {}).get("commit", "")
            resolved_commit, resolve_error = resolve_module_manifest_commit(
                manifest_commit, args.mays_source
            )
            if resolve_error:
                artifact_errors.append(resolve_error)
            elif resolved_commit != mays_entry["commit"]:
                artifact_errors.append(
                    "generated module source commit differs from selected Mays test version"
                )
        else:
            module_dir = None
        result["module_artifact"] = {
            "path": str(module_dir or (ROOT / "terraform" / "modules" / "mays_orders")),
            "source_commit": module_manifest.get("source", {}).get("commit") if module_manifest else None,
            "source_commit_resolved": resolved_commit,
            "zip_sha256": module_sha or None,
            "manifest_sha256": sha256(manifest_path) if manifest_path.is_file() else None,
            "status": "VERIFIED" if module_dir and not artifact_errors else "BLOCKED",
            "errors": artifact_errors,
        }
        if profile in ("FULL", "UPGRADE_GATE") and args.mays_version == "upgrade_candidate":
            result["upgrade_candidate_status"] = "CANDIDATE_TESTS_ONLY_NOT_UPGRADE_AUTHORIZATION"
        if profile == "UPGRADE_GATE" and args.mays_version == "integrated":
            result["upgrade_candidate_status"] = "BLOCKED: UPGRADE_GATE requires --mays-version upgrade_candidate"
        selected = profile_jobs(profile, args.mays_source, version_key=version_key)
        if exact_group:
            try:
                selected = exact_node_jobs(
                    exact_group, args.mays_source, version_key=version_key
                )
            except ValueError as exc:
                parser.error(str(exc))
        if profile == "RIS_PRIVACY":
            # Continue independent RIS-local QA, but never execute provider
            # tests from a missing, dirty, or wrong-revision checkout.
            selected = [job for job in selected if job.repository == "RIS"]
            selected.extend(privacy_provider_jobs(
                args.mays_source, provenance_verified=not provenance_errors))
        test_manifest = {
            "profile": profile,
            "version_key": version_key,
            "version_map_sha256": sha256(VERSIONS_FILE),
            "selection_source": "scripts/unified_tests.py",
            "selection_source_sha256": sha256(Path(__file__)),
            "jobs": [
                {"group": job.key, "repository": job.repository, "args": job.args}
                for job in selected
            ],
        }
        result["test_manifest"] = {
            **test_manifest,
            "sha256": hashlib.sha256(json.dumps(
                test_manifest, sort_keys=True, separators=(",", ":")
            ).encode("utf-8")).hexdigest(),
        }
        for job in selected:
            python = args.mays_python if job.repository == "MAYS_ORDERS" else args.ris_python
            junit_output = (args.json_report.with_name(f"{exact_group}.{job.key}.junit.xml")
                            if exact_group else None)
            row = run_job(job, python=python, base_env=os.environ,
                          mays_source=args.mays_source, module_dir=module_dir,
                          module_sha=module_sha,
                          source_commit=mays_entry["commit"], junit_output=junit_output)
            result["groups"].append(row)
        required = [row for row in result["groups"] if row.get("group") not in ("provenance",)]
        result["profile_status"] = "PASS" if required and all(
            row.get("status") == "PASS" and row.get("collection_errors", 0) == 0
            for row in required
        ) else "BLOCKED"
        if profile in ("MODULE_BUILD", "FULL", "UPGRADE_GATE") and result[
            "module_artifact"]["status"] != "VERIFIED":
            result["profile_status"] = "BLOCKED"
        if profile == "UPGRADE_GATE" and args.mays_version != "upgrade_candidate":
            result["profile_status"] = "BLOCKED"
        if exact_group:
            result["exact_node_group"] = exact_group
            result["expected_nodeids"] = expected_nodeids
            actual_rows = [node for row in result["groups"] for node in row.get("node_results", [])]
            actual = {node["nodeid"]: node for node in actual_rows}
            collection_errors = [row for row in result["groups"]
                                 if row.get("collection_errors", 0) and row.get("node_results")]
            selected_by_key = {job.key: job for job in selected}
            result["exact_node_results"] = [
                actual.get(nodeid, next((
                    {"nodeid": nodeid, "status": "ERROR", "reason": error["node_results"][0].get("reason", "collection error")}
                    for error in collection_errors
                    if nodeid in getattr(selected_by_key.get(error.get("group")), "exact_nodeids", [])
                ), {"nodeid": nodeid, "status": "NOT_COLLECTED", "reason": ""}))
                for nodeid in expected_nodeids
            ]
            if len(actual_rows) != len(expected_nodeids) or set(actual) != set(expected_nodeids):
                result["profile_status"] = "BLOCKED"

    args.json_report.parent.mkdir(parents=True, exist_ok=True)
    args.json_report.write_text(json.dumps(result, indent=2, ensure_ascii=False) + "\n",
                                encoding="utf-8")
    print(json.dumps({
        "profile": result["profile"], "status": result["profile_status"],
        "mays_provenance": result["mays_orders"]["provenance_status"],
        "groups": [{"group": row.get("group"), "status": row.get("status"),
                    "passed": row.get("passed"), "failed": row.get("failed"),
                    "skipped": row.get("skipped"), "subtests_passed": row.get("subtests_passed"),
                    "collection_errors": row.get("collection_errors")}
                   for row in result["groups"]],
        "report": str(args.json_report),
    }, indent=2))
    return 0 if result["profile_status"] == "PASS" else 1


if __name__ == "__main__":
    raise SystemExit(main())
