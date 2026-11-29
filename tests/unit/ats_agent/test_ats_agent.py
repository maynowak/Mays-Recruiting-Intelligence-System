"""Regression tests for the intentionally disabled ATS placeholder."""

import http.client
import importlib
import inspect
import socket
import unittest
import urllib.request

import pytest

from agents.ats_agent import ATSAgent
from agents.ats_agent import agent as ats_agent_module

CHECK = unittest.TestCase()


def work_item():
    return {
        "workId": "ats-disabled-1",
        "type": "ats_process",
        "tenantId": "tenant-test",
        "idempotencyKey": "ats-disabled-key",
        "agentId": "ats-agent",
        "capability": "analyze.job",
        "payload": {"job": {"title": "Synthetic Engineer"},
                    "profile": {"skills": ["synthetic"]}},
    }


def test_agent_validates_existing_envelope_but_always_reports_disabled():
    agent = ATSAgent({"api_base_url": "https://must-not-be-used.invalid",
                      "timeout": 1})
    item = work_item()
    CHECK.assertTrue(agent.validate_work(item))
    result = agent.process_work(item)
    CHECK.assertFalse(result["success"])
    CHECK.assertEqual(result["error"]["type"], "AgentDisabled")
    CHECK.assertEqual(result["error"]["code"], "ATS_DISABLED")
    CHECK.assertEqual(result["metrics"]["status"], "DISABLED")
    CHECK.assertEqual(agent.get_status(item["workId"], item["tenantId"])["status"],
                      "DISABLED")


def test_agent_has_no_http_client_or_transport_dependencies():
    CHECK.assertFalse(hasattr(ats_agent_module, "ATSHttpClient"))
    CHECK.assertFalse(hasattr(ats_agent_module, "_open_http_only"))
    source = inspect.getsource(ats_agent_module).lower()
    for forbidden in ("httpx", "requests", "urllib", "urlopen", "ats_api_base_url"):
        CHECK.assertNotIn(forbidden, source)


def test_processing_attempts_no_outbound_http(monkeypatch):
    calls = []

    def deny(*args, **kwargs):
        calls.append((args, kwargs))
        raise AssertionError("ATS attempted outbound network I/O")

    monkeypatch.setattr(socket, "create_connection", deny)
    monkeypatch.setattr(socket.socket, "connect", deny)
    monkeypatch.setattr(urllib.request, "urlopen", deny)
    monkeypatch.setattr(urllib.request.OpenerDirector, "open", deny)
    monkeypatch.setattr(http.client.HTTPConnection, "connect", deny)
    monkeypatch.setattr(http.client.HTTPSConnection, "connect", deny)

    # If a removed third-party transport is installed in the test environment,
    # block its request entry point too. The ATS module itself must not import it.
    for module_name, attr_path in (
        ("requests", ("sessions", "Session", "request")),
        ("httpx", ("Client", "request")),
    ):
        try:
            module = importlib.import_module(module_name)
        except ImportError:
            continue
        target = module
        for attr in attr_path[:-1]:
            target = getattr(target, attr)
        monkeypatch.setattr(target, attr_path[-1], deny)

    result = ATSAgent().process_work(work_item())
    CHECK.assertEqual(result["error"]["code"], "ATS_DISABLED")
    CHECK.assertEqual(calls, [])


@pytest.mark.parametrize("mutate", [
    lambda item: item.pop("tenantId"),
    lambda item: item.update(capability="ats.other"),
    lambda item: item.update(payload={"job": "not-an-object"}),
])
def test_invalid_work_envelopes_are_rejected(mutate):
    item = work_item()
    mutate(item)
    CHECK.assertFalse(ATSAgent().validate_work(item))


def test_importing_ats_module_does_not_construct_transport():
    CHECK.assertFalse(any(name in ats_agent_module.__dict__
                          for name in ("requests", "httpx", "urllib", "socket")))
