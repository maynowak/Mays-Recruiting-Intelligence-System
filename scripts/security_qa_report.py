"""Normalize supported security scanner outputs without retaining secrets."""

from __future__ import annotations

import argparse
import json
import os
from pathlib import Path
from typing import Any


JOB_ENV = {
    "codeql": "CODEQL_RESULT",
    "bandit": "PYTHON_RESULT",
    "pip-audit": "PYTHON_RESULT",
    "gitleaks": "GITLEAKS_RESULT",
    "trivy": "TERRAFORM_RESULT",
}


def _load(path: Path) -> Any:
    try:
        return json.loads(path.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError):
        return None


def _finding(tool: str, severity: str, rule: str, path: str,
             line: Any, cause: str) -> dict[str, Any]:
    return {
        "tool": tool,
        "severity": (severity or "UNKNOWN").upper(),
        "rule": rule or "unspecified",
        "path": path or "",
        "line": line,
        "root_cause": (cause or "No scanner explanation supplied.")[:500],
    }


def collect(root: Path) -> tuple[list[dict[str, Any]], dict[str, str]]:
    findings: list[dict[str, Any]] = []
    statuses = {name: "BLOCKED_MISSING_REPORT" for name in JOB_ENV}

    for path in root.rglob("*.json"):
        data = _load(path)
        if data is None:
            continue
        name = path.name.lower()
        if "bandit" in name and isinstance(data, dict):
            statuses["bandit"] = "REPORT_FOUND"
            for row in data.get("results", []):
                loc = row.get("issue_text", "")
                findings.append(_finding(
                    "Bandit", row.get("issue_severity", ""),
                    row.get("test_id", ""), row.get("filename", ""),
                    row.get("line_number"), loc))
        elif "pip-audit" in name and isinstance(data, dict):
            statuses["pip-audit"] = "REPORT_FOUND"
            for dep in data.get("dependencies", []):
                for vuln in dep.get("vulns", []):
                    findings.append(_finding(
                        "pip-audit", "UNKNOWN",
                        vuln.get("id", ""), dep.get("name", ""), None,
                        vuln.get("description", "")))
        elif "trivy" in name and isinstance(data, dict):
            statuses["trivy"] = "REPORT_FOUND"
            for result in data.get("Results", []):
                for misconfig in result.get("Misconfigurations") or []:
                    findings.append(_finding(
                        "Trivy", misconfig.get("Severity", ""),
                        misconfig.get("ID", ""),
                        result.get("Target", "") or misconfig.get("CauseMetadata", {}).get("Resource", ""),
                        misconfig.get("CauseMetadata", {}).get("StartLine"),
                        misconfig.get("Message", "") or misconfig.get("Description", "")))
        elif "gitleaks" in name and isinstance(data, list):
            statuses["gitleaks"] = "REPORT_FOUND"
            for row in data:
                # Deliberately do not copy Secret/Match fields into the report.
                findings.append(_finding(
                    "Gitleaks", "HIGH", row.get("RuleID", ""),
                    row.get("File", ""), row.get("StartLine"),
                    row.get("Description", "Potential secret detected; value redacted.")))

    for path in root.rglob("*.sarif"):
        data = _load(path)
        if not isinstance(data, dict):
            continue
        for run in data.get("runs", []):
            driver = (run.get("tool", {}).get("driver", {}).get("name", "")
                      or path.stem).lower()
            if "codeql" in driver or "codeql" in path.name.lower():
                statuses["codeql"] = "REPORT_FOUND"
                tool = "CodeQL"
            elif "gitleaks" in driver or "gitleaks" in path.name.lower():
                statuses["gitleaks"] = "REPORT_FOUND"
                tool = "Gitleaks"
            else:
                continue
            rules = {rule.get("id"): rule for rule in
                     run.get("tool", {}).get("driver", {}).get("rules", [])}
            for row in run.get("results", []):
                rule = rules.get(row.get("ruleId"), {})
                loc = ((row.get("locations") or [{}])[0]
                       .get("physicalLocation", {}))
                artifact = (loc.get("artifactLocation", {}).get("uri", ""))
                region = loc.get("region", {})
                message = row.get("message", {}).get("text", "")
                properties = rule.get("properties", {})
                severity_value = properties.get("security-severity")
                if severity_value is not None:
                    try:
                        score = float(severity_value)
                        severity = ("CRITICAL" if score >= 9 else
                                    "HIGH" if score >= 7 else
                                    "MEDIUM" if score >= 4 else "LOW")
                    except (TypeError, ValueError):
                        severity = row.get("level", "warning")
                else:
                    severity = row.get("level", "warning")
                findings.append(_finding(
                    tool, severity, row.get("ruleId", ""),
                    artifact, region.get("startLine"),
                    ("Potential secret detected; value redacted."
                     if tool == "Gitleaks" else
                     message or rule.get("shortDescription", {}).get("text", ""))))

    return findings, statuses


def write_report(artifacts: Path, output: Path, candidate: str) -> dict[str, Any]:
    findings, report_status = collect(artifacts)
    statuses = {
        scanner: os.environ.get(env_key, "UNKNOWN")
        for scanner, env_key in JOB_ENV.items()
    }
    scanner_status_path = next(iter(artifacts.rglob("scanner-status.json")), None)
    scanner_status = _load(scanner_status_path) if scanner_status_path else None
    scanner_exit_codes = {
        "bandit": scanner_status.get("bandit_exit"),
        "pip-audit": scanner_status.get("pip_audit_exit"),
    } if isinstance(scanner_status, dict) else {}
    findings.sort(key=lambda item: (item["severity"], item["tool"],
                                    item["path"], str(item["line"]), item["rule"]))
    mode_report = next(iter(artifacts.rglob("git-mode-audit.json")), None)
    mode_data = _load(mode_report) if mode_report else None
    mode_complete = isinstance(mode_data, dict) and mode_data.get("passed") is True
    reports_complete = mode_complete and all(
        report_status[name] == "REPORT_FOUND"
        or (name == "gitleaks" and statuses[name] == "success")
        for name in report_status
    )
    if report_status["gitleaks"] != "REPORT_FOUND" and statuses["gitleaks"] == "success":
        statuses["gitleaks"] += ":CLEAN_NO_SARIF_EMITTED"
    for scanner, state in report_status.items():
        if state == "REPORT_FOUND":
            exit_code = scanner_exit_codes.get(scanner)
            result = ("success" if exit_code == 0 else
                      "failure" if exit_code is not None else
                      statuses[scanner])
            statuses[scanner] = f"{result}:REPORT_FOUND"
        elif scanner != "gitleaks" or not statuses[scanner].endswith(
                ":CLEAN_NO_SARIF_EMITTED"):
            statuses[scanner] += ":REPORT_MISSING"
    npm_data = _load(next(iter(artifacts.rglob("npm-applicability.json")), Path("")))
    npm_status = "BLOCKED_MISSING_REPORT"
    if isinstance(npm_data, dict):
        manifests = npm_data.get("manifests")
        if isinstance(manifests, list):
            npm_status = "SCANNED" if manifests else "NOT_APPLICABLE"
    reports_complete = reports_complete and npm_status != "BLOCKED_MISSING_REPORT"
    summary = {
        "candidate_sha": candidate or "UNKNOWN",
        "scan_coverage": statuses,
        "scanner_exit_codes": scanner_exit_codes,
        "finding_count": len(findings),
        "reports_complete": reports_complete,
        "git_index_mode_audit": mode_data or {"status": "BLOCKED_MISSING_REPORT"},
        "findings": findings,
        "npm_applicability": npm_status,
        "npm_manifests": npm_data.get("manifests", []) if isinstance(npm_data, dict) else [],
    }
    output.mkdir(parents=True, exist_ok=True)
    (output / "summary.json").write_text(
        json.dumps(summary, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    lines = ["# RIS consolidated security scan", "",
             f"Candidate: `{summary['candidate_sha']}`", "",
             f"Total findings: **{len(findings)}**", "",
             "## Scanner coverage", "", "| Scanner | Status |", "|---|---|"]
    lines.extend(f"| {name} | `{state}` |" for name, state in statuses.items())
    if scanner_exit_codes:
        lines.extend(["", "Scanner exit codes: " + ", ".join(
            f"{name}={code}" for name, code in sorted(scanner_exit_codes.items()))])
    lines.extend(["", "Git index mode audit: **" +
                  ("PASS" if mode_complete else "BLOCKED") + "**", ""])
    lines.extend(["", "## Findings", "",
                  "| Severity | Scanner | Rule | File:line | Root cause |",
                  "|---|---|---|---|---|"])
    if findings:
        for finding in findings:
            location = finding["path"]
            if finding["line"] is not None:
                location += f":{finding['line']}"
            cause = finding["root_cause"].replace("|", "\\|").replace("\n", " ")
            lines.append(f"| {finding['severity']} | {finding['tool']} | "
                         f"{finding['rule']} | `{location}` | {cause} |")
    else:
        lines.append("| — | — | — | — | No finding was present in available machine-readable reports. This is not a clean scan unless all mandatory report statuses are complete. |")
    lines.extend(["", f"npm applicability: **{npm_status}**", ""])
    (output / "summary.md").write_text("\n".join(lines), encoding="utf-8")
    return summary


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--artifacts", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    summary = write_report(args.artifacts, args.output,
                           os.environ.get("CANDIDATE_SHA", ""))
    print(json.dumps({"candidate_sha": summary["candidate_sha"],
                      "finding_count": summary["finding_count"],
                      "scan_coverage": summary["scan_coverage"]}, sort_keys=True))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
