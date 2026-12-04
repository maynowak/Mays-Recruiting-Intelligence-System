# RIS G04 Security Closure — Exact-Run Evidence Review

**Status: BLOCKED — scanner gates remain failed; owner evidence is required.**
**Reviewed source:** `502ba42b7d6ce0e09f8886333fb94f1e719fb81a`.
**Exact Security QA run/artifact ID:** `47110572690`.
**Artifact set:** `C:\Users\DCI-Student\AppData\Local\Temp\opencode\ris-47110572690-artifacts`.
This is an evidence reconciliation, not a new scan, vulnerability clearance,
credential disposition, infrastructure approval, or deployment assessment.

## RIS admin authorization-path source remediation (2026-12-04)

Review of the existing RIS credential CLI found a trust-anchor path gap:
`resolve_admin_authorization` checked the authorization JSON file's owner/mode,
but not whether an ancestor directory could replace its directory entry. The
existing implementation now rejects symlink/non-directory ancestors and
group/other-writable ancestor directories, while allowing sticky shared
directories such as `/tmp`. Tests were added for writable and symlinked parents.
Focused local Windows run: `python -m pytest
tests/test_ris_admin_credentials.py -q` — **36 passed, 16 skipped**. The
POSIX-specific regression cases were skipped on Windows and remain unverified
until POSIX CI. No scan was run; scanner status and all historic raw findings
are unchanged. This remediation does not close any Gitleaks candidate or Trivy
finding and does not imply owner disposition, deployed-state proof, or live
authorization. Existing RIS credential management is reused; no Jobsearch
admin component, secret, credential operation, AWS change, or infrastructure
work was introduced.

## Scope and provenance

The requested base was verified as HEAD before work. This report was prepared
in isolated branch `security/g04-closure-20261203` created from that exact
source. Raw scan files were read in place and left unchanged. Consolidated
summary identifies complete reports and 2,605 rows: Bandit 2,235 (exit 1),
CodeQL 343 (report/job success), Trivy 8 HIGH, Gitleaks 19, and pip-audit 53
dependencies / 0 advisories (exit 0). Git index mode audit passed; npm is not
applicable. Complete artifacts include Bandit JSON, CodeQL Python/Actions
SARIF, Trivy JSON, Gitleaks SARIF, pip-audit/status JSON and consolidated
summary. CodeQL success means report generation succeeded, not zero findings.

## Causal reconciliation and disposition

### Gitleaks — 19 raw findings; no owner closure

Raw SARIF contains 19 `generic-api-key` results, each with a path and line;
matched values were not emitted or copied. Matching locations to the existing
owner worksheet confirms its original 17 entries are all still represented:

| Worksheet ID | Exact location in this run | Evidence / disposition |
|---:|---|---|
| 1 | `docs/reports/RIS-B3-MACHINE-CREDENTIAL-ENTRYPOINT-IMPLEMENTATION-08-EXECUTION_LOG.md:112` | Owner must establish whether credential material was ever valid and, if so, provide owner-controlled revocation/rotation evidence. Pending. |
| 2 | `docs/reports/RIS-P17-CREDENTIAL-LIFECYCLE-E2E-06.md:58` | Credential-lifecycle owner must validate fixture/provenance or expiry/revocation. Pending. |
| 3 | `docs/reports/RIS-R08-DEV2-PARTNER-COLLISION-23.md:89` | R08 privacy/credential owner must validate synthetic-vs-authentic status. Pending. |
| 4 | `docs/reports/evidence/RIS-MO-RC-01-2026/07-roundtrip-pipeline.txt:7819` | Orders evidence owner must confirm run and credential provenance. Pending. |
| 5 | `docs/reports/RIS-DEV2-LIVE-CANARY-PREFLIGHT-20A.md:174` | DEV2 operator must confirm canary identity/cleanup and credential status. Pending. |
| 6 | `docs/reports/evidence/20A/canary-contract.json:10` | Canary contract owner must establish marker is non-authentication material or provide credential action evidence. Pending. |
| 7 | `docs/reports/RIS-ATS-RESULT-TRANSPORT-GATE-01.md:38` | ATS transport/security owner must decide with source/run evidence. Pending. |
| 8 | `docs/reports/RIS-R08-DEV2-PARTNER-COLLISION-23.md:73` | R08 privacy/credential owner must decide. Pending. |
| 9 | `docs/reports/RIS-R08-DEV2-PARTNER-COLLISION-23.md:113` | R08 privacy/credential owner must decide. Pending. |
| 10 | `docs/reports/RIS-R08-DEV2-PARTNER-COLLISION-23.md:117` | R08 privacy/credential owner must decide. Pending. |
| 11 | `docs/reports/RIS-DEV2-TEST-IDENTITY-02-APPLY-READINESS-EXECUTION_LOG.md:9` | Test identity owner must confirm environment, non-auth status or revocation. Pending. |
| 12 | `docs/reports/RIS-JOBSEARCH-API-KEY-CONSOLIDATION.md:12` | Jobsearch API credential owner must decide. Pending. |
| 13 | `docs/reports/RIS-JOBSEARCH-APIPROFILE-CREATE-02.md:194` | Jobsearch profile owner must decide. Pending. |
| 14 | `docs/reports/RIS-JOBSEARCH-APIPROFILE-CREATE-02.md:211` | Jobsearch profile owner must decide. Pending. |
| 15 | `docs/reports/RIS-JOBSEARCH-APIPROFILE-CREATE-02.md:224` | Jobsearch profile owner must decide. Pending. |
| 16 | `docs/reports/RIS-P22-USER-AGENT-CAPABILITY-AND-PRODUCT-ADMIN-01-EXECUTION_LOG.md:72` | Product-admin/security owner must establish source and credential status. Pending. |
| 17 | `docs/reports/RIS-MAYS-ORDERS-INTEGRATION-STATUS.md:23` | SARIF resolves to this historical line in this exact run; evidence/provenance owner must map the source revision and decide. Pending. |
| 18 | `docs/reports/MAYS-XREPO-DSGVO-CANDIDATE-ACCEPTANCE-11-RIS-EXECUTION_LOG.md:8` | Ordinary execution-summary prose, corroborated by the earlier SARIF review and existing worksheet. Documentation false-positive; raw finding retained. |
| 19 | `tests/test_public_erasure_lifecycle.py:182` | The fixed local `idempotencyKey` marker in the fake-backed resume test, corroborated by the existing worksheet and test context. Synthetic, non-auth fixture; raw finding retained. |

IDs 1–17 above preserve the worksheet's stable numbering, not the current
SARIF array order. In this raw file the findings are ordered by path; therefore
its array entries 1–19 are not the worksheet IDs. No candidate string was
tested as a credential, deemed harmless, rotated, or suppressed by this review.
The stale-source mapping for worksheet ID 17 remains an owner/evidence-provenance
blocker. See `docs/reports/RIS-GITLEAKS-CREDENTIAL-OWNER-DECISIONS-17.md`.

### Bandit — 2,235 rows

The two HIGH `B103` results are the known adversarial mode tests at
`tests/test_ris_admin_credentials.py:159` (world-writable file rejection) and
`:273` (world-writable directory rejection). Existing causal review confirms
private temporary-root fixtures, negative assertions, and mode restoration;
the matching CodeQL overly-permissive-file rows are overlapping reports, not
additional production mode settings. Retain tests and raw findings; POSIX CI
coverage remains required. Other Bandit findings include test `B101` assertions,
heuristic string/mode/temp-path detections and source-call patterns for
subprocesses, exception handling, URL opens and randomness. Those groups are
not blanket-cleared: the exact per-row root causes remain in consolidated
`summary.md` and `bandit.json`; no broad transformation or test weakening is
justified by alert volume. Bandit remains nonzero.

### CodeQL — 343 rows

All 343 Python/Actions SARIF rows are retained. The Python findings are warning
level quality/security queries; grouping in the raw SARIF and consolidated
summary shows hygiene/correctness clusters (unused imports/locals/globals,
import cycles or duplicate import forms, resource closure, exception handling,
imprecise assertions, repeated imports, ineffectual/unreachable statements,
possible wrong-argument calls, and related code-quality rules). The Actions
SARIF is included in the complete artifact. Scanner success is not a clean
result. Existing policy requires zero aggregate findings; no finding is
excluded. No behavior-safe fix can be asserted for all these rows solely from
rule names; cleanup would need per-location tests/review and a new exact-head
scan.

### Trivy — 8 HIGH rows; architecture/owner blocker

The exact rows are six `AWS-0132` S3 customer-managed-key checks:
root `main.tf:445`, Analysis `modules/analysis_runtime/main.tf:76`, CloudTrail
bucket `modules/cloudtrail/main.tf:48`, Documents `modules/documents/main.tf:41`,
Health State `modules/health_plane/main.tf:19`, and public presentation
`modules/health_public/main.tf:22`; one `AWS-0015` CloudTrail key check at
`modules/cloudtrail/main.tf:134`; and one `AWS-0011` no-WAF check at
`modules/health_public/main.tf:59`.

These are source/IaC findings, not evidence of deployed AWS state. Binding
security/owner direction is no CMKs, no WAF, and no new paid AWS resources;
incremental resource cost target is $0/month. Existing SSE-S3, SSE-SQS,
CloudTrail delivery/integrity, and static-health OAC/HTTPS controls remain the
architecture basis described in
`docs/security/RIS-GH-SECURITY-FINDINGS-TRIAGE-01.md` and
`docs/AI_AUDITLOG.md`. The binding no-CMK/no-WAF owner decision is recorded in
`docs/reports/MAYS-XREPO-DSGVO-CANDIDATE-ACCEPTANCE-11-OWNER-APPROVALS.md`;
its required data-class/routine/key-custody/read-path and health-content
attestations remain open. This is not proof of live configuration. Keep all
eight HIGH findings open; do not add exceptions, change infrastructure, or
claim encryption of application-layer PII without that evidence.

### Dependency audit

`pip-audit` reports 53 dependencies and zero advisories for this run. This
closes only dependency advisory coverage for the scanned input; it does not
offset other scanner findings or change the aggregate gate result.

## Decision and next actions

No source-level security defect was newly proven by this reconciliation that
can be safely corrected without broad behavior review. The established B103
findings are deliberately retained tests. The remaining closure blockers are
owner decisions and security-policy evidence, not permission to modify scanner
policy: (1) named owner disposition for each of Gitleaks 1–17 without placing
values in reports; (2) mapping/provenance decision for #17; (3) retain raw
findings 18–19 with prior context, then verify future revisions with required
Gitleaks; (4) fulfill the still-open data-class/routine/read-path and
health-content evidence under the already recorded no-CMK/no-WAF owner
decision; and (5) POSIX execution of the B103 rejection tests. After
evidence/dispositions, run the required workflow on the reviewed
exact source. Until then the aggregate security gate is FAIL and DSGVO/provider
acceptance remains BLOCKED.

No credential rotation, AWS read/mutation, CMK/WAF change, Terraform plan/apply,
provider pin change, deployment, erasure activation, Main merge, scanner
suppression, or gate softening was performed. Raw artifacts were not copied
into the repository or modified.
