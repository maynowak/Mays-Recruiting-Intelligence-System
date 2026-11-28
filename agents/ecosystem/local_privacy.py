"""Load exact local package privacy contracts and build/test evidence.

This loader is intentionally a local-artifact verifier, not a package manager.
Any missing or changed input causes the capability to remain ineligible.
"""

from __future__ import annotations

import hashlib
import json
from pathlib import Path
from typing import Optional

from agents.ecosystem.privacy_contract import (
    PRIVACY_CONTRACT_VERSION,
    CapabilityPrivacyDeclaration,
    PrivacyEvidence,
    declaration_digest,
    declaration_from_mapping,
)


ROOT = Path(__file__).resolve().parents[2]


def _inside_root(path: Path) -> bool:
    return ROOT == path or ROOT in path.parents


def _content_digest(paths: list[Path]) -> str:
    digest = hashlib.sha256()
    for path in sorted(set(paths), key=lambda item: item.as_posix()):
        if not path.is_file() or not _inside_root(path.resolve()):
            raise ValueError("privacy evidence input missing or unsafe")
        digest.update(path.relative_to(ROOT).as_posix().encode("utf-8"))
        digest.update(b"\0")
        digest.update(path.read_bytes())
        digest.update(b"\0")
    return digest.hexdigest()


def load_local_privacy_material(
    package_name: str, capability: str,
) -> tuple[Optional[CapabilityPrivacyDeclaration], Optional[PrivacyEvidence],
           Optional[str], Optional[str]]:
    """Return verified package material or four ``None`` values."""
    package = ROOT / "agent-installations" / package_name
    try:
        evidence_data = json.loads(
            (package / "privacy-evidence.json").read_text(encoding="utf-8"))
        contract_path = (ROOT / evidence_data["contract_path"]).resolve()
        manifest_path = (ROOT / evidence_data["manifest_path"]).resolve()
        report_path = (ROOT / evidence_data["test_report_path"]).resolve()
        artifact_path = (ROOT / evidence_data["artifact_path"]).resolve()
        source_paths = [(ROOT / name).resolve()
                        for name in evidence_data["source_paths"]]
        test_paths = [(ROOT / name).resolve()
                      for name in evidence_data["test_paths"]]
        files = [manifest_path, contract_path, *source_paths, *test_paths]
        source_sha = _content_digest(files)
        if source_sha != evidence_data.get("source_sha"):
            return None, None, None, None
        report_bytes = report_path.read_bytes()
        if hashlib.sha256(report_bytes).hexdigest() != evidence_data.get(
                "test_report_sha256"):
            return None, None, None, None
        report = json.loads(report_bytes)
        test_integrity = report.get("testIntegrity")
        if (report.get("exitCode") != 0 or report.get("requiredTestsSkipped")
                or report.get("sourceSha256") != source_sha
                or not isinstance(test_integrity, dict)
                or test_integrity.get("status") != "PASS"
                or not isinstance(test_integrity.get("tests_run"), int)
                or test_integrity.get("tests_run", 0) < 1
                or any(test_integrity.get(key, 0) for key in (
                    "failed", "skipped", "xfailed", "xpassed", "collection_errors",
                    "unexpected_skipped", "unexpected_xfailed",
                    "unexpected_deselected"))):
            return None, None, None, None
        artifact_sha = hashlib.sha256(artifact_path.read_bytes()).hexdigest()
        if artifact_sha != evidence_data.get("artifact_sha256"):
            return None, None, None, None
        contract = declaration_from_mapping(json.loads(
            contract_path.read_text(encoding="utf-8")))
        if contract.capability != capability:
            return None, None, None, None
        evidence = PrivacyEvidence(**{
            key: evidence_data[key]
            for key in PrivacyEvidence.__dataclass_fields__
        })
        selection = {"paths": evidence_data["test_paths"],
                     "args": evidence_data.get("test_args", [])}
        selection_sha = hashlib.sha256(json.dumps(
            selection, sort_keys=True, separators=(",", ":"),
            ensure_ascii=False).encode("utf-8")).hexdigest()
        if (evidence.contract_version != PRIVACY_CONTRACT_VERSION
                or evidence.contract_sha256 != declaration_digest(contract)
                or evidence.source_sha != source_sha
                or evidence.artifact_sha256 != artifact_sha
                or evidence.test_selection_sha256 != selection_sha
                or not evidence.tests_passed or evidence.required_tests_skipped):
            return None, None, None, None
        return contract, evidence, source_sha, artifact_sha
    except (OSError, KeyError, TypeError, ValueError, json.JSONDecodeError):
        return None, None, None, None


def builtin_privacy_descriptor(agent_id: str):
    """Resolve only repository-owned descriptors with package-bound evidence."""
    try:
        if agent_id == "reference_agent":
            from agents.reference_agent.registry import get_reference_descriptor
            return get_reference_descriptor()
        if agent_id in {"dummy-a", "dummy-b"}:
            from agents.dummy.agents import DummyAgentA, DummyAgentB, dummy_descriptor
            agent = DummyAgentA if agent_id == "dummy-a" else DummyAgentB
            return dummy_descriptor(agent.AGENT_ID, agent.CAPABILITY, agent.WORK_TYPE)
        if agent_id == "addition_agent":
            from agents.addition_agent.registry import get_addition_descriptor
            return get_addition_descriptor()
        if agent_id == "ats-agent":
            from agents.ats_agent.registry import get_ats_descriptor
            return get_ats_descriptor()
        if agent_id == "cv-parser-agent":
            from agents.cv_parser_agent.registry import get_cv_parser_descriptor
            return get_cv_parser_descriptor()
        if agent_id == "job-parser-agent":
            from agents.job_parser_agent.registry import get_job_parser_descriptor
            return get_job_parser_descriptor()
        if agent_id == "analysis-agent":
            from agents.analysis_agent.registry import get_analysis_descriptor
            return get_analysis_descriptor()
        if agent_id == "orders_function":
            from agents.orders.function import orders_descriptor
            return orders_descriptor()
    except (ImportError, OSError, ValueError):
        return None
    return None
