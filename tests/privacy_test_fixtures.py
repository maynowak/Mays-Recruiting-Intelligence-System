"""Synthetic, test-only capability evidence for generic pipeline unit tests.

These descriptors are process-local fixtures, not package evidence or runtime
approval. Production package evidence is still loaded through the normal
fail-closed registry path.
"""

from agents.ecosystem.privacy_contract import (
    PRIVACY_CONTRACT_VERSION,
    CapabilityPrivacyDeclaration,
    PrivacyEvidence,
    declaration_digest,
)


def bind_synthetic_test_capability(
    descriptor, capability: str, *,
    input_field_types=(('value', 'string'),),
    result_field_types=(('value', 'string'),),
):
    input_field_types = tuple(input_field_types)
    result_field_types = tuple(result_field_types)
    input_fields = tuple(name for name, _ in input_field_types)
    result_fields = tuple(name for name, _ in result_field_types)
    declaration = CapabilityPrivacyDeclaration(
        capability=capability,
        processing_purpose="isolated synthetic unit test",
        technical_inputs=input_fields,
        business_inputs=(),
        allowed_input_fields=input_fields,
        input_field_types=input_field_types,
        prohibited_inline_categories=("personal-data",),
        actor_identity="test-fixture",
        requester_identity="test-fixture",
        tenant_identity="test-fixture",
        authorization_requirements=("unit-test-only",),
        storage_locations=("none",),
        external_recipients=(),
        result_categories=("value",),
        allowed_result_fields=result_fields,
        order_result_disposition="forbidden",
        allowed_order_result_fields=(),
        result_field_types=result_field_types,
        lifecycle_phases=("execution",),
        cleanup_mechanism="no-storage",
    )
    source_sha = "a" * 40
    artifact_sha = "b" * 64
    evidence = PrivacyEvidence(
        agent_id=descriptor.agent_id,
        agent_version=descriptor.version,
        capability=capability,
        contract_version=PRIVACY_CONTRACT_VERSION,
        contract_sha256=declaration_digest(declaration),
        source_sha=source_sha,
        test_report_sha256="c" * 64,
        artifact_sha256=artifact_sha,
        tests_passed=True,
        source_commit=source_sha,
        test_selection_sha256="d" * 64,
        build_tool_version="synthetic-test-fixture",
    )
    descriptor.privacy_contract_version = PRIVACY_CONTRACT_VERSION
    descriptor.privacy_declarations = {capability: declaration}
    descriptor.privacy_evidence = {capability: evidence}
    descriptor.privacy_source_shas = {capability: source_sha}
    descriptor.privacy_artifact_shas = {capability: artifact_sha}
    descriptor.source_sha = source_sha
    descriptor.artifact_sha256 = artifact_sha
    return descriptor


def synthetic_agent_descriptor(
    agent_id: str, capability: str, *, version: str = '1.0.0',
    input_field_types=(('value', 'string'),),
    result_field_types=(('value', 'string'),),
):
    """Build a process-local descriptor; never package/activation evidence."""
    from agents.ecosystem.registry import AgentDescriptor, AgentStatus

    descriptor = AgentDescriptor(
        agent_id=agent_id, name=agent_id, version=version,
        status=AgentStatus.ACTIVE, capabilities=[capability],
    )
    return bind_synthetic_test_capability(
        descriptor, capability,
        input_field_types=input_field_types,
        result_field_types=result_field_types,
    )


def synthetic_reference_descriptor():
    return synthetic_agent_descriptor(
        'reference_agent', 'reference.echo',
        input_field_types=(('message', 'bounded-string:256'),),
        result_field_types=(
            ('echoed', 'object'), ('workId', 'string'), ('agentId', 'string'),
            ('capability', 'string'), ('processedAt', 'string'),
        ),
    )


def synthetic_dummy_descriptor(agent_id: str):
    return synthetic_agent_descriptor(
        agent_id, agent_id, version='0.0.1-dev',
        input_field_types=(('probe', 'bounded-string:64'),),
        result_field_types=(
            ('processed_by', 'string'), ('capability', 'string'),
            ('input', 'object'), ('workId', 'string'), ('processedAt', 'string'),
        ),
    )
