"""Synthetic public-route exercise of persistent C1A/C1B lifecycle wiring."""

import json
import os
import sys
import threading
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from unittest.mock import patch

import pytest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "lambda"))

import handler  # noqa: E402
from agents.ecosystem.privacy_document_erasure import DocumentErasureIntegration  # noqa: E402
from agents.ecosystem.privacy_deletion_ledger import (  # noqa: E402
    DeletionLedgerError, LedgerScope, LocalDeletionLedger,
)
from agents.ecosystem.privacy_erasure_repository import (  # noqa: E402
    ErasureOperationRepository, WriteFreezeRepository,
)
from agents.ecosystem.privacy_profile_erasure import ProfileOnlyErasureExecutor  # noqa: E402
from agents.ecosystem.privacy_public_lifecycle import PublicErasureLifecycle  # noqa: E402
from agents.ecosystem.privacy_s3_erasure import (  # noqa: E402
    FencedS3ErasureOrchestrator, S3VersionRef,
)
from tests.test_privacy_erasure_repository import (  # noqa: E402
    ConditionalFakeTable, FreezeFakeTable,
)
from tests.test_r08_c1a_profile_only_erasure import Profiles, item  # noqa: E402
from tests.test_r08_c1b_document_erasure_integration import (  # noqa: E402
    PhaseFake, S3Fake,
)


def test_production_builder_stays_disabled_without_all_explicit_gates():
    flags = (
        'ERASURE_OPERATION_REPOSITORY_ENABLED', 'ERASURE_WRITE_FREEZE_ENABLED',
        'ERASURE_S3_PHASE_REPOSITORY_ENABLED', 'ERASURE_S3_EXECUTION_ENABLED',
        'ERASURE_S3_QUIESCENCE_ENABLED',
        'ERASURE_UPLOAD_TICKET_LEDGER_ENABLED', 'ERASURE_UPLOAD_CUTOVER_ENABLED',
        'DELETION_LEDGER_ENABLED')
    with patch.dict(os.environ, {name: 'false' for name in flags}, clear=False), \
            patch.object(handler, '_get_dynamodb', side_effect=AssertionError(
                'disabled composition must not construct clients')):
        assert handler._build_public_erasure_lifecycle() is None


def test_production_builder_composes_existing_components_without_live_calls():
    flags = (
        'ERASURE_OPERATION_REPOSITORY_ENABLED', 'ERASURE_WRITE_FREEZE_ENABLED',
        'ERASURE_S3_PHASE_REPOSITORY_ENABLED', 'ERASURE_S3_EXECUTION_ENABLED',
        'ERASURE_S3_QUIESCENCE_ENABLED',
        'ERASURE_UPLOAD_TICKET_LEDGER_ENABLED', 'ERASURE_UPLOAD_CUTOVER_ENABLED',
        'DELETION_LEDGER_ENABLED')
    names = (
        'ERASURE_OPERATION_TABLE', 'PARTNER_PROFILE_TABLE',
        'ERASURE_S3_PHASE_TABLE', 'UPLOAD_TICKET_LEDGER_TABLE',
        'UPLOAD_CUTOVER_TABLE', 'UPLOAD_CUTOVER_ID', 'DOCUMENTS_BUCKET',
        'USER_PROFILE_TABLE', 'DELETION_LEDGER_TABLE')
    environment = {name: 'true' for name in flags}
    environment.update({name: f'local-{name.lower()}' for name in names})
    environment['UPLOAD_CUTOVER_ID'] = 'approved-cutover-06d'
    dynamodb = type('DynamoDBFake', (), {
        'meta': type('Meta', (), {'client': object()})(),
        'Table': staticmethod(lambda _name: object()),
    })()
    with patch.dict(os.environ, environment, clear=False), \
            patch.object(handler, '_get_dynamodb', return_value=dynamodb), \
            patch('boto3.client', return_value=object()):
        lifecycle = handler._build_public_erasure_lifecycle()
    assert isinstance(lifecycle, PublicErasureLifecycle)
    assert isinstance(lifecycle.document_integration, DocumentErasureIntegration)
    assert lifecycle.document_integration.profile_executor.deletion_ledger.enabled is True
    assert lifecycle.document_integration.adapter.supports_fencing is True
    assert lifecycle.document_integration.adapter.local_only is False


class InterruptAfterC1A:
    def __init__(self, executor, real_integration):
        self.executor = executor
        self.real_integration = real_integration
        self.interrupt = True

    def run(self, operation, context, **kwargs):
        if self.interrupt:
            self.executor.run(operation, context)
            self.interrupt = False
            raise SystemExit("synthetic process termination after durable C1A checkpoint")
        return self.real_integration.run(operation, context, **kwargs)


def build_lifecycle(operation_table, freeze_table, profiles, s3_adapter,
                    phases, *, interrupt=False, deletion_ledger=None):
    operations = ErasureOperationRepository(
        table=operation_table, table_name="synthetic-erasure-operations",
        enabled=True)
    freezes = WriteFreezeRepository(
        table=freeze_table, table_name="synthetic-partner-profiles", enabled=True)
    executor = ProfileOnlyErasureExecutor(
        profile_repository=profiles, operation_repository=operations,
        delete_user_profile=lambda *_args, **_kwargs: None,
        deletion_ledger=deletion_ledger, page_size=1)
    s3 = FencedS3ErasureOrchestrator(
        phases=phases, adapter=s3_adapter, enabled=True)
    integration = DocumentErasureIntegration(
        profile_executor=executor, profile_repository=profiles,
        operation_repository=operations, s3_orchestrator=s3,
        phases=phases, adapter=s3_adapter, allow_synthetic_completion=False)
    public_integration = (InterruptAfterC1A(executor, integration)
                          if interrupt else integration)
    return PublicErasureLifecycle(
        operations=operations, freezes=freezes,
        document_integration=public_integration)


def request(mode, *, body=None, user="u1", tenant="t1", partner="p1",
            issuer="issuer"):
    claims = {
        "sub": user, "custom:tenant_id": tenant,
        "custom:partner_application_id": partner,
        "iss": issuer, "token_use": "access", "client_id": "client-test",
    }
    return {
        "httpMethod": "POST", "path": "/me/erasure",
        "queryStringParameters": {"mode": mode},
        "body": json.dumps(body or {}),
        "requestContext": {"authorizer": {"jwt": {"claims": claims}}},
    }


def test_public_preview_execute_interrupt_resume_and_inspect():
    operation_table = ConditionalFakeTable()
    freeze_table = FreezeFakeTable()
    profiles = Profiles({
        "cv-1": item("cv-1", "CVDocument", cvId="cv-1", documentId="doc-1"),
        "sp-1": item("sp-1", "CVSearchProfile", cvId="cv-1",
                      searchProfileId="sp-1", parentId="cv-1"),
    }, page_size=1)
    key = "tenant/t1/users/u1/documents/doc-1"
    s3_adapter = S3Fake([
        S3VersionRef(key, "v1"), S3VersionRef(key, "marker-1", True),
    ])
    phases = PhaseFake()
    class RecordingDeletionLedger:
        def __init__(self):
            self.states = {}

        def mark_erasure_result(self, *, operation_id, scope, resource_type,
                                resource_ref, complete):
            self.states[(operation_id, resource_type, resource_ref)] = (
                "ABSENT_AFTER_ERASURE" if complete else "PRESENT_BEFORE_ERASURE")

    ledger = RecordingDeletionLedger()
    first = build_lifecycle(operation_table, freeze_table, profiles,
                            s3_adapter, phases, interrupt=True,
                            deletion_ledger=ledger)
    restarted = build_lifecycle(operation_table, freeze_table, profiles,
                                s3_adapter, phases, deletion_ledger=ledger)
    services = [first, restarted, restarted, restarted]
    factory = lambda: services.pop(0)
    registry = {"status": "ACTIVE", "applicationId": "p1", "tenantId": "t1"}

    with patch("handler._build_public_erasure_lifecycle", side_effect=factory), patch(
            "agents.ecosystem.partner_registry.resolve_partner_application",
            return_value=registry):
        # A preview never authorizes or invokes execute; its inventory stays
        # explicit about unsupported categories even with synthetic stores.
        with patch("handler._build_erasure_preview_inventory", return_value={
                "complete": False, "categories": {
                    "cvDocuments": {"status": "INVENTORIED", "supported": True,
                                     "count": 1},
                    "s3Versions": {"status": "UNSUPPORTED", "supported": False,
                                   "count": None}},
                "unsupportedCategories": ["s3Versions"]}):
            preview = handler.handler(request("preview"), None)
        assert preview["statusCode"] == 200
        assert json.loads(preview["body"])["mutated"] is False

        with pytest.raises(SystemExit):
            handler.handler(request("execute", body={"idempotencyKey": "idem-public-01"}), None)

        # A fresh service instance and repository object see the persisted
        # operation/checkpoint and resume the same identity-bound operation.
        resumed = handler.handler(request(
            "resume", body={"operationId": next(
                item["operationId"] for item in operation_table.items.values()
                if item.get("resourceType") == "ErasureOperation")}), None)
        assert resumed["statusCode"] == 207
        result = json.loads(resumed["body"])
        assert result["status"] == "PARTIAL"  # other G5 categories remain open
        assert result["progress"]["cvDocuments"]["status"] == "COMPLETED"
        assert result["progress"]["credentials"]["status"] == "PENDING"
        assert len(s3_adapter.deleted) == 2
        assert {ref.version_id for ref in s3_adapter.deleted} == {"v1", "marker-1"}

        replay = handler.handler(request(
            "execute", body={"idempotencyKey": "idem-public-01"}), None)
        assert replay["statusCode"] == 207
        assert json.loads(replay["body"])["operationId"] == result["operationId"]
        assert len(s3_adapter.deleted) == 2

        operation_id = result["operationId"]
        inspected = handler.handler(request(
            "inspect", body={"operationId": operation_id}), None)
        assert inspected["statusCode"] == 200
        inspected_body = json.loads(inspected["body"])
        assert inspected_body["operationId"] == operation_id
        assert inspected_body["progress"]["cvDocuments"]["status"] == "COMPLETED"
        assert inspected_body["progress"]["credentials"]["status"] == "PENDING"
        assert profiles.items == {}
        assert ledger.states
        assert all(state == "ABSENT_AFTER_ERASURE" for state in ledger.states.values())
        assert {kind for _, kind, _ in ledger.states} >= {
            "PROFILE_RESOURCE", "CV_DOCUMENT", "S3_OBJECT", "USER_PROFILE"}


def test_public_lifecycle_rejects_foreign_inspect_and_body_identity_override():
    operation_table = ConditionalFakeTable()
    freeze_table = FreezeFakeTable()
    profiles = Profiles({}, page_size=1)
    adapter = S3Fake([])
    phases = PhaseFake()
    lifecycle = build_lifecycle(operation_table, freeze_table, profiles,
                                adapter, phases)
    registry = {"status": "ACTIVE", "applicationId": "p1", "tenantId": "t1"}
    with patch("handler._build_public_erasure_lifecycle", return_value=lifecycle), patch(
            "agents.ecosystem.partner_registry.resolve_partner_application",
            return_value=registry):
        bad_body = handler.handler(request(
            "execute", body={"idempotencyKey": "idem-public-02", "userId": "victim"}), None)
        assert bad_body["statusCode"] == 400
        foreign = handler.handler(request(
            "inspect", body={"operationId": "erasure-foreign-operation"}, user="other"), None)
        assert foreign["statusCode"] == 404


def test_public_execution_fails_closed_without_production_fenced_adapter():
    registry = {"status": "ACTIVE", "applicationId": "p1", "tenantId": "t1"}
    with patch("agents.ecosystem.partner_registry.resolve_partner_application",
               return_value=registry):
        response = handler.handler(request(
            "execute", body={"idempotencyKey": "idem-unavailable-01"}), None)
    assert response["statusCode"] == 503
    assert "unavailable" in json.loads(response["body"])["error"].lower()


def test_public_pre_serving_restore_gate_requires_complete_clean_ledger():
    operation_table = ConditionalFakeTable()
    freeze_table = FreezeFakeTable()
    ledger = LocalDeletionLedger()
    lifecycle = build_lifecycle(
        operation_table, freeze_table, Profiles({}), S3Fake([]), PhaseFake(),
        deletion_ledger=ledger)
    owner = {"userId": "u1", "tenantId": "t1",
             "partnerApplicationId": "p1", "issuer": "issuer"}
    with pytest.raises(DeletionLedgerError, match="MISSING_LEDGER_EVIDENCE"):
        lifecycle.pre_serving_restore_gate(
            operation_id="restore-op", user_context=owner,
            restored_resources=[], inventory_complete=True)

    ledger.mark_erasure_result(
        operation_id="restore-op",
        scope=LedgerScope("u1", "t1", "p1", "issuer"),
        resource_type="PROFILE_RESOURCE", resource_ref="erased-profile",
        complete=True)
    with pytest.raises(DeletionLedgerError, match="RESTORED_ERASED_RESOURCE"):
        lifecycle.pre_serving_restore_gate(
            operation_id="restore-op", user_context=owner,
            restored_resources=[{
                "tenantId": "t1", "userId": "u1",
                "partnerApplicationId": "p1", "issuer": "issuer",
                "resourceType": "PROFILE_RESOURCE",
                "resourceRef": "erased-profile",
            }], inventory_complete=True)
    with pytest.raises(DeletionLedgerError, match="MISSING_INVENTORY_COMPLETENESS"):
        lifecycle.pre_serving_restore_gate(
            operation_id="restore-op", user_context=owner,
            restored_resources=[], inventory_complete=False)
    clean = lifecycle.pre_serving_restore_gate(
        operation_id="restore-op", user_context=owner,
        restored_resources=[], inventory_complete=True)
    assert clean.status == "CLEAN"
    assert clean.inventory_complete is True


def test_parallel_public_execute_requests_for_one_subject_are_freeze_exclusive():
    operation_table = ConditionalFakeTable()
    freeze_table = FreezeFakeTable()
    profiles = Profiles({}, page_size=1)
    adapter = S3Fake([])
    phases = PhaseFake()
    entered = threading.Event()
    release = threading.Event()

    class BlockingIntegration:
        def __init__(self):
            self.calls = 0

        def run(self, operation, _context, **_kwargs):
            self.calls += 1
            entered.set()
            assert release.wait(timeout=5)
            return operation

    operations = ErasureOperationRepository(
        table=operation_table, table_name="synthetic-erasure-operations",
        enabled=True)
    freezes = WriteFreezeRepository(
        table=freeze_table, table_name="synthetic-partner-profiles", enabled=True)
    integration = BlockingIntegration()
    lifecycle = PublicErasureLifecycle(
        operations=operations, freezes=freezes,
        document_integration=integration)
    registry = {"status": "ACTIVE", "applicationId": "p1", "tenantId": "t1"}

    with patch("handler._build_public_erasure_lifecycle", return_value=lifecycle), patch(
            "agents.ecosystem.partner_registry.resolve_partner_application",
            return_value=registry):
        with ThreadPoolExecutor(max_workers=2) as pool:
            first = pool.submit(handler.handler, request(
                "execute", body={"idempotencyKey": "idem-parallel-a"}), None)
            assert entered.wait(timeout=5)
            second = handler.handler(request(
                "execute", body={"idempotencyKey": "idem-parallel-b"}), None)
            release.set()
            first_response = first.result(timeout=5)

    assert first_response["statusCode"] == 200
    assert second["statusCode"] == 503
    assert integration.calls == 1
