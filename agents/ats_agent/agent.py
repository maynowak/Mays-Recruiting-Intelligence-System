"""Disabled ATS runtime adapter.

The ATS integration is intentionally incomplete. This module validates the
existing work-item envelope, but it performs no analysis and has no outbound
transport. Re-enabling ATS requires a separately approved implementation.
"""

from __future__ import annotations

import json
import logging
from typing import Any, Dict, Optional

from agents.base import AgentBase
from agents.ats_agent.contract import CONTRACT_VERSION
from agents.timeutil import utcnow, utcnow_naive_iso

logger = logging.getLogger(__name__)


class ATSAgent(AgentBase):
    """Fail-closed placeholder for the disabled ``analyze.job`` capability."""

    CAPABILITY_ANALYZE_JOB = "analyze.job"
    DISABLED_ERROR = {
        "message": "ATS agent is disabled; no analysis was performed.",
        "type": "AgentDisabled",
        "code": "ATS_DISABLED",
    }

    def __init__(self, config: Optional[Dict[str, Any]] = None):
        super().__init__(config)
        self.name = "ats_agent"
        self.version = "1.0.0"

    def process_work(self, work_item: Dict[str, Any]) -> Dict[str, Any]:
        """Return a stable disabled result without processing input or I/O."""
        started = utcnow()
        result = {
            "success": False,
            "error": dict(self.DISABLED_ERROR),
            "metrics": {
                "durationMs": (utcnow() - started).total_seconds() * 1000,
                "workId": work_item.get("workId") if isinstance(work_item, dict) else None,
                "agentVersion": self.version,
                "contractVersion": CONTRACT_VERSION,
                "status": "DISABLED",
            },
        }
        return result

    def validate_work(self, work_item: Dict[str, Any]) -> bool:
        """Validate the legacy envelope; execution remains disabled regardless."""
        if not isinstance(work_item, dict):
            return False
        required_fields = ("workId", "type", "tenantId", "idempotencyKey")
        if any(field not in work_item for field in required_fields):
            return False
        if work_item.get("capability") != self.CAPABILITY_ANALYZE_JOB:
            return False

        payload = work_item.get("payload")
        if isinstance(payload, dict) and "job" not in payload:
            inner = payload.get("payload")
            if isinstance(inner, dict):
                payload = inner
        return isinstance(payload, dict) and isinstance(payload.get("job"), dict)

    def get_status(self, work_id: str, tenant_id: str) -> Dict[str, Any]:
        """Report disabled state; no ATS work is accepted or completed."""
        return {
            "workId": work_id,
            "status": "DISABLED",
            "result": {"message": "ATS agent is disabled", "timestamp": utcnow_naive_iso()},
        }


def create_ats_handler(config: Optional[Dict[str, Any]] = None):
    """Create the existing Lambda envelope handler around the disabled agent."""
    agent = ATSAgent(config)

    def handler(event: Dict[str, Any], context: Any) -> Dict[str, Any]:
        results = []
        for record in event.get("Records", []):
            try:
                work_item = json.loads(record["body"])
                if agent.validate_work(work_item):
                    result = agent.process_work(work_item)
                    results.append({"workId": work_item.get("workId"), "result": result})
                else:
                    results.append({
                        "workId": work_item.get("workId"),
                        "error": "Validation failed",
                    })
            except Exception as exc:
                logger.error("Disabled ATS handler rejected record: %s", type(exc).__name__)
                results.append({"error": "Invalid work item",
                                "messageId": record.get("messageId")})

        return {
            "statusCode": 200,
            "body": json.dumps({"processed": len(event.get("Records", [])),
                                 "results": results}),
        }

    return handler


lambda_handler = create_ats_handler()
