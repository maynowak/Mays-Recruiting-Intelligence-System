"""Read-only OLD maintenance/drain evidence collector for the on-call owner."""
from __future__ import annotations

import argparse
import hashlib
import json
import re
import sys
from datetime import datetime, timezone
from typing import Any


def validate_inventory_lists(inventory: Any, actual: dict[str, list[str]]) -> None:
    if not isinstance(inventory, dict):
        raise ValueError("owner-approved complete writer/worker inventory must be a JSON object")
    for key, listed in actual.items():
        expected = inventory.get(key)
        if (not isinstance(expected, list)
                or any(not isinstance(value, str) or not value for value in expected)
                or len(expected) != len(set(expected))
                or sorted(expected) != sorted(listed)):
            raise ValueError(f"explicit evidence resource list differs from approved complete inventory: {key}")


def latest_zero_concurrency_fence(function_name: str, function_arn: str,
                                 events: list[dict[str, Any]]) -> datetime:
    fence_times = []
    for event in events:
        try:
            detail = json.loads(event.get("CloudTrailEvent", "{}"))
        except json.JSONDecodeError:
            continue
        request = detail.get("requestParameters") or {}
        request_name = request.get("functionName") or request.get("FunctionName")
        reserved = request.get("reservedConcurrentExecutions")
        resources = event.get("Resources", [])
        resource_match = any(
            resource.get("ResourceName", "").endswith(f":function:{function_name}")
            or resource.get("ResourceName") == function_name for resource in resources)
        matches = request_name in (function_name, function_arn) and (not resources or resource_match)
        if matches and reserved == 0 and isinstance(event.get("EventTime"), datetime):
            fence_times.append(event["EventTime"].astimezone(timezone.utc))
    if not fence_times:
        raise ValueError(f"CloudTrail does not prove a reserved-concurrency=0 fence for {function_name}")
    return max(fence_times)


def build_evidence(*, upgrade_id: str, approval_id: str,
                   api_functions: list[dict[str, Any]],
                   worker_functions: list[dict[str, Any]],
                   mays_orders_writer_functions: list[dict[str, Any]],
                   mays_orders_worker_functions: list[dict[str, Any]],
                   mappings: list[dict[str, Any]], queues: list[dict[str, Any]],
                   mays_orders_mappings: list[dict[str, Any]],
                   mays_orders_queues: list[dict[str, Any]],
                   active_work_items: int, inventory_sha256: str,
                   observed_at: datetime | None = None) -> dict[str, Any]:
    if upgrade_id != "ris-dev-old-to-ris-dev2":
        raise ValueError("unexpected upgrade id")
    if not re.fullmatch(r"[A-Za-z0-9._:/-]{1,128}", approval_id):
        raise ValueError("an owner maintenance approval reference is required")
    if not re.fullmatch(r"[0-9a-f]{64}", inventory_sha256):
        raise ValueError("an owner-approved complete writer/worker inventory SHA-256 is required")
    if (not api_functions or not worker_functions or not mays_orders_writer_functions
            or not mays_orders_worker_functions or not mappings or not queues
            or not mays_orders_mappings or not mays_orders_queues):
        raise ValueError("RIS and Mays-Orders API/workers, event mappings and queues must all be explicitly listed")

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

    checked_mays_functions = []
    for role, functions in (("MAYS_ORDERS_WRITER", mays_orders_writer_functions),
                            ("MAYS_ORDERS_WORKER", mays_orders_worker_functions)):
        for function in functions:
            reserved = function.get("reserved_concurrent_executions")
            if reserved != 0:
                raise ValueError(f"{role} Lambda must have reserved concurrency 0 before final snapshot")
            last_modified = function.get("fence_applied_at")
            timeout = function.get("timeout") or function.get("Timeout")
            try:
                modified = datetime.fromisoformat(str(last_modified).replace("Z", "+00:00"))
            except ValueError as exc:
                raise ValueError(f"{role} CloudTrail concurrency-fence event time is missing or invalid") from exc
            if modified.tzinfo is None or not isinstance(timeout, int) or timeout < 1:
                raise ValueError(f"{role} timeout/fence event time is invalid")
            age = int((now - modified).total_seconds())
            if age < timeout:
                raise ValueError(f"{role} concurrency fence has not remained active for its maximum Lambda timeout")
            checked_mays_functions.append({
                "function_name": function.get("function_name") or function.get("FunctionName"),
                "role": role,
                "reserved_concurrent_executions": 0,
                "fence_applied_at": modified.astimezone(timezone.utc).isoformat().replace("+00:00", "Z"),
                "timeout_seconds": timeout,
                "fence_age_seconds": age,
            })

    all_mappings = [*mappings, *mays_orders_mappings]
    if any(mapping.get("state", mapping.get("State")) != "Disabled"
           or mapping.get("enabled", mapping.get("Enabled")) is not False for mapping in all_mappings):
        raise ValueError("all RIS and Mays-Orders event-source mappings must be technically Disabled")
    all_queues = [*queues, *mays_orders_queues]
    if any(int(queue.get("visible", queue.get("ApproximateNumberOfMessages", -1))) != 0
           or int(queue.get("in_flight", queue.get("ApproximateNumberOfMessagesNotVisible", -1))) != 0
           for queue in all_queues):
        raise ValueError("RIS or Mays-Orders worker/dispatch queues are not drained")
    if active_work_items != 0:
        raise ValueError("OLD has active/queued WorkItems; drain must complete before final snapshot")

    result = {
        "schema_version": 1,
        "evidence_type": "RIS_OLD_MAINTENANCE_AND_DRAIN",
        "upgrade_id": upgrade_id,
        "approval_id": approval_id,
        "approved_inventory_sha256": inventory_sha256,
        "status": "FENCED_AND_DRAINED",
        "api_write_fence_verified": True,
        "workers_paused_verified": True,
        "event_sources_disabled_verified": True,
        "queues_drained_verified": True,
        "active_work_items": 0,
        "functions": sorted(checked_functions, key=lambda row: row["function_name"] or ""),
        "mays_orders_functions": sorted(checked_mays_functions, key=lambda row: (row["role"], row["function_name"] or "")),
        "event_source_mapping_count": len(all_mappings),
        "mays_orders_event_source_mapping_count": len(mays_orders_mappings),
        "queue_count": len(all_queues),
        "mays_orders_queue_count": len(mays_orders_queues),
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
    cloudtrail = session.client("cloudtrail")
    inventory_bytes = args.inventory.read_bytes()
    inventory_sha256 = hashlib.sha256(inventory_bytes).hexdigest()
    if inventory_sha256 != args.inventory_sha256:
        raise ValueError("owner-approved writer/worker inventory hash does not match")
    inventory = json.loads(inventory_bytes)
    actual_inventory = {
        "api_functions": args.api_function,
        "worker_functions": args.worker_function,
        "mays_orders_writer_functions": args.mays_orders_writer_function,
        "mays_orders_worker_functions": args.mays_orders_worker_function,
        "event_source_mapping_uuids": args.event_source_mapping_uuid,
        "mays_orders_event_source_mapping_uuids": args.mays_orders_event_source_mapping_uuid,
        "queue_urls": args.queue_url,
        "mays_orders_queue_urls": args.mays_orders_queue_url,
    }
    validate_inventory_lists(inventory, actual_inventory)
    def function_evidence(name: str) -> dict[str, Any]:
        configuration = lam.get_function_configuration(FunctionName=name)
        concurrency = lam.get_function_concurrency(FunctionName=name)
        configuration["reserved_concurrent_executions"] = concurrency.get("ReservedConcurrentExecutions")
        return configuration

    api_functions = [function_evidence(name) for name in args.api_function]
    worker_functions = [function_evidence(name) for name in args.worker_function]
    def mays_function_evidence(name: str) -> dict[str, Any]:
        configuration = function_evidence(name)
        events = []
        token = None
        while True:
            query = {
                "LookupAttributes": [
                    {"AttributeKey": "EventName", "AttributeValue": "PutFunctionConcurrency"},
                    {"AttributeKey": "ResourceName", "AttributeValue": name},
                ],
                "MaxResults": 50,
            }
            if token:
                query["NextToken"] = token
            page = cloudtrail.lookup_events(**query)
            events.extend(page.get("Events", []))
            token = page.get("NextToken")
            if not token:
                break
        fence_time = latest_zero_concurrency_fence(
            name, configuration.get("FunctionArn", ""), events)
        configuration["fence_applied_at"] = fence_time.isoformat().replace("+00:00", "Z")
        return configuration

    mays_writer_functions = [mays_function_evidence(name) for name in args.mays_orders_writer_function]
    mays_worker_functions = [mays_function_evidence(name) for name in args.mays_orders_worker_function]
    def read_mappings(uuids):
        found = []
        for uuid in uuids:
            item = lam.get_event_source_mapping(UUID=uuid)
            found.append({"state": item.get("State"), "enabled": item.get("Enabled")})
        return found

    mappings = read_mappings(args.event_source_mapping_uuid)
    mays_mappings = read_mappings(args.mays_orders_event_source_mapping_uuid)
    def read_queues(urls):
        found = []
        for url in urls:
            attrs = sqs.get_queue_attributes(
                QueueUrl=url,
                AttributeNames=["ApproximateNumberOfMessages", "ApproximateNumberOfMessagesNotVisible"],
            )["Attributes"]
            found.append({
                "visible": int(attrs.get("ApproximateNumberOfMessages", "-1")),
                "in_flight": int(attrs.get("ApproximateNumberOfMessagesNotVisible", "-1")),
            })
        return found

    queues = read_queues(args.queue_url)
    mays_queues = read_queues(args.mays_orders_queue_url)

    active = 0
    paginator = ddb.get_paginator("scan")
    for page in paginator.paginate(
        TableName=args.work_items_table,
        ProjectionExpression="#s",
        FilterExpression="#s IN (:queued, :running, :failed, :in_progress)",
        ExpressionAttributeNames={"#s": "status"},
        ExpressionAttributeValues={
            ":queued": {"S": "QUEUED"},
            ":running": {"S": "RUNNING"},
            ":failed": {"S": "FAILED"},
            ":in_progress": {"S": "IN_PROGRESS"},
        },
        ConsistentRead=True,
    ):
        active += len(page.get("Items", []))
    return build_evidence(
        upgrade_id=args.upgrade_id, approval_id=args.approval_id,
        api_functions=api_functions, worker_functions=worker_functions,
        mays_orders_writer_functions=mays_writer_functions,
        mays_orders_worker_functions=mays_worker_functions,
        mappings=mappings, queues=queues,
        mays_orders_mappings=mays_mappings, mays_orders_queues=mays_queues,
        active_work_items=active, inventory_sha256=inventory_sha256,
    )


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--region", required=True)
    parser.add_argument("--upgrade-id", default="ris-dev-old-to-ris-dev2")
    parser.add_argument("--approval-id", required=True)
    parser.add_argument("--api-function", action="append", required=True)
    parser.add_argument("--worker-function", action="append", required=True)
    parser.add_argument("--mays-orders-writer-function", action="append", required=True,
                        help="Mays-Orders API/write Lambda; owner must first set reserved concurrency to 0")
    parser.add_argument("--mays-orders-worker-function", action="append", required=True,
                        help="Mays-Orders async worker Lambda; owner must first set reserved concurrency to 0")
    parser.add_argument("--event-source-mapping-uuid", action="append", required=True)
    parser.add_argument("--mays-orders-event-source-mapping-uuid", action="append", required=True)
    parser.add_argument("--queue-url", action="append", required=True)
    parser.add_argument("--mays-orders-queue-url", action="append", required=True)
    parser.add_argument("--work-items-table", required=True)
    parser.add_argument("--inventory", required=True, type=Path,
                        help="owner-approved complete inventory JSON covering every writer, worker, mapping and queue")
    parser.add_argument("--inventory-sha256", required=True,
                        help="owner-approved SHA-256 for the complete inventory JSON")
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
