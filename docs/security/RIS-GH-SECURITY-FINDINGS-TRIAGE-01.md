# RIS-GH-SECURITY-FINDINGS-TRIAGE-01

**Status: `PARTIAL`** — triage is a grouped review, not scanner clearance. No findings were dismissed, path-excluded, or suppressed.

## Scope and evidence

Primary inventory: exact consolidated report for candidate `70707f59e2b48e5ee6e41c6972838e38b9a89f78`, run [46189757447](https://github.com/maynowak/Mays-Recruiting-Intelligence-System/actions/runs/46189757447). It contains **2,524 alert rows**: Bandit 2,111, CodeQL 400, Trivy 13. Severity counts are HIGH 15, MEDIUM 11, LOW 2,098, CodeQL WARNING 400. `pip-audit` produced no report, so this inventory has no dependency coverage and is incomplete.

File-context categories were counted from artifact paths, but do **not** determine inclusion: test paths 2,239; Terraform 13; example/fixture 3; runtime/tooling/other 269. “Runtime/tooling/other” is deliberately not equated with production runtime; every item there requires context review. The consolidated inventory has 2,493 distinct `(path,line)` locations; 31 rows are additional alerts at locations already reported by one or more rules.

### Latest exact checkpoint inventory

Run [46191234307](https://github.com/maynowak/Mays-Recruiting-Intelligence-System/actions/runs/46191234307) scanned exact candidate `7538f25ebd3547ff4e47f33762ee76b1d83a6e93`. It has **2,520 alert rows** (Bandit 2,112; CodeQL 395; Trivy 13), complete artifacts, but failed gates. The 2,520 rows map to 2,489 file/line locations and 2,518 scanner/rule/location tuples. There are **34 scanner/rule groups**, not 34 confirmed vulnerabilities. Context counts: tests 2,239; Terraform 13; examples/fixtures 3; runtime/tooling/other 265. Of those, all 13 Trivy locations are Terraform; generated `terraform/modules/mays_orders/` was not reported. No result is classified as provider-owned.

Exact alert groups (severity and count):

| Bandit | Count | CodeQL | Count | Trivy | Count |
|---|---:|---|---:|---|---:|
| `B101` LOW | 1,924 | `py/unused-import` WARNING | 193 | `AWS-0132` HIGH (S3 CMK) | 6 |
| `B103` HIGH / MEDIUM | 2 / 1 | `py/unused-local-variable` WARNING | 43 | `AWS-0135` HIGH (SQS CMK) | 5 |
| `B105` LOW | 63 | `py/file-not-closed` WARNING | 39 | `AWS-0015` HIGH (CloudTrail CMK) | 1 |
| `B106` LOW | 6 | `py/import-and-import-from` WARNING | 31 | `AWS-0011` HIGH (WAF) | 1 |
| `B107` LOW | 3 | `py/empty-except` WARNING | 25 | | |
| `B108` MEDIUM | 6 | `py/cyclic-import` WARNING | 16 | | |
| `B110` LOW | 13 | `py/unused-global-variable` WARNING | 13 | | |
| `B112` LOW | 3 | `py/repeated-import` WARNING | 8 | | |
| `B310` MEDIUM | 4 | `py/ineffectual-statement` WARNING | 7 | | |
| `B311` LOW | 3 | `py/imprecise-assert` WARNING | 7 | | |
| `B404` LOW | 24 | `py/overly-permissive-file` WARNING | 4 | | |
| `B603` LOW | 43 | `py/call/wrong-arguments` WARNING | 2 | | |
| `B607` LOW | 17 | `py/implicit-string-concatenation-in-list` WARNING | 2 | | |
| | | `py/multiple-definition` WARNING | 2 | | |
| | | `py/procedure-return-value-used` WARNING | 1 | | |
| | | `py/unreachable-statement` WARNING | 1 | | |
| | | `py/unnecessary-lambda` WARNING | 1 | | |

Bandit B310 had two runtime hits (ATS/Orders stdlib `urlopen`) and two loopback HTTP test-harness hits. The runtime fix in `92f2bbd` adds HTTP/HTTPS-only openers and request-boundary scheme validation; the exact-candidate scan after that commit is required to establish whether the two runtime alerts disappear. `B103` and CodeQL `py/overly-permissive-file` overlap on synthetic, temporary authorization/permission test fixtures; those modes intentionally exercise fail-closed checks and are not evidence of deployed writable credentials. Review/retain them as adversarial tests rather than weakening the fixture. Bandit `B404/B603/B607` co-report subprocess imports/calls/PATH lookup; inspect each call site once, with 16 `B603`/`B607` same-location overlaps.

### Remediation candidate `92f2bbd` — run `46192449581`

Exact candidate inventory: **2,521 alerts** = Bandit 2,113 (2 HIGH, 9 MEDIUM, 2,102 LOW), CodeQL 395 WARNING, Trivy 13 HIGH; report artifacts are complete, gate failed. Context: tests 2,242; Terraform 13; examples/fixtures 3; runtime/tooling/other 263. This is **34 scanner/rule groups**, 2,490 distinct `(path,line)` locations, and 2,519 scanner/rule/location tuples. Compared with exact baseline `7538f25` (2,520 alerts), the two runtime B310 findings are gone; two test-harness B310 alerts remain. Alert rows increased by one because the regression tests contributed Bandit B101 assertions; do not interpret this as an increased vulnerability count. CodeQL remains 395 findings across the same 17 Python query IDs and zero Actions results; no Terraform/JavaScript CodeQL coverage is claimed. pip-audit exit 0: 53 resolved dependencies, zero advisories. Gitleaks and CodeQL succeeded; Bandit and Trivy failed on reported findings.

Trivy inventory remains exactly six S3 `AWS-0132`, five SQS `AWS-0135`, one CloudTrail `AWS-0015`, and one WAF `AWS-0011`, all on RIS Terraform paths. These are configuration findings, not provider-owned findings or evidence of deployed AWS state. There are no findings on the generated/ignored `terraform/modules/mays_orders/` in this scan. The CMK/WAF design decisions remain open; no provider/pin change, AWS mutation, or scanner suppression is appropriate absent the required architecture/ownership decision.

## Rule-level classification

| Scanner / Rule | Severity / Count | Context in this report | Common root cause / triage |
|---|---:|---|---|
| Bandit `B101` | LOW / 1,923 | Tests 1,923 | Python `assert` statements; test assertion idiom, not a demonstrated runtime defect. Confirmed test-only heuristic; retain visible. |
| Bandit `B103` | HIGH 2, MEDIUM 1 | Tests 3 | `chmod` masks `0666`, `0777`, `0770`; permissive mode assertions/fixtures. Test-scoped finding, but verify temporary-file isolation before disposition. Overlaps CodeQL `py/overly-permissive-file` at all three locations. |
| Bandit `B105` | LOW / 63 | Tests 55; runtime/tooling 7; example/fixture 1 | String literals resembling passwords (e.g. `access`, `testing`). Mostly test values; inspect all non-test hits for credential material. |
| Bandit `B106` | LOW / 6 | Tests 5; runtime/tooling 1 | Password-like argument literals; review the one non-test context and confirm remaining values are synthetic. |
| Bandit `B107` | LOW / 3 | Tests 3 | Password-like default arguments; test-only path classification, still inspect semantics before closing. |
| Bandit `B108` | MEDIUM / 6 | Tests 6 | Hard-coded temporary paths; verify tests use isolated temp roots and cannot touch user/host data. |
| Bandit `B110` | LOW / 13 | Runtime/tooling 8; tests 5 | `try/except: pass`; review whether errors can hide security-relevant failures. Nine same-location overlaps with CodeQL `py/empty-except`. |
| Bandit `B112` | LOW / 3 | Runtime/tooling 3 | `try/except: continue`; assess skipped error paths and fail-closed behavior. |
| Bandit `B310` | MEDIUM / 4 | Runtime/tooling 2; tests 2 | `urlopen` permits non-HTTP schemes unless constrained. Runtime hits in `agents/ats_agent/agent.py` and `agents/orders/real.py` need URL-scheme and trust-boundary review. |
| Bandit `B311` | LOW / 3 | Runtime/tooling 3 | Non-cryptographic PRNG; verify these are not used for tokens, IDs requiring unpredictability, or security decisions. |
| Bandit `B404` | LOW / 24 | Runtime/tooling 17; tests 7 | `subprocess` module imported. Related signal to `B603`/`B607`, not by itself a vulnerable invocation. |
| Bandit `B603` | LOW / 43 | Runtime/tooling 36; tests 7 | `subprocess` call. Review argument construction, shell use, and whether inputs are trusted. |
| Bandit `B607` | LOW / 17 | Runtime/tooling 16; tests 1 | Partial executable path in subprocess. Overlaps Bandit `B603` on 16 same locations; root cause is executable resolution/PATH trust. |
| CodeQL `actions/unpinned-tag` | WARNING / 2 | Runtime/tooling 2 | Mutable `hashicorp/setup-terraform@v3` references in `ci-cd.yml` and `mays-compatibility-qa.yml`. Confirmed workflow supply-chain issue; pinned in follow-up commit `aa24bc3`, pending new CodeQL evidence. |
| CodeQL `py/call/wrong-arguments` | WARNING / 2 | Tests 2 | Lambda called with too few arguments; inspect test helper/call contract for correctness. |
| CodeQL `py/clear-text-logging-sensitive-data` | WARNING / 2 | Runtime/tooling 2 | Sensitive values may be logged: health-plane reason and local Lambda smoke response. Targeted redaction in `aa24bc3`; new run `ad343b1` reports no alerts for these rules, subject to full candidate scan. |
| CodeQL `py/cyclic-import` | WARNING / 16 | Runtime/tooling 16 | Import cycles; assess initialization order and module side effects. Structural risk, not automatically exploitable. |
| CodeQL `py/empty-except` | WARNING / 25 | Runtime/tooling 16; tests 8; example/fixture 1 | Empty `except/pass`; review swallowed errors and fail-closed semantics. Nine overlaps Bandit `B110`. |
| CodeQL `py/file-not-closed` | WARNING / 39 | Tests 39 | File handles not closed; verify fixture cleanup/resource lifetime. |
| CodeQL `py/implicit-string-concatenation-in-list` | WARNING / 2 | Runtime/tooling 2 | Adjacent string literals may be missing a comma; correctness review. |
| CodeQL `py/import-and-import-from` | WARNING / 31 | Tests 26; runtime/tooling 5 | Same module imported with both forms; cleanup/consistency. |
| CodeQL `py/imprecise-assert` | WARNING / 7 | Tests 5; runtime/tooling 2 | Assertions do not express comparison precisely; correctness/test-diagnostic review. |
| CodeQL `py/ineffectual-statement` | WARNING / 7 | Runtime/tooling 7 | Statement has no effect; correctness review. |
| CodeQL `py/multiple-definition` | WARNING / 2 | Tests 1; runtime/tooling 1 | Value overwritten before use; correctness review. |
| CodeQL `py/overly-permissive-file` | WARNING / 4 | Tests 4 | World-writable file mode. Three overlaps Bandit `B103`; all are in `test_ris_admin_credentials.py`. Verify effects are fixture-local. |
| CodeQL `py/procedure-return-value-used` | WARNING / 1 | Runtime/tooling 1 | `main()` return is consumed though always `None`; correctness review. |
| CodeQL `py/repeated-import` | WARNING / 8 | Runtime/tooling 6; tests 2 | Redundant imports; cleanup. |
| CodeQL `py/unnecessary-lambda` | WARNING / 1 | Tests 1 | Lambda only wraps callable; cleanup. |
| CodeQL `py/unreachable-statement` | WARNING / 1 | Runtime/tooling 1 | Unreachable statement; correctness review. |
| CodeQL `py/unused-global-variable` | WARNING / 13 | Runtime/tooling 13 | Unused globals; cleanup, check side effects before removal. |
| CodeQL `py/unused-import` | WARNING / 194 | Tests 115; runtime/tooling 78; example/fixture 1 | Unused imports; code hygiene, verify generated/dynamic import use before cleanup. |
| CodeQL `py/unused-local-variable` | WARNING / 43 | Tests 19; runtime/tooling 24 | Unused locals; correctness/hygiene review. |
| Trivy `AWS-0011` | HIGH / 1 | Terraform 1 | Public distribution lacks WAF association (`modules/health_public/main.tf`). Observed IaC posture; review exposure, ownership, intended architecture before changing. |
| Trivy `AWS-0015` | HIGH / 1 | Terraform 1 | CloudTrail logs not encrypted with customer-managed key (`modules/cloudtrail/main.tf`). Observed IaC posture; assess key ownership/lifecycle and cost before remediation. |
| Trivy `AWS-0132` | HIGH / 6 | Terraform 6 | S3 bucket encryption does not use customer-managed keys across root, analysis, CloudTrail, documents, health modules. Same underlying control gap repeated per bucket; review central key design and module ownership. |
| Trivy `AWS-0135` | HIGH / 5 | Terraform 5 | SQS queues do not use customer-managed keys (`modules/sqs/main.tf`). One repeated encryption-control gap across queue resources; review KMS/key-policy design. |

## Duplicate and confidence accounting

- **31 additional rows at already-reported file/line locations** are not 31 distinct vulnerabilities. Cross-scanner overlaps: Bandit `B103` ↔ CodeQL `py/overly-permissive-file` at 3 test locations; Bandit `B110` ↔ CodeQL `py/empty-except` at 9 locations.
- Within Bandit, `B603` + `B607` co-report 16 subprocess locations; `B105` has three same-rule alerts on one synthetic test line. Treat these as grouped code causes and review the underlying location once, while retaining every scanner alert in evidence. Bandit `B404` often supplies related module-import context.
- **Observed/confirmed configuration gaps:** Trivy reports the listed Terraform structures; CodeQL reported the two log expressions and two mutable action refs. Targeted logging/action changes are in `aa24bc3`; re-scan evidence, not the local diff, determines closure.
- **Needs contextual review:** Bandit URL opens, subprocess, hard-coded credential heuristics, temp paths, exception handling and randomness; CodeQL correctness/resource/code-quality alerts. Scanner output alone does not establish exploitability or false-positive status.
- **Dependency findings: BLOCKED / no evidence.** No zero-vulnerability inference is permitted while pip-audit has no report.

## Candidate `ad343b1`

Run [46190320123](https://github.com/maynowak/Mays-Recruiting-Intelligence-System/actions/runs/46190320123) ran CodeQL (Actions + Python), Bandit, Gitleaks and Trivy. CodeQL and Gitleaks jobs succeeded; Bandit and Trivy exited nonzero on findings; pip-audit did not produce a report. Trivy log confirms requested binary version `v0.76.2`, 12 Terraform files detected, and the scan exited nonzero. Consolidated inventory is **2,521** (Bandit 2,112; CodeQL 396; Trivy 13), reports incomplete. The four-count CodeQL decrease includes the two targeted logging issues and two pinned action refs; Bandit's one-count increase includes the newly added regression assertion. No candidate is a security PASS.

## Follow-up

`requirements.txt` had `types-all>=2024.1.0`, but PyPI's `types-all` project has only release `1.0.0` (a 2021 shim). The optional invalid line was removed rather than altering/pinning providers or weakening pip-audit. A fresh exact-candidate run must show a real pip-audit report; until then dependency coverage remains BLOCKED. Trivy HIGH findings need architecture-approved Terraform remediation; no AWS mutation or scanner suppression is in scope.

The ATS and Orders URL base constructors reject non-HTTP(S), missing-host, userinfo, query, or fragment URLs. Their stdlib fallback now uses an explicitly constructed HTTP/HTTPS-only opener and rejects non-HTTP(S) request URLs before opening; no file/FTP/custom-scheme handlers are installed. Regression coverage includes `file:`, `ftp:`, malformed authority, URL userinfo, query-string, and a direct stdlib-fallback file-scheme attempt; 66 focused ATS/Orders/demo tests passed. This is a targeted root-cause fix, not a Bandit exception; closure awaits a scanner report on the next exact candidate. The two `B310` findings in the local HTTP test harness remain classified by their actual loopback HTTP usage and were not filtered.
