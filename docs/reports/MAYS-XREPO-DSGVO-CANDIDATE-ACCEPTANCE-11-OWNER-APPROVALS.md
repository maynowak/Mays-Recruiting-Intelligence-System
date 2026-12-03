# Candidate Acceptance 11 — Consolidated Owner Decisions

**Status: DECISIONS REQUIRED — no acceptance or AWS change authorized.**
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

**Approval requested (choose one):**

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
plan. Exact monthly cost requires approved rule count and measured/requested
volume. **Approval requested:** `REMEDIATE` under a separately reviewed IaC
change, or `ACCEPT RISK` with named owner, justification, review date and
compensating controls.

## 5. Bandit and dependency audit

Run `47086422459`: Bandit exit 1 with 2,235 results, including B103 HIGH at
`tests/test_ris_admin_credentials.py:159` and `:273`, and B103 MEDIUM at `:286`.
These are test fixtures deliberately creating permissive temporary modes to
prove that RIS rejects them; removing or mocking the mode-setting would weaken
the security regression tests, not fix a runtime permission assignment. Keep
the tests and do not suppress the scanner. No runtime change or owner-risk
acceptance was made; Security QA must decide how this test-only classification
is adjudicated under the existing scanner policy.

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

A technically safe runner fix now forwards only a validated explicit HTTP
loopback `RIS_TEST_DYNAMODB_ENDPOINT` into RIS child jobs; arbitrary hosts,
credentials, paths and non-HTTP schemes remain stripped, and the subprocess
network guard still denies non-loopback access. Its unit tests pass locally.
The fix must be pushed and verified by focused CI before considering a full
candidate gate. This packet does **not** approve the active-pin exception,
credential disposition, KMS/WAF choice or candidate acceptance. Do not rerun
the full `UPGRADE_GATE`, change the active pin, or activate erasure until the
required decisions are recorded and all remaining candidate prerequisites are
resolved.
