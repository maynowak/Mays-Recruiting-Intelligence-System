"""Reference-agent descriptor with verified local package evidence."""

from agents.ecosystem.local_privacy import load_local_privacy_material
from agents.ecosystem.privacy_contract import PRIVACY_CONTRACT_VERSION
from agents.ecosystem.registry import (
    AgentDescriptor, AgentStatus, ExecutionProfile,
)

REFERENCE_AGENT_ID = "reference_agent"
REFERENCE_CAPABILITY = "reference.echo"


def get_reference_descriptor() -> AgentDescriptor:
    declaration, evidence, source_sha, artifact_sha = load_local_privacy_material(
        "reference-agent", REFERENCE_CAPABILITY)
    return AgentDescriptor(
        agent_id=REFERENCE_AGENT_ID, name=REFERENCE_AGENT_ID, version="1.0.0",
        status=AgentStatus.ACTIVE, capabilities=[REFERENCE_CAPABILITY],
        supported_bodies=["1.0.0"], supported_runtimes=["python3.14"],
        execution_profile=ExecutionProfile.LAMBDA, risk_level="low",
        description="Bounded synthetic reference echo (local QA only)",
        privacy_contract_version=(PRIVACY_CONTRACT_VERSION if declaration else None),
        privacy_declarations=({REFERENCE_CAPABILITY: declaration}
                              if declaration else {}),
        privacy_evidence=({REFERENCE_CAPABILITY: evidence} if evidence else {}),
        source_sha=source_sha, artifact_sha256=artifact_sha,
    )
