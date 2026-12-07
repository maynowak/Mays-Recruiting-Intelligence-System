"""R08-C0F-2D versioned legacy upload-ticket cutover evidence."""

from __future__ import annotations

import os
import re
from dataclasses import dataclass, replace
from datetime import datetime, timezone
from typing import Any, Dict, Iterable, Optional, Tuple


CUTOVER_BLOCKED = "BLOCKED"
CUTOVER_PROVEN = "PROVEN"
_CUTOVER_ID = re.compile(r"^[A-Za-z0-9][A-Za-z0-9._:-]{0,127}$")


class UploadCutoverError(RuntimeError):
    pass


class UploadCutoverConflict(UploadCutoverError):
    pass


class UploadCutoverUnavailable(UploadCutoverError):
    pass


def _now() -> str:
    return datetime.now(timezone.utc).isoformat()


def _parse(value: Optional[str]) -> Optional[datetime]:
    if not value:
        return None
    try:
        result = datetime.fromisoformat(value.replace("Z", "+00:00"))
    except (TypeError, ValueError):
        return None
    return result if result.tzinfo else None


@dataclass(frozen=True)
class UploadCutoverEvidenceV1:
    expected_issuers: Tuple[str, ...]
    covered_issuers: Tuple[str, ...]
    expected_paths: Tuple[str, ...]
    covered_paths: Tuple[str, ...]
    ledger_registration_verified: bool
    unknown_legacy_tickets: bool
    historical_max_expiry: Optional[str]
    active_actions_known_zero: bool
    inventory_complete: bool
    inventory_empty: bool
    evidence_ref: str

    def reasons(self, *, now: Optional[datetime] = None) -> Tuple[str, ...]:
        reasons = []
        if not self.expected_issuers or set(self.covered_issuers) != set(self.expected_issuers):
            reasons.append("ISSUER_COVERAGE_INCOMPLETE")
        if not self.expected_paths or set(self.covered_paths) != set(self.expected_paths):
            reasons.append("UPLOAD_PATH_COVERAGE_INCOMPLETE")
        if not self.ledger_registration_verified:
            reasons.append("LEDGER_REGISTRATION_UNPROVEN")
        if self.unknown_legacy_tickets:
            reasons.append("UNKNOWN_LEGACY_TICKETS")
        expiry = _parse(self.historical_max_expiry)
        if expiry is None:
            reasons.append("HISTORICAL_MAX_EXPIRY_UNKNOWN")
        elif expiry > (now or datetime.now(timezone.utc)):
            reasons.append("HISTORICAL_TICKETS_MAY_BE_VALID")
        if not self.active_actions_known_zero:
            reasons.append("ACTIVE_UPLOAD_ACTIONS_UNKNOWN_OR_PRESENT")
        if not self.inventory_complete:
            reasons.append("FINAL_INVENTORY_INCOMPLETE")
        if not self.inventory_empty:
            reasons.append("FINAL_INVENTORY_NOT_EMPTY")
        if not self.evidence_ref or "://" in self.evidence_ref:
            reasons.append("EVIDENCE_REFERENCE_INVALID")
        return tuple(reasons)


@dataclass(frozen=True)
class UploadCutoverStateV1:
    cutover_id: str
    introduced_at: str
    effective_at: Optional[str]
    status: str
    version: int
    evidence: UploadCutoverEvidenceV1

    def evaluate(self, *, now: Optional[datetime] = None) -> "UploadCutoverStateV1":
        reasons = self.evidence.reasons(now=now)
        return replace(self, status=CUTOVER_PROVEN if not reasons else CUTOVER_BLOCKED)

    def public_dict(self) -> Dict[str, Any]:
        return {
            "cutoverId": self.cutover_id,
            "introducedAt": self.introduced_at,
            "effectiveAt": self.effective_at,
            "status": self.status,
            "version": self.version,
            "reasons": list(self.evidence.reasons()),
        }


class UploadCutoverRepository:
    """Versioned durable repository over an injected DynamoDB-shaped table."""

    def __init__(self, *, table: Any = None, table_name: Optional[str] = None,
                 enabled: Optional[bool] = None,
                 cutover_id: Optional[str] = None):
        self.table = table
        self.table_name = table_name or os.environ.get("UPLOAD_CUTOVER_TABLE")
        self.cutover_id = cutover_id if cutover_id is not None else os.environ.get(
            "UPLOAD_CUTOVER_ID")
        self.enabled = (os.environ.get(
            "ERASURE_UPLOAD_CUTOVER_ENABLED", "false").lower() == "true"
                        if enabled is None else bool(enabled))

    def _ensure(self):
        if not self.enabled or self.table is None or not self.table_name:
            raise UploadCutoverUnavailable("upload cutover repository unavailable")

    @staticmethod
    def _validate_id(cutover_id: Optional[str]) -> str:
        if not isinstance(cutover_id, str) or not _CUTOVER_ID.fullmatch(cutover_id):
            raise UploadCutoverUnavailable("approved upload cutover id is invalid")
        return cutover_id

    @staticmethod
    def _decode_item(item: Dict[str, Any]) -> UploadCutoverStateV1:
        """Decode boto3-resource items and low-level DynamoDB AttributeValues."""
        def value(raw: Any) -> Any:
            if not isinstance(raw, dict) or len(raw) != 1:
                return raw
            if "S" in raw:
                return raw["S"]
            if "N" in raw:
                number = raw["N"]
                return int(number) if str(number).isdigit() else float(number)
            if "BOOL" in raw:
                return raw["BOOL"]
            if "NULL" in raw:
                return None
            if "L" in raw:
                return [value(item) for item in raw["L"]]
            if "M" in raw:
                return {key: value(item) for key, item in raw["M"].items()}
            return raw

        data = {key: value(raw) for key, raw in item.items()}
        raw_evidence = data.get("evidence")
        if not isinstance(raw_evidence, dict):
            raise UploadCutoverUnavailable("stored cutover evidence is invalid")
        evidence = UploadCutoverEvidenceV1(
            expected_issuers=tuple(raw_evidence.get("expectedIssuers") or ()),
            covered_issuers=tuple(raw_evidence.get("coveredIssuers") or ()),
            expected_paths=tuple(raw_evidence.get("expectedPaths") or ()),
            covered_paths=tuple(raw_evidence.get("coveredPaths") or ()),
            ledger_registration_verified=raw_evidence.get(
                "ledgerRegistrationVerified") is True,
            unknown_legacy_tickets=raw_evidence.get("unknownLegacyTickets") is True,
            historical_max_expiry=raw_evidence.get("historicalMaxExpiry"),
            active_actions_known_zero=raw_evidence.get("activeActionsKnownZero") is True,
            inventory_complete=raw_evidence.get("inventoryComplete") is True,
            inventory_empty=raw_evidence.get("inventoryEmpty") is True,
            evidence_ref=raw_evidence.get("evidenceRef") or "")
        state = UploadCutoverStateV1(
            cutover_id=data.get("resourceId", ""),
            introduced_at=data.get("introducedAt", ""),
            effective_at=data.get("effectiveAt"), status=data.get("status", ""),
            version=data.get("version", 0), evidence=evidence)
        if (data.get("resourceType") != "UploadCutoverV1"
                or not state.cutover_id or state.version < 1):
            raise UploadCutoverUnavailable("stored cutover record is invalid")
        return state

    def get(self, cutover_id: Optional[str] = None) -> UploadCutoverStateV1:
        """Consistently read the configured immutable cutover identity."""
        self._ensure()
        requested = self._validate_id(cutover_id or self.cutover_id)
        if self.cutover_id and requested != self._validate_id(self.cutover_id):
            raise UploadCutoverUnavailable("requested cutover id is not configured")
        try:
            response = self.table.get_item(
                Key={"resourceId": requested}, ConsistentRead=True)
        except Exception as exc:
            raise UploadCutoverUnavailable("cutover read failed") from exc
        item = response.get("Item") or {}
        if not item:
            raise UploadCutoverUnavailable("configured cutover evidence is missing")
        state = self._decode_item(item)
        if state.cutover_id != requested:
            raise UploadCutoverUnavailable("stored cutover identity mismatch")
        return state

    def save(self, state: UploadCutoverStateV1, *, expected_version: int):
        self._ensure()
        self._validate_id(state.cutover_id)
        if self.cutover_id and state.cutover_id != self._validate_id(self.cutover_id):
            raise UploadCutoverConflict("cutover id differs from configured identity")
        item = {
            "resourceId": state.cutover_id, "resourceType": "UploadCutoverV1",
            "introducedAt": state.introduced_at,
            "effectiveAt": state.effective_at,
            "status": state.status, "version": state.version,
            "evidence": {
                "expectedIssuers": list(state.evidence.expected_issuers),
                "coveredIssuers": list(state.evidence.covered_issuers),
                "expectedPaths": list(state.evidence.expected_paths),
                "coveredPaths": list(state.evidence.covered_paths),
                "ledgerRegistrationVerified": state.evidence.ledger_registration_verified,
                "unknownLegacyTickets": state.evidence.unknown_legacy_tickets,
                "historicalMaxExpiry": state.evidence.historical_max_expiry,
                "activeActionsKnownZero": state.evidence.active_actions_known_zero,
                "inventoryComplete": state.evidence.inventory_complete,
                "inventoryEmpty": state.evidence.inventory_empty,
                "evidenceRef": state.evidence.evidence_ref,
            },
        }
        try:
            condition = "attribute_not_exists(resourceId)" if expected_version == 0 \
                else "resourceType = :rt AND version = :v"
            values = {} if expected_version == 0 else {
                ":rt": "UploadCutoverV1", ":v": expected_version}
            kwargs = {"Item": item, "ConditionExpression": condition}
            if values:
                kwargs["ExpressionAttributeValues"] = values
            self.table.put_item(**kwargs)
        except Exception as exc:
            if "ConditionalCheckFailed" in str(exc) or "conditional" in str(exc).lower():
                raise UploadCutoverConflict("cutover version conflict") from exc
            raise UploadCutoverUnavailable("cutover persistence failed") from exc
        return state


__all__ = [
    "CUTOVER_BLOCKED", "CUTOVER_PROVEN", "UploadCutoverEvidenceV1",
    "UploadCutoverStateV1", "UploadCutoverRepository", "UploadCutoverError",
    "UploadCutoverConflict", "UploadCutoverUnavailable",
]
