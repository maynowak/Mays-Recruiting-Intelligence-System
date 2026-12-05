# RIS-ORCHESTRA-SECURITY-GATE-FINAL-01 review

**Status: REVIEW COMPLETE / GATE NOT ACTIVATED.** This review uses the existing
Security Findings Baseline V1 and its complete exact-source scan; it does not
claim a scan of the current branch head.

## Evidence and accounting

### Gitleaks producer/issuer/fixture evidence and required owner decisions

Reused the complete Gitleaks evidence from exact source
`0e8d2262bb1e637da1ab9617b41796c3dffb299e` (run `47414424714`); no scan or
fixture re-analysis was performed. The retained count is 20
`generic-api-key` alerts. The existing per-case sheet and audit history identify
the original 17 producer/issuer boundaries and two later contextual cases, but
do not provide a safe exact-match mapping from those cases to this scan's 20
alerts. A worksheet/documentation location noted in the existing audit is not
issuer or fixture evidence. Therefore no prior case disposition is transferred
to these 20: all remain individually **OPEN / HIGH**, with no risk acceptance.
No matched values or derived fingerprints are recorded.

Required approvals/evidence, grouped only where the existing producer evidence
supports the same owner boundary:

- RIS machine-credential, P17 lifecycle, R08 partner-collision, DEV2 canary /
  test-identity, ATS result-transport, and P22 product-admin owners: for each
  mapped alert, identify the producer/issuer or exact fixture and provide
  issuer status or direct fixture rejection evidence. If confirmed usable,
  that credential's authorized owner must approve and perform rotation or
  revocation, then provide a secret-free completion reference.
- Mays-Orders evidence owner: map the round-trip alert to its producer/issuer
  or fixture and obtain the corresponding issuer/rejection evidence; any
  credential action belongs to that issuer's owner.
- Jobsearch API credential/APIProfile owner: independently map the alerts to
  the Jobsearch issuer/profile (separate ownership boundary), verify current
  issuer status, and owner-authorize rotation/revocation if usable.
- Security evidence-provenance owner: resolve the stale integration-status /
  worksheet-location mapping to the exact scanned source before assigning an
  issuer; no credential disposition can precede that mapping.

These are requests for evidence and, conditionally, owner-approved credential
actions—not approvals already granted. Until exact alert-to-producer mapping
and required owner decisions exist, no genuinely necessary safe product/code
change is established. Do not test candidate material or contact issuers using
it. Existing approved fixture classifications (2,120) are untouched and were
not re-analyzed.

- Baseline source: `0e8d2262bb1e637da1ab9617b41796c3dffb299e`; workflow run
  [47414424714](https://github.com/maynowak/Mays-Recruiting-Intelligence-System/actions/runs/47414424714).
  Run metadata confirms the exact SHA and `completed / failure`.
- All five referenced artifacts were available and unexpired during review:
  consolidated report `15881999823`, CodeQL `15882692755`, Gitleaks SARIF
  `15883279249`, Python/Bandit/pip-audit `15883685944`, and Trivy
  `15883434032`. Full raw artifacts were retained for analysis outside the
  repository; no matched Gitleaks values were printed or committed. Workflow
  artifact retention is 30 days, so long-term access-controlled retention is an
  owner decision. Do not copy raw Gitleaks data into Git.
- Complete report: **2,684 rows**; CodeQL, Bandit, Gitleaks, Trivy, pip-audit,
  and Git-index mode evidence were present. Scanner results: Bandit 2,311,
  CodeQL 345, Gitleaks 20, Trivy 8. The required strict gate correctly failed:
  Bandit, Gitleaks, and Trivy reported findings. pip-audit reported zero
  advisories; this is not a clean security gate.
- Existing baseline decisions: **2,112 `EXPECTED_TEST_BEHAVIOR`, 572 `OPEN`**.
  Eight additional open Bandit B101 rows are in
  `agent-installations/addition-agent/tests/test_addition_privacy_contract.py`;
  inspection confirms they are ordinary pytest assertions about the privacy
  declaration/result shape. The focused file passes **2/2**. These eight rows
  are now individually evidence-linked as test behavior, not removed from scan
  results. Revised disposition totals: **2,120 `EXPECTED_TEST_BEHAVIOR`, 564
  `OPEN`**. The baseline still contains all 2,684 findings.
- Re-running the current normalizer/comparator over the original raw artifacts
  reproduced **2,684 findings**, complete coverage, and zero new/changed/
  severity-worsened/expired/reopened/missing IDs against the baseline. Its
  remaining `open_or_unreviewed` count is **564**. The archived consolidated
  JSON labeled Gitleaks SARIF severity `WARNING`; current normalization and the
  baseline conservatively treat all 20 Gitleaks detections as **HIGH**. The raw
  scanner artifacts are unchanged.
- Location accounting: 2,651 unique file/line locations; multiple scanner
  rows at a location are not independent vulnerabilities. The 18 Bandit
  B603/B607 same-location pairs are retained as separate raw alerts but triaged
  as one underlying subprocess call site each.

## Review of the remaining 572 baseline findings

The following is a causal/risk classification, not a bulk dismissal. Unless
explicitly noted, items remain `OPEN`, visible, and in the full scanner report.

| Source / rule family | Rows | Causal assessment and disposition |
|---|---:|---|
| Bandit B101 | 8 | Test assertions in the Addition privacy-contract pytest file. Evidence-linked `EXPECTED_TEST_BEHAVIOR`; assertions and raw findings retained. |
| Bandit B105/B106/B107 | 76 | Password-like literal heuristics. The prior source/context review found no demonstrated credential in reviewed non-test strings, but the per-row inventory is still `OPEN`; no values are reproduced here. Verify any newly changed or non-synthetic context before disposition. |
| Bandit B110/B112 | 16 | Empty exception/continue handlers. Context dependent, especially around cleanup and external operations. The reviewed privacy-profile conflict handler re-raises the conflict after best-effort checkpoint repair; S3 unknown-result handling raises a fail-closed error after a best-effort retry record. These paths do not establish silent success, but all rows remain open pending reviewer disposition. |
| Bandit B311 | 3 | Non-cryptographic randomness heuristics. No bearer-secret use was evidenced in the reviewed triage; remain open until each use is confirmed non-security-sensitive. |
| Bandit B404/B603/B607 | 101 | Subprocess imports, calls, and executable lookup; 18 B603/B607 pairs overlap. Pattern matches do not prove injection. Review each distinct caller for untrusted arguments, shell use, executable resolution, and PATH control; no bulk exemption. |
| CodeQL Actions cache-poisoning / untrusted-checkout | 9 | Seven cache-poisoning and two untrusted-checkout alerts across two exact-source QA workflows. The scanned workflows use read-only repository permissions, disable checkout credential persistence, and do not contain `actions/cache`; the QA jobs intentionally execute the requested exact source on ephemeral runners. No demonstrated persistent-cache poisoning or secret/write-token exposure was found. Still `OPEN`: workflow owners must confirm dispatch authorization, exact-SHA trust boundary, artifact provenance, and runner isolation before any disposition. |
| CodeQL Python empty-except | 25 | Error-handling/correctness findings, including the two fail-closed erasure paths above; test and tooling handlers also occur. No demonstrated security bypass from the review; all remain open. |
| CodeQL Python call/wrong-arguments | 2 | Test-helper call-contract findings only; inspect/fix test expectations if confirmed. Open. |
| CodeQL Python import/dependency hygiene | 232 | Cycles 16, mixed import forms 32, repeated imports 9, unused imports 162, unused globals 13. Primarily maintainability/initialization risk; no mass cleanup because plugin/dynamic import use must be checked. Open. |
| CodeQL Python correctness/flow | 23 | Ineffectual statements 7, imprecise assertions 6, multiple definitions 2, procedure return use 1, unexpected raise in special method 1, uninitialized local 1, unnecessary lambda 2, unreachable statement 1, implicit list concatenation 2. Review exact call/data flow before changes. In particular `required_profile` is read only after `argparse.ArgumentParser.error()` on the exceptional branch; this appears unreachable, but remains open pending independent review/test evidence. |
| CodeQL Python resource/local hygiene | 49 | Unused locals 46 and test file-not-closed 3. Correctness/resource hygiene, not automatically exploitable. Open. |
| Gitleaks generic-api-key | 20 | All remain individually `OPEN` and treated as HIGH. No issuer/owner proof or direct fixture rejection is established here. No values, hashes of values, suppressions, or allowlists added. |
| Trivy Terraform HIGH | 8 | Six S3 and one CloudTrail customer-managed-key findings; one public static-health CloudFront/WAF finding. Existing source confirms server-side AES256 (SSE-S3) on each identified bucket, private access protections on private buckets, and OAC/HTTPS/static-only access for the health projection. This is evidence of at-rest encryption and exposure boundaries, not proof that payloads/PII are application-encrypted or that each data class is legally approved. SSE-S3/SSE-SQS remain; no CMK or additional WAF is proposed. All eight remain HIGH/OPEN pending the owner decisions below. No Terraform/AWS change or added resource. |
| **Total open after eight evidence-backed test classifications** | **564** | **20 Gitleaks + 8 Trivy + 536 Bandit/CodeQL rows.** All remain visible and are not represented as risk-accepted. |

The 2,112 pre-existing test-fixture decisions are preserved. No other finding
was changed to `FALSE_POSITIVE`, `FIXED`, `BACKLOG`, or `ACCEPTED_RISK`; no
scanner finding was deleted, suppressed, or excluded.

### Trivy HIGH owner decision packet (8 findings; proposed, not accepted)

Reused the exact-source Trivy artifact and normalized rows above; no scan was
rerun and no scanner row was removed. Source review at the scanned revision
confirms explicit `AES256` SSE-S3 configuration on the six named buckets and
the CloudTrail log-encryption setting is managed by AWS using its default
encryption absent a customer key. These are storage encryption controls, not
application-side encryption. The existing queue contract retains SQS-managed
encryption (SSE-SQS); no CMK/KMS key introduction is within this decision
packet. Source review is not an account-state verification.

| Finding ID | Resource / current source evidence | Actual data class and boundary | Required accountable-owner decision |
|---|---|---|---|
| `5261350d58dbfdcca375-1` | Root `aws_s3_bucket.data`; versioned, explicit SSE-S3, public-access-blocked; passed to the Lambda execution-role policy as `s3_bucket_arn` | Implementation declares only role-level Put/Get/Delete object permissions (`terraform/modules/iam/main.tf:32-43`); targeted search found no runtime caller for this root bucket. Documents, Analysis Jobs, and Health use their distinct named buckets. The root bucket's actual application purpose, object classes, and runtime use are therefore not evidenced; no content or deployed-state assertion. | Data/bucket owner must identify the intended purpose and permitted data classes, identify actual consumers, and attest retention/deletion and deployed access/encryption before those facts can be asserted. |
| `389e58fb46a71bb0b786-1` | `modules/analysis_runtime` jobs bucket; explicit SSE-S3, public-access-blocked, lifecycle expiry | Temporary analysis/job artifacts; code comments describe backup-only and bounded app access, but do not establish all deployed payload contents or PII absence. | Analysis-runtime/data owner attests actual payload classes, lifecycle/retention and access controls; confirms SSE-S3 sufficiency or returns an explicit architecture decision. |
| `b962d4ae37e422c8752b-1` | CloudTrail trail `kms_key_id` not configured | AWS management-event audit records, which may contain account/resource/identity metadata; do not assume they contain no personal data. | Security/audit-log owner classifies fields, access and retention and decides whether AWS-managed encryption is acceptable. Any change to CMK architecture/cost requires separate approval. |
| `59d69d893c1a94a9d0b0-1` | CloudTrail S3 log bucket; explicit SSE-S3, private-access block, CloudTrail integrity validation | Same AWS management-event audit log class; CloudTrail service writes to a dedicated bucket. | Same security/audit-log owner confirms deployed bucket policy/encryption, retention, and residual-risk decision for SSE-S3. |
| `ff9071c7dee0faff80a2-1` | Documents bucket; explicit SSE-S3, versioning, private-access block; keys are tenant/user/document IDs with no PII in keys | User-uploaded documents: treat contents as potentially personal/sensitive; key schema does not establish content classification or application-layer encryption. | Documents/privacy owner attests supported content classes, retention/deletion controls, and whether SSE-S3 plus existing IAM/presigned-URL controls is adequate; no app-encryption claim is made. |
| `964a91a0a18f47d4fe1a-1` | Private health-state bucket; explicit SSE-S3 and public-access block | Health events/state are described by implementation as minimal operational metadata, with PII/payload exclusions enforced in code; actual deployed object set still requires owner verification. | Health-plane owner confirms schema/data class, no prohibited payload, retention/access boundary and deployed SSE-S3; provide evidence for any contrary content. |
| `7bf32f50ef7064d6f059-1` | Public-health presentation bucket; explicit SSE-S3, bucket public-access-blocked; CloudFront OAC is the intended read path | Static `health.html` projection plus publisher-written `public-status.json`; intended coarse component health only, no user payload/PII. Public delivery is through CloudFront OAC; not a private data store. | Health-plane/product owner confirms projection is static/coarse and contains no PII/secrets, verifies OAC-only origin access, and decides whether the no-CMK control profile is acceptable. |
| `2e62d7a8c2889a71dc29-1` | Public-health CloudFront distribution has no WAF association; GET/HEAD only, HTTPS redirect, no query strings/cookies, zero cache TTL, S3 OAC origin | Public static coarse health projection, not an authenticated user/API or PII-bearing surface per source design. No evidence warrants adding WAF or a paid resource for this projection. | Health-plane/security owner confirms content is non-PII static status and accepts the documented public exposure boundary, or identifies concrete sensitive content/abuse requirements for separate scope. |

These are grouped owner decisions, not accepted risks: finding IDs remain
`OPEN`/HIGH and visible, baseline dispositions remain unchanged, and the
proposed comparison policy remains inactive. Required evidence is an owner
attestation tied to the exact resource/configuration and data class, including
retention/access and an explicit residual-risk choice where applicable. If an
owner does not approve the current profile, pause for a separately authorized
technical/cost/architecture decision; do not infer consent to CMKs, WAF, or
  paid resources. No finding is marked fixed, false positive, or accepted risk.

### Existing-run delta — 47506908855 (exact scanned source `5567c718`)

Reused the retained consolidated report and scanner artifacts; no scanner was
rerun. The report contains 2,688 rows. Against the then-active baseline the
comparator reported 24 new rows: all are LOW Bandit B101 assertion detections
in `tests/test_security_qa_report.py`, not production code. Exact test-only
locations and test semantics were inspected; these assertions implement the
security gate's regression tests. They are non-security test-maintenance
hygiene, not a vulnerability or evidence that the gate is bypassable. The 24
rows were individually retained in baseline V1 as `BACKLOG` with the exact
source/test evidence; none was suppressed or deleted. Baseline version remains
`1.0.0` and the separate F01 approved-ID envelope still binds exactly 2,120
fixture classifications.

The stored artifacts also show 20 baseline IDs no longer present in this run;
this is not evidence that the previously observed Gitleaks material was
revoked, rotated, or otherwise resolved. The 20 alerts remain OPEN in the
existing owner-evidence packet until issuer/fixture evidence and owner action
are supplied. The retained current-run scanner coverage records Gitleaks
`CLEAN_NO_SARIF_EMITTED`; it does not retroactively close those unresolved
credential cases. After the targeted BACKLOG classification, recomparing the
same stored findings yields 0 new, 0 changed, 20 no-longer-present, and 544
open/unreviewed findings. The enforced gate remains **FAIL** solely on
`unresolved_high_or_critical_findings`; the eight Trivy HIGHs remain open. No
Security PASS or risk acceptance is claimed.

## Gate proposal completeness and technical corrections

The proposal has the right blocking dimensions: missing/incomplete evidence,
new identities, severity increases, expired decisions, changed fingerprints,
and material changes requiring re-review. Stable IDs omit source lines and use
CodeQL fingerprints where available; Gitleaks IDs intentionally avoid matched
values. Full original findings and scanner artifacts remain separately
available.

Two comparator gaps were corrected without changing the active workflow:

1. Duplicate IDs in a current report were silently overwritten in the
   comparison map. Comparison now fails closed on missing/duplicate current
   IDs.
2. `BACKLOG` was visible but did not block an unresolved HIGH/CRITICAL item;
   unknown-severity backlog could also slip through. Such entries now remain
   blockers. Regression tests cover both cases.

The current comparison remains explicitly
`COMPARISON_ONLY_NOT_GATE_ENFORCED`. The existing strict zero-finding workflow
gate is unchanged. Before activation, the policy/baseline still require:

- a fresh complete exact-HEAD scan after any source/workflow correction, with
  all artifacts bound to that run/SHA;
- a named reviewer identity for each `EXPECTED_TEST_BEHAVIOR` or
  `FALSE_POSITIVE` decision (baseline V1 currently records evidence references
  but has no per-entry reviewer identity);
- accountable owner/security decisions for the 20 Gitleaks and eight Trivy
  HIGH findings; the current 564 open rows mean the proposed policy would
  intentionally **block**;
- explicit repository/security-owner approval of policy semantics, branch
  protection required-check configuration, and the exact implementation SHA;
- an access-controlled raw-artifact retention decision, because raw Gitleaks
  artifacts may contain sensitive match data and workflow artifacts currently
  expire after 30 days.

## Activation approval request — prepared, not executed

Request the repository owner and security owner to review and explicitly
approve the policy, baseline revision, handling of the eight newly classified
test assertions, named-reviewer evidence process, owner dispositions, artifact
retention, and exact required branch-protection check. Then run the complete
scanner suite against the proposed implementation HEAD and verify the reports
are complete and source-bound. **Do not activate while unresolved HIGH or
CRITICAL findings remain under this policy.** No workflow/branch-protection
change, credential operation, AWS mutation, pin activation, deployment, or Main
merge was performed in this review.
