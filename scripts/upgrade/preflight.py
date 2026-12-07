"""Offline, fail-closed validation of the B01 immutable source selection."""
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
    if config.get("upgrade_id") != "ris-dev-to-ris-dev-old":
        raise ValueError("unexpected upgrade_id")
    for side, expected in (("source", "ris-dev"), ("target", "ris-dev-old")):
        entry = config.get(side)
        if not isinstance(entry, dict) or entry.get("installation") != expected:
            raise ValueError(f"{side} installation must be {expected}")
        if entry.get("project_name") != expected or entry.get("environment") != "dev":
            raise ValueError(f"{side} project/environment mismatch")
        if entry.get("identity_mode") != "managed":
            raise ValueError(f"{side} identity mode must remain managed")
        for pin in ("ris_git_commit", "mays_orders_commit", "jobsearch_commit"):
            if not isinstance(entry.get(pin), str) or not SHA.fullmatch(entry[pin]):
                raise ValueError(f"{side}.{pin} must be a full lowercase commit SHA")
    if config.get("candidate_status") != "TESTED_CANDIDATE_NOT_AUTHORIZED":
        raise ValueError("candidate must remain explicitly unauthorized in B01")
    guards = config.get("guardrails", {})
    if guards.get("aws_mutations_allowed") is not False:
        raise ValueError("B01 preflight must not authorize AWS mutations")
    if guards.get("backup_restore_switch_implemented") is not False:
        raise ValueError("B01 must not claim backup/restore/switch implementation")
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
        "candidate_status": config["candidate_status"],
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
