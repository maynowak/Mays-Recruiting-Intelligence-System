"""Synthetic transaction-atomicity checks for R08-A2 profile receipts."""

import copy
import os
import sys
import unittest
from dataclasses import replace
from pathlib import Path
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from agents.ecosystem.privacy_receipt_journal import PrivacyReceiptJournal  # noqa: E402
from jobsearch.partner_profile_repository import (  # noqa: E402
    PartnerProfileConflictError, PartnerProfileIndeterminateError,
    PartnerProfileRepository,
)
from tests.test_partner_manual_profiles_api import (  # noqa: E402
    FakeDynamo, USER, TENANT, PARTNER_APP, ISSUER, _unwrap,
)
from tests.test_partner_profile_integration_harness import _cv  # noqa: E402
from tests.test_privacy_receipt_journal import FakeReceiptTable  # noqa: E402


IDENTITY = {
    "user_id": USER, "tenant_id": TENANT,
    "partner_app_id": PARTNER_APP, "issuer": ISSUER,
}


class TransactionCancelled(Exception):
    def __init__(self, items, failed_index):
        super().__init__("transaction cancelled")
        reasons = [{"Code": "None"} for _ in items]
        reasons[failed_index] = {"Code": "ConditionalCheckFailed"}
        self.response = {"CancellationReasons": reasons}


class AtomicReceiptClient:
    """Apply fake profile and receipt writes as one indivisible transaction."""

    def __init__(self, profiles, receipts):
        self.profiles = profiles
        self.receipts = receipts
        self.calls = []
        self.fail_receipt_put = False

    def transact_write_items(self, *, TransactItems):
        self.calls.append(TransactItems)
        receipt_index = next((index for index, action in enumerate(TransactItems)
                              if action.get("Put", {}).get("TableName")
                              == "synthetic-receipts"), None)
        if self.fail_receipt_put and receipt_index is not None:
            raise TransactionCancelled(TransactItems, receipt_index)

        profile_actions = [action for action in TransactItems
                           if action.get("Put", {}).get("TableName")
                           != "synthetic-receipts"]
        # The base fake validates all profile/counter conditions. It is called
        # only after the receipt condition has also passed, modeling DynamoDB's
        # all-or-nothing transaction boundary.
        self.profiles.transact_write_items(TransactItems=profile_actions)
        for action in TransactItems:
            put = action.get("Put", {})
            if put.get("TableName") == "synthetic-receipts":
                item = {key: _unwrap(value) for key, value in put["Item"].items()}
                self.receipts.items[item["receiptId"]] = item


def build_repository():
    profiles = FakeDynamo()
    receipts = FakeReceiptTable()
    client = AtomicReceiptClient(profiles, receipts)
    repo = PartnerProfileRepository(table_name="synthetic-profiles")
    repo._table = profiles
    repo._client = client
    repo._privacy_receipt_journal = PrivacyReceiptJournal(
        table_name="synthetic-receipts", table=receipts, enabled=True)
    return repo, profiles, receipts, client


class TestCrudReceiptAtomicity(unittest.TestCase):
    def test_create_update_delete_emit_in_their_mutation_transaction(self):
        repo, profiles, receipts, client = build_repository()
        resource = _cv("atomic-profile-cv")
        with patch.dict(os.environ, {"PRIVACY_RECEIPT_JOURNAL_ENABLED": "true"}):
            repo.create(resource, **IDENTITY)
            repo.update(replace(resource, name="updated.pdf"), **IDENTITY)
            repo.delete("atomic-profile-cv", **IDENTITY)

        events = [entry["payload"]["eventType"]
                  for entry in receipts.items.values()]
        self.assertCountEqual(
            ["PROFILE_CREATED", "PROFILE_UPDATED", "PROFILE_DELETED"], events)
        self.assertEqual(3, len(client.calls))
        for actions in client.calls:
            receipt = next(action["Put"] for action in actions
                           if action.get("Put", {}).get("TableName")
                           == "synthetic-receipts")
            self.assertEqual("attribute_not_exists(receiptId)",
                             receipt["ConditionExpression"])
        self.assertNotIn("atomic-profile-cv", profiles.resources)

    def test_receipt_condition_failure_rolls_back_create_update_and_delete(self):
        repo, profiles, receipts, client = build_repository()
        resource = _cv("rollback-profile-cv")

        # Seed without emission so each failed transaction can be isolated.
        with patch.dict(os.environ, {"PRIVACY_RECEIPT_JOURNAL_ENABLED": "false"}):
            repo.create(resource, **IDENTITY)
        before = copy.deepcopy(profiles.resources["rollback-profile-cv"])

        with patch.dict(os.environ, {"PRIVACY_RECEIPT_JOURNAL_ENABLED": "true"}):
            client.fail_receipt_put = True
            with self.assertRaises(PartnerProfileConflictError):
                repo.update(replace(resource, name="must-rollback.pdf"), **IDENTITY)
            self.assertEqual(before, profiles.resources["rollback-profile-cv"])

            with self.assertRaises(PartnerProfileConflictError):
                repo.delete("rollback-profile-cv", **IDENTITY)
            self.assertEqual(before, profiles.resources["rollback-profile-cv"])

            with self.assertRaises(PartnerProfileIndeterminateError):
                repo.create(_cv("create-must-rollback"), **IDENTITY)
            self.assertNotIn("create-must-rollback", profiles.resources)

        self.assertEqual({}, receipts.items)
