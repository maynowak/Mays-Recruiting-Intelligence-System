"""Tests that the unfinished ATS capability stays registered but disabled."""

import sys
import os
import json
import unittest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from agents.agent_body import AgentBody
from agents.ats_agent.agent import ATSAgent
from agents.ats_agent.registry import get_ats_descriptor, ATS_ANALYZE_CAPABILITY, ATS_WORK_TYPE
from agents.ecosystem.discovery import AgentDiscovery
from agents.ecosystem.eligibility import EligibilityPipeline
from agents.ecosystem.event_hook import EventHook
from agents.ecosystem.registry import AgentRegistry, AgentStatus
from agents.ecosystem.routing import AgentRouter as EcosystemRouter
from agents.runtime.pipeline import ensure_reference_agent, process_record
from privacy_test_fixtures import synthetic_reference_descriptor


ATS_ANALYSIS = {
    "analysis": {
        "score": 87,
        "keywordCoverage": {"overall": 87},
        "requirementCoverage": 87,
        "profileEvidenceCoverage": 87,
        "roleMatch": 100,
        "analysisStatus": "complete",
        "basis": {
            "requirementCount": 1,
            "titleRequirementCount": 0,
            "hasDescription": True,
            "roleMatchAvailable": True,
        },
        "metadata": {
            "title": "QA Engineer",
            "titleTokens": ["Engineer"],
            "language": "en",
            "workMode": None,
            "jobTypes": [],
            "contractType": None,
            "contractTypeNoData": True,
        },
        "criticalGaps": [],
        "requirements": [
            {"id": "r1", "text": "Python", "category": "skill", "importance": "high", "source": "tags"}
        ],
        "matches": [
            {"requirementId": "r1", "status": "MATCHED", "confidence": "HIGH"}
        ],
    },
    "recommendations": [],
    "ai": {
        "requested": False,
        "executed": False,
        "consentRequired": True,
        "consentGiven": False,
    },
}


def ats_work(work_id="ats-1", capability="analyze.job", job=None):
    return {
        "workId": work_id,
        "type": "ats_process",
        "tenantId": "tenant-gate7",
        "idempotencyKey": f"key-{work_id}",
        "agentId": "ats-agent",
        "capability": capability,
        "payload": {"job": job if job is not None else {"title": "QA Engineer (synthetic)"},
                    "profile": {}},
    }


def record(work, message_id="msg-ats-1"):
    import json
    return {"messageId": message_id, "body": json.dumps(work)}


class FakeTable:
    class ConditionalFailed(Exception):
        @property
        def response(self):
            return {"Error": {"Code": "ConditionalCheckFailedException"}}

    def __init__(self):
        self.items = {}

    def put_item(self, Item, ConditionExpression=None):
        if ConditionExpression == "attribute_not_exists(workId)" and Item["workId"] in self.items:
            raise FakeTable.ConditionalFailed()
        self.items[Item["workId"]] = dict(Item)

    def get_item(self, Key):
        item = self.items.get(Key["workId"])
        return {"Item": dict(item)} if item else {}

    def update_item(self, Key, UpdateExpression, ExpressionAttributeNames=None,
                    ExpressionAttributeValues=None, ConditionExpression=None):
        item = self.items[Key["workId"]]
        names = ExpressionAttributeNames or {}
        values = ExpressionAttributeValues or {}
        expr = UpdateExpression.split("REMOVE")[0].strip()
        set_part = expr[len("SET "):] if expr.startswith("SET ") else expr
        for assign in set_part.split(","):
            left, right = [s.strip() for s in assign.split("=", 1)]
            item[names.get(left, left)] = values[right]
        if "REMOVE" in UpdateExpression:
            item.pop("error", None)


class TestATSRegistration(unittest.TestCase):
    def test_privacy_contract_has_no_recipient_or_result_allowlist(self):
        contract_path = os.path.join(
            os.path.dirname(os.path.dirname(os.path.abspath(__file__))),
            "agent-installations", "ats-agent", "privacy-contract.json")
        with open(contract_path, encoding="utf-8") as stream:
            contract = json.load(stream)
        self.assertEqual([], contract["external_recipients"])
        self.assertEqual("forbidden", contract["order_result_disposition"])
        self.assertEqual([], contract["allowed_order_result_fields"])

    def test_descriptor_fields(self):
        d = get_ats_descriptor()
        self.assertEqual(d.agent_id, "ats-agent")
        self.assertEqual(d.version, "1.0.0")
        self.assertEqual(d.status, AgentStatus.INACTIVE)
        self.assertIn("analyze.job", d.capabilities)
        self.assertEqual(d.execution_profile.value, "LAMBDA")
        self.assertEqual(d.risk_level, "low")

    def test_bootstrap_registers_all_three_without_override(self):
        registry, body = ensure_reference_agent(AgentRegistry(), AgentBody())
        for agent_id in ("reference_agent", "orders_function", "ats-agent"):
            self.assertTrue(registry.is_registered(agent_id))
        self.assertEqual(registry.get("ats-agent").status, AgentStatus.INACTIVE)
        routes = body.router.get_routes()
        self.assertIn("agent:ats-agent", routes)
        self.assertIn("analyze.job", routes)


class TestATSDiscoveryEligibility(unittest.TestCase):
    def test_discovery_distinguishes_ats_from_reference(self):
        registry, _ = ensure_reference_agent(AgentRegistry(), AgentBody())
        discovery = AgentDiscovery(registry)
        ats_hits = discovery.find(capability="analyze.job", status=AgentStatus.ACTIVE)
        self.assertEqual(ats_hits, [])
        disabled = discovery.find(capability="analyze.job", status=AgentStatus.INACTIVE)
        self.assertEqual([h.agent_id for h in disabled], ["ats-agent"])
        echo_hits = discovery.find(capability="reference.echo", status=AgentStatus.ACTIVE)
        self.assertEqual([h.agent_id for h in echo_hits], ["reference_agent"])

    def test_eligibility_rejects_retired(self):
        from agents.ecosystem.registry import AgentDescriptor
        registry = AgentRegistry()
        registry.register("old-ats", AgentDescriptor(
            agent_id="old-ats", name="old", version="0.1",
            status=AgentStatus.RETIRED, capabilities=["analyze.job"]))
        checker = EligibilityPipeline(registry)
        from agents.ecosystem.discovery import DiscoveryResult
        from agents.ecosystem.event_hook import create_processing_envelope_from_event
        env = create_processing_envelope_from_event(
            {"event_type": "EVENT", "tenant_id": "t",
             "payload": {"capability": "analyze.job"}})
        res = checker.check_candidates(
            [DiscoveryResult("old-ats", registry.get("old-ats"), "x")], env)
        self.assertEqual(len(res.eligible), 0)
        self.assertEqual(len(res.rejected), 1)


class TestATSInvocation(unittest.TestCase):
    def test_analysis_is_consistently_disabled(self):
        out = ATSAgent().process_work(ats_work())
        self.assertFalse(out["success"])
        self.assertEqual(out["error"]["type"], "AgentDisabled")
        self.assertEqual(out["error"]["code"], "ATS_DISABLED")

    def test_pipeline_does_not_complete_or_deliver_disabled_analysis(self):
        table = FakeTable()
        with self.assertRaisesRegex(ValueError, "Kein geeigneter Agent"):
            process_record(record(ats_work()), table=table,
                           registry=AgentRegistry(), body=AgentBody())
        self.assertNotIn("ats-1", table.items)

    def test_non_ats_item_not_routed_to_ats(self):
        from unittest.mock import patch

        table = FakeTable()
        registry = AgentRegistry()
        registry.register('reference_agent', synthetic_reference_descriptor())
        echo = {"workId": "echo-1", "type": "agent_reference_agent",
                "tenantId": "t", "idempotencyKey": "k-echo",
                "agentId": "reference_agent", "capability": "reference.echo",
                "payload": {"message": "hi"}}
        with patch.dict(os.environ, {
                "RIS_PRIVACY_LOCAL_SYNTHETIC": "1",
                "RIS_PRIVACY_NETWORK_DISABLED": "1"}):
            out = process_record(record(echo), table=table,
                                 registry=registry, body=AgentBody())
        self.assertEqual(out["agent_id"], "reference_agent")

    def test_duplicate_no_second_run(self):
        table = FakeTable()
        reg, body = AgentRegistry(), AgentBody()
        for message_id in ("msg-ats-1", "msg-2"):
            with self.assertRaisesRegex(ValueError, "Kein geeigneter Agent"):
                process_record(record(ats_work(), message_id),
                               table=table, registry=reg, body=body)
        self.assertNotIn("ats-1", table.items)


if __name__ == "__main__":
    unittest.main()
