# Candidate Acceptance 11 — Consolidated Owner Decisions

**Status: DECISIONS REQUIRED — controlled candidate upgrade review approved;
candidate not accepted and no AWS change authorized.**
Prepared from existing reports and Security QA run `47086422459` (RIS source
`a320006528cdc533b2ff4b30b169746f327dbad2`; exact Orders candidate
`0709a7e99c07dc3e69f5e1138fb97cfdc4f997b9`). No matched secret values are
included. The Gitleaks IDs below are the row IDs in the existing
[`RIS-GITLEAKS-CREDENTIAL-OWNER-DECISIONS-17.md`](RIS-GITLEAKS-CREDENTIAL-OWNER-DECISIONS-17.md).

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

- [ ] **Approve candidate upgrade review:** recognize the active-pin failure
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

## 2. Gitleaks credential-owner dispositions (17 existing findings)

**Decision owners and IDs:** use the named owner roles and exact path/line for
each row in the existing decision sheet: IDs **1–17**. It records historical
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

**Current result:** 0/17 have owner-confirmed synthetic/non-auth, expired/revoked,
or valid/rotated dispositions in the retained worksheet. All 17 remain open;
no values are reproduced here. The risk remains conditional, not a claim that
all 17 are live credentials.

**Recommended measure:** owner review out-of-band; rotate/revoke any valid
credential; then rerun the mandatory scanner. No suppression or allowlist.
**Cost/runtime impact:** owner review has labor cost but no direct infrastructure
cost. Rotation cost depends on the credential service. If valid, coordinating
replacement across consumers can cause transient authentication failures or
short interruption unless the owner stages and verifies the replacement. No
credential was read, copied, tested, or changed for this task.

## 3. KMS / customer-managed-key decisions

**Decision owners:** RIS security/data owner plus the owner of each affected
storage or audit-data class. Scanner evidence: 7 HIGH findings in run
`47086422459` (six S3 SSE-S3 findings `AWS-0132`, one CloudTrail log encryption
finding `AWS-0015`).

### Proposed least-cost domain-separated key layout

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

**Approval requested:** for each row, choose `REMEDIATE` (authorize a separate
Terraform/IaC change and reviewed plan; no apply is covered here) or `ACCEPT
RISK` (named accountable owner, rationale, expiry/review date and compensating
controls). Estimate formula is `approved CMK count × current regional
key-month price + billed KMS requests × current regional request price`;
actual key count and request rates are not established in this read-only QA.
No shared-key design or deployment is assumed.

## 4. WAF decision

**Decision owner:** RIS public-endpoint/security owner. Scanner finding
`AWS-0011 modules/health_public/main.tf:59` reports the health CloudFront
distribution has no WAF.

**Risk:** publicly reachable health presentation can receive abusive or
high-volume HTTP traffic without WAF-managed/rate-based filtering; this is an
availability and request-cost exposure, not evidence that an attack occurred.
**Recommended action:** approve a separately reviewed Web ACL association,
rule set, logging/privacy policy and staged false-positive monitoring. Do not
enable it through this QA task.
**Cost/runtime impact:** Web ACL, rule and request charges depend on the chosen
rules and traffic volume. WAF adds request inspection latency and false-positive
blocking risk; rollout needs health-check compatibility and an operator rollback
plan. The current AWS pricing page states pricing through **2027-01-31**:
one Web ACL at $5/month, $1/month per rule, $1/month per added managed rule
group, and $0.60 per million inspected requests. For one CloudFront
distribution/environment, the proposed minimal baseline of one ACL, AWS-managed
Core Rule Set group and one custom rate-based rule is **about $7/month + $0.60
per million requests**. For both DEV and DEV2: **about $14/month + $0.60 per
million requests per million** if each environment has its own distribution/ACL.
On **2027-02-01**, AWS announces a
pricing change to $0.01/hour per protected resource (~$7.30/month), plus
$0.60/million base requests, with Web ACL/rule fees removed; re-estimate then.

**Risk alternative recommended for this health endpoint:** The deployed IaC
source serves static health HTML and a publisher-written public status document
from an OAC-protected S3 origin. If the owner confirms the publication contains
only aggregate, non-personal, non-sensitive service state, prepare a 90-day
`ACCEPT RISK` for no WAF, with CloudFront HTTPS-only, S3 origin access restricted
to OAC, GET/HEAD-only behavior, no query/cookie forwarding, tight publisher
allowlist, cache disabled for current status, alarm/availability monitoring,
request-spend alerting, and a dated review. This does not mitigate volumetric
L3/L4 DDoS or guarantee request-cost containment. If health content is not
strictly public/aggregate, select the minimal WAF option instead. **Approval
requested:** choose time-bound `ACCEPT RISK` with owner attestation, or authorize
a separate reviewed IaC plan for WAF. No activation is included.

## 5. Bandit and dependency audit

Run `47086422459`: Bandit exit 1 with 2,235 results, including B103 HIGH at
`tests/test_ris_admin_credentials.py:159` and `:273`, and B103 MEDIUM at `:286`.
These are test fixtures deliberately creating permissive temporary modes to
prove that RIS rejects them; removing or mocking the mode-setting would weaken
the security regression tests, not fix a runtime permission assignment. Keep
the tests and do not suppress the scanner. No runtime change or owner-risk
acceptance was made; Security QA must decide how this test-only classification
is adjudicated under the existing scanner policy.

Formal classification proposal: retain all three permission-mode regression
fixtures unchanged; classify these as **intentional test-fixture behavior / no
production permission finding demonstrated**, but keep the scanner result
technically FAIL until Security QA's existing policy owner records whether
test-only B103 findings are eligible for a policy-approved test-path exclusion
or other approved scanner treatment. No `# nosec`, config suppression, or gate
weakening is proposed. The exact current artifact reports 2 HIGH + 1 MEDIUM and
2,232 LOW. Existing Security QA classification for the low findings is 2,035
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

## 6. Gate status and stop condition

At source `a320006528cdc533b2ff4b30b169746f327dbad2`, exact candidate provenance
was VERIFIED; candidate groups passed except `RIS_NATIVE` (3,400 passed,
0 failed, 128 unexpected skips). Worker bundle actual/expected hash matched,
39 DynamoDB Local tests passed, and the separate integrated XRepo baseline
remained 134/1 at the known active-pin test. Gitleaks, Trivy and Bandit gates
failed; CodeQL passed and pip-audit passed.

A technically safe runner fix forwards only a validated explicit HTTP loopback
`RIS_TEST_DYNAMODB_ENDPOINT` into RIS child jobs; arbitrary hosts, credentials,
paths and non-HTTP schemes remain stripped, and the subprocess network guard
still denies non-loopback access. Focused local tests previously passed 10/10.
**Hosted verification on exact commit `3fb5dd794dadbe3ba84c6ffdb47518eb801071b1`
is NOT VERIFIED:** there is no run for that SHA. The existing dispatch workflow
does not expose a targeted-only input and runs the full gate; it was not
dispatched to avoid accidentally rerunning full `UPGRADE_GATE` while residual
skips and owner decisions remain open. A targeted, non-full hosted mechanism
must be approved/available before claiming the runner fix hosted PASS.

The candidate upgrade review itself is owner-approved; candidate acceptance is
not. The active-pin defect remains separately FAIL; Gitleaks 1–17 remain
unresolved; KMS/health risk and WAF risk choices await data/security owners;
Bandit policy disposition remains open; hosted loopback verification and
128-skip resolution are outstanding. No full exact-HEAD `UPGRADE_GATE` was run.
The DSGVO acceptance remains **BLOCKED**: do not change the active pin, activate
erasure, or claim provider acceptance until technical evidence and formal
owner decisions close the relevant privacy/security gates.

AWS pricing references (public, checked 2026-12-03): [KMS pricing](https://aws.amazon.com/kms/pricing/),
[WAF pricing](https://aws.amazon.com/waf/pricing/),
[S3 SSE-KMS and Bucket Keys](https://docs.aws.amazon.com/AmazonS3/latest/userguide/UsingKMSEncryption.html).
Prices are estimates, not an account-specific quote; region/account/usage,
discounts, taxes, and AWS's 2027 WAF price transition must be confirmed before
approval.
