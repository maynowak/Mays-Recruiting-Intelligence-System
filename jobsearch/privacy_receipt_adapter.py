"""Application adapter for atomic partner-profile privacy receipts.

This module keeps ecosystem receipt contracts outside the persistence
repository. The repository receives only a prepared DynamoDB transaction
action and still commits it atomically with the profile mutation.
"""

from __future__ import annotations

import os
from typing import Any, Optional


def prepare_crud_receipt(*, journal: Any, event_type: str,
                         resource_type: str, resource_id: str,
                         version: int, user_id: str, tenant_id: str,
                         partner_app_id: Optional[str], issuer: Optional[str],
                         recorded_at: str):
    """Return receipt transaction metadata, or ``None`` while disabled."""
    if os.environ.get(
        "PRIVACY_RECEIPT_JOURNAL_ENABLED", "false"
    ).strip().lower() != "true":
        return None

    from agents.ecosystem.privacy_receipt import (
        PrivacyContextV1, profile_crud_receipt,
    )
    if journal is None:
        from agents.ecosystem.privacy_receipt_journal import PrivacyReceiptJournal
        journal = PrivacyReceiptJournal()

    context = PrivacyContextV1(
        user_id=user_id, tenant_id=tenant_id,
        partner_application_id=partner_app_id, issuer=issuer)
    receipt = profile_crud_receipt(
        context=context, event_type=event_type,
        resource_type=resource_type, resource_id=resource_id,
        version=version, recorded_at=recorded_at)
    action, stored = journal.transaction_put(receipt, context)
    return action, journal, receipt, context, stored
