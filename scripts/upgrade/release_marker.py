"""Persist the irreversible V2 write-release boundary before Terraform apply."""
from __future__ import annotations

import argparse
import hashlib
import json
import re
import sys
from datetime import datetime, timezone
from typing import Any

from scripts.upgrade.target_runtime_evidence import V2_WRITE_RELEASE_MARKER_KEY


class ReleaseMarkerError(ValueError):
    pass


def marker_item(*, plan_sha256: str, pipeline_build_id: str,
                started_at: datetime | None = None) -> dict[str, Any]:
    if not re.fullmatch(r"[0-9a-f]{64}", plan_sha256):
        raise ReleaseMarkerError("approved release plan SHA-256 is required")
    if not re.fullmatch(r"[A-Za-z0-9:/_.-]{1,256}", pipeline_build_id):
        raise ReleaseMarkerError("CodePipeline/CodeBuild execution reference is invalid")
    return {
        "workId": V2_WRITE_RELEASE_MARKER_KEY,
        "resourceType": "RISUpgradeWriteReleaseMarker",
        "schemaVersion": 1,
        "upgradeId": "ris-dev-old-to-ris-dev2",
        "state": "RELEASE_STARTED",
        "releasePlanSha256": plan_sha256,
        "pipelineBuildId": pipeline_build_id,
        "startedAt": (started_at or datetime.now(timezone.utc)).astimezone(timezone.utc).isoformat().replace("+00:00", "Z"),
        "simpleRollback": "PROHIBITED_FROM_THIS_BOUNDARY",
    }


def write_marker(table: Any, *, plan_sha256: str, pipeline_build_id: str,
                 started_at: datetime | None = None) -> dict[str, Any]:
    item = marker_item(plan_sha256=plan_sha256, pipeline_build_id=pipeline_build_id,
                       started_at=started_at)
    table.put_item(Item=item, ConditionExpression="attribute_not_exists(workId)")
    return item


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--target-config", required=True)
    parser.add_argument("--region", required=True)
    parser.add_argument("--release-plan-sha256", required=True)
    parser.add_argument("--pipeline-build-id", required=True)
    args = parser.parse_args()
    try:
        import boto3

        with open(args.target_config, encoding="utf-8") as handle:
            config = json.load(handle)
        inventory = config.get("upgrade_runtime_inventory")
        table_name = inventory.get("work_items_table") if isinstance(inventory, dict) else None
        if not isinstance(table_name, str) or not table_name:
            raise ReleaseMarkerError("approved V2 WorkItems table is missing from runtime inventory")
        table = boto3.resource("dynamodb", region_name=args.region).Table(table_name)
        item = write_marker(table, plan_sha256=args.release_plan_sha256,
                            pipeline_build_id=args.pipeline_build_id)
        print(json.dumps({"status": item["state"], "marker_sha256": hashlib.sha256(
            json.dumps(item, sort_keys=True, separators=(",", ":")).encode()).hexdigest()}, sort_keys=True))
        return 0
    except Exception as exc:
        print(f"WRITE-RELEASE MARKER STOP: {type(exc).__name__}: {exc}", file=sys.stderr)
        return 2


if __name__ == "__main__":
    raise SystemExit(main())
