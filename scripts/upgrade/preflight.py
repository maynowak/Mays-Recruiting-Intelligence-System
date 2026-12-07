"""Offline, fail-closed validation of the OLD-to-V2 source and stage contract."""
from __future__ import annotations

import argparse
import hashlib
import json
import re
import subprocess
import sys
from pathlib import Path
from typing import Any

SHA = re.compile(r"^[0-9a-f]{40}$")
ROOT = Path(__file__).resolve().parents[2]


def load_config(path: Path) -> dict[str, Any]:
    config = json.loads(path.read_text(encoding="utf-8"))
    if config.get("schema_version") != 1:
        raise ValueError("unsupported upgrade config schema_version")
    if config.get("upgrade_id") != "ris-dev-old-to-ris-dev2":
        raise ValueError("unexpected upgrade_id")
    for side, expected in (("source", "ris-dev-old"), ("target", "ris-dev2")):
        entry = config.get(side)
        if not isinstance(entry, dict) or entry.get("installation") != expected:
            raise ValueError(f"{side} installation must be {expected}")
        if entry.get("project_name") != expected or entry.get("environment") != "dev":
            raise ValueError(f"{side} project/environment mismatch")
        expected_mode = "managed" if side == "source" else "external"
        if entry.get("identity_mode") != expected_mode:
            raise ValueError(f"{side} identity mode must be {expected_mode}")
        for pin in ("ris_git_commit", "mays_orders_commit", "jobsearch_commit"):
            if not isinstance(entry.get(pin), str) or not SHA.fullmatch(entry[pin]):
                raise ValueError(f"{side}.{pin} must be a full lowercase commit SHA")
    if config.get("candidate_status") != "FIRST_TEST_PIN_DB4F9E7_NEWER_CANDIDATE_NOT_AUTHORIZED":
        raise ValueError("first test must use db4f9e7; newer candidate must remain unauthorized")
    next_gate = config.get("next_stage_gate", {})
    optional_candidate = next_gate.get("optional_newer_candidate", {})
    if (next_gate.get("status") != "READY_FOR_B03_INTEGRATION_TEST"
            or next_gate.get("first_upgrade_test_commit") != config["target"]["mays_orders_commit"]
            or not SHA.fullmatch(str(optional_candidate.get("commit", "")))
            or optional_candidate.get("status") != "BLOCKED_RIS_XREPO_AND_GENERATED_MODULE_CONTRACT"
            or optional_candidate.get("fresh_exact_source_test_status") != "PARTIAL_PASS_PLATFORM_FAILURES_AND_RIS_CONTRACT_BLOCKED"):
        raise ValueError("B03 must use the proven db4f9e7 pin and retain the newer candidate as blocked")
    guards = config.get("guardrails", {})
    if guards.get("aws_mutations_allowed") is not False:
        raise ValueError("B01 preflight must not authorize AWS mutations")
    identity = config.get("identity", {})
    if (identity.get("policy") != "PRESERVE_EXISTING"
            or identity.get("source_installation") != "ris-dev-old"
            or identity.get("target_action") != "REUSE_VERIFIED_IDENTITY_BY_REFERENCE"
            or identity.get("create_users") is not False
            or identity.get("modify_or_delete_source_identity") is not False
            or identity.get("requires_owner_verified_target_reference") is not True):
        raise ValueError("identity must be preserved by reference and fail closed until verified")
    if guards.get("aws_mutations_allowed") is not False or guards.get("live_backup_allowed") is not False:
        raise ValueError("preflight must not authorize AWS mutations or live backup")
    if guards.get("restore_implemented") is not True or guards.get("switch_implemented") is not False:
        raise ValueError("B04 restore must be staged, while productive switch remains out of scope")
    backup = config.get("backup", {})
    if backup.get("input_mode") != "LOCAL_EXPORTED_SNAPSHOT_ONLY":
        raise ValueError("B02 only accepts a local exported snapshot")
    if backup.get("require_completed_status") != "COMPLETED":
        raise ValueError("completed-result boundary must remain exact")
    return config


def git_revision(directory: Path) -> str:
    result = subprocess.run(
        ["git", "-C", str(directory), "rev-parse", "HEAD"],
        check=True, capture_output=True, text=True,
    )
    revision = result.stdout.strip()
    if not SHA.fullmatch(revision):
        raise ValueError(f"invalid git revision in {directory}")
    return revision


def preflight(path: Path, source_dir: Path | None = None) -> dict[str, Any]:
    config = load_config(path)
    if source_dir is not None:
        actual = git_revision(source_dir)
        expected = config["source"]["ris_git_commit"]
        if actual != expected:
            raise ValueError(f"source checkout mismatch: expected {expected}, got {actual}")
        dirty = subprocess.run(
            ["git", "-C", str(source_dir), "status", "--porcelain"],
            check=True, capture_output=True, text=True,
        ).stdout
        if dirty:
            raise ValueError("source checkout is not clean")
    raw = path.read_bytes()
    return {
        "schema_version": 1,
        "upgrade_id": config["upgrade_id"],
        "config_sha256": hashlib.sha256(raw).hexdigest(),
        "source": config["source"],
        "target": config["target"],
        "identity": config["identity"],
        "backup": config["backup"],
        "candidate_status": config["candidate_status"],
        "next_stage_gate": config["next_stage_gate"],
        "preflight": "PASS_SOURCE_SELECTION_ONLY",
        "aws_mutations_allowed": False,
    }


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--config", type=Path, default=ROOT / "upgrade/config.json")
    parser.add_argument("--source-dir", type=Path, help="optional clean RIS source checkout")
    parser.add_argument("--output", type=Path, help="optional JSON handoff path")
    args = parser.parse_args()
    try:
        result = preflight(args.config.resolve(), args.source_dir.resolve() if args.source_dir else None)
        rendered = json.dumps(result, indent=2, sort_keys=True) + "\n"
        if args.output:
            args.output.write_text(rendered, encoding="utf-8")
        print(rendered, end="")
        return 0
    except (OSError, ValueError, subprocess.CalledProcessError, json.JSONDecodeError) as exc:
        print(f"PREFLIGHT STOP: {exc}", file=sys.stderr)
        return 2


if __name__ == "__main__":
    raise SystemExit(main())
