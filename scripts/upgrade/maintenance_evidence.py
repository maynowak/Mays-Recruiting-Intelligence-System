"""Read-only OLD maintenance/drain evidence collector for the on-call owner."""
from __future__ import annotations

import argparse
import hashlib
import json
import re
import sys
from datetime import datetime, timezone
from typing import Any


def build_evidence(*, upgrade_id: str, approval_id: str,
                   api_functions: list[dict[str, Any]],
                   worker_functions: list[dict[str, Any]],
                   mappings: list[dict[str, Any]], queues: list[dict[str, Any]],
                   active_work_items: int, observed_at: datetime | None = None) -> dict[str, Any]:
    if upgrade_id != "ris-dev-old-to-ris-dev2":
        raise ValueError("unexpected upgrade id")
    if not re.fullmatch(r"[A-Za-z0-9._:/-]{1,128}", approval_id):
        raise ValueError("an owner maintenance approval reference is required")
    if not api_functions or not worker_functions or not mappings or not queues:
        raise ValueError("API functions, worker functions, event mappings and queues must all be explicitly listed")

    now = observed_at or datetime.now(timezone.utc)
    checked_functions = []
    for function in [*api_functions, *worker_functions]:
        env = function.get("environment", function.get("Environment", {}))
        variables = env.get("Variables", env)
        if variables.get("RIS_UPGRADE_MAINTENANCE_MODE") != "true":
            raise ValueError("an OLD API/worker function is not in upgrade maintenance mode")
        if function in worker_functions and variables.get("RIS_UPGRADE_WORKERS_PAUSED") != "true":
            raise ValueError("an OLD worker function is not paused")
        last_modified = function.get("last_modified") or function.get("LastModified")
        timeout = function.get("timeout") or function.get("Timeout")
        try:
            modified = datetime.fromisoformat(str(last_modified).replace("Z", "+00:00"))
        except ValueError as exc:
            raise ValueError("function LastModified evidence is missing or invalid") from exc
        if modified.tzinfo is None or not isinstance(timeout, int) or timeout < 1:
            raise ValueError("function timeout/LastModified evidence is invalid")
        if (now - modified).total_seconds() < timeout:
            raise ValueError("maintenance has not remained active for the maximum Lambda timeout")
        checked_functions.append({
            "function_name": function.get("function_name") or function.get("FunctionName"),
            "maintenance_mode": True,
            "workers_paused": variables.get("RIS_UPGRADE_WORKERS_PAUSED") == "true",
            "timeout_seconds": timeout,
            "maintenance_age_seconds": int((now - modified).total_seconds()),
        })

    if any(mapping.get("state", mapping.get("State")) != "Disabled"
           or mapping.get("enabled", mapping.get("Enabled")) is not False for mapping in mappings):
        raise ValueError("all OLD worker/dispatch event-source mappings must be technically Disabled")
    if any(int(queue.get("visible", queue.get("ApproximateNumberOfMessages", -1))) != 0
           or int(queue.get("in_flight", queue.get("ApproximateNumberOfMessagesNotVisible", -1))) != 0
           for queue in queues):
        raise ValueError("OLD worker/dispatch SQS queues are not drained")
    if active_work_items != 0:
        raise ValueError("OLD has active/queued WorkItems; drain must complete before final snapshot")

    result = {
        "schema_version": 1,
        "evidence_type": "RIS_OLD_MAINTENANCE_AND_DRAIN",
        "upgrade_id": upgrade_id,
        "approval_id": approval_id,
        "status": "FENCED_AND_DRAINED",
        "api_write_fence_verified": True,
        "workers_paused_verified": True,
        "event_sources_disabled_verified": True,
        "queues_drained_verified": True,
        "active_work_items": 0,
        "functions": sorted(checked_functions, key=lambda row: row["function_name"] or ""),
        "event_source_mapping_count": len(mappings),
        "queue_count": len(queues),
        "observed_at": now.astimezone(timezone.utc).isoformat().replace("+00:00", "Z"),
    }
    canonical = json.dumps(result, sort_keys=True, separators=(",", ":")).encode()
    result["evidence_sha256"] = hashlib.sha256(canonical).hexdigest()
    return result


def collect(args) -> dict[str, Any]:
    import boto3
    session = boto3.Session(region_name=args.region)
    lam = session.client("lambda")
    sqs = session.client("sqs")
    ddb = session.client("dynamodb")
    api_functions = [lam.get_function_configuration(FunctionName=name) for name in args.api_function]
    worker_functions = [lam.get_function_configuration(FunctionName=name) for name in args.worker_function]
    mappings = []
    for uuid in args.event_source_mapping_uuid:
        item = lam.get_event_source_mapping(UUID=uuid)
        mappings.append({"state": item.get("State"), "enabled": item.get("Enabled")})
    queues = []
    for url in args.queue_url:
        attrs = sqs.get_queue_attributes(
            QueueUrl=url,
            AttributeNames=["ApproximateNumberOfMessages", "ApproximateNumberOfMessagesNotVisible"],
        )["Attributes"]
        queues.append({
            "visible": int(attrs.get("ApproximateNumberOfMessages", "-1")),
            "in_flight": int(attrs.get("ApproximateNumberOfMessagesNotVisible", "-1")),
        })

    active = 0
    paginator = ddb.get_paginator("scan")
    for page in paginator.paginate(
        TableName=args.work_items_table,
        ProjectionExpression="#s",
        FilterExpression="#s IN (:queued, :running, :in_progress)",
        ExpressionAttributeNames={"#s": "status"},
        ExpressionAttributeValues={
            ":queued": {"S": "QUEUED"},
            ":running": {"S": "RUNNING"},
            ":in_progress": {"S": "IN_PROGRESS"},
        },
    ):
        active += len(page.get("Items", []))
    return build_evidence(
        upgrade_id=args.upgrade_id, approval_id=args.approval_id,
        api_functions=api_functions, worker_functions=worker_functions,
        mappings=mappings, queues=queues, active_work_items=active,
    )


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--region", required=True)
    parser.add_argument("--upgrade-id", default="ris-dev-old-to-ris-dev2")
    parser.add_argument("--approval-id", required=True)
    parser.add_argument("--api-function", action="append", required=True)
    parser.add_argument("--worker-function", action="append", required=True)
    parser.add_argument("--event-source-mapping-uuid", action="append", required=True)
    parser.add_argument("--queue-url", action="append", required=True)
    parser.add_argument("--work-items-table", required=True)
    parser.add_argument("--output", required=True)
    args = parser.parse_args()
    try:
        evidence = collect(args)
        with open(args.output, "w", encoding="utf-8") as handle:
            json.dump(evidence, handle, indent=2, sort_keys=True)
            handle.write("\n")
        print(json.dumps({"status": evidence["status"], "evidence_sha256": evidence["evidence_sha256"]}, sort_keys=True))
        return 0
    except Exception as exc:
        print(f"MAINTENANCE EVIDENCE STOP: {type(exc).__name__}: {exc}", file=sys.stderr)
        return 2


if __name__ == "__main__":
    raise SystemExit(main())
