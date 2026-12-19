"""Registry contract for the disabled ATS placeholder."""

import unittest

from agents.ats_agent import (
    ATSAgent, ATS_ANALYZE_CAPABILITY, ATS_WORK_TYPE, get_ats_descriptor,
    is_ats_registered, register_ats_agent,
)
from agents.ecosystem.registry import AgentDescriptor, AgentRegistry, AgentStatus

CHECK = unittest.TestCase()


def test_descriptor_is_inactive_and_has_no_http_integration():
    descriptor = get_ats_descriptor()
    CHECK.assertIsInstance(descriptor, AgentDescriptor)
    CHECK.assertEqual(descriptor.agent_id, "ats-agent")
    CHECK.assertIs(descriptor.status, AgentStatus.INACTIVE)
    CHECK.assertEqual(descriptor.capabilities, [ATS_ANALYZE_CAPABILITY])
    CHECK.assertEqual(descriptor.metadata, {
        "integration": "disabled", "execution": "not-implemented"})


def test_registering_keeps_agent_inactive():
    registry = AgentRegistry()
    CHECK.assertIs(register_ats_agent(registry), True)
    CHECK.assertTrue(is_ats_registered(registry))
    CHECK.assertIs(registry.get("ats-agent").status, AgentStatus.INACTIVE)


def test_agent_contract_methods_are_fail_closed():
    agent = ATSAgent()
    CHECK.assertEqual(agent.CAPABILITY_ANALYZE_JOB, ATS_ANALYZE_CAPABILITY)
    CHECK.assertEqual(ATS_WORK_TYPE, "ats_process")
    CHECK.assertTrue(callable(agent.process_work))
    CHECK.assertTrue(callable(agent.validate_work))
    CHECK.assertTrue(callable(agent.get_status))
    work = {
        "workId": "disabled", "type": ATS_WORK_TYPE, "tenantId": "t",
        "idempotencyKey": "k", "capability": ATS_ANALYZE_CAPABILITY,
        "payload": {"job": {"title": "synthetic"}},
    }
    CHECK.assertTrue(agent.validate_work(work))
    CHECK.assertEqual(agent.process_work(work)["error"]["code"], "ATS_DISABLED")
