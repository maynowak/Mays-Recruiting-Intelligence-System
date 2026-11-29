"""Local synthetic AnalysisAgent contract checks; no parser or provider egress."""

from agents.analysis.contracts import Identity
from agents.analysis_agent.agent import AnalysisAgent


class SyntheticOrchestrator:
    def run(self, request, identity, request_id=None):
        assert request["requestedResults"] == ["cv.tags"]
        assert identity.synthetic is True
        return {"schemaVersion": "1.0", "requestId": request_id,
                "results": {"cv.tags": {"stableId": "synthetic"}}}


def test_analysis_synthetic_identity_and_minimized_response():
    identity = Identity(
        tenant_id="tenant-synthetic", user_id="user-synthetic",
        entitlements=frozenset({"parse.cv"}), consent=True,
        consent_purpose="analysis-processing", consent_notice_approved=False,
        synthetic=True,
    )
    agent = AnalysisAgent(
        orchestrator=SyntheticOrchestrator(),
        identity_resolver=lambda _work: identity,
    )
    out = agent.process_work({
        "workId": "analysis-synthetic-1", "capability": "analysis.run",
        "tenantId": "tenant-synthetic", "userId": "user-synthetic",
        "payload": {
            "schemaVersion": "1.0", "requestedResults": ["cv.tags"],
            "input": {"cv": {"structured": {"skills": ["synthetic"]}}},
            "idempotencyKey": "analysis-synthetic-key",
        },
    })
    assert out["success"] is True
    assert set(out["data"]) == {"schemaVersion", "requestId", "results"}
    assert out["data"]["results"]["cv.tags"]["stableId"] == "synthetic"
