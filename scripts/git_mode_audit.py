"""Audit executable modes recorded in the Git index (not host chmod state)."""

from __future__ import annotations

import argparse
import json
import subprocess
from pathlib import Path


EXPECTED_EXECUTABLES = frozenset({
    "scripts/parallel_tests.sh",
    "scripts/xrepo/run_local_qa.sh",
    "tools/dependency-check.sh",
    "tools/ris_admin/cli.py",
})


def audit_entries(entries: list[str]) -> dict[str, object]:
    executable: list[str] = []
    unexpected: list[str] = []
    for entry in entries:
        metadata, separator, path = entry.partition("\t")
        if not separator:
            continue
        mode = metadata.split(" ", 1)[0]
        if mode == "100755":
            executable.append(path)
            if path not in EXPECTED_EXECUTABLES:
                unexpected.append(path)
    return {
        "tracked_executable_paths": sorted(executable),
        "unexpected_executable_paths": sorted(unexpected),
        "passed": not unexpected,
    }


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--output", type=Path, default=Path("git-mode-audit.json"))
    args = parser.parse_args()
    result = subprocess.run(
        ["git", "ls-files", "--stage", "-z"], check=True, capture_output=True)
    entries = [row.decode("utf-8", "surrogateescape")
               for row in result.stdout.split(b"\0") if row]
    report = audit_entries(entries)
    args.output.write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(report, sort_keys=True))
    return 0 if report["passed"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
