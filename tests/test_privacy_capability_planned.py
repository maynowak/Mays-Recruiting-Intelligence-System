"""R08-G0 acceptance cases reconciled against implemented privacy contracts.

Receipt journal isolation, metadata export and the C1A/C1B synthetic erasure
composition are exercised here. CRUD receipt emission remains gated on its
documented atomic R08-A2 integration/policy decision.
"""

import copy
import json
import sys
import os
import unittest
from dataclasses import replace as dataclass_replace
from pathlib import Path
from datetime import datetime, timezone
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from agents.ecosystem.privacy_receipt import PrivacyContextV1  # noqa: E402
from agents.ecosystem.privacy_receipt_journal import (  # noqa: E402
    PrivacyReceiptJournal, PrivacyReceiptNotFound,
)
from jobsearch.partner_profile_repository import PartnerProfileRepository  # noqa: E402
from tests.test_partner_manual_profiles_api import FakeDynamo  # noqa: E402
from tests.test_partner_profile_integration_harness import _cv  # noqa: E402
from tests.test_partner_privacy_inspection import (  # noqa: E402
    test_export_exhausts_all_profile_pages_and_separates_file_status,
)
from tests.test_privacy_receipt_journal import (  # noqa: E402
    CTX, FakeReceiptTable, make_receipt,
)
from tests.test_public_application_erasure import (  # noqa: E402
    _event, handler,
)

NOW = datetime(2026, 11, 1, tzinfo=timezone.utc)


class TestPlannedPrivacyCapability(unittest.TestCase):
    def test_receipts_are_identity_isolated(self):
        table = FakeReceiptTable()
        cursor_dynamo = FakeDynamo()
        cursor_repo = PartnerProfileRepository(table_name="partner-profiles")
        cursor_repo._table = cursor_dynamo
        cursor_repo._client = cursor_dynamo
        journal = PrivacyReceiptJournal(
            table_name="privacy-receipts-test", table=table, enabled=True,
            cursor_repo=cursor_repo, clock=lambda: NOW)
        receipt = journal.append_receipt(make_receipt(), CTX)

        for field, value in (
                ("user_id", "synthetic-other-user"),
                ("tenant_id", "synthetic-other-tenant"),
                ("partner_application_id", "synthetic-other-partner"),
                ("issuer", "https://other.example/issuer")):
            values = {
                "user_id": CTX.user_id,
                "tenant_id": CTX.tenant_id,
                "partner_application_id": CTX.partner_application_id,
                "issuer": CTX.issuer,
            }
            values[field] = value
            other = PrivacyContextV1(**values)
            with self.subTest(field=field):
                with self.assertRaises(PrivacyReceiptNotFound):
                    journal.get_receipt(receipt.receipt_id, other)
                rows, cursor = journal.list_receipts(other)
                self.assertEqual([], rows)
                self.assertIsNone(cursor)

    def test_receipt_journal_is_append_only(self):
        table = FakeReceiptTable()
        cursor_dynamo = FakeDynamo()
        cursor_repo = PartnerProfileRepository(table_name="partner-profiles")
        cursor_repo._table = cursor_dynamo
        cursor_repo._client = cursor_dynamo
        journal = PrivacyReceiptJournal(
            table_name="privacy-receipts-test", table=table, enabled=True,
            cursor_repo=cursor_repo, clock=lambda: NOW)
        first = journal.append_receipt(make_receipt(), CTX)
        before = copy.deepcopy(table.items[first.receipt_id])
        replay = journal.append_receipt(make_receipt(), CTX)

        self.assertEqual(first, replay)
        self.assertEqual(before, table.items[first.receipt_id])
        self.assertFalse(hasattr(journal, "update_receipt"))
        self.assertFalse(hasattr(journal, "delete_receipt"))

    def test_profile_create_and_receipt_share_one_transaction(self):
        from jobsearch.partner_profile_repository import PartnerProfileRepository

        class CaptureClient:
            calls = []

            def transact_write_items(self, *, TransactItems):
                self.calls.append(TransactItems)

        dynamo = FakeDynamo()
        client = CaptureClient()
        repo = PartnerProfileRepository(table_name="synthetic-profiles")
        repo._table = dynamo
        repo._client = client
        journal = PrivacyReceiptJournal(
            table_name="synthetic-receipts", table=FakeReceiptTable(),
            enabled=True, clock=lambda: NOW)
        repo._privacy_receipt_journal = journal

        with patch.dict(os.environ, {"PRIVACY_RECEIPT_JOURNAL_ENABLED": "true"}):
            created = repo.create(
                _cv("receipt-cv"), user_id=CTX.user_id,
                tenant_id=CTX.tenant_id,
                partner_app_id=CTX.partner_application_id, issuer=CTX.issuer)

        self.assertEqual("receipt-cv", created)
        actions = client.calls[0]
        profile_put = next(action["Put"] for action in actions
                           if action.get("Put", {}).get("TableName")
                           == "synthetic-profiles")
        receipt_put = next(action["Put"] for action in actions
                           if action.get("Put", {}).get("TableName")
                           == "synthetic-receipts")
        self.assertEqual("attribute_not_exists(receiptId)",
                         receipt_put["ConditionExpression"])
        self.assertEqual("attribute_not_exists(resourceId)",
                         profile_put["ConditionExpression"])
        self.assertEqual(1, sum(
            action.get("Put", {}).get("TableName") == "synthetic-profiles"
            for action in actions))
        receipt_payload = receipt_put["Item"]["payload"]["M"]
        self.assertEqual("PROFILE_CREATED", receipt_payload["eventType"]["S"])
        self.assertNotIn("resourceId", receipt_payload)
        self.assertNotIn("cvText", receipt_payload)

    def test_profile_receipt_production_gate_stays_disabled(self):
        from jobsearch.partner_profile_repository import PartnerProfileRepository
        from tests.test_partner_profile_integration_harness import _cv

        class CaptureClient:
            calls = []

            def transact_write_items(self, *, TransactItems):
                self.calls.append(TransactItems)

        dynamo = FakeDynamo()
        client = CaptureClient()
        repo = PartnerProfileRepository(table_name="synthetic-profiles")
        repo._table = dynamo
        repo._client = client
        repo._privacy_receipt_journal = PrivacyReceiptJournal(
            table_name="synthetic-receipts", table=FakeReceiptTable(),
            enabled=True, clock=lambda: NOW)
        with patch.dict(os.environ, {"PRIVACY_RECEIPT_JOURNAL_ENABLED": "false"}):
            repo.create(_cv("gate-cv"), user_id=CTX.user_id,
                        tenant_id=CTX.tenant_id,
                        partner_app_id=CTX.partner_application_id,
                        issuer=CTX.issuer)
        self.assertEqual(1, len(client.calls))
        self.assertFalse(any(
            action.get("Put", {}).get("TableName") == "synthetic-receipts"
            for action in client.calls[0]))

    def test_preview_inventories_supported_categories_and_marks_rest_unsupported(self):
        from types import SimpleNamespace

        class ProfileRepo:
            calls = []

            def __init__(self, **_kwargs):
                self.pages = 0

            def list_by_user(self, *args, **kwargs):
                self.calls.append((args, kwargs))
                self.pages += 1
                if self.pages == 1:
                    return ([object()], {"resourceId": "cursor"})
                return ([object()], None)

        class AppRepo:
            def __init__(self, **_kwargs):
                pass

            def list_by_user(self, *args, **kwargs):
                return ([{"applicationId": "synthetic"}], None)

        class Ddb:
            def Table(self, _name):
                return SimpleNamespace(get_item=lambda **_kwargs: {"Item": {"userId": "user-1"}})

        with patch.dict(os.environ, {
                "PARTNER_PROFILE_TABLE": "synthetic-partner-profiles",
                "USER_PROFILE_TABLE": "synthetic-user-profiles",
                "APPLICATIONS_TABLE": "synthetic-applications"}), patch(
                    "jobsearch.partner_profile_repository.PartnerProfileRepository",
                    ProfileRepo), patch(
                    "jobsearch.application_repository.ApplicationRepository",
                    AppRepo), patch("handler._get_dynamodb", return_value=Ddb()):
            inventory = handler._build_erasure_preview_inventory({
                "userId": "user-1", "tenantId": "tenant-1",
                "partnerApplicationId": "partner-1",
                "issuer": "https://issuer.example",
            })

        self.assertFalse(inventory["complete"])
        self.assertEqual(2, inventory["categories"]["atsSearchProfiles"]["count"])
        self.assertEqual(1, inventory["categories"]["applications"]["count"])
        self.assertTrue(inventory["categories"]["userProfile"]["supported"])
        self.assertEqual("UNSUPPORTED", inventory["categories"]["s3Versions"]["status"])
        self.assertIn("credentials", inventory["unsupportedCategories"])
        self.assertIn("privacyReceipts", inventory["unsupportedCategories"])

    def test_export_is_machine_readable_and_minimal(self):
        # Reuse the existing route-level contract test: it checks JSON-shaped
        # output, all profile pages, explicit file incompleteness, and excludes
        # storage URLs/presigned data.
        test_export_exhausts_all_profile_pages_and_separates_file_status()

    def test_erasure_preview_does_not_mutate(self):
        event = _event()
        event["queryStringParameters"] = {"mode": "preview"}
        inventory = {
            "complete": False,
            "categories": {
                "cvDocuments": {"status": "INVENTORIED", "supported": True,
                                 "count": 2},
                "s3Versions": {"status": "UNSUPPORTED", "supported": False,
                               "count": None},
            },
            "unsupportedCategories": ["s3Versions"],
        }
        with patch("handler._build_erasure_preview_inventory",
                   return_value=inventory), patch(
                       "agents.ecosystem.partner_registry.resolve_partner_application",
                       return_value={"status": "ACTIVE", "applicationId": "partner-1",
                                     "tenantId": "tenant-1"}):
            response = handler.handler(event, None)
        self.assertEqual(200, response["statusCode"])
        body = json.loads(response["body"])
        self.assertTrue(body["preview"])
        self.assertFalse(body["mutated"])
        self.assertFalse(body["inventoryComplete"])
        self.assertEqual("user-1", body["userId"])
        self.assertTrue(all(step["affected"] is None for step in body["steps"]))
        self.assertIn("PREVIEW_IS_NOT_A_COMPLETE_DATA_INVENTORY", body["warnings"])
        self.assertEqual(2, body["inventory"]["categories"]["cvDocuments"]["count"])
        self.assertEqual(["s3Versions"], body["inventory"]["unsupportedCategories"])

    def test_erasure_execute_is_idempotent_and_resumable(self):
        from agents.ecosystem.privacy_erasure_contract import (
            ErasureExecutionContextV1, OPERATION_SCOPE_USER, new_operation,
        )
        from agents.ecosystem.privacy_erasure_repository import ErasureOperationRepository
        from agents.ecosystem.privacy_profile_erasure import ProfileOnlyErasureExecutor
        from tests.test_r08_c1a_profile_only_erasure import (
            Profiles, item,
        )
        from tests.test_privacy_erasure_repository import ConditionalFakeTable

        profiles = Profiles({
            "ats": item("ats", "ATSSearchProfile", atsProfileId="ats"),
            "manual": item("manual", "ManualSearchProfile", manualProfileId="manual"),
        }, page_size=1)
        scope = {
            "userId": "u1", "tenantId": "t1",
            "partnerApplicationId": "p1", "issuer": "issuer",
        }
        table = ConditionalFakeTable()
        store = ErasureOperationRepository(
            table=table, table_name="synthetic-erasure-operations", enabled=True)
        pending = new_operation(
            operation_id="op_resume_0123456789", idempotency_key="idem_resume_012345",
            user_id="u1", tenant_id="t1", partner_application_id="p1",
            issuer="issuer", scope=OPERATION_SCOPE_USER,
            now=NOW.isoformat())
        store.create(pending, scope)
        operation = store.resume(pending.operation_id, context=scope, now=NOW.isoformat())
        context = ErasureExecutionContextV1(
            operation_id=operation.operation_id, user_id="u1", tenant_id="t1",
            partner_application_id="p1", issuer="issuer", scope=OPERATION_SCOPE_USER,
            operation_version=operation.version, freeze_version=1)
        first = ProfileOnlyErasureExecutor(
            profile_repository=profiles, operation_repository=store,
            delete_user_profile=lambda *args, **kwargs: None,
            page_size=1).run(operation, context)
        self.assertEqual("PARTIAL", first.status)  # documents remain explicit
        self.assertEqual(["ats", "manual"], profiles.deleted)

        # Reconstruct the repository around the same persisted table to model
        # a process restart, then replay with the exact identity/keyed operation.
        restarted_store = ErasureOperationRepository(
            table=table, table_name="synthetic-erasure-operations", enabled=True)
        partial = restarted_store.get(pending.operation_id, scope)
        resumed_operation = restarted_store.resume(
            pending.operation_id, context=scope, now=NOW.isoformat())
        resumed_context = dataclass_replace(
            context, operation_version=resumed_operation.version)
        resumed = ProfileOnlyErasureExecutor(
            profile_repository=profiles, operation_repository=restarted_store,
            delete_user_profile=lambda *args, **kwargs: None,
            page_size=1).run(resumed_operation, resumed_context)
        self.assertEqual("PARTIAL", resumed.status)
        self.assertEqual(["ats", "manual"], profiles.deleted)
        self.assertEqual("COMPLETED", resumed.progress["atsSearchProfiles"].status)
        self.assertGreater(resumed.version, partial.version)

    def test_erasure_completeness_across_partner_profiles_and_versions(self):
        # Execute the existing C1A/C1B synthetic integration acceptance case:
        # it removes the whole profile hierarchy and every version/delete
        # marker, then verifies metadata release only after empty reinventory.
        from tests.test_r08_c1b_document_erasure_integration import (
            test_complete_user_fixture_removes_hierarchy_and_multiple_document_versions,
        )
        test_complete_user_fixture_removes_hierarchy_and_multiple_document_versions()
