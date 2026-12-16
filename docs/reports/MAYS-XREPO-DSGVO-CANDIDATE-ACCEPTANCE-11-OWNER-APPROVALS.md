# Candidate Acceptance 11 — Consolidated Owner Decisions

**Status: DECISIONS REQUIRED — controlled candidate upgrade review approved;
candidate not accepted; no new paid AWS resources authorized.**
Prepared from existing reports and Security QA run `47086422459` (RIS source
`a320006528cdc533b2ff4b30b169746f327dbad2`; exact Orders candidate
`0709a7e99c07dc3e69f5e1138fb97cfdc4f997b9`). No matched secret values are
included. The Gitleaks IDs below are the row IDs in the existing
[`RIS-GITLEAKS-CREDENTIAL-OWNER-DECISIONS-17.md`](RIS-GITLEAKS-CREDENTIAL-OWNER-DECISIONS-17.md).

## OWNER CORRECTION — binding, supersedes the earlier KMS/WAF proposal

Per `RIS-DSGVO-OWNER-SECURITY-DECISION — CORRECTION` (2026-12-03), the prior
proposal for four CMKs per environment, its cost estimates, and the optional WAF
implementation/cost alternative are **withdrawn**. The binding decision is:

- **No additional AWS WAF.** Keep the existing static, isolated public health
  presentation and its current OAC/CloudFront/S3 protections.
- **No additional customer-managed KMS keys.** Keep existing SSE-S3 (AES-256)
  and the ecosystem's existing data-protection routines; no KMS resources,
  policies or object migration are authorized.
- **No additional paid AWS resources.** Incremental AWS resource cost from this
  decision is **$0/month**. Existing CloudFront/S3 service usage charges remain
  as-is; this is not a forecast that all existing service costs are zero.

This is an owner risk decision—not a scanner clearance. Preserve all eight
current Trivy Terraform findings (six `AWS-0132`, one `AWS-0015`, one
`AWS-0011`) as **reported / not remediated**. No suppression, severity change,
threshold change, or PASS is claimed. The exact existing compensating controls,
decision basis and only outstanding evidence gaps are in §3–4 below. The earlier
cost/key/WAF-option text in this report is retained as historical draft context
only and is not an active recommendation or authorization.

## 3. Current Trivy mapping — no CMKs, no added cost

Source and prior security evidence are mapped to all eight rows below. The
controls are configured/source evidence, **not verification of deployed AWS
state**. The owner's decision accepts the residual customer-managed-key findings
while retaining existing SSE-S3 and ecosystem protections. All eight HIGH
findings remain open in the scanner and the mandatory finding gate remains FAIL.

| Finding | Existing controls that compensate in scope | Current decision and remaining class-specific evidence gap |
|---|---|---|
| `AWS-0132` private Documents bucket | SSE-S3; versioning; all four public-access blocks; tenant/user/document object-key convention; short-lived presigned access and origin-limited CORS; existing ecosystem protection routines per owner. | No CMK. Prior evidence does not tie the cited application-level routine to document bytes, key custody and ordinary decrypt/read path; document version-aware retention/deletion is also unresolved. |
| `AWS-0132` Root Data bucket | SSE-S3; versioning; all four public-access blocks; existing ecosystem access/privacy controls. | No CMK. Data categories, consumers, retention/deletion and mapping of the existing protection routine to any personal payload are not evidenced by the bucket declaration. |
| `AWS-0132` Analysis Jobs bucket | SSE-S3; private access block; dedicated role and scoped prefixes; one-day lifecycle default; application denies access after 2h by default / 4h maximum; Analysis remains separately gated. | No CMK. Establish whether CV/PII is copied into jobs, map the existing encryption routine if it is, and verify version cleanup on normal/error/retry paths before any real-data activation. |
| `AWS-0132` CloudTrail destination S3 bucket | SSE-S3; BucketOwnerEnforced; public-access blocks; CloudTrail-only delivery, account log prefix and trail-ARN restrictions. | No CMK. Audit owner must establish whether retained management events include personal identifiers and their retention/deletion basis; live delivery/integrity is not verified. |
| `AWS-0132` Health State bucket | SSE-S3; public-access blocks; versioning; private health-publisher path and `api,lambda,dynamodb` allowlist. Contract data is component ID/type, status, timestamps and source (operational metadata). | No CMK. Confirm existing component ID/source values do not encode personal or tenant-linked data and document version retention; do not broaden the schema to sensitive data. |
| `AWS-0132` Health Public bucket | SSE-S3; public-access blocks; OAC SigV4; distribution-ARN-scoped `s3:GetObject`; static page; publisher emits only allowlisted component type/status and aggregate timestamps, not private IDs/source. | No CMK. Owner accepts the bounded aggregate-public-data risk. Content owner must keep generated/public data within this projection; this is not deployed-content proof. |
| `AWS-0015` CloudTrail trail encryption | Trail writes to the SSE-S3 audit bucket; multi-region/global management-event logging; log-file validation; restricted CloudTrail delivery policy. | No CMK. The finding is the missing customer-managed-key configuration, not absence of encryption. Same audit-event retention/deletion and live-integrity evidence gap as the destination bucket; finding remains visible. |
| `AWS-0011` Health Public CloudFront WAF | Static-only health distribution; HTTPS redirect; GET/HEAD only; no query/cookie forwarding; zero TTL; private SSE-S3 origin, OAC and distribution-scoped bucket policy. | **No WAF.** Owner accepts bounded public-health request-volume/cost and disclosure risk. Reassess before expanding routes, methods, audience or fields; finding remains visible. |

**Only data-class follow-up gaps:** (1) Documents—prove existing app-level
encryption applies to object bytes/key custody/read path and resolve version
retention; (2) Root Data—inventory payload classes/consumers/retention and map
existing routine; (3) Analysis Jobs—prove whether PII is copied, protection
coverage and failure/version cleanup; (4) CloudTrail—classify retained identity
fields and establish retention/deletion. Health-State component/source values
and actual public output remain owner/content verification items. No new security
architecture or paid-resource work is requested.

The scanner findings do not establish deployed state, and owner acceptance does
not make them PASS. Total new AWS resources and incremental monthly AWS cost:
**zero**. Existing SSE-S3/S3/CloudTrail/CloudFront charges are unchanged.

### Encryption evidence by layer (no application-encryption claim inferred)

| Layer | Existing evidence | Boundary / result |
|---|---|---|
| Transport | `lambda/documents.py:47–53` constructs the regional S3 client with an HTTPS endpoint; `:95–99` and `:128–132` generate the presigned PUT/part URLs. Historical `GATE-14-SECURE-CV-STORAGE-01.md` §Storage records the synthetic live PUT/GET round trip over API Gateway + S3 HTTPS. `G0-2-AWS-TERRAFORM-FOUNDATION.md` §Security Measures records TLS 1.2+ as the system target. Health Public distribution config enforces HTTPS redirect (`terraform/modules/health_public/main.tf`). | Source and historical test evidence for transport, not current live-state proof for every route/client. The generated presigned URL's HTTPS endpoint is the relevant document-byte path. |
| Storage | Explicit S3 SSE-S3 `AES256` is configured for Root Data (`terraform/main.tf`), Documents (`terraform/modules/documents/main.tf`), Analysis Jobs (`terraform/modules/analysis_runtime/main.tf`), CloudTrail (`terraform/modules/cloudtrail/main.tf`), Health State and Health Public. `agents/analysis/job_store.py` also specifies `ServerSideEncryption="AES256"` on writes. `GATE-14` documents a historical two-tenant synthetic document round trip and SSE-S3 object/bucket. | At-rest server-side encryption is evidenced. It is not application-level encryption, customer-managed key control, or proof of current deployed configuration. Retention/version controls are separate. |
| Application-side | Searched current tracked runtime, agent, installer and dependency declarations for encryption/decryption implementations (AES-GCM/Fernet/cipher APIs); none was found for CV/document, Root Data, Analysis payload, Health or CloudTrail data. `agents/ecosystem/credentials.py` generates opaque credentials and stores a digest; that is one-way credential verification, not encryption of personal data. | The owner's assertion that ecosystem routines protect personal data is not substantiated by existing source/protocol evidence for these stored payload classes. Do not claim app-side PII encryption. No cryptographic implementation is authorized. |

`RIS_PRIVACY_DATA_INVENTORY_V1.md` §table/retention identifies CV objects and
versions, WorkItems, profiles, credentials and CloudTrail identity fields; it
also marks legal retention and some coverage open. It does not identify an
application encryption routine. Existing `GATE-14` proves historical HTTPS,
private S3, SSE-S3 and tenant isolation for synthetic document bytes, not
application-layer ciphertext. Therefore the concrete blocker is owner evidence
or correction of the security rationale—not a code or resource change: the
security/data owner must cite the exact existing repository/module+revision,
algorithm, key custody/rotation owner, and write/read/decrypt path for each
personal-data class claimed to use application encryption; otherwise explicitly
confirm the no-CMK risk decision relies on TLS + SSE-S3 + authorization only
and identify whether that protection is acceptable for CVs, Root Data and
Analysis payloads. Audit owner separately confirms CloudTrail identity fields
and retention; Health content owner confirms component/source schema is
non-personal. No secret/key values should be supplied in the report.

## 1. Active-pin owner-scope baseline vs. alpha.2

**Decision owners:** RIS release/upgrade owner and Mays-Orders provider owner.

**Evidence:** The active integrated pin `db4f9e79980443de1cd3d5b688a33c0cf0eb771f`
fails `TestMaysPrivacyOwnerContract::test_ris_fixture_is_discoverable_and_scoped_by_pinned_mays_service`
(134 pass / 1 fail): `inspect_subject` counts same-subject records across two
consumer IDs, rather than only the authenticated consumer. Exact alpha.2
candidate contract passes (135 pass / 0 fail / 4 subtests); its XRepo E2E is
39/39. The provider change request already documents the defect and required
provider regression. No source or pin has been changed here.

**Existing contract interpretation:** `RIS-MAYS-ORDERS-PROVIDER-OWNER-CHANGE-REQUEST-01.md`
§Acceptance says current integrated-pin results do **not** substitute for
candidate verification. The old-pin result must remain recorded as FAIL; it
must not be relabeled PASS. Candidate verification is separate and must still
pass the complete exact-source `UPGRADE_GATE`.

**Owner decision (RIS-DSGVO-OWNER-DECISIONS-11): APPROVED for controlled
alpha.2 candidate upgrade review only.** This approval does not approve provider
acceptance, pin movement or deployment.

**Remaining acceptance gate (not an override):**

- [x] **Approve candidate upgrade review:** recognize the active-pin failure
  as the known defect that alpha.2 corrects; allow candidate acceptance to be
  decided on the exact candidate contract/original tests/module evidence and a
  passing exact-source `UPGRADE_GATE`. Keep the active pin unchanged until a
  separately approved pin-change task. The integrated baseline remains visibly
  FAIL; this is not a gate override or a claim that the old pin is healthy.
- [ ] **Do not approve:** require the provider owner to supply a new reviewed
  source correction/evidence or keep acceptance blocked. Do not change the pin.

**Risk / impact:** Leaving the old pin active retains cross-consumer privacy
exposure in inspect (and the existing provider request identifies corresponding
export/erase isolation requirements). Moving to the verified candidate changes
the provider behavior and needs normal upgrade review, compatibility/rollback
planning and a separate explicit pin-change authorization. No deployment,
AWS mutation or runtime change is requested by this packet. No new order
candidate is proposed.

## 2. Gitleaks credential-owner dispositions (17 original + 2 fresh-scan findings)

**Decision owners and IDs:** use the named owner roles and exact path/line for
each row in the existing decision sheet: IDs **1–19**. It records historical
report/evidence locations, not matched values. The run's Gitleaks gate failed;
location in documentation does not establish that a match is harmless, expired,
or valid.

**Risk:** if a match is a usable credential, readers of the repository/history
may be able to authenticate or exercise the associated privilege. Treat each
as unresolved until its accountable owner classifies it.

**Required decision for each ID (record in the existing sheet, never this
packet):** `SYNTHETIC/NON-AUTH` with fixture/rejection proof;
`EXPIRED/REVOKED` with owner evidence reference; or `VALID/ROTATE` with
owner-controlled revocation/rotation evidence. For ID 17, the source-revision
owner must also map the stale SARIF location to the exact scanned revision.

### Individual evidence-only classifications

These are triage classes, **not owner attestations**. Existing DEV2-PREACCEPTANCE-03
evidence groups the findings by context; it does not prove a specific match's
validity, rejection, or revocation. Consequently no item is marked cleared.

| ID | Existing context | Evidence-only classification | Required owner disposition |
|---:|---|---|---|
| 1 | Machine-credential entrypoint execution log | Possible credential/access-token narrative; **UNRESOLVED / P1** | Machine-credential/security owner: synthetic fixture rejection proof, revocation proof, or owner-controlled rotate. |
| 2 | Credential lifecycle E2E report | Possible one-time credential/JWT; **UNRESOLVED / P1** | Credential lifecycle/security owner: establish environment and validity; revoke/rotate if ever usable. |
| 3 | Partner-collision report, line 89 | Credential-like value in privacy/collision evidence; **UNRESOLVED / P1** | R08 privacy + credential owner: verify no live authentication value and fixture cleanup, otherwise rotate/revoke. |
| 4 | Mays Orders round-trip pipeline evidence | Reported as synthetic idempotency/round-trip marker, but no item-level rejection proof; **UNRESOLVED / P1** | Evidence owner: confirm synthetic-only run and that value cannot authenticate; otherwise revoke/rotate. |
| 5 | DEV2 live-canary preflight | Canary/test credential provenance not proven in retained classification; **UNRESOLVED / P1** | DEV2 operator/canary owner: establish whether ever valid in DEV2; provide revocation/expiry proof or classify synthetic. |
| 6 | Canary contract JSON | Repeated synthetic idempotency-marker context; item-level auth-rejection proof absent; **UNRESOLVED / P1** | Canary contract owner: prove non-authentication and cleanup; otherwise rotate/revoke. |
| 7 | ATS result transport report | Likely opaque transport identifier/digest, not established for this match; **UNRESOLVED / P2** | ATS transport/security owner: confirm non-secret vs bearer/once-only secret. |
| 8 | Partner-collision report, line 73 | Likely opaque ID/digest context; **UNRESOLVED / P2** | R08 privacy + credential owner: identify data type without repeating value; confirm non-authentication. |
| 9 | Partner-collision report, line 113 | Likely synthetic metadata/identifier context; **UNRESOLVED / P2** | Same owner: confirm fixture-only/non-auth and absence of live response material. |
| 10 | Partner-collision report, line 117 | Likely synthetic metadata/identifier context; **UNRESOLVED / P2** | Same owner: confirm fixture-only/non-auth and cleanup. |
| 11 | DEV2 test identity apply-readiness log | Test identity or credential-shaped material; **UNRESOLVED / P2** | DEV2 test identity owner: confirm never valid outside test, or provide owner revocation/rotation evidence. |
| 12 | Jobsearch API-key consolidation report | API-key-related context; **UNRESOLVED / P2** | Jobsearch credential owner: confirm value is redacted/non-auth or expired/revoked; rotate if valid. |
| 13 | Jobsearch API-profile creation report, line 194 | Likely profile/owner metadata; **UNRESOLVED / P2** | API-profile owner: confirm non-secret and no once-only response secret. |
| 14 | Same report, line 211 | Likely profile/owner metadata; **UNRESOLVED / P2** | Same owner: confirm non-secret and no live credential disclosure. |
| 15 | Same report, line 224 | Likely profile/owner metadata; **UNRESOLVED / P2** | Same owner: confirm non-secret and no live credential disclosure. |
| 16 | Product-admin capability execution log | Likely synthetic capability/profile metadata; **UNRESOLVED / P2** | Product-admin/security owner: confirm non-authentication and test-only scope. |
| 17 | Mays Orders integration status; stale SARIF path | Source-revision/path mismatch, classification impossible from current location; **UNRESOLVED / PROVENANCE** | Scanner/evidence owner: map SARIF to exact commit and path, then assign accountable credential owner and disposition. |

The latest Security QA scan, run `47104599201` on source
`13ac7ebc343ff241efce2e34e86bdc9b8fcc1302`, found 19 generic-api-key
matches: original IDs 1–17 plus (18) the Acceptance-11 execution log at line 8
and (19) the public-erasure test at line 182. ID 18 is documentation prose: the
SARIF range was inspected without emitting its matched text and is not a
credential value. The phrase is reworded in this follow-up. ID 19 is the fixed
`idempotencyKey` marker in `test_public_preview_execute_interrupt_resume_and_inspect`,
replayed through fake tables/S3 and patched handler services; its targeted test
passed 1/1. This is a verified synthetic test fixture, not an authentication
credential. Both findings remain in the old raw scan; neither is suppressed.
The exact locations and owner actions are in the worksheet addendum.

**Current result:** the 17 original credential candidates remain unresolved
pending the concrete owner checks in the worksheet (establish whether each is
live/authenticating; if so, revoke/rotate through its owning system and verify
rejection/expiry without placing values in reports; otherwise provide test or
non-authentication evidence). IDs 18–19 have the bounded contextual outcomes
above, with raw scanner evidence preserved. No matched values are reproduced;
this does not claim all 17 are live credentials.

**Recommended measure:** owner review out-of-band; rotate/revoke any valid
credential; then rerun the mandatory scanner. No suppression or allowlist.
**Cost/runtime impact:** owner review has labor cost but no direct infrastructure
cost. Rotation cost depends on the credential service. If valid, coordinating
replacement across consumers can cause transient authentication failures or
short interruption unless the owner stages and verifies the replacement. No
credential was read, copied, tested, or changed for this task.

### Historical CMK plan — withdrawn; retained only for audit context

**Decision owners:** RIS security/data owner plus the owner of each affected
storage or audit-data class. Scanner evidence: 7 HIGH findings in run
`47086422459` (six S3 SSE-S3 findings `AWS-0132`, one CloudTrail log encryption
finding `AWS-0015`).

### Withdrawn proposal (historical only)

The former four-CMK layout and its $4/environment / $8 combined estimate are
withdrawn by the owner correction above. Do not implement or use those figures
for budgeting. No CMK, key policy, additional AWS resource or object re-encryption
is approved.

Reuse one customer-managed symmetric KMS key per data domain **per AWS account
and Region**, not one key per bucket: (1) private documents; (2) root application
data; (3) temporary analysis jobs; (4) CloudTrail/audit, shared by the trail's
log-encryption setting and its destination bucket if the required service/key
policies validate. Enable S3 Bucket Keys on SSE-KMS buckets where supported.
That is **4 CMKs per environment / 8 across RIS-DEV and RIS-DEV2**, rather than
6 S3 bucket keys plus a separate trail key per environment. No key resource,
policy, or Terraform change is authorized by this proposal.

Cost basis: AWS KMS currently lists **$1 per customer-managed key-month** and
**$0.03 per 10,000 eligible symmetric API requests**; 20,000 KMS requests/month
are in the published free tier. S3 Bucket Keys can reduce S3-to-KMS request
traffic by up to 99%. Thus the known fixed floor is **$4/month RIS-DEV** and
**$4/month RIS-DEV2** (**$8/month combined**, before eligible request charges,
tax/discounts, and any key rotation storage charges). If both environments are
in one account, the free request tier is shared at the account/Region scope;
confirm actual account boundaries and regions before budgeting. At the listed
rate, each additional 1 million billable requests is $3 before free-tier offsets;
actual request counts are unavailable, so variable cost cannot responsibly be
quoted as a point estimate. Existing object conversion/re-encryption and S3
request/data-transfer costs are excluded.

| Data domain | Key reuse / recommendation | Per-env fixed monthly estimate | Data / runtime consequence |
|---|---|---:|---|
| Private documents | Dedicated documents CMK; S3 Bucket Keys on | $1 + KMS requests | Scope key users to required document Lambdas/roles; default encryption affects new writes only. Existing objects remain under their current encryption until separately copied/re-encrypted; plan versioning, downtime and rollback. |
| Root data bucket | Dedicated application-data CMK | $1 + KMS requests | Establish actual bucket consumers and least-privilege key policy before rollout; KMS authorization/availability/throttle becomes a write/read dependency. Existing objects need explicit migration. |
| Analysis jobs | Dedicated ephemeral-job CMK; Bucket Keys on if compatible with current access patterns | $1 + KMS requests | Restrict to analysis runtime; preserve existing 2h default/4h max access and bucket retention. No automatic re-encryption of existing temporary objects. |
| CloudTrail and audit destination | Reuse one audit-domain CMK for trail encryption and S3 default only after validating CloudTrail delivery and reader policies; Bucket Keys on destination where supported | $1 + KMS requests | KMS/key-policy denial can stop delivery or audit retrieval; preserve break-glass/read access and recovery. Trail and S3 encryption settings must both be explicit and tested in a separate reviewed plan. |

#### Health data classification and risk options

The existing Terraform config makes Health State a **private** bucket with all
S3 public-access blocks, versioning, and only health-publisher reads. Its
`HealthState` contract stores `component_id`, `component_type`, status,
timestamps and `source`—operational metadata that could identify infrastructure
but is not a customer-profile schema. The publisher allowlist is
`api,lambda,dynamodb`. Its public projection intentionally emits only the fixed
allowlisted `componentType`, `OK` state, aggregate `overall`, `lastUpdate` and
`validUntil`; it omits `component_id`, `source` and raw timestamps from the
private records. The public bucket is OAC-only from CloudFront; the health HTML
is static. These code facts support (but do not prove deployed-data) the view
that Health Public is aggregate service status and Health State is private
operational metadata, not customer documents. They do **not** prove there are
no personal/tenant-linked values in private `component_id`/`source` values or
deployed objects. Owner attestation remains required. Do not put tenant, person,
customer identifiers or raw alarm text in either health object.

Recommended cost-conscious disposition: prioritize and remediate private
Documents, Root Data, Analysis Jobs, and CloudTrail/Audit as above; prepare a
**90-day, conditional risk acceptance** for `health_plane` and `health_public`
staying SSE-S3 only if the Health/Data owner confirms the stored/published schema
contains only aggregate service state and no personal, tenant-linked, or
customer-confidential fields. Compensating controls: retain private bucket
access block/OAC and HTTPS; restrict writer/publisher IAM; keep health public
allowlisted and static; no sensitive details in object bodies/keys; review
schema and access logs before the 90-day expiry. If that attestation is not
available or the schema can contain linked data, do not accept; add them as
separate KMS domains in a later approved plan (incremental fixed floor +$1/env
per key, plus requests; same-environment reuse is only acceptable if owner and
access boundaries align).

The two Health S3 findings (`health_plane` and `health_public`) are therefore
proposed for conditional time-bound risk acceptance, not suppression. Both
remain scanner findings and require policy-owner approval; acceptance does not
turn the scan green or substitute for DSGVO controls.

| Finding ID / location | IaC object | Risk and recommended action | Cost/runtime impact / approval |
|---|---|---|---|
| `AWS-0132 main.tf:445` | Root `aws_s3_bucket.data` encryption | SSE-S3 lacks CMK control, key policy and key-use audit. Decide whether this data class requires SSE-KMS; if yes, approve a scoped CMK/key policy and migration plan. | CMK monthly key fee plus KMS request fees; key count and request volume are unknown. Existing objects are not automatically re-encrypted by changing bucket defaults. KMS permissions, availability and throttling become runtime dependencies. Approve data classification, key ownership, key reuse/segregation and migration/cost plan. |
| `AWS-0132 modules/analysis_runtime/main.tf:76` | Temporary analysis `jobs` bucket | Same CMK control gap for temporary job material. Decide key controls and retention compatibility. | CMK and request charges; extra encrypt/decrypt calls and IAM/key-policy dependency. Approve the key/retention interaction and operational access. |
| `AWS-0015 modules/cloudtrail/main.tf:134` | CloudTrail log encryption | Trail logs lack the reported customer-managed key. Approve a CloudTrail-compatible key policy and log-reader access. | CMK and CloudTrail KMS request charges; delivery/access fails if key policy or key availability is wrong. Approve audit-owner access, recovery and budget. |
| `AWS-0132 modules/cloudtrail/main.tf:48` | CloudTrail destination S3 bucket | Bucket default encryption is SSE-S3 rather than CMK. | CMK/request charges and CloudTrail delivery policy dependency. Approve in coordination with the CloudTrail log-key decision; do not assume one shared key. |
| `AWS-0132 modules/documents/main.tf:41` | Private documents bucket | Customer documents lack CMK-specific control/auditability in this IaC rule. | CMK/request charges; reads/writes require authorized key access. Existing objects need a separately reviewed re-encryption strategy. Approve data-owner policy and migration budget. |
| `AWS-0132 modules/health_plane/main.tf:19` | Health-state bucket | Health data lacks CMK-specific key control. | CMK/request charges; health writer/reader access depends on key policy and availability. Approve whether this operational data class requires a dedicated/shared key and recovery access. |
| `AWS-0132 modules/health_public/main.tf:22` | Health-public presentation bucket | Public presentation origin lacks CMK-specific key control (separate from CloudFront OAC). | CMK/request charges and origin-read dependency. Approve whether this public, non-document data class requires CMK and expected origin access. |

**Owner decision:** retain current SSE-S3 for every row. The scanner findings
remain visible and fail the security finding gate. There is no KMS cost, key
count or migration proposal under the binding decision. Existing encryption is
at rest; the owner cites additional ecosystem protection routines, but those
must be tied to the relevant data class by existing technical evidence if that
claim is used as a compensating control.

## 4. WAF risk decision — no additional WAF

**Decision owner:** RIS public-endpoint/security owner. Scanner finding
`AWS-0011 modules/health_public/main.tf:59` reports the health CloudFront
distribution has no WAF.

**Risk:** publicly reachable health presentation can receive abusive or
high-volume HTTP traffic without WAF-managed/rate-based filtering; this is an
availability and request-cost exposure, not evidence that an attack occurred.
**Binding owner decision:** no AWS WAF and no new paid AWS resources. The
confirmed scope is the static public health presentation only; user, CV, order
and agent APIs are out of scope. The owner rationale is that it is deliberately
isolated/static and existing protections and ecosystem controls are retained.
No WAF is enabled or proposed for implementation. Incremental AWS-resource cost
is **$0/month**; existing CloudFront/S3 request and transfer costs are unchanged.

**Existing compensating controls:** S3 public access is blocked; CloudFront
OAC signs with SigV4; the bucket policy permits only CloudFront `s3:GetObject`
from this distribution ARN; viewers are HTTPS-only; only GET/HEAD are allowed;
query strings and cookies are not forwarded; cache TTLs are zero. The public
publisher projects only allowlisted component type, status and aggregate health
timestamps, omitting private component ID/source fields. These controls narrow
exposure but do not prevent request-volume abuse or make public content
confidential. Keep the public fields minimal and review request/cost signals
using existing operations; do not claim a new cost alarm or monitoring resource
was provisioned.

**Risk record:** owner decision `RIS-DSGVO-OWNER-SECURITY-DECISION — CORRECTION`,
dated 2026-12-03, is the explicit no-WAF choice and rationale. Residual risks
accepted for this bounded scope: abusive request volume and resulting costs on
existing services, and accidental disclosure if content expands beyond aggregate
public health status. Reassess before expanding routes, methods, data fields or
audience. The Trivy `AWS-0011` row remains FAIL/open as scanner evidence; this
risk decision is not a scanner PASS or a DSGVO provider acceptance.

## 5. Bandit and dependency audit

Run `47086422459`: Bandit exit 1 with 2,235 results, including B103 HIGH at
`tests/test_ris_admin_credentials.py:159` and `:273`, and B103 MEDIUM at `:286`.
These are test fixtures deliberately creating permissive temporary modes to
prove that RIS rejects them; removing or mocking the mode-setting would weaken
the security regression tests, not fix a runtime permission assignment. Keep
the tests and do not suppress the scanner. This is classification under the
existing policy, not a finding dismissal or owner-risk acceptance; Bandit's
nonzero exit remains in force.

Formal classification under the existing security triage: all three are
**intentional adversarial permission-test fixtures; no production permissive
mode assignment demonstrated**. The two HIGH tests confine mode changes beneath
a private temporary root, assert the production guard rejects unsafe files or
directories, and restore safe modes in `finally`; the MEDIUM test checks
group-writable rejection. Keep all tests unchanged. The binding policy in
`RIS-GH-SECURITY-FINDINGS-TRIAGE-01.md` requires retaining the alerts and POSIX
CI coverage; it does not authorize `# nosec`, path exclusion, suppression, or
gate weakening. Therefore the finding classification is test-only, while
Bandit's exit remains FAIL. The exact current artifact reports 2 HIGH + 1
MEDIUM and 2,232 LOW. Existing Security QA classification for the low findings is 2,035
B101 assertions, 66 B105, 54 B603 subprocess, 29 B404 imports, 18 B607 partial
paths, 15 B110 try/except pass, 7 B106 hardcoded bind-interface, 3 B311
pseudo-random, 3 B107, and 2 B112; none of those 2,232 is dismissed by this
summary. Existing policy/security owners must retain the lower-severity
classifications and individually resolve any relevant runtime finding; no
blanket waiver is given. CodeQL passed its job but its historical 339 alerts
are not all proven resolved by that status.

`pip-audit` exit 0: 53 dependency records, 0 reported vulnerabilities. No
dependency upgrade is indicated by this run. The combined Bandit/dependency job
failed due to Bandit's nonzero result, not a pip-audit finding.

### Latest hosted scanner evidence — run `47107311920`

The existing Security QA workflow ran on `72b73ab3fd2c5c4356390f9d6ae4a37051b13209`;
its redacted consolidated report is complete with **2,605 alert rows**:
Bandit 2,235 (2 HIGH, 1 MEDIUM, 2,232 LOW), CodeQL 343, Trivy 8 HIGH and
Gitleaks 19. Bandit exit 1, pip-audit exit 0 (53 dependencies, 0 advisories);
CodeQL passed its job, Gitleaks and Trivy failed, and the mandatory security
gate failed. The eight Trivy rows are unchanged by this owner decision:
6 `AWS-0132`, 1 `AWS-0015`, 1 `AWS-0011`. No finding was suppressed or
reclassified as scanner PASS. Gitleaks rows remain 19: original 17 plus the
execution-log prose match and the synthetic idempotency-test marker. Both are
classified by source context in the worksheet, but the raw findings remain and
the wording revision must be rescanned. B103 remains 2 HIGH + 1 MEDIUM; its
fixture test file locally passed 36 tests with 13 Windows-only skips, while the
hosted POSIX scanner result remains exit 1.

## 6. Gate status and stop condition

Hosted run `47107311920` on exact source `72b73ab3fd2c5c4356390f9d6ae4a37051b13209`
verified the corrected loopback path. Standalone DynamoDB Local was **39/39
PASS**; candidate `RIS_NATIVE` executed those tests and reported **3,441 passed,
0 failed, 89 skipped**, still BLOCKED. The exact candidate's XRepo Contract
passed 135/135 + 4 subtests, XRepo E2E 39/39, and module/build groups passed.
The candidate gate is still BLOCKED by the 89 native-context skips. The
separate integrated active-pin baseline remains 134 passed / 1 failed at the
known owner-scope defect. The owner-approved review is not candidate acceptance;
no pin change is authorized.

**Remaining skip decisions/actions (no blanket disposition):**

**Exact Native-only inventory update:** Hosted run
[`47117925471`](https://github.com/maynowak/Mays-Recruiting-Intelligence-System/actions/runs/47117925471)
at source `ae836744f8a48c3541ea157efd5bedace742eef2` ran only the isolated
`RIS_NATIVE` profile (the candidate, Security, and other QA jobs were skipped).
Its uploaded `RIS_NATIVE.json` includes all 89 pytest skips with test ID, exact
reason, and per-test count. Categories reviewed from that full inventory:

| Classification | Count | Disposition |
|---|---:|---|
| Optional/profile-scoped Mays/XRepo prerequisites | 64 | Keep process isolation; these belong to dedicated Mays/XRepo/module profiles, not `RIS_NATIVE`. Their presence in Native remains counted by the unchanged gate; separate candidate profile PASS is not a blanket Native waiver. Integrated active-pin XRepo still has the distinct 134/1 owner-scope failure. |
| Parser-tool prerequisites | 13 | Pinned Jobsearch source `29d8b730bb0660d48d1ba774c773e88d9aa7142e` lacks the CLI/parser sources required by the existing build tool; parser owner must provide approved exact source/version, license and reproducible artifact/hash, or explicitly retain parser-backed cases outside the required profile while ATS/Analysis are inactive. No stub/fake parser. |
| AWS credential/live-only cases | 8 | Not run live; credentials were intentionally absent. They require a separate authorized live-test task if still mandatory; this Native run is not live evidence. |
| Saved-plan fixture prerequisites | 4 | Captured plan absent. QA owner must provide an approved sanitized fixture or decide these optional checks are outside the required profile. No fabricated plan. |

All 89 rows are classified; this does **not** make them gate-allowed. The machine
result still records `unexpected_skipped=89` and `profile_status=BLOCKED`; no
pytest skip policy, expected-skip list, or gate was changed. The workflow now
stores JUnit-derived skip details rather than relying on the truncated console
tail. It also builds the declared RIS bundles before Native tests; this fixed a
local artifact prerequisite (3 additional tests pass) without changing source
or profile selection.

- Cross-repository and generated-module checks are intentionally isolated from
  `RIS_NATIVE` and passed in their dedicated candidate groups above. QA owner:
  decide whether these duplicate native-context skips may be removed from the
  native selection while preserving the dedicated mandatory groups; no skip
  suppression or aggregate-gate relaxation is authorized here.

#### G03-A exact-node coverage reconciliation (evidence vs. gap; no waiver)

The skip inventory is the retained `RIS_NATIVE` artifact from source
`ae836744f8a48c3541ea157efd5bedace742eef2`, hosted run
[`47117925471`](https://github.com/maynowak/Mays-Recruiting-Intelligence-System/actions/runs/47117925471).
It supplies the exact 64 profile-scoped nodeids and reasons (classification
`optional_profile_scoped_xrepo_prerequisite`) and eight live-only nodeids. The
64 exact nodes were then run with the additive allowlisted QA path, against RIS
source `c4e09bb3e2194730a66692930e6b7ff4b5791f80` and registered Mays candidate
`0709a7e99c07dc3e69f5e1138fb97cfdc4f997b9`. Harness commits were `aa064c9`
for MODULE_BUILD/XREPO_E2E and `5747eb3` for the final XREPO_CONTRACT run;
these changed selection/evidence handling only.

| Inventory nodeid group | Intended existing mandatory profile(s) | Exact-ID result in retained candidate evidence | Decision status |
|---|---|---|---|
| `tests.test_generated_module_artifact.GeneratedModuleArtifactTest` (9) | `MODULE_BUILD` (module artifact/build checks); `MAYS_MODULE` only where its explicit selector includes these RIS tests | Run [`47141313931`](https://github.com/maynowak/Mays-Recruiting-Intelligence-System/actions/runs/47141313931), artifact `15745351737`; exact-node JSON + JUnit. | **9 PASS / 0 FAIL / 0 SKIP** |
| `tests.test_cross_repo_mo_contract.TestMaysOrdersContract` (5), `tests.test_mo_contract_compat.TransportContractCompatibility` (9), `tests.test_mo_privacy_owner_contract.TestMaysPrivacyOwnerContract` (1), `tests.test_ris_mo_owner_contract` (1) | `XREPO_CONTRACT` | Run [`47142007854`](https://github.com/maynowak/Mays-Recruiting-Intelligence-System/actions/runs/47142007854), artifact `15744612677`; 15 exact nodes pass. One node errors at collection because the registered candidate lacks `owner_assertion`. | **15 PASS / 1 ERROR / 0 SKIP** |
| `tests.test_agent_order_dispatch_e2e.TestAgentOrderDispatchE2E` (8), `tests.test_mo_dispatch_handoff.TestDispatchHandoff` (10), `tests.test_partner_e2e_real.PartnerE2E` (16), `tests.test_lambda_bridge_e2e.LambdaBridgeE2E` (5) | `XREPO_E2E` | Run [`47141313994`](https://github.com/maynowak/Mays-Recruiting-Intelligence-System/actions/runs/47141313994), artifact `15743582127`; exact-node JSON + JUnit. | **39 PASS / 0 FAIL / 0 SKIP** |
| `tests.test_lambda_packaging.TestLiveContract` (2), `tests.test_observability_foundation.TestObservabilityFoundation` (6) | Existing separately authorized `LIVE` acceptance contract | Inventory explicitly records no AWS credentials/live run. No live result artifact was found; do not run or infer a result here. | **NOT RUN / NOT PROVEN** |

Exact live-only nodeids (not executed):

```text
tests.test_lambda_packaging.TestLiveContract::test_e_noop_live_hash_matches
tests.test_lambda_packaging.TestLiveContract::test_h_reader_hash_matches
tests.test_observability_foundation.TestObservabilityFoundation::test_alarms_present
tests.test_observability_foundation.TestObservabilityFoundation::test_dashboard_exists_with_real_widgets
tests.test_observability_foundation.TestObservabilityFoundation::test_log_groups_exist
tests.test_observability_foundation.TestObservabilityFoundation::test_project_isolation_no_mo_overlap
tests.test_observability_foundation.TestObservabilityFoundation::test_trail_active
tests.test_observability_foundation.TestObservabilityFoundation::test_trail_bucket_protected_and_separate
```

The first three rows cover all 64 profile-scoped nodeids: **63 PASS and one
ERROR**. These are exact-node results, not profile totals. For exact names and
per-node reasons in the original Native run use the retained artifact
[`RIS_NATIVE.json` for run 47117925471](https://github.com/maynowak/Mays-Recruiting-Intelligence-System/actions/runs/47117925471).
The other locally retained inventory copy is run-independent evidence at
`C:\Users\DCI-Student\AppData\Local\Temp\ris-g03-artifacts-2\ris-native-skip-evidence-ae836744f8a48c3541ea157efd5bedace742eef2\results\RIS_NATIVE.json`.
Exact-node outcomes are retained in the three run artifacts above. The eight
LIVE IDs remain unrun. No test selection, skip rule, mandatory gate, or
acceptance semantics is changed.

Exact original profile-scoped nodeids (from the inventory, unchanged; outcomes
are in the group-specific artifacts above):

```text
tests.test_agent_order_dispatch_e2e.TestAgentOrderDispatchE2E::test_addition_order_round_trip_and_authorized_read_back
tests.test_agent_order_dispatch_e2e.TestAgentOrderDispatchE2E::test_agent_order_rejects_identity_spoof_fields
tests.test_agent_order_dispatch_e2e.TestAgentOrderDispatchE2E::test_agent_order_write_derives_mo_privacy_owner_from_verified_identity
tests.test_agent_order_dispatch_e2e.TestAgentOrderDispatchE2E::test_ats_order_never_executes_or_emits_order_result
tests.test_agent_order_dispatch_e2e.TestAgentOrderDispatchE2E::test_foreign_profile_is_rejected_before_persistence
tests.test_agent_order_dispatch_e2e.TestAgentOrderDispatchE2E::test_internal_agent_order_is_mo_compatible
tests.test_agent_order_dispatch_e2e.TestAgentOrderDispatchE2E::test_retail_order_is_never_dispatched
tests.test_agent_order_dispatch_e2e.TestAgentOrderDispatchE2E::test_verified_client_mismatch_fails_closed_before_write
tests.test_cross_repo_mo_contract.TestMaysOrdersContract::test_adapter_body_is_accepted_by_real_mo_validator
tests.test_cross_repo_mo_contract.TestMaysOrdersContract::test_documented_divergence_exactly_one_item
tests.test_cross_repo_mo_contract.TestMaysOrdersContract::test_mo_normalised_description_round_trips_into_ris
tests.test_cross_repo_mo_contract.TestMaysOrdersContract::test_payload_accepted_by_mo_is_accepted_by_reader
tests.test_cross_repo_mo_contract.TestMaysOrdersContract::test_payload_rejected_by_mo_is_rejected_by_reader
tests.test_generated_module_artifact.GeneratedModuleArtifactTest::test_agent_transport_is_wired_and_default_off
tests.test_generated_module_artifact.GeneratedModuleArtifactTest::test_cognito_modes_are_evaluation_safe
tests.test_generated_module_artifact.GeneratedModuleArtifactTest::test_dynamodb_module_carries_the_ownership_index
tests.test_generated_module_artifact.GeneratedModuleArtifactTest::test_every_handler_module_imports_from_the_zip_only
tests.test_generated_module_artifact.GeneratedModuleArtifactTest::test_lambda_handlers_expose_a_callable_handler
tests.test_generated_module_artifact.GeneratedModuleArtifactTest::test_manifest_records_the_exact_source_commit
tests.test_generated_module_artifact.GeneratedModuleArtifactTest::test_ris_transport_outputs_are_exposed_additively
tests.test_generated_module_artifact.GeneratedModuleArtifactTest::test_zip_is_intact_and_has_the_deployment_set
tests.test_generated_module_artifact.GeneratedModuleArtifactTest::test_zip_sha256_matches_the_recorded_artifact
tests.test_lambda_bridge_e2e.LambdaBridgeE2E::test_duplicate_result_is_idempotent
tests.test_lambda_bridge_e2e.LambdaBridgeE2E::test_foreign_partner_gets_404
tests.test_lambda_bridge_e2e.LambdaBridgeE2E::test_full_bridge_returns_42_to_the_owner
tests.test_lambda_bridge_e2e.LambdaBridgeE2E::test_no_secret_material_anywhere
tests.test_lambda_bridge_e2e.LambdaBridgeE2E::test_tampered_result_is_rejected_by_the_consumer
tests.test_mo_contract_compat.TransportContractCompatibility::test_orders_dispatch_is_accepted_by_ris
tests.test_mo_contract_compat.TransportContractCompatibility::test_orders_rejects_an_unsupported_ris_version
tests.test_mo_contract_compat.TransportContractCompatibility::test_orders_rejects_unknown_result_field
tests.test_mo_contract_compat.TransportContractCompatibility::test_required_dispatch_fields_are_pinned
tests.test_mo_contract_compat.TransportContractCompatibility::test_required_result_fields_are_pinned
tests.test_mo_contract_compat.TransportContractCompatibility::test_result_direction_is_ris_to_orders
tests.test_mo_contract_compat.TransportContractCompatibility::test_result_message_types_match
tests.test_mo_contract_compat.TransportContractCompatibility::test_ris_result_is_accepted_by_orders
tests.test_mo_contract_compat.TransportContractCompatibility::test_ris_schema_version_is_accepted_by_orders
tests.test_mo_dispatch_handoff.TestDispatchHandoff::test_cancelled_order_is_not_dispatched
tests.test_mo_dispatch_handoff.TestDispatchHandoff::test_consumer_rejects_unsigned_result
tests.test_mo_dispatch_handoff.TestDispatchHandoff::test_duplicate_result_is_idempotent
tests.test_mo_dispatch_handoff.TestDispatchHandoff::test_foreign_owner_cannot_dispatch
tests.test_mo_dispatch_handoff.TestDispatchHandoff::test_full_round_trip_returns_42_to_the_same_order
tests.test_mo_dispatch_handoff.TestDispatchHandoff::test_send_state_is_recorded_and_repeatable
tests.test_mo_dispatch_handoff.TestDispatchHandoff::test_stale_attempt_is_rejected
tests.test_mo_dispatch_handoff.TestDispatchHandoff::test_tampered_fingerprint_blocks_dispatch
tests.test_mo_dispatch_handoff.TestDispatchHandoff::test_work_id_is_stable_across_repeated_dispatch_attempts
tests.test_mo_dispatch_handoff.TestDispatchHandoff::test_wrong_work_id_result_is_rejected
tests.test_mo_privacy_owner_contract.TestMaysPrivacyOwnerContract::test_ris_fixture_is_discoverable_and_scoped_by_pinned_mays_service
tests.test_partner_e2e_real.PartnerE2E::test_cancelled_order_accepts_no_result
tests.test_partner_e2e_real.PartnerE2E::test_dispatch_envelope_uses_the_bound_work_id
tests.test_partner_e2e_real.PartnerE2E::test_duplicate_result_is_idempotent
tests.test_partner_e2e_real.PartnerE2E::test_foreign_tenant_is_denied
tests.test_partner_e2e_real.PartnerE2E::test_html_contains_no_credentials
tests.test_partner_e2e_real.PartnerE2E::test_missing_dispatch_message_never_reports_success
tests.test_partner_e2e_real.PartnerE2E::test_missing_identity_reference_blocks_dispatch
tests.test_partner_e2e_real.PartnerE2E::test_no_secret_in_transport_or_response
tests.test_partner_e2e_real.PartnerE2E::test_partner_a_gets_42_through_the_real_stack
tests.test_partner_e2e_real.PartnerE2E::test_partner_b_cannot_read_a_foreign_order
tests.test_partner_e2e_real.PartnerE2E::test_repeated_dispatch_does_not_duplicate_the_execution
tests.test_partner_e2e_real.PartnerE2E::test_stale_attempt_is_rejected
tests.test_partner_e2e_real.PartnerE2E::test_tampered_result_signature_is_rejected
tests.test_partner_e2e_real.PartnerE2E::test_unsupported_capability_is_denied
tests.test_partner_e2e_real.PartnerE2E::test_work_item_reaches_the_addition_agent_unchanged
tests.test_partner_e2e_real.PartnerE2E::test_wrong_work_id_is_rejected
tests.test_ris_mo_owner_contract::test_ris_assertion_is_accepted_by_mays_verifier_and_request_bound
```

**Registered-candidate result and provider task-branch follow-up:**
`tests.test_ris_mo_owner_contract::test_ris_assertion_is_accepted_by_mays_verifier_and_request_bound`
errors with `ModuleNotFoundError: No module named 'owner_assertion'` on the exact
registered Mays candidate `0709a7e99c07dc3e69f5e1138fb97cfdc4f997b9`; this is
not a harness-path issue (`MO_ORDERS_SRC` points to candidate `lambda/src`).
That candidate's lambda ZIP SHA-256 is
`fb531413775a131745aa94aeb4d3029597783b4dfca1fd5880e7dd41057a2da4`.
Separately, provider task branch
[`task/owner-assertion-verifier-20261203`](https://github.com/maynowak/mays-order-aws/tree/task/owner-assertion-verifier-20261203)
at `f7fd7b09cbabf1b230ffa0feb366028a931d61d7`, based on provider source
`db4f9e79980443de1cd3d5b688a33c0cf0eb771f`, implements the owner-approved
`RIS-MO-OWNER/1` RS256 verifier and atomic existing-table idempotency binding.
It passed 11 focused verifier tests, all 251 Lambda unit tests, Terraform
format/isolated validation, and this exact RIS contract node (**1 passed**) in
the isolated provider-candidate test. The internal delegated route remains
Cognito-JWT protected and also fails closed until trusted public JWKS, issuer,
and audience configuration is supplied.

**Provider task branch is not integrated or active:** no Mays pin was changed
or activated. Thus the registered-candidate row above remains 15 PASS / 1
ERROR; the branch result does not convert it to PASS or satisfy deployed
integration. Adopting it requires the normal provider task integration/review
and a separately authorized pin/deployment step. No such step occurred.

**Owner-approved security contract recorded:** authenticate the RIS service
principal, require exact `consumerId` mapping to its verified Cognito issuer
and client, derive `ownerId` only from RIS-authenticated/authorized context in
the signed assertion, match both identities on existing orders, and atomically
bind new orders plus durable idempotency to consumer, owner, operation and
request digest. Identical retries return the same order within assertion
validity; conflicting reuse, body, owner, consumer, operation or path fails
closed. No user JWT forwarding, replay store, new table/resource, or AWS
mutation is authorized.

**Exact-ID status / next controlled integration gate:**

> The 64 exact profile-scoped IDs from `47117925471` have retained node-level
> evidence against RIS source `c4e09bb3e2194730a66692930e6b7ff4b5791f80` and
> registered Mays candidate `0709a7e99c07dc3e69f5e1138fb97cfdc4f997b9`: 63
> PASS / 1 ERROR. The failing owner-assertion node separately passes against
> provider task commit `f7fd7b09cbabf1b230ffa0feb366028a931d61d7`, but those
> results are not transferable to the registered candidate. Keep the candidate
> ERROR visible until the provider change is integrated through the normal
> review/version path and the exact registered candidate is rerun. This grants
> no pin activation, test removal, skip, gate waiver, profile change, or new
> Orders release. The eight AWS-only IDs remain NOT RUN and require their
> separate LIVE authorization.

- Parser tests remain skipped because the pinned Jobsearch checkout
  `29d8b730bb0660d48d1ba774c773e88d9aa7142e` has no `scripts/ris-parser-cli.mjs`
  or parser Lambda sources required by the existing build tool. Parser owner:
  provide the approved exact-source/commit and reproducible CLI artifact/hash,
  or state that parser-backed tests remain out of scope while ATS/Analysis are
  inactive. No stub/fake parser is acceptable.
- Live AWS-contract checks lack credentials and are not run. AWS/service-test
  owner: identify an existing isolated, read-only contract fixture/test path if
  these checks are mandatory; do not provide live credentials or authorize
  mutation under this task.
- Two real-plan-reference tests still lack their optional captured plan. Their
  test docstring says the synthetic cases above cover the measured shape.
  QA owner: either provide an approved sanitized captured-plan artifact, or
  explicitly decide whether those optional evidence checks are outside the
  required gate. Do not substitute fabricated “real” plan data.
- Existing privacy evidence gaps and the application-encryption mapping remain
  as listed in §3 and the encryption-layer evidence subsection. Data/security owners must provide the cited existing
  implementation evidence or explicitly state that TLS + SSE-S3 + authorization
  is the accepted control basis for each relevant personal-data class.

#### G03-C prior saved-plan evidence reconciliation

The four missing-plan skips were compared with already-retained installer and
lifecycle evidence. No new plan or Terraform operation was performed. Historical
plan reports, approval manifests, and plan summaries do not substitute for the
serialized plan bytes required by each test contract.

| Exact test contract | Existing evidence reviewed | Fixture decision |
|---|---|---|
| `tests.test_analysis_apply_preflight.ApprovedPlanFileTest::test_saved_plan_matches_the_approved_sha_if_present` | `RIS-ANALYSIS-16C1-FRESH-PLAN.md`, `RIS-ANALYSIS-16C1-PLAN-MANIFEST.json` | No current tracked serialized plan was established at the recorded historical path; compatibility, sanitization, and fixture SHA are unproven. **NOT PROVEN.** |
| `tests.test_analysis_full_canary_preflight.FullCanaryManifestTest::test_saved_plan_matches_if_present` | `analysis-canary-10b-plan-manifest.json` | Manifest is approval metadata, not the saved-plan bytes required by the test. No matching fixture SHA/provenance established. **NOT PROVEN.** |
| `tests.test_dryrun_handoff.TestRealPlanFixture::test_real_plan_name_is_known_and_arn_is_not` | Historical installer/plan-guard reports; tracked `terraform/g6-plan.out` and `terraform/g7-plan.out` were considered | No approved, sanitized, compatible real-plan fixture or proven provenance/hash established. Historical plan descriptions do not satisfy the contract. **NOT PROVEN.** |
| `tests.test_dryrun_handoff.TestRealPlanFixture::test_real_plan_yields_a_usable_binding` | Same retained plan/lifecycle records and tracked plan files | No available fixture was shown to satisfy the usable-binding assertions with verified provenance and SHA. **NOT PROVEN.** |

QA/fixture owner decision required:

> For each of the four saved-plan test contracts above, confirm whether an
> approved, sanitized fixture is available. If yes, provide its immutable path,
> source revision, SHA-256, sanitization basis, and explicit compatibility and
> use approval for that exact test contract. If no qualifying artifact is
> available, keep that contract blocked or explicitly decide it is outside the
> required profile. Do not substitute historical reports, manifests, summaries,
> unrelated plan files, fabricated data, or a newly generated plan.

No qualifying fixture is currently evidenced. The four skips remain skips and
are not treated as passing; no test, gate, or profile selection was changed.

#### C1A/C1B acceptance criteria v2 — approved scope boundary (2026-12-03)

**Owner decision: APPROVED by the explicit instruction at RIS continuation
baseline `d0f6b7b`.** This version supersedes the prior proposed scope wording
for current C1A/C1B acceptance only; it does not alter any test, CI profile,
skip policy, or aggregate gate. The current C1A/C1B erasure acceptance path does not
invoke the CV parser, ATS, or Analysis; the documented safety condition is to
keep ATS and Analysis inactive. The four saved-plan tests are named
`if_present` and do not implement or gate the erasure flow. Existing evidence
reviewed identifies no functional or security dependency from these parser/plan
fixtures into current C1A/C1B erasure. This is a bounded release-scope decision,
not a finding that the skipped checks passed or are unimportant to their own
profiles. If contrary safety/dependency evidence emerges, stop acceptance and
return it for owner review. Criteria treatment:

| Requirement | Approved C1A/C1B acceptance criterion | Boundary |
|---|---|---|
| 13 parser/ATS/Analysis prerequisites | **Out of current C1A/C1B product scope** while ATS/Analysis remain inactive; **P1 for a future ATS/Analysis release** | Native still records these as skips; existing aggregate gate remains BLOCKED under its unchanged rules. No parser/license decision is implied. |
| Four `if_present` saved-plan checks | **Out of current C1A/C1B product scope**; **P1 only for separately approved plan/apply/deployment acceptance** | Keep test outcomes as skips, not PASS. A future deployment requires its own fresh plan, SHA-256, reviewed action list, and approval. |
| Eight AWS-only checks | **P1 for separate Live acceptance only** | Remain NOT RUN until separate live authorization; no live execution is implied. |
| 64 profile-scoped integration checks | **P1 integration evidence** | Current exact-node outcome is 63 PASS / 1 ERROR. Keep the missing `owner_assertion` contract error explicit; no test removal, skip exception, or Orders-version change. |

**Approved scope decision (current C1A/C1B only):**

> Approve the current DSGVO C1A/C1B release scope without parser, ATS, Analysis,
> or the four `if_present` Saved-Plan fixture requirements, provided ATS and
> Analysis remain inactive. This approval is limited to current C1A/C1B erasure
> release relevance; it does not assert those checks passed or have no relevance
> to future ATS/Analysis or plan/apply/deployment acceptance. Keep every current
> `RIS_NATIVE` skip visible and the existing aggregate gate BLOCKED; QA must
> separately approve any coverage-preserving profile/gate disposition. Do not
> remove tests, change skip policy, waive a gate, or label skips PASS. Any future
> ATS/Analysis release requires separate parser source/version/license and
> Linux/ARM64 artifact approval; any separately approved deployment requires a
> fresh reviewed plan, SHA-256, action review, and approval. This scope decision
> alone authorizes no live test, plan, apply, deployment, erasure, or other
> criterion change.

Security remains **FAIL** (Bandit/Gitleaks/Trivy); no scanner result is
reclassified. The DSGVO/provider acceptance remains **BLOCKED**; no erasure
activation, AWS mutation, pin change, or Main merge.
