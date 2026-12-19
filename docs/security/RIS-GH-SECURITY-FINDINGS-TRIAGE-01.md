# RIS-GH-SECURITY-FINDINGS-TRIAGE-01

**Status: `PARTIAL`** — triage is a grouped review, not scanner clearance. No findings were dismissed, path-excluded, or suppressed.

## RIS admin authorization-path hardening — local source checkpoint (2026-12-04)

Source review found that `tools/ris_admin/credentials.py::resolve_admin_authorization`
checked the trust-anchor file's owner and mode, but did not reject symlinked
files or check parent directories. On POSIX, a group/other-writable directory
could allow replacement of the file entry while the replacement itself has
restrictive mode bits. The existing RIS credential-management path now rejects
symlinked files, symlink/non-directory ancestors and group/other-writable ancestors (except sticky shared directories,
where another user cannot replace this user's entry). Regression tests cover
unsafe-parent and symlink cases. Focused Windows result: 36 passed, 16 platform skips;
the new POSIX-only checks are **not verified on this host** and require POSIX
CI. This is a local source change, not scanner clearance or live authorization
evidence; no Jobsearch component, credential operation, AWS change, or policy
exception was added. Run the required exact-source security workflow before
claiming scanner deltas; all existing G04 owner and Trivy findings remain open.

## Exact-head security checkpoint — `8ba8696` / run `46300604314`

The complete consolidated report for source `8ba8696ab3db811b91d85fba64e458469b78be0b` contains **2,433 findings**: Bandit 2,087, CodeQL 338, and Trivy 8. `pip-audit` exited 0; CodeQL and Gitleaks passed; Bandit and Trivy reported findings and the mandatory gate failed. CodeQL removed the unused ATS registry import identified in the preceding report. The changed ATS tests use unittest checks rather than adding Bandit B101 assertions. This is remediation progress, not scanner clearance; no findings were suppressed or dismissed.

The same security suite was included in exact-head XRepo Compatibility QA run [46300614897](https://github.com/maynowak/Mays-Recruiting-Intelligence-System/actions/runs/46300614897): CodeQL passed, while Bandit, Gitleaks, Trivy, and the aggregate security gate failed. Gitleaks reported detected leaks; investigate the uploaded SARIF/report before disposition. Neither workflow failure constitutes a clean security result. The complete consolidated artifact is preserved at `ris-security-qa-8ba8696ab3db811b91d85fba64e458469b78be0b/summary.json` in the workflow artifact.

## ATS / Analysis disabled boundary — exact source `8ba8696`

ATS and Analysis remain separate open functional-development tasks and are INACTIVE. Analysis stays `pending-approval`; both are forbidden from external result delivery. No ATS/Analysis evidence was generated; their four pre-existing evidence/report files were left untouched. Focused negative tests passed, and the nine active-package evidence sets remain normal-loader current. See the Master checkpoint for exact QA outcomes; no security or Unified QA acceptance is inferred.

## ATS outbound transport removal — local checkpoint (not scanner clearance)

The unfinished ATS package is now explicitly disabled (`manifest: disabled`,
registry descriptor: `INACTIVE`). Its runtime HTTP client/fallbacks and ATS
endpoint allowlist were removed; no alternative transport was added. Focused
ATS tests pass and include outbound-network denial hooks plus checks that
inactive eligibility prevents ATS execution and `ORDER_RESULT` delivery. The
shared `requests` dependency and other RIS HTTP functionality remain unchanged.
Terraform/provider files and the nine verified capability evidence packages
were not changed; the four pre-existing ATS/Analysis evidence/report artifacts
were preserved. No ATS/Analysis evidence was generated. This source-level
checkpoint has not been independently scanned or hosted-validated; findings in
the historical exact-run inventories below remain tied to their scanned SHAs.

## Latest bootstrap remediation checkpoint — exact run 46265757607

Run [46265757607](https://github.com/maynowak/Mays-Recruiting-Intelligence-System/actions/runs/46265757607) scanned exact PR head `77acfc2b971759f12cbf82160bd55c56cf646b1c`. Consolidated report is complete: **2,488 findings** (Bandit 2,133; CodeQL 347; Trivy 8); pip-audit exit 0; Gitleaks and CodeQL succeeded; Bandit and Trivy reported findings and the mandatory security gate failed. Compared with run `46255500946` (2,462), the net increase is 26; this includes visible Bandit test-assertion findings from adversarial bootstrap coverage and must not be equated with 26 demonstrated vulnerabilities.

Targeted alert deltas are confirmed in the exact consolidated artifact: Bandit B607 is absent from both `installer/agent_install.py` and `installer/privacy_test_bootstrap.py` (prior bootstrap findings: five and one, respectively); CodeQL `py/repeated-import` is absent from `tests/test_privacy_bootstrap_boundary.py`. This follows resolved absolute Git executable paths and consolidation of the test module import. Related B404/B603 heuristics remain visible for subprocess use; no suppression or test weakening was applied. This is a narrow remediation result, not a security clearance. Full-history source-provenance workflow correction was committed after this scan and is not covered by run `46265757607`.

The subsequent hosted Ground Zero run [46265766009](https://github.com/maynowak/Mays-Recruiting-Intelligence-System/actions/runs/46265766009) passed the isolated Addition bootstrap and Terraform static checks on exact head `77acfc2`; its source digest (`ee65bbf…`) and artifact SHA (`146f712c…`) match local evidence. That shallow checkout reported HEAD in `sourceCommit`. Workflow commit `db74a1a` adds `fetch-depth: 0`; full-history Hosted run [46266124912](https://github.com/maynowak/Mays-Recruiting-Intelligence-System/actions/runs/46266124912) then passed with exact source-input commit `915ae2c…`, digest `ee65bbf…`, and artifact SHA `146f712c…` matching local. Draft PR #19 remains open/unmerged.

## Bootstrap security delta — exact-source comparison

Compared complete reports for run [46255500946](https://github.com/maynowak/Mays-Recruiting-Intelligence-System/actions/runs/46255500946) (SHA `cea597c4b67c731cdb215ea675291c910aaf93a3`, 2,462 rows) and run [46262279231](https://github.com/maynowak/Mays-Recruiting-Intelligence-System/actions/runs/46262279231) (SHA `f951f62828dcd9fa2d596ac2d62a351b4562be4f`, 2,491 rows): net **+29** rows at that historical checkpoint. Later exact scan `46265757607` confirms the targeted B607 and repeated-import findings described above are now absent. The B603/B607 pairs at the earlier five call sites were overlapping heuristics, not ten distinct demonstrated injection flaws. Reviewed subprocess arguments are internally constructed; no shell execution or attacker-controlled command construction was demonstrated. These historical scanner rows remain part of their source-bound reports; no finding suppression or test weakening was used, and the current security gate remains failed.

The `+29` is the **net inventory change**, not a claim that only 29 new raw fingerprint tuples appeared: exact fingerprint differencing also records removals/re-lines as implementation edits. The latest exact-source result remains 2,491 findings and Gate FAIL. No scanner suppression, exclusion, provider upgrade, or security-test weakening was made.

The separate hosted Ground Zero CI run [46263408224](https://github.com/maynowak/Mays-Recruiting-Intelligence-System/actions/runs/46263408224) passed the isolated Addition bootstrap and terraform-static checks on `9a84921`; this is not a security-gate pass. Draft PR #19 remains open/unmerged.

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

Trivy inventory remains exactly six S3 `AWS-0132`, five SQS `AWS-0135`, one CloudTrail `AWS-0015`, and one WAF `AWS-0011`, all on RIS Terraform paths. These are configuration findings, not provider-owned findings or evidence of deployed AWS state. There are no findings on the generated/ignored `terraform/modules/mays_orders/` in this scan. The CloudFront no-WAF architecture target is confirmed below; formal owner risk acceptance remains pending. The CMK decisions remain open individually. No provider/pin change, AWS mutation, or scanner suppression is appropriate.

### Trivy decision matrix — baseline `bb6b623` (no implementation authorized)

These findings come from exact-SHA Trivy scan `46192779594`. Existing IaC controls below describe configured posture only, not queried AWS state. The CloudFront disposition is a confirmed target architecture with owner risk acceptance pending; the CMK rows remain conditional on individual risk review and owner approval. No blanket customer-key requirement is inferred from the HIGH label.

| Finding / Terraform resource | Existing configured controls | Actual gap and options | Cost / integration impact | Required approval |
|---|---|---|---|---|
| `AWS-0132` S3 `data` (`terraform/main.tf`) | SSE-S3, versioning, public access block | Data encrypted; missing customer-key control. CMK if policy mandates, else document SSE-S3 acceptance. | KMS charge; key/IAM policy integration. | Data owner, security/compliance, deployment approver. |
| `AWS-0132` S3 `jobs` (`modules/analysis_runtime`) | SSE-S3, private, one-day lifecycle; runtime opt-in/off by default | Temporary analysis may contain PII. CMK if mandated; retain lifecycle and opt-in defaults. | KMS charge; analysis-role permissions. | Analysis/data owner, privacy/security, deployment approver. |
| `AWS-0132` S3 `trail` (`modules/cloudtrail`) | SSE-S3, private, ACLs off, CloudTrail-restricted bucket policy | Audit logs encrypted, but no customer key. CMK if mandated, else accept SSE-S3. | KMS charge; preserve CloudTrail delivery and reader access. | Audit owner, security/compliance, deployment approver. |
| `AWS-0132` S3 `documents` (`modules/documents`) | SSE-S3, versioning, private/public-block, tenant/user keys, short presigned URLs | Sensitive docs lack customer key. CMK if mandated; it does not replace tenant authorization. | KMS charge; validate key policy, roles, presigned reads, versions. | Document/data owner, privacy/security, deployment approver. |
| `AWS-0132` S3 `health_state` (`modules/health_plane`) | SSE-S3, versioning, public access block | Encrypted; customer-key control absent. CMK if mandated, else retain SSE-S3. | KMS charge; writer/publisher permissions. | Health-plane owner, security/compliance, deployment approver. |
| `AWS-0132` S3 `public_presentation` (`modules/health_public`) | SSE-S3, public access block, CloudFront OAC and distribution-restricted bucket policy | Intentionally public via CloudFront; CMK would not privatize content. Retain SSE-S3 unless key-control policy requires otherwise. | KMS charge; OAC/key-policy integration tests. | Publication owner, privacy/security, CloudFront owner. |
| `AWS-0135` SQS `work_queue` (`modules/sqs`) | SSE with `alias/aws/sqs`, DLQ/redrive | Encrypted with AWS-managed key; customer-key control absent. CMK if mandated, else document acceptance. | KMS charge; producer/worker/key policies. | Runtime/queue owner, security/compliance, deployment approver. |
| `AWS-0135` SQS `dlq` (`modules/sqs`) | `alias/aws/sqs`, 14-day retention | Failed payloads lack customer-key control; CMK if mandated. Retention/access remain separate safeguards. | KMS charge; retain redrive and incident decrypt access. | DLQ owner, privacy/security, deployment approver. |
| `AWS-0135` SQS `agent_cv_queue` (`modules/sqs`) | `alias/aws/sqs`, DLQ/redrive | Potential CV payload lacks customer-key control. CMK if mandated, else accept current SSE. | KMS charge; producer/consumer/key policy. | Runtime/data owner, privacy/security, deployment approver. |
| `AWS-0135` SQS `agent_ats_queue` (`modules/sqs`) | `alias/aws/sqs`, DLQ/redrive | Same key-control gap; documented as defined but unused. Confirm actual use before changing; otherwise acceptance. | KMS charge and IAM changes if used. | Queue/runtime owner, security/compliance, deployment approver. |
| `AWS-0135` SQS `agent_match_queue` (`modules/sqs`) | `alias/aws/sqs`, DLQ/redrive | Same key-control gap; confirm payload and use. CMK if mandated, else accept current SSE. | KMS charge; consumer/key policy. | Queue/runtime owner, security/compliance, deployment approver. |
| `AWS-0015` CloudTrail trail (`modules/cloudtrail`) | Multi-region management events, log-file validation, private SSE-S3 destination | Logging/integrity and encryption exist; only customer-managed key control is absent. Same CMK decision as `trail` bucket above. | KMS charge; incorrect policy can interrupt delivery/investigation. | Audit owner, security/compliance, deployment approver. |
| `AWS-0011` CloudFront `health_public` (`modules/health_public`) | Static public health presentation only; HTTPS redirect, GET/HEAD only, private SSE-S3 origin, OAC with SigV4 signing, S3 bucket policy restricted to the distribution ARN, zero cache TTL | **Target decision confirmed: no additional AWS WAF.** This distribution is only for static health status; user, CV, order, and agent APIs are explicitly out of scope. Formal risk acceptance remains pending from the accountable owner. | Residual risks: request-volume abuse and resulting CloudFront/origin costs; unintended disclosure if public health content includes sensitive details. Monitor request/usage costs and keep published content minimal. Reassess WAF if public functionality expands. | Health/public resource owner: formally accept residual risk; Security/network: review exposure and controls; CloudFront/platform owner: monitor operation/cost and enforce static-only scope; content owner: approve/minimize public information. |

No Terraform change is approved by this matrix alone. Obtain the listed data/service owner and security/compliance decision, key-management model and cost owner for CMK rows, and explicit CloudFront/WAF ownership approval before implementation and a reviewed plan. No provider upgrade, pin change, AWS mutation, or generated-module edit is in scope.

### REMEDIATION-05 disposition request

**Status: ARCHITECTURE DECISION CONFIRMED — OWNER RISK ACCEPTANCE PENDING.** The target decision is to retain SSE-S3 (AES-256) for the six S3 findings, retain the existing AWS-managed SQS keys and CloudTrail SSE-S3, and operate CloudFront without additional AWS WAF for the static public health-status presentation. This confirms the target architecture, not formal risk acceptance or evidence of live AWS state.

**Terraform evidence (`terraform/modules/health_public/main.tf`):** `aws_s3_bucket_public_access_block.public_presentation` enables all four public-access blocks (lines 14–20); `aws_s3_bucket_server_side_encryption_configuration.public_presentation` sets `AES256` (22–29); `aws_s3_bucket_policy.public_presentation` grants only CloudFront `s3:GetObject` for this bucket and conditions access on the distribution ARN (31–49); `aws_cloudfront_origin_access_control.health_public` uses an S3 origin with `signing_behavior = "always"` and `signing_protocol = "sigv4"` (51–57); `aws_cloudfront_distribution.health_public` uses that S3 origin, redirects viewers to HTTPS, allows only GET/HEAD, forwards neither query strings nor cookies, and sets min/default/max TTL to zero (59–84). `health.html` is the configured default root object (line 61). This is source-configuration evidence only; no deployed AWS state was queried.

The distribution must not serve user, CV, order, or agent APIs. Residual risks are request-volume abuse and resulting CloudFront/origin costs, plus inadvertent disclosure if the public status content contains sensitive detail. The CloudFront/platform owner is responsible for monitoring request volume and cost and enforcing static-only scope; the content owner must keep the published information minimal; Security/network reviews the exposure; the accountable health/public resource owner must provide formal risk acceptance. Obtain and record that owner sign-off before marking acceptance complete. If the public function expands, reassess WAF before release. Keep the Trivy `AWS-0011` finding visible and open; no suppression, Terraform change, or AWS mutation is authorized. For the six S3 buckets, document existing encryption, access restrictions, tenant isolation, and privacy controls. CMK findings remain open until individual risk assessment and owner approval; only introduce customer-managed keys for demonstrated additional protection need. All 13 Trivy findings remain visible; none is dismissed by this decision.

#### Prepared formal risk-acceptance record — awaiting owner

This record is prepared for owner review only. The requester authorized documentation and preparation; that authorization is **not** the accountable resource owner's approval and does not close or dismiss `AWS-0011`.

| Approval field | Entry |
|---|---|
| Decision status | **PENDING — do not treat as formally accepted until signed by the accountable owner** |
| Accountable health/public resource owner (name/title) | To be identified and completed by the service/resource owner |
| Security/network reviewer (name/title) | Pending review |
| CloudFront/platform operator | Responsible role: monitor request volume/cost and maintain static-only scope; named owner pending |
| Public-content owner | Responsible role: approve and minimize published health information; named owner pending |
| Risk decision | Confirm target architecture: no additional AWS WAF on `health_public`; retain Trivy `AWS-0011` visibly open |
| Scope and controls acknowledged | Static public health-status page only; HTTPS redirect; GET/HEAD only; private SSE-S3 S3 origin; OAC SigV4; distribution-restricted `s3:GetObject`; no user/CV/order/agent APIs |
| Residual risks acknowledged | Request-volume abuse and resulting CloudFront/origin costs; unintended disclosure through public status content |
| Reassessment trigger | Before any expansion of public functionality or exposure; reassess WAF need and risk |
| Owner decision / rationale | Pending — owner to complete |
| Owner name, signature, date | Pending — owner to complete |
| Security review / date | Pending |
| Review/expiry date | Owner to set at approval |

Do not change the decision status from pending without recording the accountable owner's explicit approval and date. Keep the Trivy finding, scanner configuration, Terraform, and AWS state unchanged until separately authorized.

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

The ATS and Orders URL base constructors reject non-HTTP(S), missing-host, userinfo, query, or fragment URLs. Their stdlib fallback now uses an explicitly constructed HTTP/HTTPS-only opener and rejects non-HTTP(S) request URLs before opening; no file/FTP/custom-scheme handlers are installed. Regression coverage includes `file:`, `ftp:`, malformed authority, URL userinfo, query-string, and a direct stdlib-fallback file-scheme attempt; 66 focused ATS/Orders/demo tests passed. The two remaining `B310` findings at baseline `bb6b623` were confined to the local HTTP test harness. Commit `c668aa2` replaced those helpers with direct `http.client.HTTPConnection` requests to fixed loopback plus request paths; `tests/test_partner_addition_demo.py` passes (15 tests, 4 subtests). The scan of the new exact candidate is pending; no finding has been suppressed or excluded.

## RIS-GH-SECURITY-REMEDIATION-04 review — exact baseline `bd12b49`

Source evidence: exact candidate `bd12b49beaa37217eb34f1efef109e5178eb5404`, run [46193763255](https://github.com/maynowak/Mays-Recruiting-Intelligence-System/actions/runs/46193763255). The consolidated report has **2,519 alerts** and complete artifacts. The sections below distinguish scanner alert volume from confirmed vulnerability counts; no scanner result was dismissed.

### Complete Bandit Rule-ID histogram (2,111)

| Rule | Count | Severity / confidence | Common cause and disposition |
|---|---:|---|---|
| `B101` | 1,927 | LOW / HIGH | Python `assert` in tests and agent-package tests. Test correctness checks; preserve them, do not rewrite to lower scanner volume. |
| `B105` | 63 | LOW / MEDIUM | Password-like string heuristics; largely synthetic tests. Non-test strings reviewed include `ris_` prefix, `None`, demo `access`, and Terraform output-name text; none is a credential value. |
| `B603` | 43 | LOW / HIGH | Subprocess calls (`shell=False` pattern); review each caller/input boundary, not a common injection proof. |
| `B404` | 24 | LOW / HIGH | Subprocess imports, co-reported context for the same tooling cluster. |
| `B607` | 17 | LOW / HIGH | Partial executable names; 16 overlap `B603`. Check PATH trust at the underlying call site. |
| `B110` | 13 | LOW / HIGH | `except/pass`; context-sensitive cleanup/error swallowing, overlaps CodeQL `py/empty-except`. |
| `B106` | 6 | LOW / MEDIUM | Password-like argument literals; test/tooling values, not evidence of a deployed secret. |
| `B108` | 6 | MEDIUM / MEDIUM | Fixed `/tmp` paths in test harnesses, including fake runner working dirs and a read-only optional captured-plan path; no production temp-file creation identified. |
| `B112` | 3 | LOW / HIGH | `except/continue`; inspect skipped failures at each cleanup/iteration boundary. |
| `B311` | 3 | LOW / HIGH | PRNG for retry jitter/development simulation; no cryptographic-token use identified. |
| `B107` | 3 | LOW / MEDIUM | Password-like defaults in tests. |
| `B103` | 3 | HIGH / HIGH 2; MEDIUM / HIGH 1 | Deliberately permissive `chmod` in credential-file negative tests (`0666`, `0777`, `0770`); these verify fail-closed rejection and are not production modes. |

Severity total: **HIGH 2, MEDIUM 7, LOW 2,102**. Confidence total: **HIGH 2,033, MEDIUM 78, LOW 0**. The two runtime B310 findings remain closed and absent; no B310 rows appear in this exact scan. The largest shared clusters are assertions (1,927) and subprocess API/import/executable checks (84 alerts, with B603/B607 overlap). Review found no shared production defect supported by these pattern counts alone. Broad assertion rewrites, test fixture weakening, and blanket subprocess changes would be unsafe; hence no speculative source change or scanner-specific workaround was made. B110/B112 remain for call-site remediation only when a swallowed error is shown to affect a security-relevant outcome.

### CodeQL — 395 findings, grouped by rule and causal family

All results are SARIF severity `WARNING` in Python; Actions SARIF has zero results. Query/language scope is Actions + Python with `+security-and-quality`; it does not cover Terraform or JavaScript.

| Rule ID | Count | Root-cause family |
|---|---:|---|
| `py/unused-import` | 193 | Unused imports; confirm no dynamic/plugin registration dependency before cleanup. |
| `py/unused-local-variable` | 43 | Unused locals; correctness/hygiene review. |
| `py/file-not-closed` | 39 | File resource lifecycle; all 39 occur in tests in this report. |
| `py/import-and-import-from` | 31 | Inconsistent duplicate import form. |
| `py/empty-except` | 25 | Empty handlers; 9 overlap Bandit B110. |
| `py/cyclic-import` | 16 | Module dependency cycles; review initialization side effects/contracts. |
| `py/unused-global-variable` | 13 | Unused globals. |
| `py/repeated-import` | 8 | Repeated imports. |
| `py/ineffectual-statement` | 7 | Statements with no observable effect. |
| `py/imprecise-assert` | 7 | Assertions not expressing a precise comparison. |
| `py/overly-permissive-file` | 4 | Permission fixtures; overlap Bandit B103 on 3 negative-test locations. |
| `py/call/wrong-arguments` | 2 | Test call arity/call-contract mismatch. |
| `py/multiple-definition` | 2 | Overwritten definitions. |
| `py/implicit-string-concatenation-in-list` | 2 | Possible missing list comma. |
| `py/procedure-return-value-used` | 1 | Procedure result treated as a value. |
| `py/unreachable-statement` | 1 | Unreachable code. |
| `py/unnecessary-lambda` | 1 | Lambda only wraps a callable. |

The CodeQL job itself **succeeded**. At the workflow-policy level, `security-gate` requires every scanner job to succeed, complete reports, and aggregate `finding_count == 0`; therefore CodeQL findings count toward a green gate, even though they did not make the CodeQL job fail. For run `46193763255`, the immediate failed required jobs were Bandit and Trivy; CodeQL/Gitleaks/pip-audit succeeded. The gate also failed its nonzero aggregate-finding test. Thus the 395 CodeQL alerts are gate-relevant policy inputs, but they were not the failing CodeQL job/root cause for this run. No alert dismissal, threshold change, or branch-protection claim is made.

### Trivy and Addition dispositions — historical inventory

At the historical 13-finding checkpoint, the inventory was six S3 `AWS-0132`, five SQS `AWS-0135`, one CloudTrail `AWS-0015`, and one WAF `AWS-0011`. The matrix above records configured controls, risks, options, and required owners for that inventory. Subsequent exact scans `46251636530`, `46255117989` and `46255500946` report eight Trivy rows: six S3, one CloudTrail and one CloudFront; the five SQS rows are absent following the source change. This is not dismissal, live-state proof or owner acceptance. The no-WAF CloudFront target is confirmed, but formal owner risk acceptance remains pending. CMK decisions remain subject to individual owner/security/cost evidence. At the historical checkpoint SQS source used `alias/aws/sqs`; current source enables SSE-SQS on the five queues. No AWS state was queried or changed.

Addition remains `BLOCKED`: the evidence producer runs tests before writing final evidence; Addition registration/eligibility for the full worker/order tests requires verified final evidence. A build proof that cannot authorize runtime cannot break this cycle. Under unchanged gate semantics, no first-run staged bootstrap meets unfiltered integration tests + post-check final evidence + no synthetic permit/bypass. Approval is needed either for a genuinely independent trusted runtime attestation boundary or an explicit isolated, ephemeral test-only permit architecture that cannot yield production eligibility or final evidence; until then keep the runtime gate unchanged and do not claim full integration acceptance.

### Bandit confidence and causal review — exact baseline `bb6b623`

The raw Bandit JSON contains 2,113 results: **HIGH confidence 2,035** (2 HIGH, 3 MEDIUM, 2,030 LOW severity) and **MEDIUM confidence 78** (6 MEDIUM, 72 LOW severity); LOW confidence 0. Severity is HIGH 2, MEDIUM 9, LOW 2,102. The one HIGH-severity rule group is `B103` (three calls in `tests/test_ris_admin_credentials.py`); the fixture deliberately creates permissive modes to prove the authorization-file guard rejects them. These are isolated adversarial tests, not production mode settings. Keep the negative tests intact; if portability is an issue, change only their fixture mechanism while preserving assertion of rejection.

Confidence grouped by exact Rule ID: **HIGH** — `B101` 1,927, `B103` 3, `B110` 13, `B112` 3, `B310` 2, `B311` 3, `B404` 24, `B603` 43, `B607` 17 (2,035); **MEDIUM** — `B105` 63, `B106` 6, `B107` 3, `B108` 6 (78); **LOW** — 0. The runtime/tooling HIGH- and MEDIUM-severity review found no additional demonstrated vulnerability solely from Bandit pattern matches. `B105`/`B106`/`B107` string findings are heuristic literals; the non-test `ris_` prefix, `None`, and output-name strings are not credentials. `B108` is six test-only fixed temporary paths. `B110`/`B112` require call-site review where errors affect privacy cleanup, connectivity, or installation correctness; silent failures in those security-relevant paths must fail closed or be surfaced. `B311` includes non-secret retry jitter and other low-severity random calls; no reported use was identified as a bearer secret. `B404`/`B603`/`B607` are 84 alerts across subprocess imports/calls/PATH lookup and are a smaller set of call-site review clusters, not 84 proven injection flaws; inspect untrusted arguments, `shell=False`, and executable/PATH trust at each call. B101's 1,927 alerts comprise 1,919 test assertions and 8 agent-installation package tests; assertions are test integrity, not defects to remove. Synthetic password-like test/demo values are not deployed credentials. These contextual findings remain visible to the scanners; no blanket suppression or test exclusion is used.

### Addition bootstrap dependency cycle — architecture blocker

At baseline `bb6b623`, `installer/agent_install.py::generate_privacy_evidence` builds the artifact and runs manifest-declared tests before writing `privacy-test-report.json` and final `privacy-evidence.json`. `agents/ecosystem/local_privacy.py::load_local_privacy_material` verifies those files and hashes; `privacy_contract.py::validate_capability_privacy` and `eligibility.py::check_eligibility` require valid `tests_passed` evidence; Addition registration and `AgentExecutor` use that same gate. The original worker/order integration tests register and execute Addition through this gate. Thus the tests need final evidence, while final evidence is issued only after the tests pass. The Mays cross-repository handoff tests additionally require job-scoped `MO_ORDERS_SRC`; omission would skip required integration coverage.

A build artifact/proof that does not authorize runtime cannot satisfy the test-time gate. Authorizing from build proof, injecting synthetic evidence, bypassing eligibility, filtering/skipping the integration tests, or issuing final evidence before all checks would violate the stated invariants. Therefore there is no safe first-run two-stage implementation under the unchanged gate semantics. Keep the status `BLOCKED` until the architecture owner approves a contract redesign that changes a legitimate boundary (for example, make integration tests validate the contract through an independently provisioned trusted runtime attestation, while build proof remains non-authorizing and final evidence remains post-check); do not implement a test-only exception or claim full acceptance meanwhile.

### Current exact-SHA resource evidence checkpoint — run `46251636530`

The current scan at SHA `112f723bde77a7f5cf0a913502bd8db3ee432f74` is complete but **FAIL**: 2,464 findings (Bandit 2,107; CodeQL 349; Trivy 8). Its Trivy set is six S3 `AWS-0132`, one CloudTrail `AWS-0015`, and one CloudFront `AWS-0011`. The five SQS `AWS-0135` rows present in earlier scans are absent after the five queue resources were configured for SSE-SQS. This records scanner output for the exact source only; it does not establish deployed settings, dismiss historical findings, or provide resource-owner acceptance.

The following is source/configuration evidence for the remaining resource risks, not live-state proof:

| Resource | Source evidence reviewed | DSGVO-specific proof still needed |
|---|---|---|
| S3 `data` | `terraform/main.tf:419–448`: project-scoped bucket, versioning enabled, explicit SSE-S3 (`AES256`), all four S3 public-access-block controls enabled. | Name the data classes/purposes and consumers; prove access scope and retention/deletion behavior; document owner decision on residual customer-key control. No explicit lifecycle is present in this resource block. |
| S3 `jobs` | `terraform/modules/analysis_runtime/main.tf:42–57,61–100`: dedicated analysis role reads document objects under `${documents_bucket_arn}/tenant/*`; temporary job objects are limited to `${jobs_bucket_arn}/jobs/*`; bucket is SSE-S3/private; lifecycle expiration defaults to one day (`variables.tf:19–22`). The module comments state the application rejects access after 2h default / 4h maximum. | Verify the application deadline and lifecycle apply to every object/version and error path; confirm payload minimization, tenant binding, opt-in/runtime use and owner acceptance. IaC lifecycle is a backstop, not proof of deletion execution. |
| S3 `trail` / CloudTrail | `terraform/modules/cloudtrail/main.tf:19–56,63–130,134–149`: dedicated SSE-S3 bucket; BucketOwnerEnforced, public-access block, service-scoped write policy constrained to account log prefix and trail ARN; multi-region management events, read/write selector, logging and log-file validation enabled. | Audit/security owner must inventory personal data in control-plane events, access/retention controls and deletion obligations; record residual CMK risk. No lifecycle rule or live delivery/integrity verification is established here. |
| S3 `documents` | `terraform/modules/documents/main.tf:7–8,10–52`: documented tenant/user/document key shape with no PII in keys; versioning, SSE-S3, public-access block; browser CORS uses configured origins and PUT/GET/HEAD. The module comment explicitly says no lifecycle; versions persist pending a separate deletion rule. | Verify actual presigned URL authorization, tenant/user checks, expiry, CORS origins, content minimization and version-aware erasure. The key-schema comment is not proof that callers enforce isolation. Document/data owner must resolve the missing version-retention/deletion rule. |
| S3 `health_state` | `terraform/modules/health_plane/main.tf:6–33,76–89`: private-access block, SSE-S3, versioning; publisher receives `HEALTH_ALLOWLIST=api,lambda,dynamodb`. `agents/health/publisher.py:60–94` publishes only allowlisted component type/status plus aggregate timestamps, and malformed allowlisted state now makes overall status `NOT_OK`. | Confirm component values contain no personal/secret data, writer/publisher IAM and version retention/deletion; health/public owner must review published fields. No live bucket/role state or owner sign-off is available. |
| S3 `public_presentation` / CloudFront | `terraform/modules/health_public/main.tf:14–29,31–57,59–84`: S3 public-access block, SSE-S3; only CloudFront `GetObject` constrained by distribution ARN; OAC SigV4; HTTPS redirect, GET/HEAD only, no query/cookie forwarding and zero TTL. Object is the static `health.html` (`:6–12`). | Content owner must verify the actual generated object stays non-sensitive and static; platform/security owners must attest cost monitoring and exposure controls. Formal no-WAF residual-risk acceptance remains pending; source review is not deployed configuration proof. |
| Five RIS SQS queues | `terraform/modules/sqs/main.tf:3–73`: all five queues use `sqs_managed_sse_enabled=true`; work/CV/ATS/match queues define DLQ redrive; DLQ retention is 14 days. Module outputs expose the queue endpoints/ARNs. Current exact scan reports no SQS Trivy row. | For each queue, identify producer/consumer, payload classes, retention, retry/redrive and tenant/user linkage; verify IAM, actual use (ATS queue previously documented unused), deployed SSE-SQS and DLQ access. Owners' evidence and risk acceptance remain open; no AWS query or apply occurred. |

No resource owner or security approver evidence was supplied in this continuation. Accordingly the table records verified source facts and explicitly outstanding proof; it does not infer legal basis, operational use, live state, retention completion, or risk acceptance. The subsequent exact-SHA scan `46255117989` for `4395e4d164143cf38ad6e8a8d74820076c012204` confirms the same eight Trivy rows; the total is 2,463 (Bandit 2,107; CodeQL 348; Trivy 8), all reports are complete, and the finding gate remains FAIL.

### Bandit B103 causal review — run `46255500946`

The exact current report contains three B103 rows in `tests/test_ris_admin_credentials.py`; the two HIGH rows specifically requested for causal review are:

| Finding | Test purpose and boundary | Result |
|---|---|---|
| HIGH `B103`, line 159, `os.chmod(path, 0o666)` | `test_world_writable_authorization_file_is_rejected` creates a temporary authorization mapping under the test's private `self.tmp` directory (mode `0700` at setup), makes only that file group/other-writable, and asserts `resolve_admin_authorization` raises `AdminAuthorizationError`. A `finally` restores mode `0600`. The production check at `tools/ris_admin/credentials.py:81–97` rejects `S_IWGRP|S_IWOTH` on non-Windows before parsing the trust-anchor policy. | Deliberate adversarial fixture, not a production permissive mode. Removing or neutralizing the mode would remove the rejection test. |
| HIGH `B103`, line 273, `os.chmod(loose, 0o777)` | `test_world_writable_directory_rejected` creates `loose` beneath the same private temp root, makes that child directory world-writable, and asserts `precheck_output_destination` rejects a would-be secret path. `finally` restores `0700`. Production code checks the actual parent with `lstat`, ownership and group/other-write bits at `credentials.py:167–184`, before credential issuance. | Deliberate adversarial fixture, confined by the private parent and restored in `finally`; retain the test. |

Related MEDIUM `B103` at line 286 uses mode `0770` to test group-writable directory rejection and the same cleanup pattern. These findings were not a new Bandit-count increase: runs `46255117989` and `46255500946` both report 2,107 Bandit rows; CodeQL decreased 348→347 after the health-contract unused-import cleanup, while Trivy stayed 8. On this Windows host the two HIGH tests are individually skipped because Windows `st_mode` cannot represent POSIX ACL bits. The whole focused file run was 36 passed/13 skipped; the targeted pair reported 2 platform skips. POSIX execution evidence is not inferred from these Windows results. No scanner suppression, relaxed mode check or test weakening is warranted; keep the alerts visible and require POSIX CI coverage for these exact cases.
