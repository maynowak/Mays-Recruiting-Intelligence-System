"""Read-only technical proof that RIS-DEV2 is still write-fenced and drained."""
from __future__ import annotations

import argparse
import hashlib
import json
import re
import sys
from datetime import datetime, timezone
from typing import Any


class TargetRuntimeEvidenceError(ValueError):
    pass


V2_WRITE_RELEASE_MARKER_KEY = "upgrade-write-release#ris-dev-old-to-ris-dev2"


def verify_evidence(evidence: Any) -> None:
    if not isinstance(evidence, dict):
        raise TargetRuntimeEvidenceError("target runtime evidence must be an object")
    digest = evidence.get("evidence_sha256")
    payload = {key: value for key, value in evidence.items() if key != "evidence_sha256"}
    actual = hashlib.sha256(json.dumps(payload, sort_keys=True, separators=(",", ":")).encode()).hexdigest()
    if (digest != actual or evidence.get("evidence_type") != "RIS_V2_WRITE_FENCE_AND_DRAIN"
            or evidence.get("status") != "V2_FENCED_AND_DRAINED"
            or evidence.get("api_write_fence_verified") is not True
            or evidence.get("workers_paused_verified") is not True
            or evidence.get("event_sources_disabled_verified") is not True
            or evidence.get("queues_drained_verified") is not True
            or evidence.get("active_work_items") != 0
            or evidence.get("write_release_marker_present") is not False):
        raise TargetRuntimeEvidenceError("V2 runtime evidence is invalid or does not prove a paused target")


def build_release_evidence(*, inventory_sha256: str, api_functions: list[dict[str, Any]],
                           worker_functions: list[dict[str, Any]],
                           mappings: list[dict[str, Any]],
                           write_release_marker_present: bool,
                           observed_at: datetime | None = None) -> dict[str, Any]:
    if not re.fullmatch(r"[0-9a-f]{64}", inventory_sha256) or not api_functions or not worker_functions or not mappings:
        raise TargetRuntimeEvidenceError("write-release evidence requires the complete approved runtime inventory")
    for role, functions in (("API", api_functions), ("WORKER", worker_functions)):
        for function in functions:
            variables = function.get("Environment", {}).get("Variables", {})
            if variables.get("RIS_UPGRADE_MAINTENANCE_MODE") != "false":
                raise TargetRuntimeEvidenceError(f"V2 {role} function is not released from maintenance")
            if role == "WORKER" and variables.get("RIS_UPGRADE_WORKERS_PAUSED") != "false":
                raise TargetRuntimeEvidenceError("V2 worker is still paused")
    if any(row.get("State") != "Enabled" or row.get("Enabled") is not True for row in mappings):
        raise TargetRuntimeEvidenceError("one or more V2 worker/dispatch event-source mappings are not enabled")
    if write_release_marker_present is not True:
        raise TargetRuntimeEvidenceError("durable V2 write-release boundary marker is missing")
    result = {
        "schema_version": 1,
        "evidence_type": "RIS_V2_WRITE_RELEASE",
        "status": "V2_WRITES_RELEASED",
        "inventory_sha256": inventory_sha256,
        "api_write_release_verified": True,
        "workers_release_verified": True,
        "event_sources_enabled_verified": True,
        "write_release_marker_present": True,
        "observed_at": (observed_at or datetime.now(timezone.utc)).astimezone(timezone.utc).isoformat().replace("+00:00", "Z"),
    }
    result["evidence_sha256"] = hashlib.sha256(
        json.dumps(result, sort_keys=True, separators=(",", ":")).encode()).hexdigest()
    return result


def verify_release_evidence(evidence: Any) -> None:
    if not isinstance(evidence, dict):
        raise TargetRuntimeEvidenceError("write-release evidence must be an object")
    digest = evidence.get("evidence_sha256")
    payload = {key: value for key, value in evidence.items() if key != "evidence_sha256"}
    actual = hashlib.sha256(json.dumps(payload, sort_keys=True, separators=(",", ":")).encode()).hexdigest()
    if (digest != actual or evidence.get("evidence_type") != "RIS_V2_WRITE_RELEASE"
            or evidence.get("status") != "V2_WRITES_RELEASED"
            or evidence.get("api_write_release_verified") is not True
            or evidence.get("workers_release_verified") is not True
            or evidence.get("event_sources_enabled_verified") is not True
            or evidence.get("write_release_marker_present") is not True):
        raise TargetRuntimeEvidenceError("V2 write-release evidence is invalid")


def validate_inventory(inventory: Any) -> dict[str, Any]:
    required = ("api_functions", "worker_functions", "event_source_mapping_uuids",
                "queue_urls", "work_items_table")
    if not isinstance(inventory, dict) or any(not inventory.get(key) for key in required):
        raise TargetRuntimeEvidenceError("target runtime inventory must enumerate API/workers/mappings/queues/WorkItems table")
    if (not isinstance(inventory["api_functions"], list)
            or not isinstance(inventory["worker_functions"], list)
            or not isinstance(inventory["event_source_mapping_uuids"], list)
            or not isinstance(inventory["queue_urls"], list)
            or not isinstance(inventory["work_items_table"], str)):
        raise TargetRuntimeEvidenceError("target runtime inventory has invalid field types")
    if any(not isinstance(value, str) or not value for key in required[:-1]
           for value in inventory[key]):
        raise TargetRuntimeEvidenceError("target runtime inventory contains empty resource identifiers")
    return inventory


def build_evidence(*, inventory_sha256: str, api_functions: list[dict[str, Any]],
                   worker_functions: list[dict[str, Any]], mappings: list[dict[str, Any]],
                   queues: list[dict[str, Any]], active_work_items: int,
                   write_release_marker_present: bool,
                   observed_at: datetime | None = None) -> dict[str, Any]:
    if not re.fullmatch(r"[0-9a-f]{64}", inventory_sha256):
        raise TargetRuntimeEvidenceError("approved V2 runtime inventory SHA-256 is required")
    if not api_functions or not worker_functions or not mappings or not queues:
        raise TargetRuntimeEvidenceError("V2 API/workers/mappings/queues must all be explicitly observed")
    all_functions = []
    for role, functions in (("API", api_functions), ("WORKER", worker_functions)):
        for function in functions:
            env = function.get("Environment", {}).get("Variables", {})
            if env.get("RIS_UPGRADE_MAINTENANCE_MODE") != "true":
                raise TargetRuntimeEvidenceError(f"V2 {role} function is not write-fenced")
            if role == "WORKER" and env.get("RIS_UPGRADE_WORKERS_PAUSED") != "true":
                raise TargetRuntimeEvidenceError("V2 worker is not paused")
            all_functions.append({"function_name": function.get("FunctionName"), "role": role,
                                  "maintenance": True, "workers_paused": role == "WORKER"})
    if any(row.get("State") != "Disabled" or row.get("Enabled") is not False for row in mappings):
        raise TargetRuntimeEvidenceError("V2 worker/dispatch event-source mapping is not Disabled")
    if any(int(row.get("ApproximateNumberOfMessages", -1)) != 0
           or int(row.get("ApproximateNumberOfMessagesNotVisible", -1)) != 0 for row in queues):
        raise TargetRuntimeEvidenceError("V2 worker/dispatch queue is not drained")
    if active_work_items != 0:
        raise TargetRuntimeEvidenceError("V2 has active/queued WorkItems")
    if write_release_marker_present:
        raise TargetRuntimeEvidenceError("V2 write-release boundary marker already exists; simple rollback is prohibited")
    result = {
        "schema_version": 1,
        "evidence_type": "RIS_V2_WRITE_FENCE_AND_DRAIN",
        "status": "V2_FENCED_AND_DRAINED",
        "inventory_sha256": inventory_sha256,
        "api_write_fence_verified": True,
        "workers_paused_verified": True,
        "event_sources_disabled_verified": True,
        "queues_drained_verified": True,
        "active_work_items": 0,
        "write_release_marker_present": False,
        "functions": sorted(all_functions, key=lambda row: (row["role"], row["function_name"] or "")),
        "event_source_mapping_count": len(mappings),
        "queue_count": len(queues),
        "observed_at": (observed_at or datetime.now(timezone.utc)).astimezone(timezone.utc).isoformat().replace("+00:00", "Z"),
    }
    result["evidence_sha256"] = hashlib.sha256(
        json.dumps(result, sort_keys=True, separators=(",", ":")).encode()).hexdigest()
    return result


def collect(config: dict[str, Any], *, region: str) -> dict[str, Any]:
    import boto3

    inventory = validate_inventory(config.get("upgrade_runtime_inventory"))
    canonical = json.dumps(inventory, sort_keys=True, separators=(",", ":")).encode()
    inventory_hash = hashlib.sha256(canonical).hexdigest()
    session = boto3.Session(region_name=region)
    lam, sqs, ddb = session.client("lambda"), session.client("sqs"), session.client("dynamodb")
    api = [lam.get_function_configuration(FunctionName=name) for name in inventory["api_functions"]]
    workers = [lam.get_function_configuration(FunctionName=name) for name in inventory["worker_functions"]]
    mappings = [lam.get_event_source_mapping(UUID=uuid) for uuid in inventory["event_source_mapping_uuids"]]
    queues = [sqs.get_queue_attributes(
        QueueUrl=url, AttributeNames=["ApproximateNumberOfMessages", "ApproximateNumberOfMessagesNotVisible"]
    )["Attributes"] for url in inventory["queue_urls"]]
    active = 0
    paginator = ddb.get_paginator("scan")
    for page in paginator.paginate(
        TableName=inventory["work_items_table"], ProjectionExpression="#s",
        FilterExpression="#s IN (:queued, :running, :failed, :in_progress)",
        ExpressionAttributeNames={"#s": "status"},
        ExpressionAttributeValues={":queued": {"S": "QUEUED"},
                                   ":running": {"S": "RUNNING"},
                                   ":failed": {"S": "FAILED"},
                                   ":in_progress": {"S": "IN_PROGRESS"}},
        ConsistentRead=True,
    ):
        active += len(page.get("Items", []))
    marker = ddb.get_item(
        TableName=inventory["work_items_table"],
        Key={"workId": {"S": V2_WRITE_RELEASE_MARKER_KEY}},
        ConsistentRead=True,
    ).get("Item")
    result = build_evidence(inventory_sha256=inventory_hash, api_functions=api,
                            worker_functions=workers, mappings=mappings,
                            queues=queues, active_work_items=active,
                            write_release_marker_present=marker is not None)
    verify_evidence(result)
    return result


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--mode", choices=("verify-paused", "verify-released"), default="verify-paused")
    parser.add_argument("--target-config", required=True)
    parser.add_argument("--region", required=True)
    parser.add_argument("--output", required=True)
    args = parser.parse_args()
    try:
        with open(args.target_config, encoding="utf-8") as handle:
            config = json.load(handle)
        if args.mode == "verify-paused":
            result = collect(config, region=args.region)
        else:
            import boto3
            inventory = validate_inventory(config.get("upgrade_runtime_inventory"))
            inventory_hash = hashlib.sha256(json.dumps(inventory, sort_keys=True, separators=(",", ":")).encode()).hexdigest()
            session = boto3.Session(region_name=args.region)
            lam = session.client("lambda")
            api = [lam.get_function_configuration(FunctionName=name) for name in inventory["api_functions"]]
            workers = [lam.get_function_configuration(FunctionName=name) for name in inventory["worker_functions"]]
            mappings = [lam.get_event_source_mapping(UUID=uuid) for uuid in inventory["event_source_mapping_uuids"]]
            marker = session.resource("dynamodb").Table(inventory["work_items_table"]).get_item(
                Key={"workId": V2_WRITE_RELEASE_MARKER_KEY}, ConsistentRead=True).get("Item")
            result = build_release_evidence(inventory_sha256=inventory_hash,
                                            api_functions=api, worker_functions=workers,
                                            mappings=mappings,
                                            write_release_marker_present=marker is not None)
            verify_release_evidence(result)
        with open(args.output, "w", encoding="utf-8") as handle:
            json.dump(result, handle, indent=2, sort_keys=True)
            handle.write("\n")
        print(json.dumps({"status": result["status"], "evidence_sha256": result["evidence_sha256"]}, sort_keys=True))
        return 0
    except Exception as exc:
        print(f"V2 RUNTIME EVIDENCE STOP: {type(exc).__name__}: {exc}", file=sys.stderr)
        return 2


if __name__ == "__main__":
    raise SystemExit(main())
