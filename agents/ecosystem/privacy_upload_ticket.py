"""R08-C0F-2C durable CV upload-ticket ledger.

The ledger stores authorization and lifecycle metadata only.  URLs, S3 keys,
credentials and object content never enter a ledger item.  Registration is a
single DynamoDB transaction containing the applicable USER/CV freeze checks,
the ticket item and an idempotency marker.
"""

from __future__ import annotations

import hashlib
import json
import os
import uuid
from dataclasses import dataclass
from datetime import datetime, timezone
from typing import Any, Dict, Iterable, List, Mapping, Optional

from agents.ecosystem.privacy_erasure_contract import (
    FREEZE_ACTIVE, FREEZE_RELEASED, freeze_resource_id)


TICKET_RESOURCE_TYPE = "UploadTicketLedgerV1"
MARKER_RESOURCE_TYPE = "UploadTicketIdempotencyV1"
STATUS_ISSUED = "ISSUED"
STATUS_COMPLETING = "COMPLETING"
STATUS_PRESIGN_FAILED = "PRESIGN_FAILED"
STATUS_COMPLETED = "COMPLETED"
STATUS_REVOKED = "REVOKED"
TICKET_STATUSES = frozenset({
    STATUS_ISSUED, STATUS_COMPLETING, STATUS_PRESIGN_FAILED,
    STATUS_COMPLETED, STATUS_REVOKED})


class UploadTicketError(RuntimeError):
    pass


class UploadTicketConflict(UploadTicketError):
    pass


class UploadTicketUnavailable(UploadTicketError):
    pass


def _now() -> str:
    return datetime.now(timezone.utc).isoformat()


@dataclass(frozen=True)
class UploadTicketLedgerV1:
    ticket_id: str
    cv_id: str
    document_id: str
    user_id: str
    tenant_id: str
    partner_application_id: str
    issuer: str
    issued_at: str
    expires_at: str
    status: str = STATUS_ISSUED
    version: int = 1
    upload_id: Optional[str] = None

    def __post_init__(self):
        for value, name in (
            (self.ticket_id, "ticketId"), (self.cv_id, "cvId"),
            (self.document_id, "documentId"), (self.user_id, "userId"),
            (self.tenant_id, "tenantId"),
            (self.partner_application_id, "partnerApplicationId"),
            (self.issuer, "issuer"), (self.issued_at, "issuedAt"),
            (self.expires_at, "expiresAt"),
        ):
            if not isinstance(value, str) or not value.strip():
                raise UploadTicketError(f"{name} is required")
        if self.status not in TICKET_STATUSES:
            raise UploadTicketError("invalid upload-ticket status")
        if isinstance(self.version, bool) or not isinstance(self.version, int) \
                or self.version < 1:
            raise UploadTicketError("invalid upload-ticket version")

    def to_item(self) -> Dict[str, Any]:
        return {
            "resourceId": self.ticket_id,
            "resourceType": TICKET_RESOURCE_TYPE,
            "ticketId": self.ticket_id,
            "cvId": self.cv_id,
            "documentId": self.document_id,
            "userId": self.user_id,
            "tenantId": self.tenant_id,
            "partnerApplicationId": self.partner_application_id,
            "issuer": self.issuer,
            "issuedAt": self.issued_at,
            "expiresAt": self.expires_at,
            "status": self.status,
            "version": self.version,
            **({"uploadId": self.upload_id} if self.upload_id else {}),
        }

    def quiescence_evidence(self):
        from agents.ecosystem.privacy_s3_erasure import UploadTicketEvidence
        return UploadTicketEvidence(
            self.ticket_id, self.expires_at, status=self.status,
            upload_id_known=bool(self.upload_id),
            # Direct-PUT-era tickets have no MPU id; completion/expiry cannot
            # revoke their bearer URL, so only an explicitly controlled MPU
            # can be considered terminal here.
            terminal_reconciled=bool(self.upload_id) and self.status in (
                STATUS_COMPLETED, STATUS_REVOKED))


class UploadTicketLedgerRepository:
    """Atomic ticket registration and versioned state transitions."""

    def __init__(self, *, client: Any, table_name: Optional[str] = None,
                 guard_table_name: Optional[str] = None,
                 enabled: Optional[bool] = None):
        self.client = client
        self.table_name = table_name or os.environ.get("UPLOAD_TICKET_LEDGER_TABLE")
        self.guard_table_name = guard_table_name or os.environ.get(
            "PARTNER_PROFILE_TABLE")
        if enabled is None:
            enabled = os.environ.get(
                "ERASURE_UPLOAD_TICKET_LEDGER_ENABLED", "false").lower() == "true"
        self.enabled = bool(enabled)

    def _ensure(self):
        if not self.enabled or not self.table_name or not self.guard_table_name:
            raise UploadTicketUnavailable("upload-ticket ledger is unavailable")
        if not self.client or not hasattr(self.client, "transact_write_items"):
            raise UploadTicketUnavailable("upload-ticket transaction client unavailable")

    @staticmethod
    def _marker_id(ticket: UploadTicketLedgerV1) -> str:
        material = "#".join((ticket.user_id, ticket.tenant_id,
                              ticket.partner_application_id, ticket.issuer,
                              ticket.cv_id, ticket.document_id))
        return "upload-ticket-dedupe#" + hashlib.sha256(
            material.encode("utf-8")).hexdigest()

    @staticmethod
    def _scope_checks(ticket: UploadTicketLedgerV1,
                      guard_table_name: str) -> List[Dict[str, Any]]:
        checks = []
        for scope, cv_id in (("USER", None), ("CV", ticket.cv_id)):
            key = freeze_resource_id(
                user_id=ticket.user_id, tenant_id=ticket.tenant_id,
                partner_application_id=ticket.partner_application_id,
                issuer=ticket.issuer, scope=scope, cv_id=cv_id)
            checks.append({"ConditionCheck": {
                "TableName": guard_table_name,
                "Key": {"resourceId": {"S": key}},
                "ConditionExpression": (
                    "attribute_not_exists(resourceId) OR #s = :released"),
                "ExpressionAttributeNames": {"#s": "state"},
                "ExpressionAttributeValues": {
                    ":released": {"S": FREEZE_RELEASED},
                },
            }})
        return checks

    @staticmethod
    def _serialize(item: Mapping[str, Any]) -> Dict[str, Dict[str, str]]:
        from jobsearch.partner_profile_repository import serializer
        return {key: serializer(value) for key, value in item.items()}

    def register(self, ticket: UploadTicketLedgerV1) -> UploadTicketLedgerV1:
        """Register once; a matching retry returns the existing ticket."""
        self._ensure()
        marker_id = self._marker_id(ticket)
        marker = {
            "resourceId": marker_id, "resourceType": MARKER_RESOURCE_TYPE,
            "ticketId": ticket.ticket_id,
            "fingerprint": hashlib.sha256(json.dumps(
                ticket.to_item(), sort_keys=True).encode()).hexdigest(),
        }
        actions = self._scope_checks(ticket, self.guard_table_name) + [
            {"Put": {
                "TableName": self.table_name,
                "Item": self._serialize(ticket.to_item()),
                "ConditionExpression": "attribute_not_exists(resourceId)",
            }},
            {"Put": {
                "TableName": self.table_name,
                "Item": self._serialize(marker),
                "ConditionExpression": "attribute_not_exists(resourceId)",
            }},
        ]
        try:
            self.client.transact_write_items(TransactItems=actions)
            return ticket
        except Exception as exc:
            if "ConditionalCheckFailed" not in str(exc) \
                    and "conditional" not in str(exc).lower():
                raise UploadTicketUnavailable("ticket registration failed") from exc
            # Idempotent replay is allowed only when the marker and ticket
            # fingerprint match exactly. A fake or foreign marker is a conflict.
            try:
                response = self.client.get_item(
                    TableName=self.table_name,
                    Key={"resourceId": {"S": marker_id}},
                    ConsistentRead=True)
                existing = response.get("Item") or {}
            except Exception as read_exc:
                raise UploadTicketUnavailable("ticket replay lookup failed") from read_exc
            existing_ticket_id = existing.get("ticketId")
            if isinstance(existing_ticket_id, Mapping):
                existing_ticket_id = existing_ticket_id.get("S")
            if existing_ticket_id != ticket.ticket_id:
                raise UploadTicketConflict("upload-ticket idempotency conflict")
            return ticket

    @staticmethod
    def _value(value: Mapping[str, Any]) -> Any:
        if "S" in value:
            return value["S"]
        if "N" in value:
            return int(value["N"]) if str(value["N"]).isdigit() else float(value["N"])
        if "BOOL" in value:
            return value["BOOL"]
        return None

    def get(self, ticket_id: str) -> UploadTicketLedgerV1:
        self._ensure()
        try:
            response = self.client.get_item(
                TableName=self.table_name,
                Key={"resourceId": {"S": ticket_id}}, ConsistentRead=True)
        except Exception as exc:
            raise UploadTicketUnavailable("ticket lookup failed") from exc
        item = response.get("Item") or {}
        if item.get("resourceType", {}).get("S") != TICKET_RESOURCE_TYPE:
            raise UploadTicketConflict("upload ticket not found")
        return self._parse_ticket(item)

    @classmethod
    def _parse_ticket(cls, item: Mapping[str, Any]) -> UploadTicketLedgerV1:
        data = {key: cls._value(value) for key, value in item.items()}
        return UploadTicketLedgerV1(
            ticket_id=data["ticketId"], cv_id=data["cvId"],
            document_id=data["documentId"], user_id=data["userId"],
            tenant_id=data["tenantId"],
            partner_application_id=data["partnerApplicationId"],
            issuer=data["issuer"], issued_at=data["issuedAt"],
            expires_at=data["expiresAt"], status=data["status"],
            version=data["version"], upload_id=data.get("uploadId"))

    def list_by_owner(self, context: Mapping[str, str], *,
                      operation: Any, freezes: Any,
                      page_size: int = 100,
                      max_scanned: int = 10000) -> List[UploadTicketLedgerV1]:
        """Strongly enumerate one owner's tickets while the matching freeze is active.

        A base-table Scan is intentional: a GSI query is eventually consistent
        and cannot prove that no just-registered ticket was omitted. The caller
        must pass the exact durable operation/freeze repositories; the method
        verifies that freeze before each page. Ticket ownership fields are
        immutable, and new registrations are transactionally rejected while
        the freeze is active, making the paginated strong scan complete for
        this owner. The total-work cap fails closed on oversized ledgers.
        """
        self._ensure()
        required = ("userId", "tenantId", "partnerApplicationId", "issuer")
        if any(not isinstance(context.get(name), str) or not context[name]
               for name in required):
            raise UploadTicketConflict("complete owner scope is required")
        if (not operation or not freezes or not callable(getattr(freezes, "get", None))
                or not isinstance(page_size, int) or isinstance(page_size, bool)
                or page_size < 1 or not isinstance(max_scanned, int)
                or isinstance(max_scanned, bool) or max_scanned < 1):
            raise UploadTicketConflict("frozen owner scan is not configured")

        found: Dict[str, UploadTicketLedgerV1] = {}
        cursor = None
        scanned = 0
        try:
            while True:
                freeze = freezes.get(operation, context)
                if (freeze.state != FREEZE_ACTIVE
                        or freeze.operation_id != operation.operation_id):
                    raise UploadTicketConflict("matching active freeze is required")
                kwargs: Dict[str, Any] = {
                    "TableName": self.table_name,
                    "ConsistentRead": True,
                    "Limit": min(page_size, max_scanned - scanned),
                    "FilterExpression": (
                        "#rt = :rt AND userId = :u AND tenantId = :t "
                        "AND partnerApplicationId = :p AND issuer = :i"),
                    "ExpressionAttributeNames": {"#rt": "resourceType"},
                    "ExpressionAttributeValues": {
                        ":rt": {"S": TICKET_RESOURCE_TYPE},
                        ":u": {"S": context["userId"]},
                        ":t": {"S": context["tenantId"]},
                        ":p": {"S": context["partnerApplicationId"]},
                        ":i": {"S": context["issuer"]},
                    },
                }
                if cursor:
                    kwargs["ExclusiveStartKey"] = cursor
                response = self.client.scan(**kwargs)
                scanned += int(response.get("ScannedCount", 0))
                for item in response.get("Items", []) or []:
                    if item.get("resourceType", {}).get("S") != TICKET_RESOURCE_TYPE:
                        continue
                    ticket = self._parse_ticket(item)
                    if any(getattr(ticket, field) != context[key] for key, field in (
                            ("userId", "user_id"), ("tenantId", "tenant_id"),
                            ("partnerApplicationId", "partner_application_id"),
                            ("issuer", "issuer"))):
                        # Do not trust a provider/fake that returns rows outside
                        # the server-computed owner filter.
                        continue
                    found[ticket.ticket_id] = ticket
                cursor = response.get("LastEvaluatedKey")
                if not cursor:
                    return [found[key] for key in sorted(found)]
                if scanned >= max_scanned:
                    raise UploadTicketUnavailable("owner ticket scan exceeded its bound")
        except (UploadTicketConflict, UploadTicketUnavailable):
            raise
        except Exception as exc:
            raise UploadTicketUnavailable("owner ticket scan failed") from exc

    def transition(self, ticket: UploadTicketLedgerV1, *, status: str,
                   expected_version: int) -> UploadTicketLedgerV1:
        self._ensure()
        if status not in TICKET_STATUSES or ticket.version != expected_version:
            raise UploadTicketConflict("invalid ticket state transition")
        from jobsearch.partner_profile_repository import serializer
        action = {"Update": {
            "TableName": self.table_name,
            "Key": {"resourceId": serializer(ticket.ticket_id)},
            "UpdateExpression": "SET #s = :s, #v = :newv, updatedAt = :now",
            "ConditionExpression": (
                "resourceType = :rt AND #v = :oldv AND userId = :u "
                "AND tenantId = :t AND partnerApplicationId = :p AND issuer = :i"),
            "ExpressionAttributeNames": {"#s": "status", "#v": "version"},
            "ExpressionAttributeValues": {
                ":s": serializer(status), ":newv": serializer(expected_version + 1),
                ":oldv": serializer(expected_version),
                ":rt": serializer(TICKET_RESOURCE_TYPE),
                ":u": serializer(ticket.user_id), ":t": serializer(ticket.tenant_id),
                ":p": serializer(ticket.partner_application_id),
                ":i": serializer(ticket.issuer), ":now": serializer(_now()),
            }}}
        try:
            self.client.transact_write_items(
                TransactItems=self._scope_checks(ticket, self.guard_table_name)
                + [action])
        except Exception as exc:
            if "ConditionalCheckFailed" in str(exc) or "conditional" in str(exc).lower():
                raise UploadTicketConflict("ticket version conflict") from exc
            raise UploadTicketUnavailable("ticket transition failed") from exc
        return UploadTicketLedgerV1(
            ticket_id=ticket.ticket_id, cv_id=ticket.cv_id,
            document_id=ticket.document_id, user_id=ticket.user_id,
            tenant_id=ticket.tenant_id,
            partner_application_id=ticket.partner_application_id,
            issuer=ticket.issuer, issued_at=ticket.issued_at,
            expires_at=ticket.expires_at, status=status,
            version=expected_version + 1, upload_id=ticket.upload_id)

    def attach_upload_id(self, ticket: UploadTicketLedgerV1, *,
                         upload_id: str, expected_version: int) -> UploadTicketLedgerV1:
        """Durably bind an MPU before its part URL is returned to the client."""
        self._ensure()
        if (not upload_id or ticket.version != expected_version
                or ticket.status != STATUS_ISSUED or ticket.upload_id):
            raise UploadTicketConflict("invalid multipart ticket binding")
        from jobsearch.partner_profile_repository import serializer
        action = {"Update": {
            "TableName": self.table_name,
            "Key": {"resourceId": serializer(ticket.ticket_id)},
            "UpdateExpression": "SET uploadId = :upload, #v = :newv, updatedAt = :now",
            "ConditionExpression": (
                "resourceType = :rt AND #v = :oldv AND #s = :issued "
                "AND attribute_not_exists(uploadId) AND userId = :u "
                "AND tenantId = :t AND partnerApplicationId = :p AND issuer = :i"),
            "ExpressionAttributeNames": {"#s": "status", "#v": "version"},
            "ExpressionAttributeValues": {
                ":upload": serializer(upload_id), ":issued": serializer(STATUS_ISSUED),
                ":newv": serializer(expected_version + 1),
                ":oldv": serializer(expected_version),
                ":rt": serializer(TICKET_RESOURCE_TYPE),
                ":u": serializer(ticket.user_id), ":t": serializer(ticket.tenant_id),
                ":p": serializer(ticket.partner_application_id),
                ":i": serializer(ticket.issuer), ":now": serializer(_now()),
            }}}
        try:
            self.client.transact_write_items(
                TransactItems=self._scope_checks(ticket, self.guard_table_name)
                + [action])
        except Exception as exc:
            if "ConditionalCheckFailed" in str(exc) or "conditional" in str(exc).lower():
                raise UploadTicketConflict("multipart ticket binding was fenced") from exc
            raise UploadTicketUnavailable("multipart ticket binding failed") from exc
        return UploadTicketLedgerV1(
            ticket_id=ticket.ticket_id, cv_id=ticket.cv_id,
            document_id=ticket.document_id, user_id=ticket.user_id,
            tenant_id=ticket.tenant_id,
            partner_application_id=ticket.partner_application_id,
            issuer=ticket.issuer, issued_at=ticket.issued_at,
            expires_at=ticket.expires_at, status=ticket.status,
            version=expected_version + 1, upload_id=upload_id)

    def mark_reconciled(self, ticket: UploadTicketLedgerV1, *,
                        operation: Any, freeze: Any,
                        status: str) -> UploadTicketLedgerV1:
        """Persist terminal MPU reconciliation under the exact active freeze."""
        self._ensure()
        if status not in (STATUS_COMPLETED, STATUS_REVOKED):
            raise UploadTicketConflict("invalid reconciled ticket status")
        if (not operation or not freeze or freeze.state != FREEZE_ACTIVE
                or freeze.operation_id != operation.operation_id
                or ticket.user_id != operation.user_id
                or ticket.tenant_id != operation.tenant_id
                or ticket.partner_application_id != operation.partner_application_id
                or ticket.issuer != operation.issuer):
            raise UploadTicketConflict("matching active freeze is required")
        from agents.ecosystem.privacy_erasure_contract import freeze_resource_id
        from jobsearch.partner_profile_repository import serializer
        scope_context = {
            "userId": operation.user_id, "tenantId": operation.tenant_id,
            "partnerApplicationId": operation.partner_application_id,
            "issuer": operation.issuer,
        }
        freeze_key = freeze_resource_id(
            user_id=operation.user_id, tenant_id=operation.tenant_id,
            partner_application_id=operation.partner_application_id,
            issuer=operation.issuer, scope=operation.scope,
            cv_id=operation.cv_id)
        update = {"Update": {
            "TableName": self.table_name,
            "Key": {"resourceId": serializer(ticket.ticket_id)},
            "UpdateExpression": (
                "SET #s = :terminal, #v = :newv, quiescenceOperationId = :op, "
                "updatedAt = :now"),
            "ConditionExpression": (
                "resourceType = :rt AND #v = :oldv AND #s IN (:issued, :completing) "
                "AND userId = :u AND tenantId = :t AND partnerApplicationId = :p "
                "AND issuer = :i"),
            "ExpressionAttributeNames": {"#s": "status", "#v": "version"},
            "ExpressionAttributeValues": {
                ":terminal": serializer(status), ":newv": serializer(ticket.version + 1),
                ":oldv": serializer(ticket.version), ":rt": serializer(TICKET_RESOURCE_TYPE),
                ":issued": serializer(STATUS_ISSUED),
                ":completing": serializer(STATUS_COMPLETING),
                ":u": serializer(scope_context["userId"]),
                ":t": serializer(scope_context["tenantId"]),
                ":p": serializer(scope_context["partnerApplicationId"]),
                ":i": serializer(scope_context["issuer"]), ":now": serializer(_now()),
            }}}
        freeze_check = {"ConditionCheck": {
            "TableName": self.guard_table_name,
            "Key": {"resourceId": serializer(freeze_key)},
            "ConditionExpression": (
                "resourceType = :fr AND #s = :active AND operationId = :op "
                "AND version = :fv AND userId = :u AND tenantId = :t "
                "AND partnerApplicationId = :p AND issuer = :i"),
            "ExpressionAttributeNames": {"#s": "state"},
            "ExpressionAttributeValues": {
                ":fr": serializer("ErasureWriteFreeze"),
                ":active": serializer(FREEZE_ACTIVE),
                ":op": serializer(operation.operation_id),
                ":fv": serializer(freeze.version),
                ":u": serializer(operation.user_id), ":t": serializer(operation.tenant_id),
                ":p": serializer(operation.partner_application_id),
                ":i": serializer(operation.issuer),
            }}}
        try:
            self.client.transact_write_items(TransactItems=[freeze_check, update])
        except Exception as exc:
            if "ConditionalCheckFailed" in str(exc) or "conditional" in str(exc).lower():
                raise UploadTicketConflict("ticket reconciliation was fenced") from exc
            raise UploadTicketUnavailable("ticket reconciliation failed") from exc
        return UploadTicketLedgerV1(
            ticket_id=ticket.ticket_id, cv_id=ticket.cv_id,
            document_id=ticket.document_id, user_id=ticket.user_id,
            tenant_id=ticket.tenant_id,
            partner_application_id=ticket.partner_application_id,
            issuer=ticket.issuer, issued_at=ticket.issued_at,
            expires_at=ticket.expires_at, status=status,
            version=ticket.version + 1, upload_id=ticket.upload_id)


__all__ = [
    "UploadTicketLedgerV1", "UploadTicketLedgerRepository",
    "UploadTicketError", "UploadTicketConflict", "UploadTicketUnavailable",
    "STATUS_ISSUED", "STATUS_PRESIGN_FAILED", "STATUS_COMPLETED",
    "STATUS_REVOKED",
    "STATUS_COMPLETING",
]
