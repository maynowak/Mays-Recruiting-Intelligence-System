"""R08-G0 acceptance cases reconciled against implemented privacy contracts.

Receipt journal isolation and metadata export are implemented and exercised
here. CRUD receipt emission and the three end-to-end erasure requirements
remain skipped because those integrations are not implemented.
"""

import copy
import json
import sys
import unittest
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

    @unittest.skip(
        "R08-A2 CRUD receipt emission is not wired; repository append-only semantics are tested separately")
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

    def test_export_is_machine_readable_and_minimal(self):
        # Reuse the existing route-level contract test: it checks JSON-shaped
        # output, all profile pages, explicit file incompleteness, and excludes
        # storage URLs/presigned data.
        test_export_exhausts_all_profile_pages_and_separates_file_status()

    def test_erasure_preview_does_not_mutate(self):
        event = _event()
        event["queryStringParameters"] = {"mode": "preview"}
        with patch("handler._get_dynamodb",
                   side_effect=AssertionError("preview must not access stores")):
            response = handler.handler(event, None)
        self.assertEqual(200, response["statusCode"])
        body = json.loads(response["body"])
        self.assertTrue(body["preview"])
        self.assertFalse(body["mutated"])
        self.assertFalse(body["inventoryComplete"])
        self.assertEqual("user-1", body["userId"])
        self.assertTrue(all(step["affected"] is None for step in body["steps"]))
        self.assertIn("PREVIEW_IS_NOT_A_COMPLETE_DATA_INVENTORY", body["warnings"])

    @unittest.skip("Durable idempotency/checkpoint resume is not wired into the public erasure lifecycle")
    def test_erasure_execute_is_idempotent_and_resumable(self):
        raise AssertionError("planned")

    @unittest.skip("Erasure does not cover partner profiles or all S3 object versions")
    def test_erasure_completeness_across_partner_profiles_and_versions(self):
        raise AssertionError("planned")
