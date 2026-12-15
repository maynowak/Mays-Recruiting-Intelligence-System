"""Verify a version-pinned S3 CodePipeline source artifact."""
from __future__ import annotations

import argparse
import json
import os
import sys
from pathlib import Path

from scripts.upgrade.pipeline_provenance import require_s3_source


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--manifest", type=Path, required=True)
    parser.add_argument("--resolved-version-id", required=True)
    parser.add_argument("--source-directory", type=Path, required=True)
    parser.add_argument("--downloaded-object", type=Path)
    parser.add_argument("--output", type=Path)
    args = parser.parse_args()
    try:
        result = require_s3_source(
            args.manifest,
            resolved_version_id=args.resolved_version_id,
            expected_version_id=os.environ["RIS_APPROVED_SOURCE_VERSION_ID"],
            expected_ris_commit=os.environ["RIS_APPROVED_SOURCE_COMMIT"],
            expected_runtime_mays_commit=os.environ["RIS_APPROVED_RUNTIME_MAYS_COMMIT"],
            expected_candidate_mays_commit=os.environ["RIS_APPROVED_CANDIDATE_MAYS_COMMIT"],
            expected_artifact_sha256=os.environ["RIS_SOURCE_ARTIFACT_SHA256"],
            downloaded_object=args.downloaded_object,
            source_directory=args.source_directory,
        )
        result = {
            "schema_version": 1,
            "s3_version_id": args.resolved_version_id,
            "source_artifact_sha256": os.environ["RIS_SOURCE_ARTIFACT_SHA256"],
            "ris_source_commit": result["ris_source_commit"],
            "runtime_mays_orders_commit": result["runtime_mays_orders_commit"],
            "candidate_mays_orders_commit": result["candidate_mays_orders_commit"],
            "status": "PASS",
        }
        rendered = json.dumps(result, indent=2, sort_keys=True) + "\n"
        if args.output:
            args.output.write_text(rendered, encoding="utf-8")
        print(rendered, end="")
        return 0
    except (OSError, KeyError, ValueError, json.JSONDecodeError) as exc:
        print(f"SOURCE PREFLIGHT STOP: {exc}", file=sys.stderr)
        return 2


if __name__ == "__main__":
    raise SystemExit(main())
