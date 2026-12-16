# Gitleaks owner reconciliation — GL-01–GL-20

**Status:** evidence mapping only; no scan rerun, credential test/contact/action, or secret-value disclosure. All rows remain visible in baseline V1. Existing evidence is not treated as proof of validity, expiry, or revocation unless specifically stated below.

## Exact mapping to existing baseline rows

GL-01–GL-17 refer to the stable rows in `docs/reports/RIS-GITLEAKS-CREDENTIAL-OWNER-DECISIONS-17.md`; the baseline IDs below are independently matched by the recorded path and line, not by ordinal assumption. Their existing producer/issuer worksheet records the producing report/run context but does not bind the finding to a credential or fixture.

| GL-ID | Exact baseline finding ID | Baseline source | Existing producer/fixture evidence and result |
|---|---|---|---|
| GL-01 | `8a9e6af101f7ebde2f26-1` | `docs/reports/RIS-B3-MACHINE-CREDENTIAL-ENTRYPOINT-IMPLEMENTATION-08-EXECUTION_LOG.md:112` | B3 entrypoint/lifecycle context exists; no row-to-issued/revoked credential or fixture-rejection correlation. **OPEN / unresolved.** |
| GL-02 | `7b65df7515da3bf88618-1` | `docs/reports/RIS-P17-CREDENTIAL-LIFECYCLE-E2E-06.md:58` | P17 lifecycle/run context exists; prior controlled lifecycle revocation records are not tied to this match. The sensitive-looking documentation span on this current line is now masked; surrounding test/run evidence is retained. The worksheet notes bearer checks intercepted by Cognito do not prove credential rejection. **OPEN / unresolved.** Masking is hygiene only and does not establish credential status. |
| GL-03 | `bb32b5ccfc5e220ca6e9-2` | `docs/reports/RIS-R08-DEV2-PARTNER-COLLISION-23.md:89` | R08 describes synthetic profiles/credentials and cleanup, but no exact match-to-fixture/issuer evidence. **OPEN / unresolved.** |
| GL-04 | `3edb3feea45c35b47bed-1` | `docs/reports/evidence/RIS-MO-RC-01-2026/07-roundtrip-pipeline.txt:7819` | Round-trip run provenance exists; no issuer record or fixture contract tied to this match. **OPEN / unresolved; Mays-Orders credential owner required.** |
| GL-05 | `c6a2331887c8e80baed4-1` | `docs/reports/RIS-DEV2-LIVE-CANARY-PREFLIGHT-20A.md:174` | Preflight documents no verified live subject/profile/entitlement or supplied credential; absence is not proof of fixture status. **OPEN / unresolved.** |
| GL-06 | `0fe148cf97f6a18bf12f-1` | `docs/reports/evidence/20A/canary-contract.json:10` | Existing canary contract only; no issuer acceptance or direct rejection evidence. **OPEN / unresolved.** |
| GL-07 | `e9bde80d1d089e37f843-1` | `docs/reports/RIS-ATS-RESULT-TRANSPORT-GATE-01.md:38` | Transport gate describes out-of-band provisioning and a secret reference, but not a mapping from this match to configured material. **OPEN / unresolved.** |
| GL-08 | `bb32b5ccfc5e220ca6e9-1` | `docs/reports/RIS-R08-DEV2-PARTNER-COLLISION-23.md:73` | R08 context only; no per-match contract or issuer status. **OPEN / unresolved.** |
| GL-09 | `bb32b5ccfc5e220ca6e9-3` | `docs/reports/RIS-R08-DEV2-PARTNER-COLLISION-23.md:113` | R08 run context only; no per-match provenance/status. **OPEN / unresolved.** |
| GL-10 | `bb32b5ccfc5e220ca6e9-4` | `docs/reports/RIS-R08-DEV2-PARTNER-COLLISION-23.md:117` | R08 run context only; no direct fixture rejection or issuer evidence. **OPEN / unresolved.** |
| GL-11 | `2ed0a51b0c7775e0f917-1` | `docs/reports/RIS-DEV2-TEST-IDENTITY-02-APPLY-READINESS-EXECUTION_LOG.md:9` | Secret-free design/readiness evidence exists; no issuer or exact-match mapping. **OPEN / unresolved.** |
| GL-12 | `804a681f62e2a6ac5eba-1` | `docs/reports/RIS-JOBSEARCH-API-KEY-CONSOLIDATION.md:12` | Exact scan-source location is APIProfile metadata for non-secret profile ID `aprof_6dcfd2a3097b460d`; it is not a credential identifier. Historical profile status is ACTIVE, not a current credential status. **OPEN pending current owner-side status check of the associated profile credentials.** |
| GL-13 | `9d44c89ae64206c1738b-1` | `docs/reports/RIS-JOBSEARCH-APIPROFILE-CREATE-02.md:194` | Exact scan-source field is `apiProfileId` with the same non-secret ID `aprof_6dcfd2a3097b460d`; this is not a credential identifier. **OPEN pending current owner-side status check of associated profile credentials.** |
| GL-14 | `9d44c89ae64206c1738b-2` | `docs/reports/RIS-JOBSEARCH-APIPROFILE-CREATE-02.md:211` | Exact scan-source field is `apiProfileId` with the same non-secret ID `aprof_6dcfd2a3097b460d` in the historical partner record. **OPEN pending current owner-side status check of associated profile credentials.** |
| GL-15 | `9d44c89ae64206c1738b-3` | `docs/reports/RIS-JOBSEARCH-APIPROFILE-CREATE-02.md:224` | Exact scan-source field is `apiProfileId` with the same non-secret ID, inside a credential-metadata record; adjacent `credentialId` is `cred_a3bfb5c470ec416f`, but is outside the SARIF match range. Historical record reports ACTIVE and expiry `2027-12-31`; no current status/revocation check is established. **OPEN pending current owner-side status check.** |
| GL-16 | `ed1c08b7ce164ecc19cd-1` | `docs/reports/RIS-P22-USER-AGENT-CAPABILITY-AND-PRODUCT-ADMIN-01-EXECUTION_LOG.md:72` | The historical line records a negative cross-user profile probe (User B attempts User A's profile and receives no result). Current Product Admin is existing JWT/role-authorized offer and entitlement management; tests deny plain users and reject role spoofing via body/header (`tests/test_p23_offer_product_admin.py`). The scanner's matched substring is not available in safe evidence, so the negative probe does not prove that exact match is only a fixture/profile identifier or that it grants admin access. **OPEN / exact-match-to-issuer-or-fixture unresolved.** No new admin system is proposed. |
| GL-17 | `4963d1ecca5d584c079d-1` | `docs/reports/RIS-MAYS-ORDERS-INTEGRATION-STATUS.md:23` | Historical SARIF location cannot be reconciled to source `0e8d2262bb1e637da1ab9617b41796c3dffb299e`: line 23 is blank in that revision. The current worksheet identifies a stale-source/path provenance issue. **OPEN / source and exact location unresolved; no issuer attribution.** |
| GL-18 | `8e1acb290d32ba48d408-1` | `docs/reports/MAYS-XREPO-DSGVO-CANDIDATE-ACCEPTANCE-11-RIS-EXECUTION_LOG.md:8` | Existing exact-run SARIF review identifies ordinary execution-summary prose, not a credential; prior wording and a later same-line sentence were reworded while retaining the historical run evidence. **FALSE_POSITIVE**, finding remains visible. |
| GL-19 | `526f86e9538cc9986b7a-1` | `tests/test_public_erasure_lifecycle.py:182` | Existing source/test evidence identifies a fixed local marker in fake-table/fake-S3 test `test_public_preview_execute_interrupt_resume_and_inspect`; existing focused run passed 1/1. **EXPECTED_TEST_BEHAVIOR**, finding remains visible. |
| GL-20 | `8d815a1040d40233d5fe-1` | `docs/reports/RIS-GITLEAKS-CREDENTIAL-OWNER-DECISIONS-17.md:318` | This is a historical `generic-api-key` alert, but line 318 does not exist in the recorded scan source `0e8d2262bb1e637da1ab9617b41796c3dffb299e` (the file has 276 lines there). The concrete historical text/match cannot be recovered from the current source-bound record, so no issuer/fixture or credential-status claim is justified. **OPEN / scan-location provenance unresolved.** |

GL-18/19 are contextual adjudications only; neither implies credential status for GL-01–17 or GL-20. The baseline changes only these two evidence-supported dispositions. No accepted-risk disposition is used; therefore no risk-acceptance owner/approval/expiry envelope is applicable.

## GL-02 documentation hygiene and credential status

The requested public-document masking is a **documentation-only hygiene edit**, not a product-code fix or credential disposition. On the specified current source line, exactly one long value-like span was masked as `[REDACTED]`; surrounding report context and the finding remain. No value was emitted or used. The existing pre-mask repository revision was retained (no history rewrite); no separate protected-copy location was verifiable here, so no claim of external protected retention is made. Even after masking, GL-02 stays OPEN until direct fixture rejection or issuer-side status evidence supports a disposition. Credential status is independent of documentation hygiene.

## Concrete credential-owner approval request (prepared, not approved)

**To:** repository Security owner and the relevant credential/system owners listed below. **Request:** authorize owner-only, read-only issuer status checks for GL-01–17 and GL-20 after exact row-to-issuer/fixture mapping; do not test/authenticate with candidate material. For any row confirmed usable—or whose validity cannot promptly be ruled out—approve a separate owner-executed revoke/rotate action. Retain secret-free completion/status references. This task did not perform issuer checks, contact owners, rotate or revoke credentials.

| Approval scope | IDs / accountable boundary | Required owner decision |
|---|---|---|
| RIS machine credential and P17 lifecycle | GL-01–02; respective RIS credential owners | Map match to issuer/fixture, then issuer status or direct rejection evidence. |
| RIS R08 partner collision | GL-03, GL-08–10; R08 and identified issuer owners | Per-row run/issuer mapping and status/rejection evidence. |
| Mays-Orders evidence and transport | GL-04, GL-07; Mays-Orders / secret-provisioning owner | Identify producer and issuer, then status/rejection evidence. |
| DEV2 canary and test identity | GL-05–06, GL-11; RIS DEV2 owner | Identify producer/issuer and status/rejection evidence. |
| Jobsearch API credential/APIProfile | GL-12–15; **Jobsearch system owner/operator `maynowak`** | Read-only current status/expiry/revocation check for credentials associated with the exact matched APIProfile ID. No RIS-side/new admin system. |
| RIS Product Admin | GL-16; RIS product-admin/security owner | Confirm architecture/issuer or fixture mapping; status/rejection evidence. |
| Security evidence provenance | GL-17 and GL-20; security scan/evidence owner | Resolve exact historical source/path provenance first, then identify the responsible owner. |

### Agent C scope: GL-12–16

**GL-12–15 — Jobsearch issuer-side request (approval pending).** Exact
scan-source SARIF ranges now establish that all four findings point to the
same non-secret APIProfile ID; GL-15's adjacent credential ID is outside the
match span. This maps the findings to the profile, not to four individual
credentials or a secret. The separate Jobsearch owner/operator, `maynowak`, is
asked to use the existing authorized read-only credential list/lifecycle path
for that profile and record current status, expiry, and revocation metadata
without testing candidate material. **That query was not run in this task**
because the existing principal-bound authorization mapping and store context
were not configured. Do not infer current status from the historical report.
No issuer was contacted, no credential was tested, revealed, or changed, and
all four findings remain OPEN pending the current metadata result or approved
disposition. Credential mutation remains outside this authorization.

**GL-16 — Product Admin architecture and boundary.** Its exact baseline row
points to the historical P22 execution-log line documenting a negative
cross-user `X-Api-Profile` probe. That evidence establishes only that the probe
returned no profiles; it does not identify the scanner match or prove fixture
status, issuer, or admin capability. The current RIS Product Admin described
by `tests/test_p23_offer_product_admin.py` is existing offer/entitlement
management: authenticated routes consume Gateway-authorized JWT claims,
management authorization derives from `actor["groups"]`, and domain
operations enforce it. Focused tests cover unauthenticated/plain-user/Staff
denial and rejection of role spoofing via headers or request body. This is
technical architectural context, not a match-to-issuer determination. No new
Jobsearch or RIS admin component and no product-code change are warranted by
the available exact-match evidence. Keep GL-16 OPEN pending protected
match-to-issuer-or-fixture correlation and owner-only status/rejection
evidence; request owner approval for issuer-side revoke/rotate only if
correlation and status warrant it.

**GL-18/19 remain out of scope for this task and unchanged.**

### GL-12–15 exact scan-source metadata and current-status check

The retained exact run is `47110572690`, scanned source
`502ba42b7d6ce0e09f8886333fb94f1e719fb81a`. Its SARIF result indices 12–15
map to GL-12–15 in the owner worksheet. Location ranges only (no matched text
or value read out): GL-12 line 12 columns 6–41; GL-13 line 194 columns 5–43;
GL-14 line 211 columns 7–45; GL-15 line 224 columns 5–43. All four ranges
overlap the same non-secret `apiProfileId` value, `aprof_6dcfd2a3097b460d`.
The GL-15 range is on the `apiProfileId` field; adjacent line 223 contains
credential metadata ID `cred_a3bfb5c470ec416f`, not the reported match.

Existing contract evidence says an APIProfile is not a credential; the
`X-Api-Profile` header is an untrusted selection hint, while authorization
requires a separate opaque bearer credential (`agents/ecosystem/credentials.py`
and `docs/API/API-STANDARD.md:253-305`). The historical 2026-10-21 report
records the associated profile as ACTIVE and the linked credential metadata as
ACTIVE with expiry `2027-12-31T23:59:59Z`. That is a historical snapshot, not
current issuer status or proof that the credential was not subsequently
revoked.

The requested current read-only `ris-admin apiprofile show` / `ris-admin
credential list --apiProfileId …` check was **not run**. At verification time
the execution context had no configured `RIS_ADMIN_AUTHORIZATION_FILE`,
`API_PROFILES_TABLE`, `CREDENTIALS_TABLE`, AWS profile/region, or RIS
project/environment. The existing CLI requires the owner-approved,
principal-bound authorization file and configured stores; no trust anchor,
principal, tenant, account, or table was inferred or created. Therefore current
credential `status`, `expiresAt`, and `revokedAt` remain unverified. Concrete
missing evidence: provide the already-authorized local trust-anchor mapping for
the executing principal/tenant and the intended existing RIS store context.
No AWS request, credential authentication, secret output, or credential
mutation was performed. Keep GL-12–15 OPEN pending that read-only status result
or an approved finding disposition based on the identifier-only match.

For each approved revocation/rotation request, the owner must record affected GL IDs, issuer/system, source/run correlation, reason, action, service-impact/rollback owner, approval reference, and secret-free verification evidence. **Approval status: pending.**

## Evidence boundary

The existing baseline rows, owner worksheet, historical run records, and auditlog were reused. Producer/system context is not treated as proof of authenticity or fixture status. No matched values, hashes/fingerprints of values, raw SARIF, or credential material are included here. No scan was rerun. GL-01–17 and GL-20 remain OPEN/HIGH; no risk acceptance is recorded.
