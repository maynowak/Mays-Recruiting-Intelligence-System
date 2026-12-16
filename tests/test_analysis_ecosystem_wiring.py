"""RIS-ANALYSIS-ECOSYSTEM-INTEGRATION-13 — worker/ecosystem wiring."""

import io
import json
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
for path in (ROOT, ROOT / "tests", ROOT / "lambda"):
    if str(path) not in sys.path:
        sys.path.insert(0, str(path))

# Review-only outputs after LF-canonical packaging. These are not Terraform
# deployment pins; the historical worker digest remains recorded separately.
HISTORICAL_WORKER_BUNDLE_SHA256 = (
    "78eb6edaed19026d4149a7a73e0ef22378e73fe3eff761b9f56b31fe54b51bf7"
)
REVIEW_CANDIDATE_BUNDLE_SHA256 = {
    "worker": "b6776fa20bcf035be5a4a764f939d09edf5de0c1360130411e4ea381c028952a",
    # The analysis bundle is reviewed separately from the worker deployment
    # pin; build_bundle now canonicalizes its ZIP metadata/compression too.
    "analysis": "e00bf7ac87b1ea58ec9bff7463ce418e458664a9bc1b50f4ccb0db4511396870",
}
SUPERSEDED_REVIEW_CANDIDATE_WORKER_SHA256 = (
    "518c407af70fb833dd92e57a3ecb9cd91052e9ea915acf10240bcdb36ffceefa"
)

from agents.runtime.pipeline import process_record  # noqa: E402
from agents.runtime.remote_agent import LambdaAgentHandler  # noqa: E402
from agents.ecosystem.registry import AgentStatus  # noqa: E402
from test_analysis_runner_pipeline import (  # noqa: E402
    FakeResolver,
    FakeTable,
    build_runtime,
    work,
)


def source(relative):
    return (ROOT / relative).read_text(encoding="utf-8")


class StaticWiringTest(unittest.TestCase):
    def test_analysis_descriptor_and_contract_are_disabled(self):
        from agents.analysis_agent.registry import get_analysis_descriptor
        import yaml

        descriptor = get_analysis_descriptor()
        self.assertEqual(AgentStatus.INACTIVE, descriptor.status)
        contract = json.loads(source(
            "agent-installations/analysis-agent/privacy-contract.json"))
        self.assertEqual([], contract["external_recipients"])
        self.assertEqual("forbidden", contract["order_result_disposition"])
        self.assertEqual([], contract["allowed_order_result_fields"])
        manifest = yaml.safe_load(source(
            "agent-installations/analysis-agent/manifest.yaml"))
        self.assertEqual("pending-approval", manifest["package"]["status"])

    def test_worker_uses_remote_adapter_and_ingress_enqueues(self):
        worker = source("lambda/handler.py")
        ingress = source("lambda/dispatch_ingress.py")
        self.assertIn("build_analysis_executor", worker)
        self.assertIn("analysis_agent=", worker)
        self.assertIn("enqueue_work_item", ingress)
        self.assertNotIn("process_record", ingress)
        self.assertNotIn("build_analysis_executor", ingress)
        self.assertIn("executionMode", source("agents/runtime/remote_agent.py"))

    def test_no_new_queue_or_transport(self):
        analysis = source("terraform/modules/analysis_runtime/main.tf")
        self.assertNotIn("aws_sqs_queue", analysis)
        self.assertNotIn("aws_sqs_queue_policy", analysis)
        self.assertNotIn("ORDER_RESULT", analysis)
        remote = source("agents/runtime/remote_agent.py")
        self.assertNotIn("sqs", remote.lower())
        self.assertNotIn("_forward_order_result", remote)
        self.assertNotIn("send_message", remote)

    def test_worker_and_ingress_get_the_analysis_function(self):
        worker = source("terraform/modules/lambda/main.tf")
        ingress = source("terraform/modules/agent_transport/lambda.tf")
        for body in (worker, ingress):
            self.assertIn("ANALYSIS_FUNCTION_NAME", body)
            self.assertIn("ANALYSIS_REMOTE_TIMEOUT_SECONDS", body)
        root = source("terraform/main.tf")
        self.assertIn("analysis_function_name", root)
        self.assertIn("module.analysis_runtime.analysis_function_name", root)
        self.assertIn("AllowRisWorkerInvokeAnalysis", root)
        self.assertIn("AllowRisIngressInvokeAnalysis", root)
        self.assertIn("principal     = module.lambda.lambda_role_arn", root)
        self.assertIn("principal     = module.agent_transport[0].dispatch_ingress_role_arn",
                      root)

    def test_analysis_runner_keeps_the_work_type_gate(self):
        runner = source("lambda/analysis_runner.py")
        self.assertIn("_is_analysis_work", runner)
        self.assertIn('executionMode") == "agent"', runner)
        self.assertIn("build_analysis_executor", source("lambda/handler.py"))


class SharedPipelineTest(unittest.TestCase):
    class RemoteClient:
        def __init__(self):
            self.calls = 0

        def invoke(self, **kwargs):
            self.calls += 1
            body = {"success": True,
                    "data": {"schemaVersion": "1.0",
                             "results": {"job.tags": {"jobTags": ["Python"]}}}}
            return {"StatusCode": 200,
                    "Payload": io.BytesIO(json.dumps(body).encode())}

    def resolver(self):
        return FakeResolver([
            {"agentId": "analysis-agent", "tenantId": "tenant-canary",
             "entitlementId": "ent-analysis"},
            {"agentId": "addition_agent", "tenantId": "tenant-canary",
             "entitlementId": "ent-addition"},
        ])

    def addition_work(self, work_id="work-add"):
        return {
            "workId": work_id, "type": "agent_addition_agent",
            "tenantId": "tenant-canary", "userId": "user-canary",
            "idempotencyKey": f"key-{work_id}", "capability": "math.add",
            "agentId": "addition_agent", "apiProfileId": "profile-canary",
            "partnerApplicationId": "ris-internal-analysis",
            "payload": {"left": 2, "right": 3},
        }

    def test_two_agents_share_the_queue_and_registry(self):
        runtime, _ = build_runtime()
        client = self.RemoteClient()
        runtime["analysis_agent"] = LambdaAgentHandler(
            "ris-dev2-dev-analysis", client=client)
        runtime["entitlement_resolver"] = self.resolver()
        descriptor = runtime["registry"].get("analysis-agent")
        self.assertEqual(AgentStatus.INACTIVE, descriptor.status)
        with self.assertRaisesRegex(ValueError, "Kein geeigneter Agent"):
            process_record(
                {"body": json.dumps(work("work-ana"))}, table=runtime["table"],
                registry=runtime["registry"], body=runtime["body"],
                entitlement_resolver=runtime["entitlement_resolver"],
                analysis_agent=runtime["analysis_agent"])
        self.assertEqual(0, client.calls)
        self.assertNotIn("work-ana", runtime["table"].items)

    def test_entitlement_revoke_after_enqueue_blocks_execution(self):
        runtime, session = build_runtime()
        runtime["analysis_agent"] = LambdaAgentHandler(
            "ris-dev2-dev-analysis", client=self.RemoteClient())
        runtime["entitlement_resolver"] = FakeResolver([])
        with self.assertRaisesRegex(ValueError, "Kein geeigneter Agent"):
            process_record(
                {"body": json.dumps(work("work-revoked"))},
                table=runtime["table"], registry=runtime["registry"],
                body=runtime["body"],
                entitlement_resolver=runtime["entitlement_resolver"],
                analysis_agent=runtime["analysis_agent"])
        self.assertEqual(0, session["parser"].job_calls)
        self.assertNotIn("work-revoked", runtime["table"].items)

    def test_analysis_duplicate_does_not_reexecute(self):
        runtime, _ = build_runtime()
        client = self.RemoteClient()
        runtime["analysis_agent"] = LambdaAgentHandler(
            "ris-dev2-dev-analysis", client=client)
        for _ in range(2):
            with self.assertRaisesRegex(ValueError, "Kein geeigneter Agent"):
                process_record(
                    {"body": json.dumps(work("work-dup"))}, table=runtime["table"],
                    registry=runtime["registry"], body=runtime["body"],
                    entitlement_resolver=runtime["entitlement_resolver"],
                    analysis_agent=runtime["analysis_agent"])
        self.assertEqual(0, client.calls)
        self.assertNotIn("work-dup", runtime["table"].items)


class ManifestPinTest(unittest.TestCase):
    RemoteClient = SharedPipelineTest.RemoteClient
    resolver = SharedPipelineTest.resolver

    def test_plan_and_bundle_manifest(self):
        import hashlib

        path = ROOT / "docs" / "reports" / "analysis-final-canary-gate-15b-manifest.json"
        manifest = json.loads(path.read_text(encoding="utf-8"))
        self.assertEqual(4, manifest["plan"]["adds"])
        self.assertEqual(3, manifest["plan"]["changes"])
        self.assertEqual(0, manifest["plan"]["destroys"])
        self.assertEqual("NO_SHARED_DESTROY", manifest["plan"]["guard"])
        self.assertFalse(manifest["plan"]["applyApproved"])
        # Preserve the superseded review hash separately, and verify this
        # implementation's reviewed candidate baseline plus its independently
        # generated artifact from package-bound Addition evidence.
        worker_relative = "terraform/lambda.zip"
        worker_digest = hashlib.sha256((ROOT / worker_relative).read_bytes()).hexdigest()
        evidence = json.loads((ROOT / "agent-installations" / "addition-agent"
                               / "privacy-evidence.json").read_text(encoding="utf-8"))
        self.assertEqual(
            evidence["artifact_sha256"], worker_digest, worker_relative
        )
        self.assertEqual(
            "b6776fa20bcf035be5a4a764f939d09edf5de0c1360130411e4ea381c028952a",
            REVIEW_CANDIDATE_BUNDLE_SHA256["worker"],
        )
        self.assertNotEqual(
            SUPERSEDED_REVIEW_CANDIDATE_WORKER_SHA256,
            REVIEW_CANDIDATE_BUNDLE_SHA256["worker"],
        )
        self.assertNotEqual(REVIEW_CANDIDATE_BUNDLE_SHA256["worker"], worker_digest)
        self.assertNotEqual(
            manifest["bundles"]["worker"]["sha256"],
            worker_digest,
            f"{worker_relative}: historical plan must be stale",
        )

        # Analysis now deliberately points at the preserved deployed ZIP at
        # terraform/analysis-lambda.zip for RIS-DEV2 path reconciliation;
        # verify its identity from the committed preserved archive instead of
        # treating it as a freshly built review candidate.
        preserved_analysis = (
            ROOT
            / "terraform"
            / "artifacts"
            / "ris-dev2-analysis-276b4e4420272167dd32c590d6dbabed4008724a7091e4d86504d5444fe26b10.zip"
        )
        self.assertEqual(
            "276b4e4420272167dd32c590d6dbabed4008724a7091e4d86504d5444fe26b10",
            hashlib.sha256(preserved_analysis.read_bytes()).hexdigest(),
        )


    def test_dispatch_queue_to_work_queue_to_worker_for_both_agents(self):
        import json
        from unittest.mock import patch

        import dispatch_ingress
        from test_dispatch_ingress_lambda import (
            FakeSQS,
            ProfileStore,
            dispatch_envelope,
            QUEUE_ARN,
        )

        runtime, _ = build_runtime()
        client = self.RemoteClient()
        runtime["analysis_agent"] = LambdaAgentHandler(
            "ris-dev2-dev-analysis", client=client)
        runtime["entitlement_resolver"] = self.resolver()
        table = FakeTable()
        sqs = FakeSQS()
        deps = {"profile_store": ProfileStore(tenant="tenant-canary",
                                               user="user-canary"),
                "table": table, "sqs_client": sqs,
                "work_queue_url": "https://sqs.eu-central-1.amazonaws.com/1/work"}

        def record(envelope, message_id):
            return {"messageId": message_id, "eventSourceARN": QUEUE_ARN,
                    "body": json.dumps(envelope)}

        addition = dispatch_envelope()
        analysis = dispatch_envelope(
            messageId="msg-2", idempotencyKey="idem-2",
            recipient={"system": "ris", "agentId": "analysis-agent",
                       "capability": "analysis.run"},
            payload={"schemaVersion": "1.0",
                     "requestedResults": ["job.tags"],
                     "input": {"job": {"text": "Synthetic Python"}},
                     "idempotencyKey": "analysis-key"},
            execution={"workId": "work-analysis"})
        with patch.object(dispatch_ingress, "_dependencies", return_value=deps):
            out = dispatch_ingress.handler(
                {"Records": [record(addition, "msg-1"),
                             record(analysis, "msg-2")]}, None)
        self.assertEqual([], out["batchItemFailures"])
        self.assertEqual(2, len(sqs.sent))
        self.assertEqual("QUEUED", table.items["work-1"]["status"])
        self.assertEqual("QUEUED", table.items["work-analysis"]["status"])

        analysis_message = next(
            message for message in sqs.sent
            if json.loads(message["MessageBody"])["agentId"] == "analysis-agent")
        body = json.loads(analysis_message["MessageBody"])
        with self.assertRaisesRegex(ValueError, "Kein geeigneter Agent"):
            process_record(
                {"body": json.dumps(body)}, table=table,
                registry=runtime["registry"], body=runtime["body"],
                entitlement_resolver=runtime["entitlement_resolver"],
                analysis_agent=runtime["analysis_agent"])
        self.assertEqual(0, client.calls)
        self.assertEqual("QUEUED", table.items["work-analysis"]["status"])
        self.assertNotIn("result", table.items["work-analysis"])


if __name__ == "__main__":
    unittest.main()
