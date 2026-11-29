"""Registry contract for the disabled ATS placeholder."""

from agents.ats_agent import (
    ATSAgent, ATS_ANALYZE_CAPABILITY, ATS_WORK_TYPE, get_ats_descriptor,
    is_ats_registered, register_ats_agent,
)
from agents.ecosystem.registry import AgentDescriptor, AgentRegistry, AgentStatus


def test_descriptor_is_inactive_and_has_no_http_integration():
    descriptor = get_ats_descriptor()
    assert isinstance(descriptor, AgentDescriptor)
    assert descriptor.agent_id == "ats-agent"
    assert descriptor.status is AgentStatus.INACTIVE
    assert descriptor.capabilities == [ATS_ANALYZE_CAPABILITY]
    assert descriptor.metadata == {
        "integration": "disabled", "execution": "not-implemented"}


def test_registering_keeps_agent_inactive():
    registry = AgentRegistry()
    assert register_ats_agent(registry) is True
    assert is_ats_registered(registry)
    assert registry.get("ats-agent").status is AgentStatus.INACTIVE


def test_agent_contract_methods_are_fail_closed():
    agent = ATSAgent()
    assert agent.CAPABILITY_ANALYZE_JOB == ATS_ANALYZE_CAPABILITY
    assert ATS_WORK_TYPE == "ats_process"
    assert callable(agent.process_work)
    assert callable(agent.validate_work)
    assert callable(agent.get_status)
    work = {
        "workId": "disabled", "type": ATS_WORK_TYPE, "tenantId": "t",
        "idempotencyKey": "k", "capability": ATS_ANALYZE_CAPABILITY,
        "payload": {"job": {"title": "synthetic"}},
    }
    assert agent.validate_work(work)
    assert agent.process_work(work)["error"]["code"] == "ATS_DISABLED"
