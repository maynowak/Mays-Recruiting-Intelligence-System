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


def bind_synthetic_test_capability(descriptor, capability: str):
    declaration = CapabilityPrivacyDeclaration(
        capability=capability,
        processing_purpose="isolated synthetic unit test",
        technical_inputs=("value",),
        business_inputs=(),
        allowed_input_fields=("value",),
        input_field_types=(("value", "string"),),
        prohibited_inline_categories=("personal-data",),
        actor_identity="test-fixture",
        requester_identity="test-fixture",
        tenant_identity="test-fixture",
        authorization_requirements=("unit-test-only",),
        storage_locations=("none",),
        external_recipients=(),
        result_categories=("value",),
        allowed_result_fields=("value",),
        order_result_disposition="forbidden",
        allowed_order_result_fields=(),
        result_field_types=(("value", "string"),),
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
