"""Current evidence for active packages; disabled package gates fail closed."""

import json
import unittest
from pathlib import Path

from agents.ats_agent.registry import get_ats_descriptor
from agents.analysis_agent.registry import get_analysis_descriptor
from agents.ecosystem.registry import AgentStatus
from agents.ecosystem.local_privacy import load_local_privacy_material

ROOT = Path(__file__).resolve().parents[1]
CHECK = unittest.TestCase()


def test_addition_package_material_is_current_and_synthetic_only():
    declaration, evidence, source_sha, artifact_sha = (
        load_local_privacy_material("addition-agent", "math.add"))
    CHECK.assertIsNotNone(declaration, "addition-agent")
    CHECK.assertIsNotNone(evidence, "addition-agent")
    CHECK.assertIs(declaration.synthetic_scope_only, True, "addition-agent")
    CHECK.assertTrue(evidence.tests_passed and not evidence.required_tests_skipped,
                     "addition-agent")
    CHECK.assertEqual(evidence.source_sha, source_sha, "addition-agent")
    CHECK.assertEqual(evidence.artifact_sha256, artifact_sha, "addition-agent")


def test_refreshed_active_synthetic_packages_have_current_evidence():
    packages = {
        "dummy-a-agent": "dummy-a", "dummy-b-agent": "dummy-b",
        "cv-parser-agent": "parse.cv", "job-parser-agent": "parse.job",
        "orders-create-agent": "orders.create",
        "orders-status-agent": "orders.status",
        "orders-cancel-agent": "orders.cancel", "reference-agent": "reference.echo",
    }
    for package, capability in packages.items():
        declaration, evidence, source_sha, artifact_sha = (
            load_local_privacy_material(package, capability))
        CHECK.assertIsNotNone(declaration, package)
        CHECK.assertIsNotNone(evidence, package)
        CHECK.assertTrue(declaration.synthetic_scope_only, package)
        CHECK.assertTrue(evidence.tests_passed and not evidence.required_tests_skipped,
                         package)
        CHECK.assertEqual(evidence.source_sha, source_sha, package)
        CHECK.assertEqual(evidence.artifact_sha256, artifact_sha, package)


def test_ats_and_analysis_remain_inactive_without_external_result_paths():
    for descriptor in (get_ats_descriptor(), get_analysis_descriptor()):
        CHECK.assertIs(descriptor.status, AgentStatus.INACTIVE)
    for package in ("ats-agent", "analysis-agent"):
        contract = json.loads((ROOT / "agent-installations" / package
                               / "privacy-contract.json").read_text(encoding="utf-8"))
        declaration, evidence, source_sha, artifact_sha = (
            load_local_privacy_material(package, contract["capability"]))
        CHECK.assertIsNone(declaration)
        CHECK.assertIsNone(evidence)
        CHECK.assertIsNone(source_sha)
        CHECK.assertIsNone(artifact_sha)
        CHECK.assertEqual(contract["external_recipients"], [])
        CHECK.assertEqual(contract["order_result_disposition"], "forbidden")
        CHECK.assertEqual(contract["allowed_order_result_fields"], [])
