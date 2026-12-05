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
| GL-12 | `804a681f62e2a6ac5eba-1` | `docs/reports/RIS-JOBSEARCH-API-KEY-CONSOLIDATION.md:12` | Jobsearch API credential-management context. Separate issuer boundary; no exact match mapping or current status. **OPEN / unresolved; Jobsearch credential owner/operator `maynowak` must check.** |
| GL-13 | `9d44c89ae64206c1738b-1` | `docs/reports/RIS-JOBSEARCH-APIPROFILE-CREATE-02.md:194` | Jobsearch APIProfile output context; no match-to-profile/issuer mapping. **OPEN / unresolved; Jobsearch owner/operator `maynowak`.** |
| GL-14 | `9d44c89ae64206c1738b-2` | `docs/reports/RIS-JOBSEARCH-APIPROFILE-CREATE-02.md:211` | Jobsearch APIProfile context; historical profile status is not a current row-specific status. **OPEN / unresolved; Jobsearch owner/operator `maynowak`.** |
| GL-15 | `9d44c89ae64206c1738b-3` | `docs/reports/RIS-JOBSEARCH-APIPROFILE-CREATE-02.md:224` | Jobsearch APIProfile context; no match-to-issuer mapping. **OPEN / unresolved; Jobsearch owner/operator `maynowak`.** |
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
| Jobsearch API credential/APIProfile | GL-12–15; **Jobsearch system owner/operator `maynowak`** | Correlate each match to profile/issuer and verify current status. No RIS-side/new admin system. |
| RIS Product Admin | GL-16; RIS product-admin/security owner | Confirm architecture/issuer or fixture mapping; status/rejection evidence. |
| Security evidence provenance | GL-17 and GL-20; security scan/evidence owner | Resolve exact historical source/path provenance first, then identify the responsible owner. |

### Agent C scope: GL-12–16

**GL-12–15 — Jobsearch issuer-side request (approval pending).** The existing
producer evidence is limited to the Jobsearch API-key consolidation report
(GL-12) and APIProfile provisioning report (GL-13–15). Those reports describe
Jobsearch APIProfile/credential production, but do not establish that any
specific Gitleaks match is a particular profile, issued credential, or fixture.
The separate Jobsearch owner/operator, `maynowak`, is asked to correlate each
GL ID to its issuer/profile using protected scan evidence, then perform an
issuer-only status/rejection check without trying the candidate credential.
For any match confirmed usable, or whose validity cannot promptly be ruled out,
request owner approval for a separate issuer-side revoke/rotate operation.
Record the approval, affected GL IDs, issuer, service-impact/rollback owner,
and secret-free completion evidence. **No issuer was contacted or queried and
no credential was tested, revealed, or changed here.** Until that evidence is
returned, all four findings remain OPEN.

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

For each approved revocation/rotation request, the owner must record affected GL IDs, issuer/system, source/run correlation, reason, action, service-impact/rollback owner, approval reference, and secret-free verification evidence. **Approval status: pending.**

## Evidence boundary

The existing baseline rows, owner worksheet, historical run records, and auditlog were reused. Producer/system context is not treated as proof of authenticity or fixture status. No matched values, hashes/fingerprints of values, raw SARIF, or credential material are included here. No scan was rerun. GL-01–17 and GL-20 remain OPEN/HIGH; no risk acceptance is recorded.
